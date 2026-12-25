"""ACT-DX1 sitting: start, module state, answers, routing, finish. SAT diagnostic is unchanged."""
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.db.models import Count
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from learning import test_tools
from learning.act_diagnostic_scoring import Diagnostic, SCORER_VERSION
from learning.models import (
    Answer,
    Attempt,
    DiagnosticForm,
    DiagnosticModule,
    Exam,
    Question,
    SkillMastery,
    TrapCode,
)
from learning.services import XP_PER_CORRECT, get_profile

GRACE_SECONDS = 10


def active_dx():
    return DiagnosticForm.objects.filter(exam=Exam.ACT, is_active=True).get()


def _module(form, code):
    return DiagnosticModule.objects.select_related("section").get(diagnostic=form, code=code)


def _questions(module):
    return list(Question.objects.filter(diagnostic_module=module).select_related("skill", "form_passage").order_by("num"))


def _responses(attempt):
    rows = {
        a.question_id: a
        for a in Answer.objects.filter(attempt=attempt, question__diagnostic_module__isnull=False)
    }
    out = []
    for code in attempt.served_modules:
        for q in Question.objects.filter(
            diagnostic_module__code=code, diagnostic_module__diagnostic__code="ACT-DX1"
        ).order_by("num"):
            a = rows.get(q.id)
            out.append({
                "item": q.origin,
                "choice": None if a is None else a.choice,
                "guessed": bool(a and a.guessed),
                "time_ms": None if a is None else a.time_ms,
            })
    return out


def _started(attempt):
    """A module's clock runs only after the student presses Start on its intro screen."""
    return attempt.module_started_at is not None


def _deadline(attempt, module):
    if not _started(attempt):
        return None
    return attempt.module_started_at + timedelta(seconds=test_tools.seconds(attempt, module.time_minutes) + GRACE_SECONDS)


def _expired(attempt, module):
    deadline = _deadline(attempt, module)
    return deadline is not None and timezone.now() >= deadline


def remaining_seconds(attempt, module):
    limit = test_tools.seconds(attempt, module.time_minutes)
    if not _started(attempt):
        return limit
    elapsed = (timezone.now() - attempt.module_started_at).total_seconds()
    return max(0, int(limit - elapsed))


def begin_module(attempt):
    """Start the open module's clock. Calling it again is a no-op."""
    if attempt.status != Attempt.Status.IN_PROGRESS or not attempt.current_module or _started(attempt):
        return attempt
    attempt.module_started_at = timezone.now()
    attempt.save(update_fields=["module_started_at"])
    return attempt


def _open_act(user):
    return Attempt.objects.filter(
        user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=Exam.ACT, status=Attempt.Status.IN_PROGRESS
    ).first()


def _completed_act(user):
    return (
        Attempt.objects.filter(user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=Exam.ACT, status=Attempt.Status.SUBMITTED)
        .order_by("-submitted_at")
        .first()
    )


def start(user):
    open_ = _open_act(user)
    if open_:
        return open_, False
    done = _completed_act(user)
    if done:
        return done, True
    form = active_dx()
    first = Diagnostic.from_db(form).next_module([], [])
    module = _module(form, first)
    qs = _questions(module)
    extended = test_tools.extended_pref(user)
    limit = test_tools.seconds(Attempt(extended_time=extended), module.time_minutes)
    try:
        with transaction.atomic():
            attempt = Attempt.objects.create(
                user=user,
                kind=Attempt.Kind.DIAGNOSTIC,
                exam=Exam.ACT,
                question_ids=[q.id for q in qs],
                extended_time=extended,
                time_limit=limit,
                time_left=limit,
                served_modules=[],
                current_module=first,
                module_started_at=None,
            )
        return attempt, False
    except IntegrityError:
        open_ = _open_act(user)
        if open_:
            return open_, False
        done = _completed_act(user)
        if done:
            return done, True
        raise


def _passage_payload(p):
    if not p:
        return None
    body = p.body or {}
    return {
        "ref": p.ref,
        "label": p.label,
        "title": p.title,
        "genre": p.genre,
        "source": p.source,
        "paragraphs": body.get("paragraphs") or [],
        "parts": body.get("parts") or [],
        "table": p.table if isinstance(p.table, dict) else None,
        "tables": p.table if isinstance(p.table, list) else None,
    }


def _question_public(q, answer_row, flagged):
    letters = q.choice_letters()
    return {
        "id": q.id,
        "num": q.num,
        "letters": letters,
        "stem": q.stem or q.prompt,
        "choices": q.choices,
        "table": q.table,
        "boxed": q.boxed,
        "passage_ref": q.form_passage.ref if q.form_passage_id else None,
        "choice": None if answer_row is None else answer_row.choice,
        "guessed": bool(answer_row and answer_row.guessed),
        "flagged": q.id in flagged,
        "time_ms": None if answer_row is None else answer_row.time_ms,
    }


