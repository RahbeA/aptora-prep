"""SAT-DX1 sitting: adaptive, module by module.

Flow is RW1 → RW2 (easy or hard) → M1 → M2 (easy or hard). Each module has its own clock, which starts when
the student presses Start on the module's intro screen. A finished module is locked; the next module's
questions are added to `attempt.question_ids`, so that list always holds every question served so far.
Answers live in `attempt.answers` ({question id: choice index, or typed text for typed-answer items})
until the last module is submitted and `services.grade` scores the whole sitting.

The server owns each module's clock, as in act_dx: the deadline is the module's start plus its time limit
(time and a half with extended time, see test_tools.seconds) plus a short grace for the last save in flight.
Every state read and every save checks it; an expired module is submitted with the answers already saved.
The eliminator, highlighter and Math calculator graphs are kept in `attempt.tools` (test_tools.apply).
"""
import json
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import APIException, ValidationError

from learning import test_tools
from learning.models import Attempt, DiagnosticForm, DiagnosticModule, Exam, Question
from learning.practice import is_correct

GRACE_SECONDS = 10  # same as act_dx
GRAPH_MAX_CHARS = 200_000  # matches act_runner and the Desmos frame's MAX_STATE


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
    # This module's limit in seconds, extended time included. The clock itself is module_started_at.
    attempt.time_limit = attempt.time_left = test_tools.seconds(attempt, module.time_minutes)
    attempt.current = 0
    attempt.save()
    return attempt


def start(user):
    form = active_form()
    if form is None:
        raise ValueError("The SAT diagnostic isn't loaded.")
    attempt = Attempt(user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=Exam.SAT, question_ids=[], served_modules=[],
                      extended_time=test_tools.extended_pref(user), time_limit=0, time_left=0)
    return _open(attempt, form, next_module(form, attempt))


def begin(attempt):
    """Start the open module's clock (the student pressed Start on its intro screen). Again is a no-op."""
    if attempt.status == Attempt.Status.IN_PROGRESS and attempt.current_module and not attempt.module_started_at:
        attempt.module_started_at = timezone.now()
        attempt.save(update_fields=["module_started_at"])


# ---------- The module clock (server-owned) ----------


def elapsed_seconds(attempt):
    """Seconds the open module's clock has run, capped at its limit. 0 before Start."""
    if not attempt.module_started_at:
        return 0
    return min(attempt.time_limit, max(0, int((timezone.now() - attempt.module_started_at).total_seconds())))


def remaining_seconds(attempt):
    """The open module's time left, from the server's clock. The full limit until the student presses Start."""
    return max(0, attempt.time_limit - elapsed_seconds(attempt))


def expired(attempt):
    """True once the open module is past its deadline (limit plus GRACE_SECONDS after Start)."""
    if attempt.status != Attempt.Status.IN_PROGRESS or not attempt.current_module or not attempt.module_started_at:
        return False
    deadline = attempt.module_started_at + timedelta(seconds=attempt.time_limit + GRACE_SECONDS)
    return timezone.now() >= deadline


def maybe_autosubmit(attempt):
    """Submit the open module if its time is up (graded with what was saved). Returns the fresh attempt.
    Runs under the sitting's row lock, and `expected` makes a racing submit of the same module a no-op."""
    if attempt.status != Attempt.Status.IN_PROGRESS or not is_sat_dx(attempt) or not attempt.current_module:
        return attempt
    if expired(attempt):
        submit_module(attempt, expected=attempt.current_module)
        attempt.refresh_from_db()
    return attempt


