"""Apply verified Stripe events. The only place Pro is granted or removed for a paid subscription.

Safety rules, each with a test in billing/tests.py:
- Only objects this deployment made are touched: anything without our `aptora_env` metadata marker
  (stripe_api.env_marker) is ignored, never applied and never canceled.
- A canceled subscription id is final: no later or same-second event makes it active again. The check runs
  after the row lock, so a `deleted` and an `updated` handled at the same moment can't revive it.
- One paying subscription per user: a second active one is canceled through Stripe and audited.
- A subscription whose user or customer no longer exists (account deleted before the webhook) is canceled.
  Canceled duplicates and orphans are audited as needing a refund (by hand).
- A live subscription on an inactive (closed or suspended) account is recorded and audited as
  billing.inactive_payer for review, never canceled here: closures cancel through cancel.on_close, and
  suspension must never stop billing silently.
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


def _meta_id(obj, key):
    raw = (obj.get("metadata") or {}).get(key)
    return int(raw) if isinstance(raw, str) and raw.isdigit() else None


def _paid_by_parent(obj, customer):
    """B2: the object is a parent paying for a student: server-set payer_id metadata names a parent
    account, and the customer is that parent's own Stripe customer."""
    payer_id = _meta_id(obj, "payer_id")
    return bool(payer_id and customer and Subscription.objects.filter(
        user_id=payer_id, stripe_customer_id=customer, user__profile__role="parent").exists())


def _set_payer(row, obj):
    """B2: record the parent paying. Only a parent account can be a payer."""
    payer_id = _meta_id(obj, "payer_id")
    if payer_id and payer_id != row.user_id:
        payer = get_user_model().objects.filter(pk=payer_id, profile__role="parent").first()
        if payer:
            row.payer = payer


def _close_pay_session(kind, obj):
    """B2: free the pay link's Checkout reservation, and mark it paid when the Checkout completed."""
    from django.utils import timezone

    from .models import PayRequest

    if not obj.get("id"):
        return
    reqs = PayRequest.objects.filter(checkout_session_id=obj["id"])
    if kind == "checkout.session.completed":
        reqs.filter(status=PayRequest.Status.OPEN).update(status=PayRequest.Status.PAID, paid_by_id=_meta_id(obj, "payer_id"),
                                                          paid_at=timezone.now())
    reqs.update(checkout_session_id="", checkout_url="", checkout_payer=None, checkout_expires_at=None)


def _owner(obj):
    """(row, why). row is the locked Subscription row, or None with why = "orphan" (the user or customer
    it names doesn't exist here), "mismatch" or "unknown" (names nobody)."""
    uid = _user_id(obj)
    customer = obj.get("customer") or ""
    if uid:
        if not get_user_model().objects.filter(pk=uid).exists():
            return None, "orphan"
        row, _ = Subscription.objects.select_for_update().get_or_create(user_id=uid)
        # The customer must be the one Checkout was made with (always created first and stored on the row),
        # or, for B2, the paying parent's own customer. An empty customer never matches.
        if not customer or (row.stripe_customer_id != customer and not _paid_by_parent(obj, customer)):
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


REFUND_SUBJECT = "We canceled a duplicate Aptora Pro subscription"
REFUND_BODY = (
    "Hi,\n\nA second Aptora Pro subscription was started on your account, so we canceled it. Your first "
    "subscription is unchanged. If you were charged for the second one, we'll refund that charge to the same card; "
    "there's nothing you need to do.\n\nQuestions? Reply to this email or use the Contact page.\n\nAptora"
)


def _tell_payer(user_id):
    """Email the account holder that a duplicate was canceled and a refund (made by hand) is coming. Sent after
    the event commits, so a retried event doesn't email twice. Never raises."""
    from django.conf import settings
    from django.core.mail import send_mail

    user = get_user_model().objects.filter(pk=user_id, is_active=True).first()
    if not user or not user.email:
        return

    def send():
        try:
            send_mail(REFUND_SUBJECT, REFUND_BODY, settings.DEFAULT_FROM_EMAIL, [user.email])
        except Exception as exc:  # the audit row still says a refund is needed
            log.warning("Duplicate-subscription email failed: %s", type(exc).__name__)

    transaction.on_commit(send)