def state_payload(attempt):
    form = active_dx()
    if not attempt.current_module:
        return {
            "id": attempt.id,
            "exam": "act",
            "status": attempt.status,
            "phase": "science_optional",
            "served_modules": attempt.served_modules,
            "remaining_seconds": 0,
        }
    module = _module(form, attempt.current_module)
    expired = _expired(attempt, module)
    qs = _questions(module)
    answers = {a.question_id: a for a in Answer.objects.filter(attempt=attempt, question_id__in=[q.id for q in qs])}
    flagged = set(attempt.marked or [])
    passages = []
    seen = set()
    for q in qs:
        if q.form_passage_id and q.form_passage_id not in seen:
            seen.add(q.form_passage_id)
            passages.append(_passage_payload(q.form_passage))
    flow = (form.config or {}).get("flow") or ["E", "M1", "M2", "R", "S"]
    return {
        "id": attempt.id,
        "exam": "act",
        "status": attempt.status,
        "phase": "module",
        "module": {
            "code": module.code,
            "section": module.section.name,
            "key": SECTION_KEY.get(module.section.slug, ""),  # the app shows the calculator on "math"
            "stage": module.stage,
            "route": module.route,
            "optional": module.optional,
            "time_minutes": test_tools.seconds(attempt, module.time_minutes) // 60,
            "directions": module.directions,
        },
        "extended_time": attempt.extended_time,
        "tools": test_tools.payload(attempt, module.code, [q.id for q in qs]) if _started(attempt) else {"highlights": {}, "eliminated": {}},
        "passages": passages,
        "questions": [_question_public(q, answers.get(q.id), flagged) for q in qs],
        "remaining_seconds": 0 if expired else remaining_seconds(attempt, module),
        "started": _started(attempt),
        "expired": expired,
        "served_modules": attempt.served_modules,
        "flow": flow,
        "progress": {"done": len(attempt.served_modules), "current": module.code, **_overall(form, attempt, module, flow)},
    }


def _overall(form, attempt, module, flow):
    """Where the open module sits in the whole diagnostic: questions in the modules before it, and the total
    across the modules this student will take (Science only once they are in it)."""
    counts = dict(DiagnosticModule.objects.filter(diagnostic=form).annotate(n=Count("questions")).values_list("code", "n"))
    cfg = form.config or {}
    routing = cfg.get("routing") or {}
    optional = set(cfg.get("optional_modules") or [])
    served = [c for c in attempt.served_modules if c != module.code]
    mine = {*served, module.code}
    with_optional = bool(mine & optional)
    total = 0
    for step in flow:
        if step in optional and not with_optional:
            continue
        rule = routing.get(step) or {}
        codes = [step] if step in counts else [rule.get("hard"), rule.get("easy")]
        total += counts.get(next((c for c in codes if c in mine), codes[0]), 0)
    return {"before": sum(counts.get(c, 0) for c in served), "total": total}


def expire_open_module(attempt):
    """Move the module clock past the deadline. Tests use this instead of sleeping."""
    if not attempt.current_module:
        return attempt
    module = _module(active_dx(), attempt.current_module)
    attempt.module_started_at = timezone.now() - timedelta(seconds=test_tools.seconds(attempt, module.time_minutes) + GRACE_SECONDS + 1)
    attempt.save(update_fields=["module_started_at"])
    return attempt


def save_answer(attempt, question_id, choice, guessed, flagged, time_ms):
    """Save one answer in the open module. Locks the sitting (submit_module takes the same lock) and checks the
    module on the fresh row, so a late answer can't land in a closed module or change routing after it."""
    with transaction.atomic():
        attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
        if not _expired_now(attempt):
            return _save_answer_locked(attempt, question_id, choice, guessed, flagged, time_ms)
        submit_module(attempt, expected=attempt.current_module)
    # Outside the block, so the timed-out submit above commits.
    raise ValidationError("Time is up for this module.")


def save_tools(attempt, data):
    """An eliminator or highlighter update for the open module (same lock and time check as an answer)."""
    with transaction.atomic():
        attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
        if attempt.status != Attempt.Status.IN_PROGRESS or not attempt.current_module or not _started(attempt):
            raise ValidationError("No open module.")
        if not _expired_now(attempt):
            qs = _questions(_module(active_dx(), attempt.current_module))
            refs = {q.form_passage.ref for q in qs if q.form_passage_id}
            return test_tools.apply(attempt, attempt.current_module, data, {q.id: len(q.choices) for q in qs}, refs)
    raise ValidationError("Time is up for this module.")


