"""Behavior signals: how a student takes the test, per section (CONTENT_PLAN section 8 behaviors).

Evidence is the student's most recent timed answers on one test: sittings (diagnostics, full-length and
section runs: any answer with an attempt) and timed practice (practice answers that carry `time_ms`).
Each flag needs a minimum amount of evidence, so one bad question never labels a student.

Pacing compares actual time with each question's `est_seconds`, or the section's official pace when the
question isn't tagged yet (content.DEFAULT_SECONDS). Desmos flags use only questions tagged `desmos_able`
true/false and answers that record whether Desmos was used (`Answer.response["desmos_used"]`, written by the
runner); untagged items are skipped, so these flags stay off until both exist.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass

from django.db.models import Q

from . import content
from .services import ATTEMPT_SOURCES, p_known_map

BEHAVIORS = (
    "pacing_too_slow", "pacing_too_fast", "blanks_left", "careless_errors",
    "trap_prone", "desmos_underused", "desmos_overused", "passage_time_overrun",
)

WINDOW = 200  # most recent answers considered, per test
MIN_TIMED = 10  # timed answers in a section before pacing flags
SLOW_RATIO = 1.25  # actual / expected time at or above this: pacing_too_slow
FAST_RATIO = 0.6  # at or below this, with accuracy under FAST_ACCURACY: pacing_too_fast
FAST_ACCURACY = 0.7
MIN_BLANKS = 2  # no penalty for guessing on either test, so two blanks is already a habit...
BLANK_RATE = 0.05  # ...once they are at least this share of the section's items
ITEM_TIME_CAP = 3  # one item counts for at most this many times its expected seconds (an idle tab isn't pacing)
CARELESS_KNOWN = 0.7  # "should get it": the primary skill is at or above this p_known (else it's weakness)
CARELESS_MIN_ITEMS, CARELESS_MIN_MISSES, CARELESS_RATE = 8, 3, 0.2
TRAP_REPEATS = 3  # the same trap code picked this many times
DESMOS_MIN_ITEMS = 5
DESMOS_UNDER_RATE = 0.3  # used on fewer than this share of desmos_able items
DESMOS_OVER_RATE = 0.5  # used on at least this share of items where Desmos isn't a shortcut
PASSAGE_MIN_ITEMS = 3  # timed questions on one passage before it counts
PASSAGE_RATIO = 1.5
PASSAGE_MIN_OVERRUNS = 2


@dataclass
class Item:
    section: str
    correct: bool
    blank: bool
    seconds: float | None
    expected: float | None
    difficulty: int
    primary: str | None
    trap: str | None
    desmos_able: bool | None
    desmos_used: bool | None
    passage: tuple | None


def _is_blank(a):
    """No answer given. A row holding only a saved Desmos graph is blank too (same rule as services._answered)."""
    from .services import _answered

    return not _answered(a)


def _desmos_used(a):
    r = a.response if isinstance(a.response, dict) else {}
    v = r.get("desmos_used")
    return v if isinstance(v, bool) else None


def collect(user, test):
    """Recent timed evidence on one test as Items (whole-test skills and other tests' questions left out)."""
    from learning.models import Answer

    answers = (
        Answer.objects.filter(user=user)
        .filter(Q(attempt__isnull=False) | Q(source__in=ATTEMPT_SOURCES) | Q(time_ms__isnull=False))
        .select_related("question__skill__domain__section", "question__form_section__form",
                        "question__diagnostic_module__diagnostic")
        .prefetch_related("question__secondary_skills")
        .order_by("-created_at", "-id")[:WINDOW]
    )
    items = []
    for a in answers:
        q = a.question
        tags = content.question_tags(q)
        if tags is None or tags.test_format != test:
            continue
        info = content.skill(tags.primary)
        if info is None or info.whole_test:
            continue
        section = info.section_on(test)
        if section is None:
            continue
        blank = _is_blank(a)
        trap = None if a.correct or blank else (tags.trap_codes or {}).get(str(a.choice))
        items.append(Item(
            section=section, correct=a.correct, blank=blank,
            seconds=a.time_ms / 1000 if a.time_ms else None,
            expected=content.est_seconds(tags, test, section),
            difficulty=tags.difficulty, primary=tags.primary, trap=trap,
            desmos_able=tags.desmos_able, desmos_used=_desmos_used(a),
            passage=(a.attempt_id, q.form_passage_id) if q.form_passage_id else None,
        ))
    items.extend(_unanswered(user, test))
    return items


def _unanswered(user, test):
    """Questions served in a submitted diagnostic that have no answer row at all (ACT-DX1 writes a row only
    when a choice is picked). They count as blanks."""
    from learning.models import Answer, Attempt, Question

    out = []
    attempts = Attempt.objects.filter(user=user, exam=test.lower(), status=Attempt.Status.SUBMITTED,
                                      kind=Attempt.Kind.DIAGNOSTIC).exclude(served_modules=[]).order_by("-submitted_at")[:3]
    for att in attempts:
        answered = set(Answer.objects.filter(attempt=att).values_list("question_id", flat=True))
        served = (
            Question.objects.filter(
                diagnostic_module__code__in=att.served_modules, diagnostic_module__diagnostic__exam=att.exam,
                diagnostic_module__diagnostic__is_active=True,
            )
            .exclude(id__in=answered)
            .select_related("skill__domain__section", "diagnostic_module__diagnostic")
            .prefetch_related("secondary_skills")
        )
        for q in served:
            tags = content.question_tags(q)
            info = content.skill(tags.primary) if tags else None
            section = info.section_on(test) if info and not info.whole_test else None
            if section:
                out.append(Item(section, False, True, None, None, tags.difficulty, tags.primary, None, None, None, None))
    return out


def _capped(i):
    """Seconds for one item, capped at ITEM_TIME_CAP x expected: `time_ms` is client-supplied, and one question
    left open while the student walks away would otherwise flag a whole section."""
    return min(i.seconds, ITEM_TIME_CAP * i.expected)


def _flags_for_section(items, known):
    flags = {}
    timed = [i for i in items if i.seconds and i.expected and not i.blank]
    if len(timed) >= MIN_TIMED:
        # Drop the one slowest and the one fastest item (by capped/expected): a single idle question, or a single
        # instant guess, can't decide a flag, even when its expected time is several times the others'.
        kept = sorted(timed, key=lambda i: _capped(i) / i.expected)[1:-1]
        ratio = sum(_capped(i) for i in kept) / sum(i.expected for i in kept)
        accuracy = sum(i.correct for i in timed) / len(timed)
        detail = {"time_ratio": round(ratio, 2), "timed_items": len(timed), "accuracy": round(accuracy, 2)}
        if ratio >= SLOW_RATIO:
            flags["pacing_too_slow"] = detail
        elif ratio <= FAST_RATIO and accuracy < FAST_ACCURACY:
            flags["pacing_too_fast"] = detail

    blanks = sum(i.blank for i in items)
    if blanks >= MIN_BLANKS and blanks / len(items) >= BLANK_RATE:
        flags["blanks_left"] = {"blanks": blanks, "items": len(items)}

    should = [i for i in items if not i.blank and known.get(i.primary, 0) >= CARELESS_KNOWN]
    misses = sum(not i.correct for i in should)
    if len(should) >= CARELESS_MIN_ITEMS and misses >= CARELESS_MIN_MISSES and misses / len(should) >= CARELESS_RATE:
        flags["careless_errors"] = {"misses": misses, "items": len(should)}

    traps = Counter(i.trap for i in items if i.trap)
    repeated = {code: n for code, n in traps.most_common() if n >= TRAP_REPEATS}
    if repeated:
        flags["trap_prone"] = {"traps": repeated}

    able = [i for i in items if i.desmos_able is True and i.desmos_used is not None]
    if len(able) >= DESMOS_MIN_ITEMS:
        rate = sum(i.desmos_used for i in able) / len(able)
        if rate < DESMOS_UNDER_RATE:
            flags["desmos_underused"] = {"used_rate": round(rate, 2), "items": len(able)}
    unable = [i for i in items if i.desmos_able is False and i.desmos_used is not None]
    if len(unable) >= DESMOS_MIN_ITEMS:
        rate = sum(i.desmos_used for i in unable) / len(unable)
        if rate >= DESMOS_OVER_RATE:
            flags["desmos_overused"] = {"used_rate": round(rate, 2), "items": len(unable)}

    groups = defaultdict(list)
    for i in timed:
        if i.passage:
            groups[i.passage].append(i)
    overruns = [g for g in groups.values() if len(g) >= PASSAGE_MIN_ITEMS
                and sum(_capped(i) for i in g) >= PASSAGE_RATIO * sum(i.expected for i in g)]
    if len(overruns) >= PASSAGE_MIN_OVERRUNS:
        flags["passage_time_overrun"] = {"passages": len(overruns), "of": len(groups)}
    return flags


def behavior_flags(user, test):
    """{"test", "sections": {section: {"flags": {flag: detail}, "items": n}}, "flags": [every flag raised]}."""
    items = collect(user, test)
    by_section = defaultdict(list)
    for i in items:
        by_section[i.section].append(i)
    known = p_known_map(user, {i.primary for i in items if i.primary})
    sections = {s: {"flags": _flags_for_section(v, known), "items": len(v)} for s, v in sorted(by_section.items())}
    raised = sorted({f for s in sections.values() for f in s["flags"]}, key=BEHAVIORS.index)
    return {"test": test, "sections": sections, "flags": raised}
