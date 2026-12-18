"""ACT practice tests on the 20 forms (A01-A20): full-length (English, Math, Reading) or one section.

An Attempt (kind FULL_LENGTH or SECTION, `practice_form` set) holds one AttemptSection per section, each
pinned to the ScoreTable version active when the test started. The server owns the clock: a section's time
runs from `AttemptSection.started_at` (set when the student presses Start) and is never paused, so closing
the tab and coming back resumes with the same time left. `Attempt.current` is the open question's index in
the open section. Answers autosave as Answer rows (correct=False until the section is graded).

Scores: raw = correct answers in the section, scale = ScoreTable.raw_to_scale[raw], and on a full-length
test composite = round(average of English, Math and Reading), halves rounded up.
"""
import json
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.utils import timezone
from rest_framework.exceptions import APIException, ValidationError

from learning import test_tools
from learning.act_dx import _passage_payload, _question_public
from learning.hooks import attempt_graded
from learning.models import (
    Answer,
    Attempt,
    AttemptSection,
    Exam,
    PracticeForm,
    Question,
    ScoreTable,
    TrapCode,
)

GRACE_SECONDS = 10  # network slack after the clock hits zero before an answer is refused
COMPOSITE_SECTIONS = ("act-english", "act-math", "act-reading")
SECTION_KEY = {"act-english": "english", "act-math": "math", "act-reading": "reading", "act-science": "science"}
KINDS = (Attempt.Kind.FULL_LENGTH, Attempt.Kind.SECTION)


