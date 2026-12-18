import logging

from . import stripe_api
from .models import Subscription

log = logging.getLogger(__name__)


def cancel_for_deletion(user) -> bool:
    """Before an account is deleted, cancel now every Stripe subscription it has or pays for (B2), so
    billing stops. True when there's nothing to cancel or Stripe confirmed it; False if Stripe couldn't
    be reached."""
    from django.db.models import Q

    subs = Subscription.objects.filter(Q(user=user) | Q(payer=user)).exclude(stripe_subscription_id="")
    for sub in subs:
        if sub.status in ("canceled", "incomplete_expired", ""):
            continue
        try:
            stripe_api.call("DELETE", f"subscriptions/{sub.stripe_subscription_id}")
        except stripe_api.StripeError:
            return False
    return True
