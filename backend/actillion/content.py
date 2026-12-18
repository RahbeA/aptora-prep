"""Filling the calendar (SPEC §2c, §7 phase 4) and the nightly freeze.

actillion_generate calls fill_calendar; actillion_nightly calls nightly. Both are
safe to run again: they skip days that already have a puzzle or a snapshot.
"""

import datetime as dt
import logging

from django.db import transaction
from django.db.models import Max, Q

from . import engine, generate
from .models import AnswerCount, DailySnapshot, Play, Prompt, Puzzle, PuzzlePrompt

logger = logging.getLogger(__name__)

AHEAD_WARN_DAYS = 14
LEARN_MIN_ANSWERS = 100  # don't move priors on a handful of players
LEARN_WEIGHT = 0.5  # new prior = half the old guess, half what players did
SET_REUSE_DAYS = 120


def emergency_math_prompts(day):
    return generate.emergency_math_prompts(day)


# --------------------------------------------------------------------------
# Calendar


def _week_template_counts(day: dt.date) -> dict[str, int]:
    """How often each template appears in the 6 days either side of `day`."""
    lo, hi = day - dt.timedelta(days=6), day + dt.timedelta(days=6)
    counts: dict[str, int] = {}
    for tid in PuzzlePrompt.objects.filter(
        puzzle__date__gte=lo, puzzle__date__lte=hi, prompt__template__isnull=False
    ).values_list("prompt__template_id", flat=True):
        counts[tid] = counts.get(tid, 0) + 1
    return counts


def pick_set_prompts(section: str, n: int, day: dt.date, wanted_difficulty: list[int],
                     exclude_ids: set[int]) -> list[Prompt]:
    """Approved English or Science prompts: unused in 120 days, least recently used first."""
    cutoff = day - dt.timedelta(days=SET_REUSE_DAYS)
    pool = list(
        Prompt.objects.filter(status=Prompt.Status.APPROVED, section=section)
        .exclude(id__in=exclude_ids)
        .annotate(last_used=Max("slots__puzzle__date"))
    )
    fresh = [p for p in pool if p.last_used is None or p.last_used < cutoff]
    # Already on the calendar near this day? Never put the same prompt in the same week.
    near = [p for p in pool if p.last_used and abs((p.last_used - day).days) < 7]
    stale = [p for p in pool if p not in fresh and p not in near]
    chosen = []
    for want in wanted_difficulty[:n]:
        for group in (fresh, stale):
            group.sort(key=lambda p: (p.difficulty != want, p.last_used or dt.date.min, p.id))
            pick = next((p for p in group if p not in chosen), None)
            if pick:
                chosen.append(pick)
                break
    return chosen


@transaction.atomic
def build_day(day: dt.date, log=print) -> Puzzle | None:
    """Schedule one day in SECTION_ORDER (two English slots, the rest Math; no Science while it's coming soon)."""
    from .daily import SECTION_ORDER, SPARE_SLOT, number_for
    from .loader import schedule

    if Puzzle.objects.filter(date=day).exists():
        return None
    number = number_for(day)
    if number < 1:
        log(f"  {day}: before ACTILLION_EPOCH, skipped")
        return None
    rng = generate.day_rng(day)
    english = pick_set_prompts("English", 2, day, [1, 3], set())
    for p in english:
        if p.last_used and (day - p.last_used).days < SET_REUSE_DAYS:
            log(f"  WARNING {day}: reusing {p.text!r} (last used {p.last_used}). Approve more {p.section} prompts.")
    missing = 2 - len(english)
    if missing:
        log(f"  WARNING {day}: {missing} English slot(s) have no approved prompt. Using math templates there.")
    week = _week_template_counts(day)
    # 4 core math slots (1, 3, 5, 7) plus spares: the old Science slot (6) and any English slot without a prompt.
    math = _math_prompts(4 + 1 + missing, day, rng, week)
    by_section = {"Math": math, "English": list(english)}
    prompts = []
    for i, section in enumerate(SECTION_ORDER):
        bucket = [] if i == SPARE_SLOT else by_section[section]
        prompts.append(bucket.pop(0) if bucket else math.pop())
    return schedule(prompts, day, number)


def _math_prompts(n: int, day: dt.date, rng, week: dict[str, int]) -> list[Prompt]:
    """n template prompts from different templates. A template whose parameters were all used in
    the last 120 days is swapped for another one; reuse is the very last resort."""
    picks = generate.pick_math_templates(n, rng, week_counts=week)
    spares = [t for t in generate.TEMPLATES if t not in picks]
    rng.shuffle(spares)
    spares.sort(key=lambda t: week.get(t, 0) >= 2)
    used, out = set(), []
    for tid in picks:
        prompt = None
        for candidate in [tid] + spares:
            if candidate in used:
                continue
            prompt = generate.make_prompt(candidate, day, rng)
            if prompt:
                used.add(candidate)
                break
        if prompt is None:
            prompt = generate.make_prompt(tid, day, rng, allow_reuse=True)
            used.add(tid)
        out.append(prompt)
    return out