def _expired_now(attempt):
    if attempt.status != Attempt.Status.IN_PROGRESS or not attempt.current_module or not _started(attempt):
        return False
    return _expired(attempt, _module(active_dx(), attempt.current_module))


def _save_answer_locked(attempt, question_id, choice, guessed, flagged, time_ms):
    form = active_dx()
    if attempt.status != Attempt.Status.IN_PROGRESS:
        raise ValidationError("This diagnostic is already finished.")
    if not attempt.current_module:
        raise ValidationError("No open module.")
    module = _module(form, attempt.current_module)
    if not _started(attempt):
        begin_module(attempt)
    q = Question.objects.filter(pk=question_id, diagnostic_module=module).first()
    if q is None:
        raise ValidationError("That question is not in this module.")
    if choice is not None and (choice < 0 or choice >= len(q.choices)):
        raise ValidationError("Invalid choice.")
    ans, _ = Answer.objects.update_or_create(
        user=attempt.user,
        attempt=attempt,
        question=q,
        defaults={
            "choice": choice,
            "guessed": bool(guessed),
            "time_ms": time_ms,
            "correct": False,
            "source": Answer.Source.DIAGNOSTIC,
        },
    )
    marked = set(attempt.marked or [])
    if flagged:
        marked.add(q.id)
    else:
        marked.discard(q.id)
    attempt.marked = sorted(marked)
    attempt.save(update_fields=["marked"])
    return ans


def _open_science(attempt, responses):
    dx = Diagnostic.from_db()
    nxt = dx.next_module(attempt.served_modules, responses, include_science=True)
    return nxt == "S"


@transaction.atomic
def submit_module(attempt, include_science=None, expected=None):
    """Close the open module and open the next. Locks the sitting; with `expected` (the module code being
    submitted), a repeated or racing submit for a module that is already closed changes nothing."""
    attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
    if attempt.status != Attempt.Status.IN_PROGRESS:
        return attempt
    if expected is not None and attempt.current_module != expected:
        return attempt
    form = active_dx()
    dx = Diagnostic.from_db(form)

    if not attempt.current_module:
        if include_science is None:
            return attempt
        responses = _responses(attempt)
        nxt = dx.next_module(attempt.served_modules, responses, include_science=bool(include_science))
        if nxt is None:
            return finish(attempt)
        return _open_module(attempt, form, nxt)

    module = _module(form, attempt.current_module)
    code = module.code
    from learning.services import record_timed_study

    # attempt.time_limit is this module's limit (set in _open_module).
    record_timed_study(attempt.user, attempt.module_started_at, attempt.time_limit,
                       Answer.objects.filter(attempt=attempt, question__diagnostic_module=module),
                       timed_out=_expired(attempt, module))
    served = list(attempt.served_modules)
    if code not in served:
        served.append(code)
    attempt.served_modules = served
    attempt.current_module = ""
    attempt.module_started_at = None
    attempt.save(update_fields=["served_modules", "current_module", "module_started_at"])

    responses = _responses(attempt)
    if _open_science(attempt, responses) and "S" not in served:
        nxt = dx.next_module(served, responses, include_science=False)
        if nxt is None:
            # Science is the only remaining step.
            return attempt
        return _open_module(attempt, form, nxt)

    nxt = dx.next_module(served, responses, include_science=False)
    if nxt is None:
        if _open_science(attempt, responses):
            return attempt  # science_optional
        return finish(attempt)
    return _open_module(attempt, form, nxt)


def _open_module(attempt, form, code):
    module = _module(form, code)
    qs = _questions(module)
    attempt.current_module = code
    attempt.module_started_at = None  # clock starts on begin_module
    attempt.question_ids = [q.id for q in qs]
    attempt.time_limit = attempt.time_left = test_tools.seconds(attempt, module.time_minutes)
    attempt.current = 0
    attempt.save()
    return attempt


