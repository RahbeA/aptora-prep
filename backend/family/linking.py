"""Parent codes and invite links: a student connects by typing a parent's 6-character code or opening
the parent's invite link. Nothing is created until the student accepts and picks what to share.

The invite link carries a signed token holding the parent's current code, so making a new code
turns off the old code and every link made with it. Links also expire after INVITE_DAYS."""

import logging
import secrets

from django.core import signing
from django.db import IntegrityError, transaction

from accounts.models import Profile

from .models import INVITE_DAYS

log = logging.getLogger(__name__)

# No 0/O, 1/I/L or U, so codes read cleanly aloud and over text.
ALPHABET = "ABCDEFGHJKMNPQRSTVWXYZ23456789"
LENGTH = 6
SALT = "family.parent-link"
MAX_AGE = INVITE_DAYS * 24 * 3600


def normalize(raw):
    """Upper-case and drop spaces and dashes. Returns "" for anything that can't be a code."""
    if not isinstance(raw, str):
        return ""
    code = "".join(raw.split()).replace("-", "").upper()
    return code if len(code) == LENGTH and all(c in ALPHABET for c in code) else ""


def _new_code():
    return "".join(secrets.choice(ALPHABET) for _ in range(LENGTH))


def set_code(profile, rotate=False):
    """The parent's code, making one if there is none (or a new one when rotating)."""
    if profile.parent_code and not rotate:
        return profile.parent_code
    for _ in range(10):
        code = _new_code()
        if code == profile.parent_code:
            continue
        try:
            with transaction.atomic():
                Profile.objects.filter(pk=profile.pk).update(parent_code=code)
        except IntegrityError:  # taken by another parent: try again
            continue
        profile.parent_code = code
        return code
    raise RuntimeError("Couldn't find a free parent code")


def token_for(code):
    return signing.dumps({"c": code}, salt=SALT, compress=True)


def code_from_token(token):
    if not isinstance(token, str) or not token or len(token) > 200:
        return ""
    try:
        data = signing.loads(token, salt=SALT, max_age=MAX_AGE)
    except signing.BadSignature:  # includes SignatureExpired
        return ""
    return normalize(data.get("c")) if isinstance(data, dict) else ""


def parent_for(code):
    """The parent account that currently holds `code`, or None."""
    if not code:
        return None
    prof = Profile.objects.filter(parent_code=code, role=Profile.Role.PARENT).select_related("user").first()
    return prof.user if prof and prof.user.is_active else None