def fill_calendar(start: dt.date, days: int, log=print) -> list[Puzzle]:
    made = []
    for i in range(days):
        day = start + dt.timedelta(days=i)
        puzzle = build_day(day, log=log)  # @transaction.atomic: a day is scheduled completely or not at all
        if puzzle:
            made.append(puzzle)
            texts = " | ".join(s.prompt.text for s in puzzle.slots.select_related("prompt"))
            log(f"  #{puzzle.number} {day}: {texts}")
    return made


def set_pool_need(start: dt.date, days: int) -> dict[str, int]:
    """How many more approved English prompts the next `days` would need (Science has no slot while it's coming soon)."""
    cutoff = start - dt.timedelta(days=SET_REUSE_DAYS)
    need = {}
    for section, per_day in (("English", 2), ("Science", 0)):  # Science: no slot, so never short
        fresh = (
            Prompt.objects.filter(status=Prompt.Status.APPROVED, section=section)
            .annotate(last_used=Max("slots__puzzle__date"))
            .filter(Q(last_used__isnull=True) | Q(last_used__lt=cutoff))
            .count()
        )
        waiting = Prompt.objects.filter(status=Prompt.Status.DRAFT, section=section).count()
        need[section] = max(0, per_day * days - fresh - waiting)
    return need


def days_scheduled_ahead(today: dt.date) -> int:
    """Consecutive days from today that already have a puzzle."""
    dates = set(Puzzle.objects.filter(date__gte=today).values_list("date", flat=True))
    n = 0
    while today + dt.timedelta(days=n) in dates:
        n += 1
    return n


# --------------------------------------------------------------------------
# Nightly: freeze yesterday, learn priors


def freeze(puzzle: Puzzle) -> DailySnapshot | None:
    """Store the final histogram, players, average and answer shares of a finished day."""
    from .daily import histogram

    if DailySnapshot.objects.filter(puzzle=puzzle).exists():
        return None
    plays = Play.objects.filter(puzzle=puzzle, finished_at__isnull=False)
    scores = list(plays.values_list("score", flat=True))
    shares = {}
    for slot in puzzle.slots.select_related("stat"):
        answered = slot.stat.answered if hasattr(slot, "stat") else 0
        counts = dict(AnswerCount.objects.filter(puzzle_prompt=slot).values_list("key", "count"))
        shares[str(slot.order)] = {
            "answered": answered,
            "shares": {k: round(c / answered, 4) for k, c in counts.items()} if answered else {},
        }
    from django.core.cache import cache

    cache.delete(f"actillion:hist:{puzzle.pk}")
    return DailySnapshot.objects.create(
        puzzle=puzzle,
        histogram=histogram(puzzle),
        players=len(scores),
        avg=round(sum(scores) / len(scores), 1) if scores else 0,
        shares=shares,
    )


def learn_priors(snapshot: DailySnapshot) -> int:
    """Move each listed answer's prior toward what players actually said. Future days only:
    scores already given are frozen and never change."""
    changed = 0
    for slot in snapshot.puzzle.slots.select_related("prompt"):
        data = snapshot.shares.get(str(slot.order)) or {}
        if data.get("answered", 0) < LEARN_MIN_ANSWERS:
            continue
        spec = slot.prompt.spec()
        for answer in slot.prompt.answers.all():
            key = engine.key_of_listed(spec, answer.canonical)
            seen = data["shares"].get(key, 0.0)
            new = round((1 - LEARN_WEIGHT) * answer.prior + LEARN_WEIGHT * seen, 4)
            if new != answer.prior:
                answer.prior = new
                answer.save(update_fields=["prior"])
                changed += 1
    return changed


def freeze_due(today: dt.date) -> list[DailySnapshot]:
    """Freeze every past day that has no snapshot yet."""
    out = []
    for puzzle in Puzzle.objects.filter(date__lt=today, snapshot__isnull=True):
        with transaction.atomic():
            snap = freeze(puzzle)
        if snap:
            learn_priors(snap)
            out.append(snap)
    return out


def nightly(today: dt.date, log=print) -> dict:
    snaps = freeze_due(today)
    for s in snaps:
        log(f"  froze #{s.puzzle.number}: {s.players} players, avg {s.avg}")
    ahead = days_scheduled_ahead(today)
    if ahead < AHEAD_WARN_DAYS:
        msg = f"only {ahead} day(s) scheduled from {today}. Run actillion_generate --days 21."
        logger.warning("ACTILLION: %s", msg)
        log(f"  WARNING: {msg}")
    return {"frozen": len(snaps), "ahead": ahead}
