"""Ace's Obby gate. The run itself is a client game; the server decides when it's open and keeps the coins."""

from django.db import IntegrityError, transaction
from django.db.models import Sum
from django.utils import timezone

from .content.games import OBBY_MAX_COINS
from .models import DailyActivity, ObbyRun


def _today_run(user):
    return ObbyRun.objects.filter(user=user, date=timezone.localdate()).first()


def status(user, profile):
    today = timezone.localdate()
    goal = max(1, profile.daily_minutes)
    seconds = DailyActivity.objects.filter(user=user, date=today).values_list("seconds", flat=True).first() or 0
    run = _today_run(user)
    if run and run.finished_at:
        state = "played"
    elif seconds >= goal * 60:
        state = "open"
    else:
        state = "locked"
    total = ObbyRun.objects.filter(user=user).aggregate(s=Sum("coins"))["s"] or 0
    return {"state": state, "goal_minutes": goal, "minutes_today": seconds // 60,
            "coins_today": run.coins if run and run.finished_at else None, "coins_total": total}


def start(user, profile):
    """Open today's run. Returns (payload, error). Starting again before finishing picks up the same run."""
    s = status(user, profile)
    if s["state"] != "open":
        return None, "Ace’s Obby opens once you meet today’s goal." if s["state"] == "locked" else "You already ran Ace’s Obby today."
    try:
        with transaction.atomic():
            ObbyRun.objects.get_or_create(user=user, date=timezone.localdate())
    except IntegrityError:
        pass
    return status(user, profile), None


def finish(user, profile, coins):
    """Close today's run and keep its coins, capped per run. Only a started, unfinished run counts."""
    coins = max(0, min(int(coins), OBBY_MAX_COINS))
    with transaction.atomic():
        run = ObbyRun.objects.select_for_update().filter(user=user, date=timezone.localdate(), finished_at__isnull=True).first()
        if not run:
            return None
        run.coins = coins
        run.finished_at = timezone.now()
        run.save(update_fields=["coins", "finished_at"])
    return status(user, profile)
