"""SAT practice tests on the forms (S01-S20): full-length (Reading and Writing, then Math) or one section.

Each section is adaptive, as in SAT-DX1: module 1, then the easier or harder module 2, picked by how many module 1
questions were right (PracticeFormSection.routing). The pieces are the T1 runner's (learning/act_runner.py):

- An Attempt (kind FULL_LENGTH or SECTION, exam SAT, `practice_form` set) holds one AttemptSection per section,
  pinned to the ScoreTable version active at the start.
- The server owns the clock, one module at a time: `Attempt.current_module` is the open module and
  `module_started_at` is when the student pressed Start on its intro. The clock never pauses, so a closed tab
  resumes with the same time left, and a module whose time ran out is submitted on the next request.
- `Attempt.question_ids` holds every question served so far; `served_modules` the modules already submitted.
- Answers autosave as Answer rows (a choice, or typed text for a student-produced response), correct=False
  until their module is graded.

Scores: a section's raw score is its questions right in module 1 plus module 2. Its scale score comes from the
section's ScoreTable for the module 2 tier the student took ({"easier": [...], "harder": [...]}); the total is
the sum of the two section scores. The tables are estimates (ScoreTable.is_estimated).
"""
import json
import re
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from learning import test_tools
from learning.act_runner import GRACE_SECONDS, GRAPH_MAX_CHARS, KINDS, GraphTooBig, TimeUp
from learning.hooks import attempt_graded
from learning.models import (
    Answer,
    Attempt,
    AttemptSection,
    ContentStatus,
    Exam,
    FormModule,
    PracticeForm,
    Question,
    ScoreTable,
    TrapCode,
)
from learning.graders import SPR_BOX_NEGATIVE, SPR_BOX_POSITIVE
from learning.practice import is_correct

SECTION_KEY = {"sat-rw": "reading_writing", "sat-math": "math"}
SECTION_NAME = {"reading_writing": "Reading and Writing", "math": "Math"}
SECTION_ORDER = ("sat-rw", "sat-math")
# Bluebook's answer box (facts.md): 5 characters for a positive answer, 6 for a negative one (with the sign).
SPR_MAX_POSITIVE, SPR_MAX_NEGATIVE = SPR_BOX_POSITIVE, SPR_BOX_NEGATIVE
SPR_TEXT = re.compile(r"^[0-9./-]*$")


def _key(fs):
    return SECTION_KEY[fs.section.slug]


def scale_for(table, tier, raw):
    conv = (table.raw_to_scale or {}).get(tier) if isinstance(table.raw_to_scale, dict) else None
    if not conv:
        raise ValidationError("This test has no score table.")
    return conv[max(0, min(raw, len(conv) - 1))]


# ---------- Catalog ----------


def forms():
    """Published SAT forms kept whole for full-length tests. Draft forms never reach students."""
    return list(
        PracticeForm.objects.filter(exam=Exam.SAT, usage=PracticeForm.Usage.ASSESSMENT, status=ContentStatus.PUBLISHED)
        .prefetch_related("form_sections__section", "form_sections__modules")
        .order_by("code")
    )


def _section_rows(form, counts, extended=False):
    timing = Attempt(extended_time=extended)
    rows = []
    for fs in form.form_sections.all():
        if fs.section.slug not in SECTION_KEY:
            continue
        mods = {m.stage: m for m in fs.modules.all()}  # either module 2 tier has the same count and time
        served = [mods[s] for s in (1, 2) if s in mods]
        rows.append({"key": _key(fs), "slug": fs.section.slug, "name": SECTION_NAME[_key(fs)],
                     "minutes": sum(test_tools.seconds(timing, m.time_minutes) for m in served) // 60,
                     "questions": sum(counts.get(m.id, 0) for m in served), "modules": len(served)})
    return rows


