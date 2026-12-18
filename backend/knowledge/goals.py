"""`daily_goal_hit`: tracked once per student per local day, the first time anything notices the goal is met.

Study time lands in learning.DailyActivity through `learning.services.record_study`, which uses `.update()`
(no signal). So the check runs (a) when Lane 2 calls `check_daily_goal(user)` after `record_study` (requested
in docs/BUILD_STATUS.md), and (b) from the knowledge endpoints the home hub calls (`next-up/`, `state/`),
which also look at yesterday so a goal met just before midnight is still counted. `detected` in the props
says which: "live" (same day) or "later".
"""
import logging
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import DailyGoalHit

log = logging.getLogger(__name__)
DEFAULT_GOAL_MINUTES = 30  # StudyProfile.daily_minutes' default: used only when there is no profile
MIN_GOAL_MINUTES = 5  # a goal of 0 (or anything under 5) counts as 5 minutes, never as the default


def goal_minutes(profile_minutes, has_profile=True):
    """The daily goal in minutes: the profile's value with a 5-minute floor, or 30 with no profile."""
    if not has_profile:
        return DEFAULT_GOAL_MINUTES
    return max(profile_minutes or 0, MIN_GOAL_MINUTES)


def check_daily_goal(user, days=(0,)):
    """Track `daily_goal_hit` for each local day offset in `days` (0 = today, 1 = yesterday) whose goal is met
    and not yet recorded. Never raises. Returns the dates newly recorded."""
    from analytics import track
    from learning.models import DailyActivity, StudyProfile

    if user is None or not getattr(user, "is_authenticated", False):
        return []
    try:
        today = timezone.localdate()
        row = StudyProfile.objects.filter(user=user).values_list("daily_minutes", flat=True)[:1]
        goal = goal_minutes(row[0], True) if row else goal_minutes(None, False)
        dates = [today - timedelta(days=d) for d in days]
        seconds = dict(DailyActivity.objects.filter(user=user, date__in=dates).values_list("date", "seconds"))
        done = set(DailyGoalHit.objects.filter(user=user, date__in=dates).values_list("date", flat=True))
        new = []
        for day in dates:
            if day in done or seconds.get(day, 0) < goal * 60:
                continue
            try:
                with transaction.atomic():
                    DailyGoalHit.objects.create(user=user, date=day, goal_minutes=goal)
            except IntegrityError:  # another request recorded it first
                continue
            track("daily_goal_hit", user, {"goal_minutes": goal, "minutes": seconds[day] // 60, "date": day.isoformat(),
                                           "detected": "live" if day == today else "later"})
            new.append(day)
        return new
    except Exception:
        log.exception("knowledge: daily goal check failed")
        return []
