"""B2: ask a parent to pay. A student makes a link with a short note; a signed-in parent opens it and
pays through Checkout; the verified webhook then gives that student Pro (billing/webhooks.py).

The parent doesn't need a family connection (ParentLink) to pay, and paying creates none. Unlinking later never
cancels the subscription: only the payer canceling it, or either account being deleted, ends it (Rahbe, Dec 18)."""
import hashlib
import re
import secrets
from datetime import timedelta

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


def expire_link_checkout(req) -> bool:
    """End the Checkout a parent has open on this link. True if none is left open (a Stripe 4xx means it is
    already complete or expired); False if Stripe couldn't be reached."""
    from . import stripe_api

    if not req.open_checkout():
        return True
    try:
        stripe_api.call("POST", f"checkout/sessions/{req.checkout_session_id}/expire")
    except stripe_api.StripeError as e:
        if e.status is None:
            return False
    req.checkout_session_id, req.checkout_url, req.checkout_payer, req.checkout_expires_at = "", "", None, None
    req.save(update_fields=["checkout_session_id", "checkout_url", "checkout_payer", "checkout_expires_at"])
    return True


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