def catalog(user):
    """Every published SAT form with its sections, plus the student's open and finished sittings on it."""
    attempts = list(Attempt.objects.filter(user=user, kind__in=KINDS, exam=Exam.SAT).order_by("-started_at"))
    counts = dict(Question.objects.filter(form_module__isnull=False, form_section__form__exam=Exam.SAT)
                  .values("form_module").annotate(n=Count("id")).values_list("form_module", "n"))
    extended = test_tools.extended_pref(user)
    out = []
    for f in forms():
        mine = [a for a in attempts if a.practice_form_id == f.id]
        out.append({
            "code": f.code,
            "sections": _section_rows(f, counts, extended),
            "open": [{"id": a.id, "kind": a.kind, "section": (a.results or {}).get("only")} for a in mine
                     if a.status == Attempt.Status.IN_PROGRESS],
            "done": [{"id": a.id, "kind": a.kind, "section": (a.results or {}).get("only"), "total": (a.results or {}).get("total_score"),
                      "date": a.submitted_at.isoformat() if a.submitted_at else None}
                     for a in mine if a.status == Attempt.Status.SUBMITTED],
        })
    return out


# ---------- Start ----------


def _open_attempt(user, form, kind, only):
    for a in Attempt.objects.filter(user=user, practice_form=form, kind=kind, status=Attempt.Status.IN_PROGRESS).order_by("-started_at"):
        if (a.results or {}).get("only") == only:
            return a
    return None


def _first(fs):
    return fs.modules.get(stage=1)


def _module_questions(module):
    return list(Question.objects.filter(form_module=module).select_related("form_passage", "skill").order_by("num"))


def start(user, form_code, section=None):
    """Start (or resume the open) full-length test on a form, or one section of it. Returns (attempt, resumed)."""
    form = PracticeForm.objects.filter(code=form_code, exam=Exam.SAT, status=ContentStatus.PUBLISHED).first()
    if form is None:
        raise ValidationError("That test doesn't exist.")
    if form.usage != PracticeForm.Usage.ASSESSMENT:
        raise ValidationError("That form is in the practice bank, not available as a test.")
    sections = sorted((fs for fs in form.form_sections.select_related("section") if fs.section.slug in SECTION_KEY),
                      key=lambda fs: SECTION_ORDER.index(fs.section.slug))
    if section:
        sections = [fs for fs in sections if section in (fs.section.slug, _key(fs))]
        if not sections:
            raise ValidationError("That section isn't on this test.")
        kind, only = Attempt.Kind.SECTION, sections[0].section.slug
    else:
        kind, only = Attempt.Kind.FULL_LENGTH, None
    if not sections:
        raise ValidationError("This test has no sections.")

    with transaction.atomic():
        # One open sitting per form/kind/section, even with tabs racing (the T1 runner's user-row lock).
        get_user_model().objects.select_for_update().filter(pk=user.pk).first()
        found = _open_attempt(user, form, kind, only)
        if found:
            return found, True
        if kind == Attempt.Kind.FULL_LENGTH:
            from billing import gating

            # The same free-test count as the ACT (gating counts full-length sittings on any exam).
            if gating.full_test_gated(user):
                raise gating.ProRequired(gating.FULL_TEST_PRO)
        tables = {}
        for fs in sections:
            table = ScoreTable.objects.filter(form_section=fs, is_active=True).first()
            if table is None:
                raise ValidationError(f"{form.code} {fs.section.name} has no score table yet.")
            tables[fs.id] = table
        extended = test_tools.extended_pref(user)
        timing = Attempt(extended_time=extended)
        seconds = 0
        for fs in sections:
            mods = {m.stage: m for m in fs.modules.all()}
            seconds += sum(test_tools.seconds(timing, mods[s].time_minutes) for s in (1, 2) if s in mods)
        first = _first(sections[0])
        attempt = Attempt.objects.create(
            user=user, kind=kind, exam=Exam.SAT, practice_form=form, extended_time=extended,
            question_ids=[q.id for q in _module_questions(first)], served_modules=[], current_module=first.code,
            time_limit=seconds, time_left=seconds, current=0, results={"only": only} if only else {},
        )
        AttemptSection.objects.bulk_create([AttemptSection(attempt=attempt, form_section=fs, score_table=tables[fs.id]) for fs in sections])
    return attempt, False


# ---------- Clock ----------


