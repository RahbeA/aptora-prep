"""B2: ask a parent to pay. A student makes a link with a short note; a signed-in parent opens it and
pays through Checkout; the verified webhook then gives that student Pro (billing/webhooks.py).

The parent doesn't need a family connection (ParentLink) to pay, and paying creates none. Unlinking later never
cancels the subscription: only the payer canceling it, or either account being deleted, ends it (Rahbe, Dec 18)."""
import hashlib
import re
import secrets
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from .models import PayRequest

DAYS = 14
NOTE_MAX = 300
# Control characters, lone surrogates, bidi overrides and zero-width marks: none belong in a note.
_STRIP = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\ud800-\udfff​-‏‪-‮⁦-⁩﻿]")


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def clean_note(raw) -> str:
    if not isinstance(raw, str):
        return ""
    text = _STRIP.sub("", raw)
    lines = [" ".join(line.split()) for line in text.splitlines()]
    return "\n".join(line for line in lines if line)[:NOTE_MAX]


def paying_through_link(student):
    """The student's open link that a parent has an open Checkout on, if any. Call with the student's
    Subscription row locked (lock_student)."""
    for req in PayRequest.objects.filter(student=student, status=PayRequest.Status.OPEN).exclude(checkout_session_id=""):
        if req.open_checkout():
            return req
    return None


def lock_student(student):
    """Lock the student's Subscription row: the one lock that both their own Checkout and a parent's pay
    Checkout take first, so neither can start while the other is being made."""
    from .models import Subscription

    return Subscription.objects.select_for_update().get_or_create(user=student)[0]


EXPIRED, COMPLETED, UNREACHABLE = "expired", "completed", "unreachable"
_WORST = {EXPIRED: 0, COMPLETED: 1, UNREACHABLE: 2}


def expire_link_checkout(req) -> str:
    """End the Checkout a parent has open on this link.
    EXPIRED: none is open any more. COMPLETED: the parent already paid (Stripe refuses to expire a complete
    session); the reservation stays for the webhook to close. UNREACHABLE: we can't tell that it's closed
    (no answer, a 5xx or 429, or a session still open), so nothing may treat it as ended."""
    from . import stripe_api

    if not req.open_checkout():
        return EXPIRED
    try:
        stripe_api.call("POST", f"checkout/sessions/{req.checkout_session_id}/expire")
    except stripe_api.StripeError:
        # Refused (already expired or complete) or failed. Ask Stripe what state the session is in.
        try:
            session = stripe_api.call("GET", f"checkout/sessions/{req.checkout_session_id}")
        except stripe_api.StripeError:
            return UNREACHABLE
        state = session.get("status") if isinstance(session, dict) else None
        if state == "complete":
            return COMPLETED
        if state != "expired":
            return UNREACHABLE  # "open", or an answer we can't read: the parent may still pay
    req.checkout_session_id, req.checkout_url, req.checkout_payer, req.checkout_expires_at = "", "", None, None
    req.save(update_fields=["checkout_session_id", "checkout_url", "checkout_payer", "checkout_expires_at"])
    return EXPIRED


def end_links(user, cancel=True) -> str:
    """Expire every open Checkout on `user`'s own pay links and, with `cancel`, turn those links off; also
    expire any link Checkout `user` opened as the paying parent. Returns the worst outcome (see
    expire_link_checkout). A link whose Checkout already completed is left for the webhook.
    Each link is handled under lock_student (its student's), so a parent can't open a new Checkout on it meanwhile."""
    from django.db.models import Q

    worst = EXPIRED
    ids = list(PayRequest.objects.filter(Q(student=user, status=PayRequest.Status.OPEN) | Q(checkout_payer=user))
               .values_list("pk", "student_id"))
    for pk, student_id in ids:
        with transaction.atomic():
            lock_student(get_user_model().objects.get(pk=student_id))
            req = PayRequest.objects.select_for_update().filter(pk=pk).first()
            if req is None:
                continue
            out = expire_link_checkout(req)
            worst = max(worst, out, key=_WORST.get)
            if cancel and out == EXPIRED and req.student_id == user.pk and req.status == PayRequest.Status.OPEN:
                req.status = PayRequest.Status.CANCELLED
                req.save(update_fields=["status"])
    return worst


@transaction.atomic
def create(student, note):
    """A new link for `student`. Any open link of theirs stops working. Returns (request, token).
    The caller has checked (under lock_student) that no parent is paying through an earlier link."""
    now = timezone.now()
    PayRequest.objects.filter(student=student, status=PayRequest.Status.OPEN).update(status=PayRequest.Status.CANCELLED)
    token = secrets.token_urlsafe(24)
    req = PayRequest.objects.create(student=student, token_hash=token_hash(token), note=clean_note(note),
                                    created_at=now, expires_at=now + timedelta(days=DAYS))
    return req, token


def find(token):
    if not isinstance(token, str) or not 20 <= len(token) <= 64:
        return None
    return PayRequest.objects.select_related("student__profile").filter(token_hash=token_hash(token)).first()


def state(req):
    if req.status == PayRequest.Status.OPEN and not req.live:
        return "expired"
    return req.status
