"""Who has Pro. Today only Founding 100 (A5); B1 adds Stripe subscriptions here.

Founding 100 follows a verified email: when an account's email is verified (code, Google, or a
login with an already-verified email) and matches a waitlist row case-insensitively, the row is
linked to that account. If the row is a Founding 100 row, the account gets Pro for good.
One waitlist row grants Pro to one account only, so changing emails can't pass it around.
"""
import logging

from django.db import transaction

logger = logging.getLogger(__name__)


def match_waitlist(user):
    """Link the user's waitlist row and grant Founding 100 if earned. Never raises."""
    from waitlist.models import WaitlistSignup

    profile = getattr(user, "profile", None)
    if profile is None or not profile.email_verified or not user.email:
        return
    try:
        with transaction.atomic():
            row = WaitlistSignup.objects.select_for_update().filter(email__iexact=user.email).first()
            if row is None or (row.account_id and row.account_id != user.pk):
                return
            if row.account_id is None and not WaitlistSignup.objects.filter(account=user).exists():
                row.account = user
                row.save(update_fields=["account"])
            if row.account_id == user.pk and row.founding_100 and not profile.founding_100:
                profile.founding_100 = True
                profile.save(update_fields=["founding_100"])
    except Exception as exc:  # matching must never break sign-in; log the type only (no email)
        logger.warning("Waitlist match failed: %s", type(exc).__name__)


def has_pro(user) -> bool:
    """The Pro entitlement: Founding 100, or a paid subscription that Stripe's verified webhooks say is
    active (billing.models.Subscription). The one check for every Pro gate."""
    if not getattr(user, "is_authenticated", False):
        return False
    profile = getattr(user, "profile", None)
    if profile and profile.founding_100:
        return True
    from billing.models import Subscription

    sub = Subscription.objects.filter(user_id=user.pk).first()
    return bool(sub and sub.active)