def _sections(attempt):
    return sorted(attempt.attempt_sections.select_related("form_section__section", "score_table"),
                  key=lambda s: SECTION_ORDER.index(s.form_section.section.slug))


def _open_section(attempt):
    return next((s for s in _sections(attempt) if s.submitted_at is None), None)


def _current(attempt):
    """The open module, or None once the sitting is over."""
    if not attempt.current_module:
        return None
    return FormModule.objects.select_related("form_section__section").filter(
        form_section__form=attempt.practice_form_id, code=attempt.current_module).first()


def _limit(attempt, module):
    return test_tools.seconds(attempt, module.time_minutes)


def remaining_seconds(attempt, module, now=None):
    if attempt.module_started_at is None:
        return _limit(attempt, module)
    elapsed = ((now or timezone.now()) - attempt.module_started_at).total_seconds()
    return max(0, int(_limit(attempt, module) - elapsed))


def _expired(attempt, module, now=None):
    if attempt.module_started_at is None:
        return False
    return (now or timezone.now()) >= attempt.module_started_at + timedelta(seconds=_limit(attempt, module) + GRACE_SECONDS)


def maybe_autosubmit(attempt):
    """Submit every module whose time ran out (also while the student was away)."""
    while attempt.status == Attempt.Status.IN_PROGRESS:
        module = _current(attempt)
        if module is None or not _expired(attempt, module):
            break
        attempt = submit_module(attempt, module.code, only_if_expired=True)
    return attempt


def begin(attempt):
    """Start the open module's clock. Calling it again changes nothing."""
    attempt = maybe_autosubmit(attempt)
    if attempt.status == Attempt.Status.IN_PROGRESS and attempt.current_module and attempt.module_started_at is None:
        now = timezone.now()
        if Attempt.objects.filter(pk=attempt.pk, current_module=attempt.current_module, module_started_at__isnull=True).update(module_started_at=now):
            asec = _open_section(attempt)
            if asec and asec.started_at is None:
                AttemptSection.objects.filter(pk=asec.pk, started_at__isnull=True).update(started_at=now)
        attempt.refresh_from_db()
    return attempt


def expire_open_module(attempt):
    """Move the open module's clock past its deadline. Tests use this instead of sleeping."""
    module = _current(attempt)
    if module:
        attempt.module_started_at = timezone.now() - timedelta(seconds=_limit(attempt, module) + GRACE_SECONDS + 1)
        attempt.save(update_fields=["module_started_at"])
    return attempt


# ---------- State ----------


def passage_payload(p):
    if not p:
        return None
    body = p.body or {}
    return {"ref": p.ref, "genre": p.genre, "source": p.source, "paragraphs": body.get("paragraphs") or [],
            "parts": body.get("parts") or [], "intro": body.get("intro") or "", "notes": body.get("notes") or [],
            "table": p.table if isinstance(p.table, dict) else None}


def _graph(ans):
    return (ans.response or {}).get("desmos") if ans is not None and isinstance(ans.response, dict) else None


def _question_public(q, ans, flagged):
    return {
        "id": q.id, "num": q.num, "letters": list("ABCD"), "stem": q.stem or q.prompt, "choices": q.choices,
        "spr": q.is_spr, "table": q.table, "passage_ref": q.form_passage.ref if q.form_passage_id else None,
        "choice": None if ans is None else ans.choice, "text": "" if ans is None else ans.text,
        "guessed": bool(ans and ans.guessed), "flagged": q.id in flagged,
        "time_ms": None if ans is None else ans.time_ms, "graph": _graph(ans),
    }


def _steps(attempt, sections):
    """The sitting's modules in order, as the student sees them (module 2's tier isn't shown)."""
    served = set(attempt.served_modules or [])
    out = []
    for s in sections:
        key = _key(s.form_section)
        for stage in (1, 2):
            codes = set(s.form_section.modules.filter(stage=stage).values_list("code", flat=True))
            out.append({"section": key, "name": SECTION_NAME[key], "module": stage, "done": bool(codes & served),
                        "current": attempt.current_module in codes})
    return out


