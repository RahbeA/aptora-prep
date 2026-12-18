"""Stopping billing. Every path that closes or deletes an account calls stop_billing() first:
self-delete, the under-13 closure, the ops console delete, and Django admin delete (billing/admin.py),
with a pre_delete signal on the user as a last net (billing/signals.py)."""
import logging

from . import stripe_api
from .models import EndedSubscription, Subscription

log = logging.getLogger(__name__)
GONE = ("canceled", "incomplete_expired")
PENDING_CHECKOUT = {
    "detail": "You have a Pro checkout open. Finish or close it, then try again in about 30 minutes, once it has expired.",
    "code": "checkout_pending",
}
NOT_CANCELED = {
    "detail": "We couldn't cancel your Pro subscription, so your account wasn't deleted. "
              "Try again, or cancel it under Manage subscription first.",
    "code": "billing_cancel_failed",
}


def cancel_subscription(sub_id: str) -> bool:
    """Cancel one Stripe subscription now. True if it is canceled afterward, including when Stripe says it
    doesn't exist (404 resource_missing) or was already canceled. Records the id as ended."""
    if not sub_id:
        return True
    ok = False
    try:
        stripe_api.call("DELETE", f"subscriptions/{sub_id}")
        ok = True
    except stripe_api.StripeError as e:
        if e.status == 404 or e.code == "resource_missing":
            ok = True
        elif e.status is not None:  # Stripe answered with an error: was it already canceled?
            try:
                ok = (stripe_api.call("GET", f"subscriptions/{sub_id}").get("status") or "") in GONE
            except stripe_api.StripeError as e2:
                ok = e2.status == 404 or e2.code == "resource_missing"
    if ok:
        EndedSubscription.objects.get_or_create(stripe_subscription_id=sub_id[:64])
    return ok


def _concerns(stripe_sub, user) -> bool:
    """A listed subscription is this user's to cancel unless its metadata names someone else."""
    meta = stripe_sub.get("metadata") or {}
    named = {str(meta.get("user_id") or ""), str(meta.get("payer_id") or "")} - {""}
    return not named or str(user.pk) in named


def checkout_pending(user) -> bool:
    sub = Subscription.objects.filter(user_id=user.pk).first()
    return bool(sub and sub.open_checkout())


def stop_billing(user) -> bool:
    """Cancel every subscription this user could be charged for: the one on their row and every
    non-canceled one on their Stripe customer. Keeps going if one fails.
    True when nothing is left to charge; False if any cancel couldn't be confirmed."""
    sub = Subscription.objects.filter(user_id=user.pk).first()
    if sub is None:
        return True
    ids, ok = set(), True
    if sub.stripe_subscription_id and sub.status not in GONE:
        ids.add(sub.stripe_subscription_id)
    if sub.stripe_customer_id:
        try:
            listed = stripe_api.call("GET", "subscriptions", {"customer": sub.stripe_customer_id, "status": "all", "limit": 100})
            ids |= {s["id"] for s in listed.get("data") or [] if s.get("id") and s.get("status") not in GONE and _concerns(s, user)}
        except stripe_api.StripeError:
            ok = False
    ended = set(EndedSubscription.objects.filter(stripe_subscription_id__in=ids).values_list("stripe_subscription_id", flat=True))
    for sub_id in sorted(ids - ended):
        if not cancel_subscription(sub_id):
            ok = False
            log.error("Could not cancel a Stripe subscription while closing an account")
    if ok and sub.stripe_subscription_id and sub.status not in GONE:
        sub.status = "canceled"
        sub.save(update_fields=["status", "updated_at"])
    return ok


def expire_checkout(user) -> bool:
    """End this user's open Checkout session so it can't be paid any more. True if none is left open."""
    sub = Subscription.objects.filter(user_id=user.pk).first()
    if not (sub and sub.open_checkout()):
        return True
    try:
        stripe_api.call("POST", f"checkout/sessions/{sub.checkout_session_id}/expire")
    except stripe_api.StripeError as e:
        if e.status is None:
            return False  # couldn't reach Stripe; a 4xx means it's already complete or expired
    sub.checkout_session_id, sub.checkout_url, sub.checkout_expires_at = "", "", None
    sub.save(update_fields=["checkout_session_id", "checkout_url", "checkout_expires_at", "updated_at"])
    return True


def before_delete(user):
    """The one gate for deleting an account (self, ops console, Django admin). Returns None when the
    account may be deleted now, else (response body, HTTP status) saying why not."""
    if checkout_pending(user):
        return PENDING_CHECKOUT, 409
    if not stop_billing(user):
        return NOT_CANCELED, 502
    user._billing_stopped = True  # the pre_delete net (billing/signals.py) skips Stripe then
    return None


def on_close(user, request=None):
    """For a closure that must happen anyway (the under-13 answer): stop any open Checkout and every
    subscription. Never blocks; a failure goes to the ops audit log to finish by hand."""
    expired = expire_checkout(user)  # both always run: a failed expire must not skip the cancels
    stopped = stop_billing(user)
    ok = expired and stopped
    if not ok:
        from ops.audit import record

        record(request, "billing.cancel_failed", "user", user.pk, "", actor_type="system", actor_label="account closure",
               risk=True)
    return ok
