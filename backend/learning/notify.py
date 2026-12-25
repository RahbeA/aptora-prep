"""Builds a student's notification feed from their study data. Items are created once per key, so
calling refresh() often is safe; it's throttled per user anyway."""
from datetime import timedelta

from django.core.cache import cache
from django.utils import timezone

from accounts import prefs
from accounts.models import Notification
from accounts.notify import notify

from .models import ReviewItem, SkillMastery

RECENT = timedelta(days=14)  # older wins aren't announced (e.g. the first time the feed is built)
THROTTLE_SECONDS = 60


def refresh(user, force=False):
    key = f"nfeed:{user.pk}"
    if not force and cache.get(key):
        return
    cache.set(key, 1, THROTTLE_SECONDS)
    _wins(user)
    _reminders(user)


def _wins(user):
    from .progress import achievements_payload
    from .services import get_profile

    profile = get_profile(user)
    cutoff = timezone.now() - RECENT
    payload = achievements_payload(user, profile)
    from .models import Achievement

    when = dict(Achievement.objects.filter(user=user, earned_at__gte=cutoff).values_list("key", "earned_at"))
    for group in payload["groups"]:
        for a in group["items"]:
            if a["key"] in when:
                notify(user, f"ach:{a['key']}", Notification.Category.ACHIEVEMENT, f"Achievement unlocked: {a['name']}",
                       f"{a['desc']}.", "/app/achievements", "award", when[a["key"]])
    for m in SkillMastery.objects.filter(user=user, level=3, mastered_at__gte=cutoff).select_related("skill"):
        notify(user, f"mastered:{m.skill_id}", Notification.Category.ACHIEVEMENT, f"Skill mastered: {m.skill.name}",
               "You answered hard questions correctly on two days at least a week apart.", f"/app/skills/{m.skill.slug}", "award",
               m.mastered_at)


def _reminders(user):
    from .content.games import GAMES
    from .progress import daily_game
    from .services import get_profile, streak_info

    p = prefs.effective(getattr(user, "profile", None))
    profile = get_profile(user)
    if not profile.onboarded:
        return
    today = timezone.localdate()
    day = today.isoformat()
    st = streak_info(user, profile.daily_minutes)
    goal = profile.daily_minutes
    done = st["today_seconds"] >= goal * 60
    study_day = profile.study_days[today.weekday()] == "1"
    R = Notification.Category.REMINDER

    if done:
        # Today's nudges no longer apply once the goal is met.
        Notification.objects.filter(user=user, key__in=[f"streak:{day}", f"remind:{day}"], read_at__isnull=True).delete()
    elif p["n_streak"] and st["streak"] > 0:
        notify(user, f"streak:{day}", R, "Your streak is at risk",
               f"Reach today's {goal}-minute goal to keep your {st['streak']}-day streak going.", "/app/dashboard", "flame")
    elif p["n_reminder"] and study_day:
        notify(user, f"remind:{day}", R, "Today is a study day",
               f"Your daily goal is {goal} minutes. A short lesson or practice set gets you started.", "/app/dashboard", "clock")

    if p["n_reminder"]:
        due = ReviewItem.objects.filter(user=user, times_missed__gt=0, cleared_at__isnull=True).count()
        if due:
            notify(user, f"review:{day}", R, f"{due} mistake{'s' if due != 1 else ''} to review",
                   "Get each one right on two different days to clear it.", "/app/review", "rotate-ccw")

    if p["n_challenges"]:
        slug = daily_game(user)  # the same pick the Games page shows this student
        name, about = next(((g[1], g[3]) for g in GAMES if g[0] == slug), ("the daily game", ""))
        notify(user, f"daily:{day}", R, f"Today's challenge: {name}",
               f"{about} The daily challenge changes at midnight.".strip(), f"/app/games/{slug}?daily=1", "zap")
