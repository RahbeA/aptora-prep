"""SAT-DX1 sitting: adaptive, module by module.

Flow is RW1 → RW2 (easy or hard) → M1 → M2 (easy or hard). Each module has its own clock, which starts when
the student presses Start on the module's intro screen. A finished module is locked; the next module's
questions are added to `attempt.question_ids`, so that list always holds every question served so far.
Answers live in `attempt.answers` ({question id: choice index, or typed text for typed-answer items})
until the last module is submitted and `services.grade` scores the whole sitting.
"""
from django.db import transaction
from django.utils import timezone

from learning.models import Attempt, DiagnosticForm, DiagnosticModule, Exam, Question
from learning.practice import is_correct


def active_form():
    return DiagnosticForm.objects.filter(exam=Exam.SAT, is_active=True).first()


def is_sat_dx(attempt):
    return attempt.exam == Exam.SAT and attempt.kind == Attempt.Kind.DIAGNOSTIC and bool(attempt.served_modules or attempt.current_module)


def _module(form, code):
    return DiagnosticModule.objects.select_related("section").get(diagnostic=form, code=code)


def module_questions(form, code):
    return list(Question.objects.filter(diagnostic_module__diagnostic=form, diagnostic_module__code=code).order_by("num"))


def _form_for(attempt):
    """The form an attempt was served from (its first module's form), falling back to the active one."""
    code = (attempt.served_modules or [attempt.current_module])[0]
    q = Question.all_objects.filter(id__in=attempt.question_ids, diagnostic_module__code=code).select_related(
        "diagnostic_module__diagnostic").first()
    return q.diagnostic_module.diagnostic if q else active_form()


def _answer(attempt, q):
    return (attempt.answers or {}).get(str(q.id))


def _correct(q, given):
    if given is None or given == "":
        return False
    if q.is_spr:
        return is_correct(q, text=str(given))
    return isinstance(given, int) and is_correct(q, choice=given)


def next_module(form, attempt):
    """The next module code in the flow, or None when the sitting is complete."""
    cfg = form.config or {}
    served = list(attempt.served_modules or [])
    for step in cfg.get("flow") or []:
        rule = (cfg.get("routing") or {}).get(step)
        if rule:
            if rule["hard"] in served or rule["easy"] in served:
                continue
            score = sum(_correct(q, _answer(attempt, q)) for q in module_questions(form, rule["after"]))
            return rule["hard"] if score >= rule.get("hard_if_score_at_least", 0) else rule["easy"]
        if step not in served:
            return step
    return None


def total_questions(form):
    """Questions in a full sitting: one module per flow step (routed steps count the easy version)."""
    cfg = form.config or {}
    n = 0
    for step in cfg.get("flow") or []:
        rule = (cfg.get("routing") or {}).get(step)
        n += len(module_questions(form, rule["easy"] if rule else step))
    return n


def overview():
    form = active_form()
    if not form:
        return {"questions": 0, "minutes": 0, "domains": 0}
    minutes = (form.config.get("times") or {}).get("core") or sum(
        m.time_minutes for m in form.modules.all() if not m.route or m.route == "easy")
    sections = {m.section_id for m in form.modules.all()}
    from learning.models import Domain

    return {"questions": total_questions(form), "minutes": minutes,
            "domains": Domain.objects.filter(section_id__in=sections).count()}


def _open(attempt, form, code):
    module = _module(form, code)
    ids = [q.id for q in module_questions(form, code)]
    attempt.current_module = code
    attempt.module_started_at = None
    attempt.question_ids = [i for i in attempt.question_ids if i not in ids] + ids
    attempt.time_limit = attempt.time_left = module.time_minutes * 60
    attempt.current = 0
    attempt.save()
    return attempt


def start(user):
    form = active_form()
    if form is None:
        raise ValueError("The SAT diagnostic isn't loaded.")
    attempt = Attempt(user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=Exam.SAT, question_ids=[], served_modules=[],
                      time_limit=0, time_left=0)
    return _open(attempt, form, next_module(form, attempt))


def begin(attempt):
    """Start the open module's clock (the student pressed Start on its intro screen)."""
    if attempt.status == Attempt.Status.IN_PROGRESS and attempt.current_module and not attempt.module_started_at:
        attempt.module_started_at = timezone.now()
        attempt.save(update_fields=["module_started_at"])


def current_ids(attempt):
    if not attempt.current_module:
        return []
    ids = set(q.id for q in module_questions(_form_for(attempt), attempt.current_module))
    return [i for i in attempt.question_ids if i in ids]


@transaction.atomic
def submit_module(attempt, expected=None):
    """Lock the open module and open the next one. Grades the sitting after the last module.
    Returns True when the whole diagnostic is finished. With `expected` (the module code being submitted),
    a repeated or racing submit for a module that is already closed changes nothing."""
    from learning.services import grade

    attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
    if expected and attempt.status == Attempt.Status.IN_PROGRESS and attempt.current_module != expected:
        return False

    if attempt.status != Attempt.Status.IN_PROGRESS or not attempt.current_module:
        return attempt.status == Attempt.Status.SUBMITTED
    form = _form_for(attempt)
    used = (attempt.results or {}).get("seconds_before", 0) + max(0, attempt.time_limit - attempt.time_left)
    attempt.served_modules = [*attempt.served_modules, attempt.current_module]
    attempt.results = {"seconds_before": used}
    nxt = next_module(form, attempt)
    if nxt is None:
        attempt.current_module = ""
        attempt.save()
        grade(attempt)
        return True
    _open(attempt, form, nxt)
    return False


def route_of(attempt, section_id):
    """'hard' or 'easy' for the second module the student got in this section, else ''."""
    form = _form_for(attempt)
    for m in DiagnosticModule.objects.filter(diagnostic=form, code__in=attempt.served_modules, section_id=section_id):
        if m.route:
            return m.route
    return ""


def module_payload(attempt):
    form = _form_for(attempt)
    module = _module(form, attempt.current_module)
    cfg = form.config or {}
    flow = cfg.get("flow") or []
    step = module.stage or module.code

    def section_of(s):
        rule = (cfg.get("routing") or {}).get(s)
        return _module(form, rule["easy"] if rule else s).section_id

    same_section = [s for s in flow if section_of(s) == module.section_id]
    title = module.section.name
    return {
        "code": module.code,
        "section": title,
        "title": f"{title}, module {same_section.index(step) + 1 if step in same_section else 1}",
        "index": flow.index(step) + 1 if step in flow else len(attempt.served_modules) + 1,
        "of": len(flow),
        "last": flow and step == flow[-1],
        "time_minutes": module.time_minutes,
        "directions": module.directions,
        "started": attempt.module_started_at is not None,
    }
