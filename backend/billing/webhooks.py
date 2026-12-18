"""Apply verified Stripe events. The only place Pro is granted or removed for a paid subscription.

Safety rules, each with a test in billing/tests.py:
- A canceled subscription id is final: no later or same-second event makes it active again.
- One paying subscription per user: a second active one is canceled through Stripe and audited.
- A subscription whose user or customer no longer exists (account deleted before the webhook) is canceled.
If a needed Stripe cancel fails, the event raises, nothing is saved, and Stripe retries it.
"""
import datetime as dt
import logging

from django.contrib.auth import get_user_model
from django.db import transaction

from . import stripe_api
from .cancel import GONE, cancel_subscription
from .models import EndedSubscription, StripeEvent, Subscription

log = logging.getLogger(__name__)
SUBSCRIPTION_EVENTS = {"customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}
CHECKOUT_EVENTS = {"checkout.session.completed", "checkout.session.expired"}
HANDLED = SUBSCRIPTION_EVENTS | CHECKOUT_EVENTS


class MustRetry(Exception):
    """A Stripe cancel the event depends on failed. Rolls the event back so Stripe sends it again."""


def _user_id(obj):
    meta = obj.get("metadata") or {}
    raw = meta.get("user_id") or obj.get("client_reference_id")
    return int(raw) if isinstance(raw, str) and raw.isdigit() else None


def _period_end(sub):
    end = sub.get("current_period_end")
    if end is None:  # newer API versions keep it on the subscription item
        items = (sub.get("items") or {}).get("data") or []
        end = items[0].get("current_period_end") if items else None
    return dt.datetime.fromtimestamp(int(end), tz=dt.timezone.utc) if end else None


def _owner(obj):
    """(row, why). row is the locked Subscription row, or None with why = "orphan" (the user or customer
    it names doesn't exist here), "mismatch" or "unknown" (names nobody)."""
    uid = _user_id(obj)
    customer = obj.get("customer") or ""
    if uid:
        if not get_user_model().objects.filter(pk=uid).exists():
            return None, "orphan"
        row, _ = Subscription.objects.select_for_update().get_or_create(user_id=uid)
        if row.stripe_customer_id and customer and row.stripe_customer_id != customer:
            return None, "mismatch"
        return row, ""
    if customer:
        row = Subscription.objects.select_for_update().filter(stripe_customer_id=customer).first()
        return (row, "") if row else (None, "orphan")
    return None, "unknown"


def _audit(action, row_user_id, after):
    from ops.audit import record

    record(None, action, "user", row_user_id or "", "", actor_type="system", actor_label="stripe webhook",
           after=after, risk=True)


def _cancel_or_retry(sub_id):
    if not cancel_subscription(sub_id):
        raise MustRetry()


def handle(event) -> str:
    """Apply one verified event. Returns "duplicate", "ignored", "applied" or "canceled".
    Raises MustRetry if a Stripe cancel it needs didn't go through."""
    event_id, kind = event.get("id"), event.get("type")
    if not event_id or not kind:
        return "ignored"
    if event.get("livemode") and not stripe_api.live_ok():
        log.error("Live-mode Stripe event refused (STRIPE_LIVE_OK is not set)")
        return "ignored"
    with transaction.atomic():
        _, created = StripeEvent.objects.get_or_create(event_id=event_id, defaults={"type": kind[:80]})
        if not created:
            return "duplicate"
        if kind not in HANDLED:
            return "ignored"
        obj = (event.get("data") or {}).get("object") or {}
        if kind in CHECKOUT_EVENTS:
            return _checkout(kind, obj)
        return _subscription(kind, obj, int(event.get("created") or 0))


def _checkout(kind, obj):
    row, why = _owner(obj)
    sub_id = str(obj.get("subscription") or "")[:64]
    if row is None:
        if why == "orphan" and kind == "checkout.session.completed" and sub_id:
            _cancel_or_retry(sub_id)
            _audit("billing.orphan_canceled", None, {"subscription": sub_id})
            return "canceled"
        log.warning("Stripe %s for an unknown user or customer", kind)
        return "ignored"
    if obj.get("customer") and not row.stripe_customer_id:
        row.stripe_customer_id = str(obj["customer"])[:64]
    if obj.get("id") and obj["id"] == row.checkout_session_id:
        row.checkout_session_id, row.checkout_url, row.checkout_expires_at = "", "", None
    if kind == "checkout.session.completed" and sub_id and not row.stripe_subscription_id:
        # Records who the customer is. Pro itself comes from the subscription events.
        row.stripe_subscription_id = sub_id
    row.save()
    return "applied"


def _subscription(kind, obj, created_at):
    sub_id = str(obj.get("id") or "")[:64]
    status = "canceled" if kind == "customer.subscription.deleted" else str(obj.get("status") or "")[:24]
    if status in GONE and sub_id:
        EndedSubscription.objects.get_or_create(stripe_subscription_id=sub_id)
    elif sub_id and EndedSubscription.objects.filter(stripe_subscription_id=sub_id).exists():
        return "ignored"  # canceled is final, whatever order or second the events arrive in
    row, why = _owner(obj)
    if row is None:
        if why == "orphan" and sub_id and status not in GONE:
            _cancel_or_retry(sub_id)
            _audit("billing.orphan_canceled", None, {"subscription": sub_id})
            return "canceled"
        log.warning("Stripe %s for an unknown user or customer (%s)", kind, why or "no owner")
        return "ignored"
    if obj.get("customer") and not row.stripe_customer_id:
        row.stripe_customer_id = str(obj["customer"])[:64]
    current = row.stripe_subscription_id
    if sub_id and current and sub_id != current and status not in GONE and row.status not in GONE \
            and not EndedSubscription.objects.filter(stripe_subscription_id=current).exists():
        # A second live subscription for someone who already has one (two Checkouts). Keep the first.
        _cancel_or_retry(sub_id)
        _audit("billing.duplicate_canceled", row.user_id, {"kept": current, "canceled": sub_id})
        row.save()
        return "canceled"
    if sub_id and current and sub_id != current and status in GONE:
        row.save()
        return "ignored"  # the end of some other subscription, not the one this row tracks
    if (not current or sub_id == current) and created_at < row.last_event_at:
        row.save()
        return "ignored"  # an older state of the same subscription arriving late
    row.stripe_subscription_id = sub_id or current
    row.status = status
    row.current_period_end = _period_end(obj)
    row.cancel_at_period_end = bool(obj.get("cancel_at_period_end"))
    row.last_event_at = created_at
    row.save()
    return "applied"
