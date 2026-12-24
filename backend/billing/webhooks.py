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
from .cancel import GONE, cancel_subscription, closed_for_good
from .models import EndedSubscription, StripeEvent, Subscription

log = logging.getLogger(__name__)
SUBSCRIPTION_EVENTS = {"customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}
CHECKOUT_EVENTS = {"checkout.session.completed", "checkout.session.expired"}
HANDLED = SUBSCRIPTION_EVENTS | CHECKOUT_EVENTS


class MustRetry(Exception):
    """A Stripe cancel the event depends on failed. Rolls the event back so Stripe sends it again."""


def _user_id(obj):
    meta = stripe_api.metadata(obj)
    raw = meta.get("user_id") or obj.get("client_reference_id")
    return int(raw) if isinstance(raw, str) and raw.isdigit() else None


def _stamp(value):
    """A Unix time from a signed event: an int, or a string of ASCII digits. Anything else is None, so a
    malformed (but correctly signed) event is ignored or treated as undated, never a 500."""
    if isinstance(value, bool):
        return None
    if isinstance(value, str) and value.isascii() and value.isdigit() and len(value) <= 12:
        value = int(value)
    return value if isinstance(value, int) and 0 <= value < 10**11 else None


def _item(sub):
    """The subscription's first item (newer API versions keep the period end there), or {}."""
    items = sub.get("items")
    data = items.get("data") if isinstance(items, dict) else None
    return data[0] if isinstance(data, list) and data and isinstance(data[0], dict) else {}


def _period_end(sub):
    end = sub.get("current_period_end")
    if end is None:
        end = _item(sub).get("current_period_end")
    end = _stamp(end)
    return dt.datetime.fromtimestamp(end, tz=dt.timezone.utc) if end else None


def _price(sub):
    """What this subscriber pays, from the subscription item: {"amount", "currency", "interval"} or None."""
    price = _item(sub).get("price")
    if not isinstance(price, dict):
        return None
    amount, recurring = price.get("unit_amount"), price.get("recurring")
    if isinstance(amount, bool) or not isinstance(amount, int) or not 0 <= amount < 10**8:
        return None
    interval = recurring.get("interval") if isinstance(recurring, dict) else None
    return {"amount": amount, "currency": str(price.get("currency") or "usd")[:8],
            "interval": interval if interval in ("day", "week", "month", "year") else "month"}


def _meta_id(obj, key):
    raw = stripe_api.metadata(obj).get(key)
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


ORPHAN_SUBJECT = "We canceled an Aptora Pro subscription you paid for"
ORPHAN_BODY = (
    "Hi,\n\nThe Aptora student account you paid Pro for no longer exists, so we canceled the subscription. "
    "We'll refund what you paid for the current billing period to the same card; there's nothing you need to do.\n\n"
    "Questions? Reply to this email or use the Contact page.\n\nAptora"
)
CLOSED_BODY = (
    "Hi,\n\nThe Aptora student account you paid Pro for has been closed, so we canceled the subscription. "
    "We'll refund what you paid for the current billing period to the same card; there's nothing you need to do.\n\n"
    "Questions? Reply to this email or use the Contact page.\n\nAptora"
)


def _tell_payer(user_id, subject=REFUND_SUBJECT, body=REFUND_BODY) -> bool:
    """Email the account holder that a subscription was canceled and a refund (made by hand) is coming. Sent
    after the event commits, so a retried event doesn't email twice. Never raises. Never emails an inactive
    account (a closed under-13 account is never contacted again, a suspended one isn't either).
    True if the email was queued."""
    from django.conf import settings
    from django.core.mail import send_mail

    from accounts.mailing import can_email

    if not user_id:
        return False
    user = get_user_model().objects.filter(pk=user_id).first()
    if not can_email(user):
        return False

    def send():
        try:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email])
        except Exception as exc:  # the audit row still says a refund is needed
            log.warning("Duplicate-subscription email failed: %s", type(exc).__name__)

    transaction.on_commit(send)
    return True


