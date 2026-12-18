"""Apply verified Stripe events. The only place Pro is granted or removed for a paid subscription."""
import datetime as dt
import logging

from django.contrib.auth import get_user_model
from django.db import transaction

from . import stripe_api
from .models import StripeEvent, Subscription

log = logging.getLogger(__name__)
SUBSCRIPTION_EVENTS = {"customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}
HANDLED = SUBSCRIPTION_EVENTS | {"checkout.session.completed"}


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


def _row_for(obj):
    """The Subscription row for a Stripe object: by our user id in metadata, else by customer id.
    A different customer may take over a row only while it has no active subscription (e.g. a parent
    paying after the student's own subscription ended)."""
    uid = _user_id(obj)
    customer = obj.get("customer") or ""
    if uid and get_user_model().objects.filter(pk=uid).exists():
        row, _ = Subscription.objects.select_for_update().get_or_create(user_id=uid)
        if row.stripe_customer_id and customer and row.stripe_customer_id != customer:
            if row.active:
                log.warning("Stripe customer mismatch for an active subscription row; event ignored")
                return None
            row.stripe_customer_id = customer[:64]
            row.stripe_subscription_id = ""
            row.payer = None
            row.last_event_at = 0
        return row
    if customer:
        return Subscription.objects.select_for_update().filter(stripe_customer_id=customer).first()
    return None


def _set_payer(row, obj):
    """B2: record the parent paying (from server-set metadata). Only a parent account can be a payer."""
    payer_id = _meta_id(obj, "payer_id")
    if payer_id and payer_id != row.user_id:
        payer = get_user_model().objects.filter(pk=payer_id, profile__role="parent").first()
        if payer:
            row.payer = payer


def _mark_paid(obj):
    from django.utils import timezone

    from .models import PayRequest

    req_id, payer_id = _meta_id(obj, "pay_request"), _meta_id(obj, "payer_id")
    if not req_id:
        return
    PayRequest.objects.filter(pk=req_id, student_id=_user_id(obj), status=PayRequest.Status.OPEN).update(
        status=PayRequest.Status.PAID, paid_by_id=payer_id, paid_at=timezone.now())


def handle(event) -> str:
    """Apply one verified event. Returns what happened ("duplicate", "ignored", "applied")."""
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
        row = _row_for(obj)
        if row is None:
            log.warning("Stripe %s for an unknown user or customer", kind)
            return "ignored"
        if obj.get("customer") and not row.stripe_customer_id:
            row.stripe_customer_id = obj["customer"][:64]
        if kind == "checkout.session.completed":
            # Records who the customer is. Pro itself comes from the subscription events.
            if obj.get("subscription") and not row.stripe_subscription_id:
                row.stripe_subscription_id = str(obj["subscription"])[:64]
            _set_payer(row, obj)
            row.save()
            _mark_paid(obj)
            return "applied"
        created_at = int(event.get("created") or 0)
        if created_at < row.last_event_at:
            row.save()
            return "ignored"  # an older state arriving late
        row.stripe_subscription_id = (obj.get("id") or row.stripe_subscription_id)[:64]
        row.status = "canceled" if kind == "customer.subscription.deleted" else (obj.get("status") or "")[:24]
        row.current_period_end = _period_end(obj)
        row.cancel_at_period_end = bool(obj.get("cancel_at_period_end"))
        row.last_event_at = created_at
        _set_payer(row, obj)
        row.save()
        return "applied"
