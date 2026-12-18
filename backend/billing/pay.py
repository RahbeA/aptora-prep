"""B2: ask a parent to pay. A student makes a link with a short note; a signed-in parent opens it and
pays through Checkout; the verified webhook then gives that student Pro (billing/webhooks.py)."""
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


@transaction.atomic
def create(student, note):
    """A new link for `student`. Any open link of theirs stops working. Returns (request, token)."""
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