def composite(scales):
    """ACT composite: the average of the section scale scores, rounded to the nearest whole number, .5 up."""
    return int((Decimal(sum(scales)) / Decimal(len(scales))).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def scale_for(table, raw):
    conv = table.raw_to_scale or []
    if not conv:
        raise ValidationError("This test has no score table.")
    return conv[max(0, min(raw, len(conv) - 1))]


# ---------- Catalog ----------


def forms():
    return list(
        PracticeForm.objects.filter(exam=Exam.ACT, usage=PracticeForm.Usage.ASSESSMENT)
        .prefetch_related("form_sections__section")
        .order_by("code")
    )


def _section_rows(form, counts, extended=False):
    timing = Attempt(extended_time=extended)  # the student's own limit: time and a half with extended time
    return [{"key": SECTION_KEY[fs.section.slug], "slug": fs.section.slug, "name": fs.section.name,
             "minutes": test_tools.seconds(timing, fs.time_minutes) // 60, "questions": counts.get(fs.id, 0)}
            for fs in form.form_sections.all() if fs.section.slug in SECTION_KEY]


def catalog(user):
    """Every ACT form with its sections, plus the student's open and finished sittings on it."""
    attempts = list(Attempt.objects.filter(user=user, kind__in=KINDS, exam=Exam.ACT).order_by("-started_at"))
    counts = dict(Question.all_objects.filter(form_section__form__exam=Exam.ACT).values("form_section").annotate(n=Count("id"))
                  .values_list("form_section", "n"))
    extended = test_tools.extended_pref(user)
    out = []
    for f in forms():
        mine = [a for a in attempts if a.practice_form_id == f.id]
        out.append({
            "code": f.code,
            "sections": _section_rows(f, counts, extended),
            "open": [{"id": a.id, "kind": a.kind, "section": (a.results or {}).get("only")} for a in mine
                     if a.status == Attempt.Status.IN_PROGRESS],
            "done": [{"id": a.id, "kind": a.kind, "section": (a.results or {}).get("only"),
                      "composite": (a.results or {}).get("composite"), "date": a.submitted_at.isoformat() if a.submitted_at else None}
                     for a in mine if a.status == Attempt.Status.SUBMITTED],
        })
    return out


# ---------- Start ----------


def _open_attempt(user, form, kind, only):
    for a in Attempt.objects.filter(user=user, practice_form=form, kind=kind, status=Attempt.Status.IN_PROGRESS).order_by("-started_at"):
        if (a.results or {}).get("only") == only:
            return a
    return None


def start(user, form_code, section=None):
    """Start (or resume the open) full-length test on a form, or one section of it. Returns (attempt, resumed)."""
    form = PracticeForm.objects.filter(code=form_code, exam=Exam.ACT).first()
    if form is None:
        raise ValidationError("That test doesn't exist.")
    if form.usage != PracticeForm.Usage.ASSESSMENT:
        raise ValidationError("That form is in the practice bank, not available as a test.")
    sections = [fs for fs in form.form_sections.select_related("section").order_by("order") if fs.section.slug in SECTION_KEY]
    if section:
        sections = [fs for fs in sections if fs.section.slug == section or SECTION_KEY[fs.section.slug] == section]
        if not sections:
            raise ValidationError("That section isn't on this test.")
        kind, only = Attempt.Kind.SECTION, sections[0].section.slug
    else:
        sections = [fs for fs in sections if fs.section.slug in COMPOSITE_SECTIONS]
        kind, only = Attempt.Kind.FULL_LENGTH, None
    if not sections:
        raise ValidationError("This test has no sections.")

    with transaction.atomic():
        # One open sitting per form/kind/section, even with tabs racing: lock the user's row (it always exists,
        # unlike the attempt rows a first start would lock), so concurrent starts queue up here.
        get_user_model().objects.select_for_update().filter(pk=user.pk).first()
        found = _open_attempt(user, form, kind, only)
        if found:
            return found, True  # a sitting already started stays open to its student, whatever their plan
        if kind == Attempt.Kind.FULL_LENGTH:
            from billing import gating

            # Counted under the user lock above, so two tabs can't both start a "first" free test. No gate while
            # billing is unavailable (Pro can't be bought yet).
            if gating.full_test_gated(user):
                raise gating.ProRequired(gating.FULL_TEST_PRO)
        tables = {}
        for fs in sections:
            table = ScoreTable.objects.filter(form_section=fs, is_active=True).first()
            if table is None:
                raise ValidationError(f"{form.code} {fs.section.name} has no score table yet.")
            tables[fs.id] = table
        qids = list(Question.all_objects.filter(form_section__in=sections).order_by("form_section__order", "num").values_list("id", flat=True))
        extended = test_tools.extended_pref(user)
        seconds = sum(test_tools.seconds(Attempt(extended_time=extended), fs.time_minutes) for fs in sections)
        try:
            attempt = Attempt.objects.create(
                user=user, kind=kind, exam=Exam.ACT, practice_form=form, question_ids=qids, extended_time=extended,
                time_limit=seconds, time_left=seconds, current=0, current_module=SECTION_KEY[sections[0].section.slug],
                results={"only": only} if only else {},
            )
        except IntegrityError as e:  # pragma: no cover - only the diagnostic has a uniqueness rule today
            raise ValidationError("Couldn't start the test. Try again.") from e
        AttemptSection.objects.bulk_create([AttemptSection(attempt=attempt, form_section=fs, score_table=tables[fs.id]) for fs in sections])
    return attempt, False


# ---------- Clock ----------


def _sections(attempt):
    return list(attempt.attempt_sections.select_related("form_section__section", "score_table").order_by("form_section__order"))


def _open_section(attempt):
    return next((s for s in _sections(attempt) if s.submitted_at is None), None)


def _limit(asec):
    return test_tools.seconds(asec.attempt, asec.form_section.time_minutes)


def remaining_seconds(asec, now=None):
    if asec.started_at is None:
        return _limit(asec)
    elapsed = ((now or timezone.now()) - asec.started_at).total_seconds()
    return max(0, int(_limit(asec) - elapsed))


def _expired(asec, now=None):
    if asec.started_at is None:
        return False
    return (now or timezone.now()) >= asec.started_at + timedelta(seconds=_limit(asec) + GRACE_SECONDS)


def _own_questions(asec):
    return list(Question.all_objects.filter(form_section=asec.form_section).select_related("form_passage").order_by("num"))


def maybe_autosubmit(attempt):
    """Submit every section whose time ran out (also the ones that ran out while the student was away)."""
    while attempt.status == Attempt.Status.IN_PROGRESS:
        asec = _open_section(attempt)
        if asec is None or not _expired(asec):
            break
        attempt = submit_section(attempt, asec.form_section.section.slug, only_if_expired=True)
    return attempt


def begin(attempt):
    """Start the open section's clock. Calling it again changes nothing."""
    attempt = maybe_autosubmit(attempt)
    asec = _open_section(attempt)
    if attempt.status == Attempt.Status.IN_PROGRESS and asec and asec.started_at is None:
        AttemptSection.objects.filter(pk=asec.pk, started_at__isnull=True).update(started_at=timezone.now())
    return attempt


def expire_open_section(attempt):
    """Move the open section's clock past its deadline. Tests use this instead of sleeping."""
    asec = _open_section(attempt)
    if asec:
        asec.started_at = timezone.now() - timedelta(seconds=_limit(asec) + GRACE_SECONDS + 1)
        asec.save(update_fields=["started_at"])
    return attempt


# ---------- State ----------


def state_payload(attempt):
    attempt = maybe_autosubmit(attempt)
    base = {"id": attempt.id, "kind": attempt.kind, "form": attempt.practice_form.code, "status": attempt.status}
    if attempt.status == Attempt.Status.SUBMITTED:
        return {**base, "phase": "done"}
    sections = _sections(attempt)
    asec = next(s for s in sections if s.submitted_at is None)
    fs = asec.form_section
    started = asec.started_at is not None
    # Questions and passages go out only once the section's clock is running: nothing to read untimed.
    qs = _own_questions(asec) if started else []
    answers = {a.question_id: a for a in Answer.objects.filter(attempt=attempt, question__in=qs)} if started else {}
    flagged = set(attempt.marked or [])
    passages, seen = [], set()
    for q in qs:
        if q.form_passage_id and q.form_passage_id not in seen:
            seen.add(q.form_passage_id)
            passages.append(_passage_payload(q.form_passage))
    return {
        **base,
        "phase": "section",
        "section": {"key": SECTION_KEY.get(fs.section.slug, fs.section.slug), "slug": fs.section.slug, "name": fs.section.name,
                    "minutes": _limit(asec) // 60, "directions": fs.directions,
                    "index": sections.index(asec), "count": len(sections)},
        "extended_time": attempt.extended_time,
        "tools": test_tools.payload(attempt, fs.section.slug, [q.id for q in qs]) if started else {"highlights": {}, "eliminated": {}},
        "sections": [{"key": SECTION_KEY.get(s.form_section.section.slug), "name": s.form_section.section.name,
                      "done": s.submitted_at is not None} for s in sections],
        "started": started,
        "question_count": Question.all_objects.filter(form_section=fs).count(),
        "remaining_seconds": remaining_seconds(asec),
        "current": min(attempt.current, max(0, len(qs) - 1)),
        "passages": passages,
        "questions": [dict(_question_public(q, answers.get(q.id), flagged), graph=_graph(answers.get(q.id))) for q in qs],
    }


# ---------- Answers ----------


class TimeUp(ValidationError):
    pass


def _writable_section(attempt):
    """Lock the sitting and return (attempt, open section). Call inside a transaction. Grading takes the same
    lock, so an answer can't land in a section while (or after) it is graded."""
    if attempt.status != Attempt.Status.IN_PROGRESS:
        raise ValidationError("This test is already finished.")
    attempt = maybe_autosubmit(attempt)
    attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
    asec = _open_section(attempt)
    if attempt.status != Attempt.Status.IN_PROGRESS or asec is None:
        raise TimeUp("Time is up for this section.")
    if asec.started_at is None:
        # The section the answer was for has been graded and the next one hasn't started.
        raise TimeUp("Time is up for this section.")
    return attempt, asec


@transaction.atomic
def save_answer(attempt, question_id, choice, guessed, flagged, time_ms, current=None):
    attempt, asec = _writable_section(attempt)
    q = Question.all_objects.filter(pk=question_id, form_section=asec.form_section).first()
    if q is None:
        raise ValidationError("That question isn't in this section.")
    if choice is not None and not 0 <= choice < len(q.choices):
        raise ValidationError("That answer choice doesn't exist.")
    source = Answer.Source.FULL_LENGTH if attempt.kind == Attempt.Kind.FULL_LENGTH else Answer.Source.SECTION
    Answer.objects.update_or_create(
        user=attempt.user, attempt=attempt, question=q,
        defaults={"choice": choice, "guessed": bool(guessed), "time_ms": time_ms, "correct": False, "source": source},
    )
    marked = set(attempt.marked or [])
    (marked.add if flagged else marked.discard)(q.id)
    attempt.marked = sorted(marked)
    fields = ["marked"]
    if current is not None:
        attempt.current = max(0, current)
        fields.append("current")
    attempt.save(update_fields=fields)


GRAPH_MAX_CHARS = 200_000  # matches the frame's MAX_STATE


def _graph(ans):
    return (ans.response or {}).get("desmos") if ans is not None and isinstance(ans.response, dict) else None


class GraphTooBig(APIException):
    """400 with {"detail": ...}, like the view's 413, so the app reads both the same way."""

    status_code = 400
    default_detail = "That graph is too big to save."
    default_code = "graph_too_big"


@transaction.atomic
def save_graph(attempt, question_id, graph, ordering=None):
    """Keep the student's Desmos graph for one question of the open Math section (or clear it with None).
    It never touches the answer itself. `ordering` is (tab, seq) as for the test tools (test_tools.stale): a
    tab's older graph save that lands late is ignored."""
    attempt, asec = _writable_section(attempt)
    if SECTION_KEY.get(asec.form_section.section.slug) != "math":
        raise ValidationError("The calculator is only for Math.")
    if graph is not None and not isinstance(graph, dict):
        raise ValidationError("A graph must be a Desmos state object.")
    # Characters, as the frame counts them (JSON.stringify: no spaces, "é" as one character).
    if graph is not None and len(json.dumps(graph, ensure_ascii=False, separators=(",", ":"))) > GRAPH_MAX_CHARS:
        raise GraphTooBig()
    q = Question.all_objects.filter(pk=question_id, form_section=asec.form_section).first()
    if q is None:
        raise ValidationError("That question isn't in this section.")
    tools = dict(attempt.tools or {})
    if test_tools.stale(tools, f"g:{q.id}", ordering):
        return
    if ordering is not None:
        attempt.tools = tools
        attempt.save(update_fields=["tools"])  # the sitting is locked (_writable_section)
    source = Answer.Source.FULL_LENGTH if attempt.kind == Attempt.Kind.FULL_LENGTH else Answer.Source.SECTION
    ans, _ = Answer.objects.get_or_create(
        user=attempt.user, attempt=attempt, question=q, defaults={"choice": None, "correct": False, "source": source}
    )
    response = dict(ans.response) if isinstance(ans.response, dict) else {}
    if graph is None:
        response.pop("desmos", None)
    else:
        response["desmos"] = graph
    # .update() skips auto_now: set updated_at so a graph edit counts as activity (services.record_timed_study).
    Answer.objects.filter(pk=ans.pk).update(response=response or None, updated_at=timezone.now())


@transaction.atomic
def save_tools(attempt, data):
    """An eliminator or highlighter update for the open section. Returns the section's tools."""
    attempt, asec = _writable_section(attempt)
    qs = _own_questions(asec)
    refs = {q.form_passage.ref for q in qs if q.form_passage_id}
    return test_tools.apply(attempt, asec.form_section.section.slug, data, {q.id: len(q.choices) for q in qs}, refs)


@transaction.atomic
def save_position(attempt, current):
    attempt, asec = _writable_section(attempt)
    n = Question.all_objects.filter(form_section=asec.form_section).count()
    attempt.current = max(0, min(current, n - 1))
    attempt.save(update_fields=["current"])


# ---------- Grading ----------


@transaction.atomic
def submit_section(attempt, section, only_if_expired=False):
    """Grade the open section, but only if it is `section` (a slug or key such as "act-math" or "math").
    A repeated, late or racing submit for a section that is already graded does nothing, so it can never
    grade the next section unseen. Returns the attempt, fresh from the database."""
    attempt = Attempt.objects.select_for_update(of=("self",)).select_related("practice_form").get(pk=attempt.pk)
    if attempt.status != Attempt.Status.IN_PROGRESS:
        return attempt
    asec = _open_section(attempt)
    if asec is None:
        return finish(attempt)
    slug = asec.form_section.section.slug
    if section not in (slug, SECTION_KEY.get(slug)):
        return attempt
    expired = _expired(asec)
    if only_if_expired and not expired:
        return attempt
    timed_out = expired
    qs = _own_questions(asec)
    key = {q.id: q.answer for q in qs}
    rows = list(Answer.objects.filter(attempt=attempt, question__in=qs).values_list("id", "question_id", "choice"))
    right = [aid for aid, qid, choice in rows if choice is not None and choice == key[qid]]
    # Queryset updates: no Answer save signals fire for sitting answers (Lane 6 applies them in apply_attempt).
    Answer.objects.filter(id__in=right).update(correct=True)
    Answer.objects.filter(attempt=attempt, question__in=qs).exclude(id__in=right).update(correct=False)
    raw = len(right)
    from learning.services import record_timed_study

    record_timed_study(attempt.user, asec.started_at, _limit(asec), Answer.objects.filter(attempt=attempt, question__in=qs),
                       timed_out=expired)
    asec.raw_score = raw
    asec.scale_score = scale_for(asec.score_table, raw)
    asec.submitted_at = timezone.now()
    if asec.started_at is None:
        asec.started_at = asec.submitted_at
    asec.save(update_fields=["raw_score", "scale_score", "submitted_at", "started_at"])
    timed = list((attempt.results or {}).get("timed_out") or [])
    if timed_out:
        timed.append(asec.form_section.section.slug)
    nxt = _open_section(attempt)
    attempt.results = {**(attempt.results or {}), "timed_out": timed}
    attempt.current = 0
    if nxt is None:
        return finish(attempt)
    attempt.current_module = SECTION_KEY[nxt.form_section.section.slug]
    attempt.save(update_fields=["results", "current", "current_module"])
    return attempt


def finish(attempt):
    from learning import mastery
    from learning.services import XP_PER_CORRECT, get_profile

    sections = _sections(attempt)
    rows = []
    for s in sections:
        fs = s.form_section
        rows.append({"key": SECTION_KEY.get(fs.section.slug), "slug": fs.section.slug, "name": fs.section.name,
                     "raw": s.raw_score, "max_raw": fs.max_raw, "scale": s.scale_score,
                     "score_table_version": s.score_table.version, "estimated": s.score_table.is_estimated,
                     "seconds": int((s.submitted_at - s.started_at).total_seconds()) if s.started_at and s.submitted_at else None})
    by_slug = {r["slug"]: r["scale"] for r in rows}
    comp = None
    if attempt.kind == Attempt.Kind.FULL_LENGTH and all(by_slug.get(s) is not None for s in COMPOSITE_SECTIONS):
        comp = composite([by_slug[s] for s in COMPOSITE_SECTIONS])
    answers = Answer.objects.filter(attempt=attempt)
    correct = answers.filter(correct=True).count()
    results = {
        **(attempt.results or {}),
        "form": attempt.practice_form.code,
        "sections": rows,
        "composite": comp,
        "correct": correct,
        "total": len(attempt.question_ids),
    }
    attempt.results = results
    attempt.status = Attempt.Status.SUBMITTED
    attempt.submitted_at = timezone.now()
    attempt.current_module = ""
    attempt.time_left = 0
    attempt.save()

    skill_ids = list(answers.values_list("question__skill_id", flat=True).distinct())
    mastery.update_mastery(attempt.user, skill_ids)
    profile = get_profile(attempt.user)
    profile.xp += XP_PER_CORRECT * correct
    profile.save(update_fields=["xp"])
    attempt_graded(attempt, "test_complete", {
        "exam": "act", "form": results["form"], "kind": attempt.kind, "composite": comp,
        **{r["key"]: r["scale"] for r in rows},  # flat: english/math/reading scale scores
    })
    return attempt


def results_payload(attempt):
    """The score report: composite and section scores, per-question time, the skills missed most, and a review
    of every question with the student's answer, the key and the explanation. Only for a submitted sitting."""
    r = attempt.results or {}
    sections, review, passages = [], [], {}
    traps = {t.code: t.description for t in TrapCode.objects.all()}
    answers = {a.question_id: a for a in Answer.objects.filter(attempt=attempt)}
    flagged = set(attempt.marked or [])
    missed = {}
    scored = {row.get("slug"): row for row in r.get("sections") or []}
    for asec in _sections(attempt):
        fs = asec.form_section
        key = SECTION_KEY.get(fs.section.slug, fs.section.slug)
        qs = list(Question.all_objects.filter(form_section=fs).select_related("form_passage", "skill").order_by("num"))
        times = []
        for q in qs:
            ans = answers.get(q.id)
            choice = None if ans is None else ans.choice
            ok = bool(ans and ans.correct)
            letters = q.choice_letters()
            pref = None
            if q.form_passage_id:
                pref = f"{key}:{q.form_passage.ref}"
                if pref not in passages:
                    passages[pref] = _passage_payload(q.form_passage)
            trap = None
            if choice is not None and not ok:
                trap = traps.get((q.distractors or {}).get(str(choice)))
            t = ans.time_ms if ans is not None and ans.time_ms else None
            if t:
                times.append(t)
            review.append({
                "section": key, "id": q.id, "num": q.num, "stem": q.stem or q.prompt, "choices": q.choices,
                "letters": letters, "choice": choice, "answer": q.answer, "correct": ok,
                "guessed": bool(ans and ans.guessed), "flagged": q.id in flagged, "time_ms": t,
                "explanation": q.explanation, "trap": trap, "passage": pref, "table": q.table,
                "skill": {"slug": q.skill.slug, "name": q.skill.name, "page": q.skill.code is None},
            })
            if not ok:
                m = missed.setdefault(q.skill_id, {"slug": q.skill.slug, "name": q.skill.name, "page": q.skill.code is None,
                                                   "missed": 0, "blank": 0, "total": 0, "section": key})
                m["missed"] += 1
                m["blank"] += choice is None
        for q in qs:  # totals per skill, for "missed 3 of 5"
            if q.skill_id in missed:
                missed[q.skill_id]["total"] += 1
        row = scored.get(fs.section.slug) or {}
        n = len(qs)
        sections.append({
            **row, "key": key, "name": fs.section.name, "questions": n,
            "answered": sum(1 for q in qs if answers.get(q.id) and answers[q.id].choice is not None),
            "avg_seconds": round(sum(times) / len(times) / 1000) if times else None,
            "pace_seconds": round(fs.time_minutes * 60 / n) if n else None,  # the official minutes per question
        })
    skills = sorted(missed.values(), key=lambda m: (-m["missed"], -m["missed"] / max(1, m["total"]), m["name"]))
    return {
        "id": attempt.id, "kind": attempt.kind, "form": r.get("form"), "status": attempt.status,
        "composite": r.get("composite"), "sections": sections, "correct": r.get("correct"),
        "total": r.get("total"), "timed_out": r.get("timed_out") or [],
        "submitted_at": attempt.submitted_at.isoformat() if attempt.submitted_at else None,
        "skills_missed": skills[:12],
        "review": review,
        "passages": passages,
    }
