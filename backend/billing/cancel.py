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
PARENT_JUST_PAID = {
    "detail": "A parent has just paid for your Pro through your link. Try again in a few minutes, once it has gone through.",
    "code": "parent_just_paid",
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
    meta = stripe_api.metadata(stripe_sub)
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
    return _stop(user)[0]


def _stop(user, seen=None):
    """stop_billing, also returning the subscription ids that are canceled now (so people are told about those
    even when another cancel failed). `seen`, if given, gets every live subscription id found (on the rows and
    on the customer in Stripe) before any cancel, so a caller still has them if something fails later."""
    from django.db.models import Q

    rows = list(Subscription.objects.filter(Q(user_id=user.pk) | Q(payer_id=user.pk)))  # B2: and the ones they pay for
    if not rows:
        return True, set()
    ids, ok, done = set(), True, set()
    for row in rows:
        if row.stripe_subscription_id and row.status not in GONE:
            ids.add(row.stripe_subscription_id)
    for customer in {r.stripe_customer_id for r in rows if r.user_id == user.pk and r.stripe_customer_id}:
        try:
            listed = stripe_api.call("GET", "subscriptions", {"customer": customer, "status": "all", "limit": 100})
            ids |= {s["id"] for s in listed.get("data") or [] if s.get("id") and s.get("status") not in GONE and _concerns(s, user)}
        except stripe_api.StripeError:
            ok = False
    if seen is not None:
        seen.update(ids)
    ended = set(EndedSubscription.objects.filter(stripe_subscription_id__in=ids).values_list("stripe_subscription_id", flat=True))
    done |= ended
    for sub_id in sorted(ids - ended):
        if cancel_subscription(sub_id):
            done.add(sub_id)
        else:
            ok = False
            log.error("Could not cancel a Stripe subscription while closing an account")
    for row in rows:
        if row.stripe_subscription_id in done and row.status not in GONE:
            row.status = "canceled"
            row.save(update_fields=["status", "updated_at"])
    return ok, done


def _other_side(user, verb="deleted"):
    """(subscription id, person to tell, message) for each live subscription between this user and someone else (B2).
    `verb` None: the account wasn't removed after all (a delete that failed part way), so the message only says
    the subscription was canceled."""
    from django.db.models import Q

    out = []
    for row in Subscription.objects.filter(Q(user_id=user.pk) | Q(payer_id=user.pk)).exclude(payer=None).select_related("user__profile", "payer"):
        if not row.active or row.payer_id == row.user_id:
            continue
        if row.user_id == user.pk and verb is None:
            out.append((row.stripe_subscription_id, row.payer,
                        f"The Pro subscription you paid for on {user.first_name or 'your student'}'s Aptora account has "
                        "been canceled at their request. You won't be charged for it again."))
        elif row.user_id == user.pk:
            out.append((row.stripe_subscription_id, row.payer,
                        f"{user.first_name or 'Your student'}'s Aptora account was {verb}, so the Pro subscription you "
                        "paid for has been canceled. You won't be charged for it again."))
        else:
            founding = bool(getattr(getattr(row.user, "profile", None), "founding_100", False))
            after = ("You still have Pro for free as one of the Founding 100." if founding
                     else "Your account is back on the free plan.")
            why = (f"The parent account that paid for your Aptora Pro was {verb}, so that subscription has been canceled."
                   if verb else "The Aptora Pro subscription a parent account paid for has been canceled at their request.")
            out.append((row.stripe_subscription_id, row.user, f"{why} {after} Your progress is all still there."))
    return out


def _tell(notices, canceled):
    """Email the people whose subscription was canceled (only those in `canceled`), after the surrounding
    transaction commits, so a rolled-back delete or close never says it happened. Uses Django's mail path, so
    the ops email kill switch applies. A failure never blocks the delete."""
    from django.conf import settings
    from django.core.mail import send_mail
    from django.db import transaction

    from accounts.mailing import can_email

    for sub_id, person, text in notices:
        if sub_id not in canceled or not can_email(person):
            continue  # nobody to tell, or an inactive (suspended or closed) account, which isn't emailed
        email, name = person.email, person.first_name or "there"

        def send(email=email, name=name, text=text):
            try:
                send_mail("Your Aptora Pro subscription was canceled", f"Hi {name},\n\n{text}\n\nThe Aptora team\n",
                          settings.DEFAULT_FROM_EMAIL, [email])
            except Exception:
                log.exception("Could not send the subscription-canceled email")

        transaction.on_commit(send)


def closed_at(user_id):
    """When the account was closed for being under 13 (its latest report), or None."""
    from ops.models import AuditEvent

    return (AuditEvent.objects.filter(action="user.reported_under_13", target_type="user", target_id=str(user_id))
            .order_by("-at").values_list("at", flat=True).first())


def closed_for_good(user_id) -> bool:
    """A closed account (the under-13 answer), as opposed to a suspension, which ops can undo. Billing on a
    suspended account carries on (and is audited); a closed one is never charged."""
    from django.contrib.auth import get_user_model

    from ops.models import AuditEvent

    if get_user_model().objects.filter(pk=user_id, is_active=True).exists():
        return False
    # The latest report counts unless ops reinstated the account after it (as purge_under_13 reads it).
    events = AuditEvent.objects.filter(target_type="user", target_id=str(user_id))
    report = events.filter(action="user.reported_under_13").order_by("-at").values_list("at", flat=True).first()
    return report is not None and not events.filter(action="user.unsuspend", at__gt=report).exists()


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
    from . import pay

    if checkout_pending(user):
        return PENDING_CHECKOUT, 409
    links = pay.end_links(user)  # a parent's open Checkout on this student's own link can't be paid afterwards
    if links == pay.COMPLETED:
        return PARENT_JUST_PAID, 409
    if links == pay.UNREACHABLE:
        return NOT_CANCELED, 502
    notices, partial = _other_side(user), _other_side(user, None)
    ok, canceled = _stop(user)
    # Whoever's subscription did get canceled is told, even if another cancel failed; but then the account
    # stays, so they're not told it was deleted.
    _tell(notices if ok else partial, canceled)
    if not ok:
        return NOT_CANCELED, 502
    user._billing_stopped = True  # the pre_delete net (billing/signals.py) skips Stripe then
    return None


def on_close(user, request=None):
    """For a closure that must happen anyway (the under-13 answer): stop any open Checkout and every
    subscription. Never blocks and never raises: the account is already inactive when this runs, so any
    failure, an unexpected error included, goes to the ops audit log (billing.cancel_failed) to finish by hand."""
    seen = set()
    try:
        return _close(user, request, seen)
    except Exception:
        log.exception("Billing cleanup failed while closing an account")
        _cancel_failed(user, request, seen)
        return False


CANCEL_FAILED_NOTE = ("A later billing.closed_account_canceled for the same subscription supersedes this row: that "
                      "one is the refund to make.")


def _cancel_failed(user, request, seen=()):
    """Audit a closure whose billing cleanup didn't finish, listing the subscriptions that may still need ops:
    the live ones on the account's rows and every one `_stop` found on the customer in Stripe (`seen`), minus
    any that had already ended before the closure and any with a refund flag. Ops checks each in Stripe, cancels
    it if it's still live, and refunds the current billing period (an error may have come after a cancel went
    through on Stripe; the closure's own records of it were rolled back)."""
    from ops.audit import record

    from .webhooks import refund_flagged

    live = set(Subscription.objects.filter(user_id=user.pk).exclude(stripe_subscription_id="").exclude(status__in=GONE)
               .values_list("stripe_subscription_id", flat=True))
    candidates = live | set(seen)
    ended = set(EndedSubscription.objects.filter(stripe_subscription_id__in=candidates)
                .values_list("stripe_subscription_id", flat=True))  # ended before the closure (its own ends rolled back)
    theirs = set(Subscription.objects.filter(payer_id=user.pk).exclude(user_id=user.pk)
                 .values_list("stripe_subscription_id", flat=True))  # paid for someone else: not refunded
    subs = sorted(s for s in candidates - ended - theirs if not refund_flagged(s))
    record(request, "billing.cancel_failed", "user", user.pk, "", actor_type="system", actor_label="account closure",
           after={"subscriptions": subs, "needs_refund": bool(subs), "note": CANCEL_FAILED_NOTE}, risk=True)


def _close(user, request, seen=None):
    from django.db import transaction

    from ops.audit import record

    from . import pay
    from .webhooks import closed_refund, refund_flagged

    expired = expire_checkout(user)  # all always run: a failed expire must not skip the cancels
    # The student's open pay links are turned off and a parent's open Checkout on them expired, so a closed
    # (under-13) account can't be paid for. A Checkout that already completed is canceled when its webhook lands.
    links = pay.end_links(user)
    # Under the student's lock (the one the webhooks take first via _owner), so a subscription event can't
    # cancel and flag the same subscription while this does. Read only after end_links: a parent's Checkout
    # webhook may have recorded a just-paid subscription (status still empty) while end_links waited.
    # Every subscription on this account, whoever paid and whatever its status, is refunded by hand (as
    # webhooks._cancel_closed does); a parent who paid is told once, the closed student never.
    # One a webhook already ended was handled there.
    with transaction.atomic():
        pay.lock_student(user)
        own = {row.stripe_subscription_id: row.payer_id for row in Subscription.objects.filter(user_id=user.pk)
               .exclude(stripe_subscription_id="")}
        already = set(EndedSubscription.objects.filter(stripe_subscription_id__in=own).values_list("stripe_subscription_id", flat=True))
        notices = [n for n in _other_side(user, "closed") if n[0] not in own]
        stopped, canceled = _stop(user, seen)
        _tell(notices, canceled)
        theirs = set(Subscription.objects.filter(payer_id=user.pk).exclude(user_id=user.pk)
                     .values_list("stripe_subscription_id", flat=True))  # ones this user pays for someone else
        for sub_id in sorted(canceled - theirs):
            if sub_id in already or refund_flagged(sub_id):  # re-checked under the lock
                continue
            record(request, "billing.closed_account_canceled", "user", user.pk, "", actor_type="system",
                   actor_label="account closure", after=closed_refund(user.pk, own.get(sub_id), sub_id), risk=True)
    ok = expired and stopped and links != pay.UNREACHABLE
    if not ok:
        _cancel_failed(user, request, seen or ())
    return ok
