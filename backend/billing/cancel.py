import logging

from . import stripe_api
from .models import Subscription

log = logging.getLogger(__name__)


def cancel_for_deletion(user) -> bool:
    """Before an account is deleted, cancel its Stripe subscription now so billing stops.
    True when there's nothing to cancel or Stripe confirmed it; False if Stripe couldn't be reached."""
    sub = Subscription.objects.filter(user=user).exclude(stripe_subscription_id="").first()
    if not sub or sub.status in ("canceled", "incomplete_expired", ""):
        return True
    try:
        stripe_api.call("DELETE", f"subscriptions/{sub.stripe_subscription_id}")
    except stripe_api.StripeError:
        return False
    return True