@transaction.atomic
def finish(attempt):
    from learning.mastery import update_mastery

    dx = Diagnostic.from_db()
    responses = _responses(attempt)
    include = "S" in attempt.served_modules
    scored = dx.score(responses, include_science=include, time_multiplier=test_tools.EXTENDED if attempt.extended_time else 1)
    composite = scored.get("composite") or {}
    rng = composite.get("range") or [1, 1]
    results = {
        **scored,
        "scorer_version": SCORER_VERSION,
        "low": rng[0],
        "high": rng[1],
        "mid": composite.get("estimate") or rng[0],
    }
    qs = list(Question.objects.filter(origin__in=[r["item"] for r in responses], diagnostic_module__isnull=False))
    by_origin = {q.origin: q for q in qs}
    skills = {}
    correct_total = 0
    for r in responses:
        q = by_origin.get(r["item"])
        if not q:
            continue
        ok = r.get("choice") is not None and r["choice"] == q.answer
        correct_total += int(ok)
        Answer.objects.filter(attempt=attempt, question=q).update(correct=ok)
        k = skills.setdefault(q.skill_id, {"total": 0, "correct": 0, "not_easy": 0})
        k["total"] += 1
        k["correct"] += int(ok)
        k["not_easy"] += q.difficulty != "easy"

    moved = 0
    for sk_id, k in skills.items():
        m, _ = SkillMastery.objects.get_or_create(user=attempt.user, skill_id=sk_id)
        m.attempted += k["total"]
        m.correct += k["correct"]
        earned = 1 if k["correct"] == k["total"] and k["not_easy"] else 0
        if earned > m.level:
            m.level = earned
            moved += 1
        m.save()
    update_mastery(attempt.user, list(skills))

    profile = get_profile(attempt.user)
    profile.xp += XP_PER_CORRECT * correct_total
    profile.save(update_fields=["xp"])

    results["skills_moved"] = moved
    results["correct"] = correct_total
    results["total"] = len(responses)
    attempt.results = results
    attempt.status = Attempt.Status.SUBMITTED
    attempt.submitted_at = timezone.now()
    attempt.current_module = ""
    attempt.save()
    from family.events import test_completed

    from learning.hooks import attempt_graded

    transaction.on_commit(lambda: test_completed(attempt))
    attempt_graded(attempt, "diagnostic_complete", {"exam": "act", "low": results["low"], "high": results["high"]})
    return attempt


def maybe_autosubmit(attempt):
    if attempt.status != Attempt.Status.IN_PROGRESS or not attempt.current_module:
        return attempt
    module = _module(active_dx(), attempt.current_module)
    if _expired(attempt, module):
        return submit_module(attempt, expected=attempt.current_module)
    return attempt


SECTION_KEY = {
    "act-english": "english",
    "act-math": "math",
    "act-reading": "reading",
    "act-science": "science",
}


def _category_label(dx, section_key, subskill):
    from learning.act_diagnostic_scoring import category_of

    cat = category_of(subskill) if subskill else ""
    meta = ((dx.dx.get("categories") or {}).get(section_key) or {}).get(cat) or {}
    return meta.get("label") or cat


def results_payload(attempt):
    from learning.act_diagnostic_scoring import Diagnostic

    r = attempt.results or {}
    dx = Diagnostic.from_db()
    traps = {t.code: t.description for t in TrapCode.objects.all()}
    review = []
    for code in attempt.served_modules:
        module = DiagnosticModule.objects.select_related("section").get(diagnostic__code="ACT-DX1", code=code)
        section_key = SECTION_KEY.get(module.section.slug, module.section.name.lower())
        section_name = module.section.name
        for q in _questions(module):
            ans = Answer.objects.filter(attempt=attempt, question=q).first()
            letters = q.choice_letters()
            yours = None if ans is None or ans.choice is None else letters[ans.choice]
            trap = None
            if ans and ans.choice is not None and ans.choice != q.answer:
                trap = traps.get((q.distractors or {}).get(str(ans.choice)))
            review.append({
                "section": section_name,
                "section_key": section_key,
                "id": q.id,
                "num": q.num,
                "stem": q.stem or q.prompt,
                "choices": q.choices,
                "letters": letters,
                "yours": yours,
                "answer": letters[q.answer],
                "correct": bool(ans and ans.correct),
                "guessed": bool(ans and ans.guessed),
                "explanation": q.explanation,
                "trap": trap,
                "category": _category_label(dx, section_key, q.subskill_code) or q.skill.name,
                "passage": _passage_payload(q.form_passage) if q.form_passage_id else None,
                "table": q.table,
            })
    return {
        "id": attempt.id,
        "exam": "act",
        "kind": "diagnostic",
        "status": attempt.status,
        "result": r,
        "review": review,
    }


def diagnostic_overview_act():
    form = DiagnosticForm.objects.filter(exam=Exam.ACT, is_active=True).first()
    if not form:
        return {"questions": 0, "minutes": 0, "domains": 0}
    cfg = form.config or {}
    minutes = (cfg.get("times") or {}).get("core") or 30
    return {"questions": 30, "minutes": minutes, "domains": 4, "optional_minutes": (cfg.get("times") or {}).get("optional") or 6}