def handle(event) -> str:
    """Apply one verified event. Returns "duplicate", "ignored", "applied" or "canceled".
    Raises MustRetry if a Stripe cancel it needs didn't go through."""
    event_id, kind = event.get("id"), event.get("type")
    if not isinstance(event_id, str) or not isinstance(kind, str) or not event_id or not kind:
        return "ignored"  # a signed but malformed event: nothing to apply, and never a 500
    data = event.get("data")
    obj = data.get("object") if isinstance(data, dict) else None
    if kind in HANDLED and not stripe_api.ours(obj):
        log.info("Stripe %s from another environment or app ignored", kind)  # never applied, never canceled
        return "ignored"
    if event.get("livemode") and not stripe_api.live_ok():
        log.error("Live-mode Stripe event refused (STRIPE_LIVE_OK is not set)")
        return "ignored"
    with transaction.atomic():
        _, created = StripeEvent.objects.get_or_create(event_id=event_id[:80], defaults={"type": kind[:80]})
        if not created:
            return "duplicate"
        if kind not in HANDLED:
            return "ignored"
        if kind in CHECKOUT_EVENTS:
            return _checkout(kind, obj)
        return _subscription(kind, obj, _stamp(event.get("created")) or 0)


SELF_PAID_NOTICE = ("none: paid by the closed under-13 account itself. Refund it to the paying card in Stripe "
                    "without contacting the account.")
PARENT_NOT_EMAILED_NOTICE = ("not emailed: the payer's account is suspended or has no email. Refund the paying card in "
                             "Stripe and contact the payer outside the app (for example the Stripe customer's email).")
CLOSED_PAYER_NOTICE = ("not emailed: the payer's account was closed because its owner is under 13 (it may since have "
                       "been deleted). Refund the paying card in Stripe and don't contact them, not even at the Stripe "
                       "customer's email.")


def payer_notice(payer_id, sent, emailed="payer emailed"):
    """The audit's `notice` for a refund: whether the payer was emailed, and if not, what ops does instead.
    A closed under-13 account is never contacted."""
    if sent:
        return emailed
    if payer_id and closed_for_good(payer_id):
        return CLOSED_PAYER_NOTICE
    return PARENT_NOT_EMAILED_NOTICE


def closed_refund(student_id, payer_id, sub_id) -> dict:
    """For a subscription canceled on a closed (under-13) account: email the parent who paid (the one email),
    and return the audit's `after`. A student who paid for it themselves is never emailed: the closed child's
    address isn't contacted again, and ops refunds the paying card with no notice."""
    after = {"subscription": sub_id, "needs_refund": True}
    if payer_id and int(payer_id) != int(student_id):
        after["notice"] = payer_notice(payer_id, _tell_payer(payer_id, ORPHAN_SUBJECT, CLOSED_BODY), "parent emailed")
    else:
        after["notice"] = SELF_PAID_NOTICE
    return after


def _orphan_canceled(obj, sub_id):
    """A payment for a student account that no longer exists: flagged for a refund, the paying parent told."""
    payer = _meta_id(obj, "payer_id")
    sent = _tell_payer(payer, ORPHAN_SUBJECT, ORPHAN_BODY)
    if not payer and closed_for_good(_user_id(obj)):
        notice = CLOSED_PAYER_NOTICE  # no parent: the deleted student paid, and was closed for being under 13
    else:
        notice = payer_notice(payer, sent)
    _audit("billing.orphan_canceled", _user_id(obj), {"subscription": sub_id, "needs_refund": True, "notice": notice})


def _ended_after_closure(obj, user_id) -> bool:
    """The subscription ended at or after the account's under-13 closure (Stripe's `ended_at`/`canceled_at`,
    with five minutes' slack for clock differences). No timestamp: assume it did, so a refund isn't missed."""
    from datetime import datetime, timedelta
    from datetime import timezone as tz

    from .cancel import closed_at

    when, closed = obj.get("ended_at") or obj.get("canceled_at"), closed_at(user_id)
    if not isinstance(when, int) or isinstance(when, bool) or closed is None:
        return True
    return datetime.fromtimestamp(when, tz=tz.utc) >= closed - timedelta(minutes=5)


def refund_flagged(sub_id) -> bool:
    """A closed-account refund is already flagged for this subscription (by the webhook or by the closure)."""
    from ops.models import AuditEvent

    return AuditEvent.objects.filter(action="billing.closed_account_canceled", after__subscription=sub_id).exists()


def _cancel_closed(row, sub_id, obj):
    """A closed (under-13) account is never charged: a payment that still went through (a Checkout finished just
    before the closure) is canceled and flagged for a refund; a parent who paid is told (see closed_refund).
    Recorded as ended, so whichever of the Checkout and subscription events comes second is ignored."""
    if EndedSubscription.objects.filter(stripe_subscription_id=sub_id).exists() or refund_flagged(sub_id):
        row.save()
        return "ignored"  # already canceled by the other event, or by the closure
    _cancel_or_retry(sub_id)
    EndedSubscription.objects.get_or_create(stripe_subscription_id=sub_id)
    _audit("billing.closed_account_canceled", row.user_id, closed_refund(row.user_id, _meta_id(obj, "payer_id"), sub_id))
    if not row.stripe_subscription_id or row.stripe_subscription_id == sub_id:
        row.stripe_subscription_id, row.status = sub_id, "canceled"
    row.save()
    return "canceled"