def handle(event) -> str:
    """Apply one verified event. Returns "duplicate", "ignored", "applied" or "canceled".
    Raises MustRetry if a Stripe cancel it needs didn't go through."""
    event_id, kind = event.get("id"), event.get("type")
    if not event_id or not kind:
        return "ignored"
    if kind in HANDLED and not stripe_api.ours((event.get("data") or {}).get("object")):
        log.info("Stripe %s from another environment or app ignored", kind)  # never applied, never canceled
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
    _close_pay_session(kind, obj)
    row, why = _owner(obj)
    sub_id = str(obj.get("subscription") or "")[:64]
    if row is None:
        if why == "orphan" and kind == "checkout.session.completed" and sub_id:
            _cancel_or_retry(sub_id)
            _audit("billing.orphan_canceled", _user_id(obj), {"subscription": sub_id, "needs_refund": True})
            return "canceled"
        log.warning("Stripe %s for an unknown user or customer", kind)
        return "ignored"
    if obj.get("customer") and not row.stripe_customer_id and not _meta_id(obj, "payer_id"):
        row.stripe_customer_id = str(obj["customer"])[:64]  # the student's own customer, never a parent's
    if obj.get("id") and obj["id"] == row.checkout_session_id:
        row.checkout_session_id, row.checkout_url, row.checkout_expires_at = "", "", None
    current = row.stripe_subscription_id
    ended = not current or row.status in GONE or EndedSubscription.objects.filter(stripe_subscription_id=current).exists()
    if kind == "checkout.session.completed" and sub_id and sub_id != current and ended:
        # Records the new subscription (a first one, or a returning subscriber's after the old one ended), so the
        # Checkout guard sees it straight away. Pro itself comes from the subscription events.
        row.stripe_subscription_id, row.status, row.last_event_at = sub_id, "", 0
        row.payer = None  # whoever paid for the ended one; the new Checkout says who pays now
        _set_payer(row, obj)
    row.save()
    return "applied"


def _subscription(kind, obj, created_at):
    sub_id = str(obj.get("id") or "")[:64]
    status = "canceled" if kind == "customer.subscription.deleted" else str(obj.get("status") or "")[:24]
    row, why = _owner(obj)  # locks the row first: the ended check below then sees any concurrent `deleted`
    if status in GONE and sub_id:
        EndedSubscription.objects.get_or_create(stripe_subscription_id=sub_id)
    elif sub_id and EndedSubscription.objects.filter(stripe_subscription_id=sub_id).exists():
        return "ignored"  # canceled is final, whatever order or second the events arrive in
    if row is None and why == "mismatch" and obj.get("customer") and sub_id and status not in GONE:
        # Ours (it carries our marker) and names our user, but someone else's customer: a second payment for
        # the same student. Cancel it; the refund is made by hand. (No customer at all: nobody paid; ignored.)
        _cancel_or_retry(sub_id)
        _audit("billing.duplicate_canceled", _user_id(obj), {"canceled": sub_id, "why": "other customer", "needs_refund": True})
        _tell_payer(_meta_id(obj, "payer_id") or _user_id(obj))
        return "canceled"
    if row is None:
        if why == "orphan" and sub_id and status not in GONE:
            _cancel_or_retry(sub_id)
            _audit("billing.orphan_canceled", _user_id(obj), {"subscription": sub_id, "needs_refund": True})
            return "canceled"
        log.warning("Stripe %s for an unknown user or customer (%s)", kind, why or "no owner")
        return "ignored"
    if obj.get("customer") and not row.stripe_customer_id and not _meta_id(obj, "payer_id"):
        row.stripe_customer_id = str(obj["customer"])[:64]
    current = row.stripe_subscription_id
    if sub_id and current and sub_id != current and status not in GONE and row.status not in GONE \
            and not EndedSubscription.objects.filter(stripe_subscription_id=current).exists():
        # A second live subscription for someone who already has one (two Checkouts). Keep the first.
        _cancel_or_retry(sub_id)
        _audit("billing.duplicate_canceled", row.user_id, {"kept": current, "canceled": sub_id, "needs_refund": True})
        _tell_payer(row.user_id)
        row.save()
        return "canceled"
    if sub_id and current and sub_id != current and status in GONE:
        row.save()
        return "ignored"  # the end of some other subscription, not the one this row tracks
    ending_this_one = status in GONE and bool(sub_id) and sub_id == current
    if (not current or sub_id == current) and created_at < row.last_event_at and not ending_this_one:
        row.save()
        return "ignored"  # an older state of the same subscription arriving late
    # (Its end is applied whenever it arrives: a canceled subscription never comes back.)
    row.stripe_subscription_id = sub_id or current
    row.status = status
    row.current_period_end = _period_end(obj)
    row.cancel_at_period_end = bool(obj.get("cancel_at_period_end"))
    row.last_event_at = max(created_at, row.last_event_at)
    if sub_id != current:
        row.payer = None  # a new subscription: its payer, if any, is set from its own metadata
    _set_payer(row, obj)
    row.save()
    if status not in GONE and not get_user_model().objects.filter(pk=row.user_id, is_active=True).exists():
        # Once per state: the first event seen while the account is inactive, then only when the subscription or
        # its status changes (not on every renewal or retry).
        after = {"subscription": row.stripe_subscription_id, "status": status}
        from ops.models import AuditEvent

        last = (AuditEvent.objects.filter(action="billing.inactive_payer", target_type="user", target_id=str(row.user_id))
                .order_by("-id").values_list("after", flat=True).first())
        if last != after:
            _audit("billing.inactive_payer", row.user_id, after)
    return "applied"
