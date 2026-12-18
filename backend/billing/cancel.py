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
    """An open Checkout this user started: their own, or one paying a student's link (B2)."""
    from .models import PayRequest

    sub = Subscription.objects.filter(user_id=user.pk).first()
    if sub and sub.open_checkout():
        return True
    return any(r.open_checkout() for r in PayRequest.objects.filter(checkout_payer_id=user.pk).exclude(checkout_session_id=""))


def stop_billing(user) -> bool:
    """Cancel every subscription this user could be charged for: the one on their row and every
    non-canceled one on their Stripe customer. Keeps going if one fails.
    True when nothing is left to charge; False if any cancel couldn't be confirmed."""
    from django.db.models import Q

    rows = list(Subscription.objects.filter(Q(user_id=user.pk) | Q(payer_id=user.pk)))  # B2: and the ones they pay for
    if not rows:
        return True
    ids, ok = set(), True
    for row in rows:
        if row.stripe_subscription_id and row.status not in GONE:
            ids.add(row.stripe_subscription_id)
    for customer in {r.stripe_customer_id for r in rows if r.user_id == user.pk and r.stripe_customer_id}:
        try:
            listed = stripe_api.call("GET", "subscriptions", {"customer": customer, "status": "all", "limit": 100})
            ids |= {s["id"] for s in listed.get("data") or [] if s.get("id") and s.get("status") not in GONE and _concerns(s, user)}
        except stripe_api.StripeError:
            ok = False
    ended = set(EndedSubscription.objects.filter(stripe_subscription_id__in=ids).values_list("stripe_subscription_id", flat=True))
    for sub_id in sorted(ids - ended):
        if not cancel_subscription(sub_id):
            ok = False
            log.error("Could not cancel a Stripe subscription while closing an account")
    if ok:
        for row in rows:
            if row.stripe_subscription_id and row.status not in GONE:
                row.status = "canceled"
                row.save(update_fields=["status", "updated_at"])
    return ok


def _other_side(user, verb="deleted"):
    """(person to tell, message) for each live subscription between this user and someone else (B2)."""
    from django.db.models import Q

    out = []
    for row in Subscription.objects.filter(Q(user_id=user.pk) | Q(payer_id=user.pk)).exclude(payer=None).select_related("user", "payer"):
        if not row.active or row.payer_id == row.user_id:
            continue
        if row.user_id == user.pk:
            out.append((row.payer, f"{user.first_name or 'Your student'}'s Aptora account was {verb}, so the Pro subscription you "
                                   "paid for has been canceled. You won't be charged for it again."))
        else:
            out.append((row.user, f"The parent account that paid for your Aptora Pro was {verb}, so that subscription has been "
                                  "canceled and your account is back on the free plan. Your progress is all still there."))
    return out


def _tell(notices):
    """Uses Django's mail path, so the ops email kill switch applies. A failure never blocks the delete."""
    from django.conf import settings
    from django.core.mail import send_mail

    for person, text in notices:
        if not person or not person.email:
            continue
        try:
            send_mail("Your Aptora Pro subscription was canceled", f"Hi {person.first_name or 'there'},\n\n{text}\n\nThe Aptora team\n",
                      settings.DEFAULT_FROM_EMAIL, [person.email])
        except Exception:
            log.exception("Could not send the subscription-canceled email")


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
    notices = _other_side(user)
    if not stop_billing(user):
        return NOT_CANCELED, 502
    _tell(notices)
    user._billing_stopped = True  # the pre_delete net (billing/signals.py) skips Stripe then
    return None


def on_close(user, request=None):
    """For a closure that must happen anyway (the under-13 answer): stop any open Checkout and every
    subscription. Never blocks; a failure goes to the ops audit log to finish by hand."""
    notices = _other_side(user, "closed")
    expired = expire_checkout(user)  # both always run: a failed expire must not skip the cancels
    stopped = stop_billing(user)
    ok = expired and stopped
    if ok:
        _tell(notices)
    else:
        from ops.audit import record

        record(request, "billing.cancel_failed", "user", user.pk, "", actor_type="system", actor_label="account closure",
               risk=True)
    return ok