def _checkout(kind, obj):
    # The student's row first (_owner locks it, as pay.lock_student does), then the pay link: the order
    # end_links and the pay Checkout use, so a link cancel and this webhook can't deadlock.
    row, why = _owner(obj)
    _close_pay_session(kind, obj)
    sub_id = str(obj.get("subscription") or "")[:64]
    if row is None:
        if why == "orphan" and kind == "checkout.session.completed" and sub_id:
            _cancel_or_retry(sub_id)
            _orphan_canceled(obj, sub_id)
            return "canceled"
        log.warning("Stripe %s for an unknown user or customer", kind)
        return "ignored"
    if obj.get("customer") and not row.stripe_customer_id and not _meta_id(obj, "payer_id"):
        row.stripe_customer_id = str(obj["customer"])[:64]  # the student's own customer, never a parent's
    if obj.get("id") and obj["id"] == row.checkout_session_id:
        row.checkout_session_id, row.checkout_url, row.checkout_expires_at = "", "", None
    if kind == "checkout.session.completed" and sub_id and closed_for_good(row.user_id):
        return _cancel_closed(row, sub_id, obj)
    current = row.stripe_subscription_id
    ended = not current or row.status in GONE or EndedSubscription.objects.filter(stripe_subscription_id=current).exists()
    if kind == "checkout.session.completed" and sub_id and sub_id != current and ended:
        # Records the new subscription (a first one, or a returning subscriber's after the old one ended), so the
        # Checkout guard sees it straight away. Pro itself comes from the subscription events. If its `deleted`
        # already arrived (events can come in any order), it's recorded as canceled: an empty status here would
        # never be replaced, and Checkout would refuse this user for good.
        gone = EndedSubscription.objects.filter(stripe_subscription_id=sub_id).exists()
        row.stripe_subscription_id, row.status, row.last_event_at = sub_id, "canceled" if gone else "", 0
        row.price = None  # the ended subscription's price; the new one's comes with its own events
        if gone:
            row.current_period_end, row.cancel_at_period_end = None, False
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
        payer = _meta_id(obj, "payer_id") or _user_id(obj)
        _audit("billing.duplicate_canceled", _user_id(obj), {"canceled": sub_id, "why": "other customer", "needs_refund": True,
                                                             "notice": payer_notice(payer, _tell_payer(payer))})
        return "canceled"
    if row is None:
        if why == "orphan" and sub_id and status not in GONE:
            _cancel_or_retry(sub_id)
            _orphan_canceled(obj, sub_id)
            return "canceled"
        log.warning("Stripe %s for an unknown user or customer (%s)", kind, why or "no owner")
        return "ignored"
    if sub_id and status not in GONE and closed_for_good(row.user_id):
        return _cancel_closed(row, sub_id, obj)
    if kind == "customer.subscription.deleted" and sub_id and closed_for_good(row.user_id) and not refund_flagged(sub_id) \
            and _ended_after_closure(obj, row.user_id):
        # The closure canceled it on Stripe, but its refund flag was lost (an error after the cancel rolled the
        # closure's records back). Flag it now, from Stripe's own word that it ended.
        payer = _meta_id(obj, "payer_id") or (row.payer_id if sub_id == row.stripe_subscription_id else None)
        _audit("billing.closed_account_canceled", row.user_id,
               {**closed_refund(row.user_id, payer, sub_id), "from": "customer.subscription.deleted"})
    if obj.get("customer") and not row.stripe_customer_id and not _meta_id(obj, "payer_id"):
        row.stripe_customer_id = str(obj["customer"])[:64]
    current = row.stripe_subscription_id
    if sub_id and current and sub_id != current and status not in GONE and row.status not in GONE \
            and not EndedSubscription.objects.filter(stripe_subscription_id=current).exists():
        # A second live subscription for someone who already has one (two Checkouts). Keep the first.
        _cancel_or_retry(sub_id)
        _audit("billing.duplicate_canceled", row.user_id, {"kept": current, "canceled": sub_id, "needs_refund": True,
                                                           "notice": payer_notice(row.user_id, _tell_payer(row.user_id))})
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
    row.price = _price(obj) or (row.price if sub_id == current else None)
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
