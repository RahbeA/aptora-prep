"""Plan v1: today's items, filling the student's daily goal from the recommender. Behind the `plan_v1` flag.

Items come from `recommender.ranked()` in rank order, each with its length. That ranking only holds lessons the
student can open now, and for a week after an ACT diagnostic it starts with the diagnostic's top priority
(recommender `_make_playable` and `_dx_lead`), so the plan's first item matches the results page:
- lessons: `Lesson.minutes`;
- videos: the manifest's `target_minutes`, rounded up;
- mistake review: the due items' `est_seconds` (else the section's official pace), up to 10 items;
- timed sets: 10 questions at the section's pace;
- games: 2 minutes.
The budget, while today's goal isn't met, is max(remaining minutes, 10): the same `ctx.slot` next-up uses. Once
the goal is met the plan is empty and says so (`goal_met`); next-up still offers one optional pick. The hard
limit is floor(budget x 1.15), and nothing chosen here goes past it:
- greedy fill in rank order, one item per skill, while the plan stays within the limit;
- then, if at least TOP_UP_MIN_MINUTES of the budget are left, a skill-practice set sized to the rest: the
  largest practice length (5, 10 or 20 questions) whose questions at the section's pace fit the remainder plus
  one minute of rounding, and still fit inside the limit;
- if nothing fits, the plan is empty for today (next-up still offers its single pick; the home hub then shows
  that pick, or the older rule-based plan);
- with little or no published content the ranking is the recommender's one fallback pick (mixed practice,
  else the course page), and that pick is the plan, like a gate.
The two recommender gates are the exception: the diagnostic and a due full-length test are the whole plan on
their own and may run past the limit, because each is one item the student starts deliberately.
"""
import math

from . import bkt, content, recommender
from .flags import is_on

FLAG = "plan_v1"
SLACK_SHARE = 0.15  # "about" the goal: within 15% over
TOP_UP_MIN_MINUTES = 4
TOP_UP_ROUNDING = 1  # a top-up may run this many minutes past the goal (whole-minute rounding), no more
PRACTICE_LENGTHS = (20, 10, 5)  # learning.practice.LENGTHS, largest first
GATES = ("diagnostic", "full_length")


def limit_for(budget):
    """The hard cap on a plan's minutes: floor(budget x 1.15)."""
    return math.floor(budget * (1 + SLACK_SHARE))


def _top_up(ctx, catalog, known, left, room, used_skills):
    """A practice set on the weakest skill with practice questions, sized to `left` minutes (plus the rounding
    minute) and never longer than `room`, the minutes left under the hard limit. None if nothing fits."""
    candidates = []
    for code, info in content.skills().items():
        if info.whole_test or info.section_on(ctx.test) in (None, *recommender.COMING_SOON) or known.get(code, bkt.P_INIT) >= recommender.WORKING_BELOW:
            continue
        slug = next((s for s in content.legacy_skills(code) if s in catalog.practice), None)
        if slug:
            candidates.append((code in used_skills, known.get(code, bkt.P_INIT), code, slug))
    if not candidates:
        return None
    _, _, code, slug = min(candidates)
    info = content.skill(code)
    for n in PRACTICE_LENGTHS:
        minutes = recommender.practice_minutes(ctx.test, info, n)
        if minutes <= min(left + TOP_UP_ROUNDING, room):
            return recommender.Pick(
                "practice", f"Practice: {info.title}",
                f"A {n}-question set on {info.title} fills the rest of your {ctx.daily_minutes}-minute goal.",
                minutes, f"/app/practice?skill={slug}", start={"mode": "skill", "skill": slug, "length": n}, skill=code)
    return None


def build(user, today=None):
    ctx, basis, picks = recommender.ranked(user, today)
    budget = ctx.slot  # max(remaining, MIN_SLOT_MINUTES) while the goal isn't met
    limit = limit_for(budget)
    goal_met = ctx.done_minutes >= ctx.daily_minutes
    if goal_met:
        chosen = []  # today's goal is done; next-up still offers one optional pick
    elif picks and picks[0].kind in GATES:
        chosen = [picks[0]]  # a gate is the whole plan, even past the limit (one item the student starts)
    else:
        chosen, used, skills = [], 0, set()
        for p in picks:
            if p.minutes is None or (p.skill and p.skill in skills):
                continue
            if used + p.minutes <= limit:
                chosen.append(p)
                used += p.minutes
                if p.skill:
                    skills.add(p.skill)
        left = budget - used
        if left >= TOP_UP_MIN_MINUTES:
            from .services import p_known_map

            extra = _top_up(ctx, recommender.Catalog(user, ctx.test), p_known_map(user), left, limit - used, skills)
            if extra:
                chosen.append(extra)
        if not chosen and picks and picks[0].extra.get("fallback"):
            chosen = [picks[0]]  # little or no content: the fallback stands in, like a gate
    items = [p.as_dict() for p in chosen]
    return {
        "enabled": True,
        "test": ctx.test,
        "basis": basis,
        "daily_minutes": ctx.daily_minutes,
        "budget_minutes": budget,
        "limit_minutes": limit,
        "done_minutes": ctx.done_minutes,
        "goal_met": goal_met,
        "total_minutes": sum(i["minutes"] or 0 for i in items),
        "items": items,
    }


def today(user):
    """The plan for the home hub, or {"enabled": False, "items": []} while the flag is off for this user. The flag
    is on by default (flags.DEFAULTS); a disabled ops row turns it off."""
    if not is_on(FLAG, user):
        return {"enabled": False, "items": []}
    return build(user)
