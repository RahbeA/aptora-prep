"""Plan v1: today's items, filling the student's daily goal from the recommender. Behind the `plan_v1` flag.

Items come from `recommender.ranked()` in rank order, each with its length:
- lessons: `Lesson.minutes`;
- videos: the manifest's `target_minutes`, rounded up;
- mistake review: the due items' `est_seconds` (else the section's official pace), up to 10 items;
- timed sets: 10 questions at the section's pace;
- games: 2 minutes.
Greedy fill: an item goes in if the plan stays within the daily goal plus SLACK_SHARE; one item per skill.
Then, if at least TOP_UP_MIN_MINUTES are left, a skill-practice set is sized to the rest: the largest practice
length (5, 10 or 20 questions) whose questions at the section's pace fit the remainder (plus one minute).
If nothing fits, the plan is the single best item, so there is always something to do. The diagnostic and a
due full-length test are the whole plan on their own (recommender gates).
"""
from . import bkt, content, recommender
from .flags import is_on

FLAG = "plan_v1"
SLACK_SHARE = 0.15  # "about" the goal: within 15% over
TOP_UP_MIN_MINUTES = 4
TOP_UP_ROUNDING = 1  # a top-up may run this many minutes past the goal (whole-minute rounding), no more
PRACTICE_LENGTHS = (20, 10, 5)  # learning.practice.LENGTHS, largest first
GATES = ("diagnostic", "full_length")


def _top_up(ctx, catalog, known, left, used_skills):
    """A practice set on the weakest skill with practice questions, sized to `left` minutes, or None."""
    candidates = []
    for code, info in content.skills().items():
        if info.whole_test or not info.section_on(ctx.test) or known.get(code, bkt.P_INIT) >= recommender.WORKING_BELOW:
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
        if minutes <= left + TOP_UP_ROUNDING:
            return recommender.Pick(
                "practice", f"Practice: {info.title}",
                f"A {n}-question set on {info.title} fills the rest of your {ctx.daily_minutes}-minute goal.",
                minutes, f"/app/practice?skill={slug}", start={"mode": "skill", "skill": slug, "length": n}, skill=code)
    return None


def build(user, today=None):
    ctx, basis, picks = recommender.ranked(user, today)
    budget = ctx.daily_minutes
    slack = max(1, round(budget * SLACK_SHARE))
    if picks and picks[0].kind in GATES:
        chosen = [picks[0]]
    else:
        chosen, used, skills = [], 0, set()
        for p in picks:
            if p.minutes is None or (p.skill and p.skill in skills):
                continue
            if used + p.minutes <= budget + slack:
                chosen.append(p)
                used += p.minutes
                if p.skill:
                    skills.add(p.skill)
        left = budget - used
        if left >= TOP_UP_MIN_MINUTES:
            from .services import p_known_map

            extra = _top_up(ctx, recommender.Catalog(user), p_known_map(user), left, skills)
            if extra:
                chosen.append(extra)
        if not chosen and picks:
            chosen = [picks[0]]
    items = [p.as_dict() for p in chosen]
    return {
        "enabled": True,
        "test": ctx.test,
        "basis": basis,
        "daily_minutes": budget,
        "done_minutes": ctx.done_minutes,
        "total_minutes": sum(i["minutes"] or 0 for i in items),
        "items": items,
    }


def today(user):
    """The plan for the home hub, or {"enabled": False, "items": []} while the flag is off for this user."""
    if not is_on(FLAG, user):
        return {"enabled": False, "items": []}
    return build(user)