def expire_open_module(attempt):
    """Move the open module's clock past its deadline. Tests use this instead of sleeping."""
    attempt.module_started_at = timezone.now() - timedelta(seconds=attempt.time_limit + GRACE_SECONDS + 1)
    attempt.save(update_fields=["module_started_at"])
    return attempt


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
    before = (attempt.results or {}).get("seconds_before", 0)
    attempt.time_left = remaining_seconds(attempt)  # the server's clock, frozen at submit
    attempt.served_modules = [*attempt.served_modules, attempt.current_module]
    attempt.results = {"seconds_before": before + attempt.time_limit - attempt.time_left}
    # Graphs are only for the open module's questions; dropping them keeps the row small.
    if (attempt.tools or {}).get("graphs"):
        attempt.tools = {k: v for k, v in attempt.tools.items() if k != "graphs"}
    nxt = next_module(form, attempt)
    if nxt is None:
        # grade() adds this last module's time_limit - time_left itself.
        attempt.results = {"seconds_before": before}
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
        "time_minutes": attempt.time_limit // 60,  # extended time included
        "time_seconds": attempt.time_limit,
        "extended_time": attempt.extended_time,
        "directions": module.directions,
        "started": attempt.module_started_at is not None,
        "calculator": is_math(module),
    }


# ---------- Tools: eliminator, highlighter, calculator graphs ----------


def is_math(module):
    """The calculator is allowed on Math and never on Reading and Writing."""
    return module.section.slug.endswith("math")


def passage_ref(question_id):
    """Each SAT-DX1 question carries its own passage, so the highlighter keys a passage by its question."""
    return f"q{question_id}"


def _open_questions(attempt):
    ids = current_ids(attempt)
    return list(Question.objects.filter(id__in=ids))


def tools_payload(attempt):
    if not attempt.module_started_at or not attempt.current_module:
        return {"highlights": {}, "eliminated": {}}
    return test_tools.payload(attempt, attempt.current_module, current_ids(attempt))


def graphs_payload(attempt):
    """{question id: saved Desmos state} for the open module."""
    shown = {str(i) for i in current_ids(attempt)}
    return {k: v for k, v in ((attempt.tools or {}).get("graphs") or {}).items() if k in shown}


def _writable(attempt):
    """The sitting, locked, with an open, started module whose time isn't up. Caller holds a transaction."""
    attempt = Attempt.objects.select_for_update().get(pk=attempt.pk)
    if attempt.status != Attempt.Status.IN_PROGRESS or not is_sat_dx(attempt) or not attempt.current_module \
            or not attempt.module_started_at:
        raise ValidationError("No open module.")
    return attempt


class TimeUp(APIException):
    """409: the open module's time ran out, so it was submitted with the answers already saved."""

    status_code = 409
    default_detail = "Time is up for this module."
    default_code = "time_up"


def save_tools(attempt, data):
    """An eliminator or highlighter update for the open module. Returns the module's tools."""
    with transaction.atomic():
        attempt = _writable(attempt)
        if not expired(attempt):
            qs = _open_questions(attempt)
            refs = {passage_ref(q.id) for q in qs if q.passage}
            return test_tools.apply(attempt, attempt.current_module, data, {q.id: len(q.choices or []) for q in qs}, refs)
        submit_module(attempt, expected=attempt.current_module)
    raise TimeUp()


def save_graph(attempt, question_id, graph, ordering=None):
    """Keep the student's Desmos graph for one question of the open Math module (or clear it with None)."""
    with transaction.atomic():
        attempt = _writable(attempt)
        if not expired(attempt):
            return _save_graph_locked(attempt, question_id, graph, ordering)
        submit_module(attempt, expected=attempt.current_module)
    raise TimeUp()


def _save_graph_locked(attempt, question_id, graph, ordering):
    from learning.act_runner import GraphTooBig

    if not is_math(_module(_form_for(attempt), attempt.current_module)):
        raise ValidationError("The calculator is only for Math.")
    if question_id not in current_ids(attempt):
        raise ValidationError("That question isn't in this module.")
    if graph is not None and not isinstance(graph, dict):
        raise ValidationError("A graph must be a Desmos state object.")
    if graph is not None and len(json.dumps(graph, ensure_ascii=False, separators=(",", ":"))) > GRAPH_MAX_CHARS:
        raise GraphTooBig()
    tools = dict(attempt.tools or {})
    if test_tools.stale(tools, f"g:{question_id}", ordering):
        return
    graphs = dict(tools.get("graphs") or {})
    if graph is None:
        graphs.pop(str(question_id), None)
    else:
        graphs[str(question_id)] = graph
    tools["graphs"] = graphs
    attempt.tools = tools
    attempt.save(update_fields=["tools"])