def state_payload(attempt):
    attempt = maybe_autosubmit(attempt)
    base = {"id": attempt.id, "exam": "sat", "kind": attempt.kind, "form": attempt.practice_form.code, "status": attempt.status}
    if attempt.status == Attempt.Status.SUBMITTED:
        return {**base, "phase": "done"}
    sections = _sections(attempt)
    module = _current(attempt)
    fs = module.form_section
    key = _key(fs)
    asec = next(s for s in sections if s.form_section_id == fs.id)
    started = attempt.module_started_at is not None
    # Questions and passages go out only once the module's clock is running: nothing to read untimed.
    qs = _module_questions(module) if started else []
    answers = {a.question_id: a for a in Answer.objects.filter(attempt=attempt, question__in=qs)} if started else {}
    flagged = set(attempt.marked or [])
    passages, seen = [], set()
    for q in qs:
        if q.form_passage_id and q.form_passage_id not in seen:
            seen.add(q.form_passage_id)
            passages.append(passage_payload(q.form_passage))
    return {
        **base,
        "phase": "module",
        "section": {"key": key, "slug": fs.section.slug, "name": SECTION_NAME[key],
                    "index": sections.index(asec), "count": len(sections)},
        "module": {"code": module.code, "stage": module.stage, "title": module.title, "directions": module.directions,
                   "minutes": _limit(attempt, module) // 60},
        "steps": _steps(attempt, sections),
        # Between sections (after module 2 of Reading and Writing): facts.md has the 10-minute break.
        "after_break": module.stage == 1 and sections.index(asec) > 0,
        "extended_time": attempt.extended_time,
        "calculator": key == "math",
        "tools": test_tools.payload(attempt, module.code, [q.id for q in qs]) if started else {"highlights": {}, "eliminated": {}},
        "started": started,
        "question_count": Question.objects.filter(form_module=module).count(),
        "remaining_seconds": remaining_seconds(attempt, module),
        "current": min(attempt.current, max(0, len(qs) - 1)),
        "passages": passages,
        "questions": [_question_public(q, answers.get(q.id), flagged) for q in qs],
    }


# ---------- Answers ----------


def _writable_module(attempt):
    """Lock the sitting and return (attempt, open module). Call inside a transaction. Grading takes the same lock,
    so an answer can't land in a module while (or after) it is graded."""
    if attempt.status != Attempt.Status.IN_PROGRESS:
        raise ValidationError("This test is already finished.")
    attempt = maybe_autosubmit(attempt)
    attempt = Attempt.objects.select_for_update(of=("self",)).select_related("practice_form").get(pk=attempt.pk)
    module = _current(attempt)
    if attempt.status != Attempt.Status.IN_PROGRESS or module is None or attempt.module_started_at is None:
        # Graded already, and the next module hasn't started.
        raise TimeUp("Time is up for this module.")
    return attempt, module


def _own_question(module, question_id):
    q = Question.objects.filter(pk=question_id, form_module=module).first()
    if q is None:
        raise ValidationError("That question isn't in this module.")
    return q


def _source(attempt):
    return Answer.Source.FULL_LENGTH if attempt.kind == Attempt.Kind.FULL_LENGTH else Answer.Source.SECTION


@transaction.atomic
def save_answer(attempt, question_id, choice=None, text="", guessed=False, flagged=False, time_ms=None, current=None):
    attempt, module = _writable_module(attempt)
    q = _own_question(module, question_id)
    text = (text or "").strip()
    if q.is_spr:
        if choice is not None:
            raise ValidationError("Type your answer for this question.")
        limit = SPR_MAX_NEGATIVE if text.startswith("-") else SPR_MAX_POSITIVE
        if len(text) > limit or not SPR_TEXT.match(text):
            raise ValidationError(f"Answers are up to {SPR_MAX_POSITIVE} characters ({SPR_MAX_NEGATIVE} with a minus sign): "
                                  "digits, a decimal point, a fraction bar or a minus sign.")
    else:
        if text:
            raise ValidationError("Choose an answer for this question.")
        if choice is not None and not 0 <= choice < len(q.choices):
            raise ValidationError("That answer choice doesn't exist.")
    Answer.objects.update_or_create(
        user=attempt.user, attempt=attempt, question=q,
        defaults={"choice": choice, "text": text, "guessed": bool(guessed), "time_ms": time_ms, "correct": False, "source": _source(attempt)},
    )
    marked = set(attempt.marked or [])
    (marked.add if flagged else marked.discard)(q.id)
    attempt.marked = sorted(marked)
    fields = ["marked"]
    if current is not None:
        attempt.current = max(0, current)
        fields.append("current")
    attempt.save(update_fields=fields)


@transaction.atomic
def save_graph(attempt, question_id, graph, ordering=None):
    """Keep the student's Desmos graph for one Math question (or clear it with None). Never touches the answer."""
    attempt, module = _writable_module(attempt)
    if _key(module.form_section) != "math":
        raise ValidationError("The calculator is only for Math.")
    if graph is not None and not isinstance(graph, dict):
        raise ValidationError("A graph must be a Desmos state object.")
    if graph is not None and len(json.dumps(graph, ensure_ascii=False, separators=(",", ":"))) > GRAPH_MAX_CHARS:
        raise GraphTooBig()
    q = _own_question(module, question_id)
    tools = dict(attempt.tools or {})
    if test_tools.stale(tools, f"g:{q.id}", ordering):
        return
    if ordering is not None:
        attempt.tools = tools
        attempt.save(update_fields=["tools"])
    ans, _ = Answer.objects.get_or_create(user=attempt.user, attempt=attempt, question=q,
                                          defaults={"choice": None, "correct": False, "source": _source(attempt)})
    response = dict(ans.response) if isinstance(ans.response, dict) else {}
    if graph is None:
        response.pop("desmos", None)
    else:
        response["desmos"] = graph
    Answer.objects.filter(pk=ans.pk).update(response=response or None, updated_at=timezone.now())


@transaction.atomic
def save_tools(attempt, data):
    """An eliminator or highlighter update for the open module. Returns the module's tools."""
    attempt, module = _writable_module(attempt)
    qs = _module_questions(module)
    refs = {q.form_passage.ref for q in qs if q.form_passage_id}
    return test_tools.apply(attempt, module.code, data, {q.id: len(q.choices) for q in qs}, refs)


@transaction.atomic
def save_position(attempt, current):
    attempt, module = _writable_module(attempt)
    n = Question.objects.filter(form_module=module).count()
    attempt.current = max(0, min(current, n - 1))
    attempt.save(update_fields=["current"])


# ---------- Grading ----------


def _right(q, ans):
    if ans is None:
        return False
    if q.is_spr:
        return bool(ans.text) and is_correct(q, text=ans.text)
    return ans.choice is not None and is_correct(q, choice=ans.choice)


def _grade(attempt, module):
    """Mark the module's answers right or wrong. Returns its raw score."""
    qs = _module_questions(module)
    rows = {a.question_id: a for a in Answer.objects.filter(attempt=attempt, question__in=qs)}
    right = [rows[q.id].id for q in qs if _right(q, rows.get(q.id))]
    # Queryset updates: no Answer save signals fire for sitting answers (knowledge applies them in apply_attempt).
    Answer.objects.filter(id__in=right).update(correct=True)
    Answer.objects.filter(attempt=attempt, question__in=qs).exclude(id__in=right).update(correct=False)
    return len(right)


@transaction.atomic
def submit_module(attempt, module_code, only_if_expired=False):
    """Grade the open module, but only if it is `module_code`. A repeated, late or racing submit for a module that
    is already graded does nothing, so it can never grade the next module unseen. Then open the next module:
    module 2 of the section by the routing rule, or the next section's module 1, or finish the sitting.
    Returns the attempt, fresh from the database."""
    from learning.services import record_timed_study

    attempt = Attempt.objects.select_for_update(of=("self",)).select_related("practice_form").get(pk=attempt.pk)
    if attempt.status != Attempt.Status.IN_PROGRESS:
        return attempt
    module = _current(attempt)
    if module is None:
        return finish(attempt)
    if module.code != module_code:
        return attempt
    expired = _expired(attempt, module)
    if only_if_expired and not expired:
        return attempt
    now = timezone.now()
    started = attempt.module_started_at or now
    raw = _grade(attempt, module)
    record_timed_study(attempt.user, started, _limit(attempt, module),
                       Answer.objects.filter(attempt=attempt, question__form_module=module), timed_out=expired)
    results = dict(attempt.results or {})
    mods = dict(results.get("modules") or {})
    mods[module.code] = {"raw": raw, "seconds": min(_limit(attempt, module), int((now - started).total_seconds()))}
    results["modules"] = mods
    if expired:
        results["timed_out"] = [*(results.get("timed_out") or []), module.code]
    attempt.served_modules = [*(attempt.served_modules or []), module.code]
    fs = module.form_section
    nxt = None
    if module.stage == 1:
        rule = fs.routing or {}
        nxt = rule["hard"] if raw >= rule.get("hard_if_score_at_least", 0) else rule["easy"]
    else:
        asec = AttemptSection.objects.select_related("score_table").get(attempt=attempt, form_section=fs)
        first = next(m for m in fs.modules.all() if m.stage == 1)
        total = (mods.get(first.code) or {}).get("raw", 0) + raw
        asec.raw_score = total
        asec.scale_score = scale_for(asec.score_table, module.tier, total)
        asec.submitted_at = now
        asec.started_at = asec.started_at or started
        asec.save(update_fields=["raw_score", "scale_score", "submitted_at", "started_at"])
        following = _open_section(attempt)
        nxt = _first(following.form_section).code if following else None
    attempt.results = results
    attempt.current = 0
    attempt.module_started_at = None
    if nxt is None:
        attempt.current_module = ""
        attempt.save(update_fields=["results", "current", "module_started_at", "current_module", "served_modules"])
        return finish(attempt)
    nxt_module = FormModule.objects.get(form_section__form=attempt.practice_form_id, code=nxt)
    attempt.current_module = nxt
    attempt.question_ids = [*attempt.question_ids, *(q.id for q in _module_questions(nxt_module))]
    attempt.save(update_fields=["results", "current", "module_started_at", "current_module", "served_modules", "question_ids"])
    return attempt


def finish(attempt):
    from learning import mastery
    from learning.services import XP_PER_CORRECT, get_profile

    rows = []
    tiers = {}
    for s in _sections(attempt):
        fs = s.form_section
        tier = next((m.tier for m in fs.modules.all() if m.stage == 2 and m.code in (attempt.served_modules or [])), "")
        tiers[_key(fs)] = tier
        rows.append({"key": _key(fs), "slug": fs.section.slug, "name": SECTION_NAME[_key(fs)],
                     "raw": s.raw_score, "max_raw": fs.max_raw, "scale": s.scale_score, "tier": tier,
                     "score_table_version": s.score_table.version, "estimated": s.score_table.is_estimated,
                     "seconds": sum((attempt.results or {}).get("modules", {}).get(m.code, {}).get("seconds", 0)
                                    for m in fs.modules.all() if m.code in (attempt.served_modules or []))})
    total = None
    if attempt.kind == Attempt.Kind.FULL_LENGTH and len(rows) == 2 and all(r["scale"] is not None for r in rows):
        total = sum(r["scale"] for r in rows)
    answers = Answer.objects.filter(attempt=attempt)
    correct = answers.filter(correct=True).count()
    attempt.results = {**(attempt.results or {}), "form": attempt.practice_form.code, "sections": rows, "total_score": total,
                       "correct": correct, "total": len(attempt.question_ids)}
    attempt.status = Attempt.Status.SUBMITTED
    attempt.submitted_at = timezone.now()
    attempt.current_module = ""
    attempt.module_started_at = None
    attempt.time_left = 0
    attempt.save()

    mastery.update_mastery(attempt.user, list(answers.values_list("question__skill_id", flat=True).distinct()))
    profile = get_profile(attempt.user)
    profile.xp += XP_PER_CORRECT * correct
    profile.save(update_fields=["xp"])
    attempt_graded(attempt, "test_complete", {
        "exam": "sat", "form": attempt.practice_form.code, "kind": attempt.kind, "total": total,
        **{r["key"]: r["scale"] for r in rows},  # flat: reading_writing / math section scores
        **{f"{k}_tier": v for k, v in tiers.items()},
    })
    return attempt


# ---------- Score report ----------


def results_payload(attempt):
    """The score report: total and section scores, per-question time, the skills missed most, and a review of
    every question served with the student's answer, the key and the explanation. Only for a submitted sitting."""
    r = attempt.results or {}
    traps = {t.code: t.description for t in TrapCode.objects.all()}
    answers = {a.question_id: a for a in Answer.objects.filter(attempt=attempt)}
    flagged = set(attempt.marked or [])
    scored = {row.get("slug"): row for row in r.get("sections") or []}
    served = attempt.served_modules or []
    sections, review, passages, missed = [], [], {}, {}
    for asec in _sections(attempt):
        fs = asec.form_section
        key = _key(fs)
        mods = [m for m in fs.modules.order_by("order") if m.code in served]
        times, n, answered = [], 0, 0
        for m in mods:
            for q in Question.all_objects.filter(form_module=m, id__in=attempt.question_ids).select_related("form_passage", "skill").order_by("num"):
                n += 1
                ans = answers.get(q.id)
                given = ans is not None and (ans.text if q.is_spr else ans.choice is not None)
                answered += bool(given)
                ok = bool(ans and ans.correct)
                pref = None
                if q.form_passage_id:
                    pref = f"{m.code}:{q.form_passage.ref}"
                    passages.setdefault(pref, passage_payload(q.form_passage))
                trap = None
                if given and not ok:
                    tag = str(ans.text) if q.is_spr else str(ans.choice)
                    trap = traps.get((q.distractors or {}).get(tag))
                t = ans.time_ms if ans is not None and ans.time_ms else None
                if t:
                    times.append(t)
                review.append({
                    "section": key, "module": m.stage, "id": q.id, "num": q.num, "stem": q.stem or q.prompt,
                    "choices": q.choices, "letters": list("ABCD"), "spr": q.is_spr,
                    "choice": None if ans is None else ans.choice, "text": "" if ans is None else ans.text,
                    "answer": None if q.is_spr else q.answer, "spr_answers": q.spr_answers or [],
                    "correct": ok, "blank": not given, "guessed": bool(ans and ans.guessed), "flagged": q.id in flagged,
                    "time_ms": t, "explanation": q.explanation, "trap": trap, "passage": pref, "table": q.table,
                    "skill": {"slug": q.skill.slug, "name": q.skill.name, "page": q.skill.code is None},
                })
                entry = missed.setdefault(q.skill_id, {"slug": q.skill.slug, "name": q.skill.name, "page": q.skill.code is None,
                                                       "missed": 0, "blank": 0, "total": 0, "section": key})
                entry["total"] += 1
                if not ok:
                    entry["missed"] += 1
                    entry["blank"] += not given
        minutes = sum(m.time_minutes for m in mods)
        sections.append({
            **(scored.get(fs.section.slug) or {}), "key": key, "name": SECTION_NAME[key], "questions": n, "answered": answered,
            "avg_seconds": round(sum(times) / len(times) / 1000) if times else None,
            "pace_seconds": round(minutes * 60 / n) if n else None,  # the SAT's minutes per question
        })
    skills = sorted((m for m in missed.values() if m["missed"]), key=lambda m: (-m["missed"], -m["missed"] / max(1, m["total"]), m["name"]))
    return {
        "id": attempt.id, "exam": "sat", "kind": attempt.kind, "form": r.get("form"), "status": attempt.status,
        "total_score": r.get("total_score"), "sections": sections, "correct": r.get("correct"), "total": r.get("total"),
        "timed_out": r.get("timed_out") or [], "estimated": any(s.get("estimated") for s in sections),
        "submitted_at": attempt.submitted_at.isoformat() if attempt.submitted_at else None,
        "skills_missed": skills[:12], "review": review, "passages": passages,
    }
