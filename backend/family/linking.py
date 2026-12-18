"""Parent codes and invite links: a student connects by typing a parent's 6-character code or opening
the parent's invite link. Nothing is created until the student accepts and picks what to share.

The invite link carries a signed token with the parent's profile id and an HMAC of the current code,
never the code itself (signed tokens are readable). Making a new code changes the HMAC, so it turns
off the old code and every link made with it. Links also expire after INVITE_DAYS.

Guessing is limited per student and per IP (failed attempts only, see `blocked` and `note_failure`)."""

import logging
import secrets

from django.core.cache import cache
from django.utils.crypto import constant_time_compare, salted_hmac

from django.core import signing
from django.db import IntegrityError, transaction

from accounts.models import Profile

from .models import INVITE_DAYS

log = logging.getLogger(__name__)

# No 0/O, 1/I/L or U, so codes read cleanly aloud and over text.
ALPHABET = "ABCDEFGHJKMNPQRSTVWXYZ23456789"
LENGTH = 6  # 30^6 is about 7.3e8; guesses are capped below (LAUNCH_PLAN fixes the length at 6)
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


def _code_mac(code):
    return salted_hmac(SALT, code).hexdigest()[:24]


def token_for(profile):
    """An invite link token for the parent's current code. It names the profile and proves the code
    without containing it, so reading the token tells nobody the code."""
    code = set_code(profile)
    return signing.dumps({"p": profile.pk, "h": _code_mac(code)}, salt=SALT, compress=True)


def parent_from_token(token):
    """The parent a live invite link points to, or None (bad, expired, or the code has changed since)."""
    if not isinstance(token, str) or not token or len(token) > 200:
        return None
    try:
        data = signing.loads(token, salt=SALT, max_age=MAX_AGE)
    except signing.BadSignature:  # includes SignatureExpired
        return None
    if not isinstance(data, dict) or not isinstance(data.get("p"), int) or not isinstance(data.get("h"), str):
        return None
    prof = Profile.objects.filter(pk=data["p"], role=Profile.Role.PARENT).select_related("user").first()
    if not prof or not prof.parent_code or not prof.user.is_active:
        return None
    return prof.user if constant_time_compare(_code_mac(prof.parent_code), data["h"]) else None


def parent_for(code):
    """The parent account that currently holds `code`, or None."""
    if not code:
        return None
    prof = Profile.objects.filter(parent_code=code, role=Profile.Role.PARENT).select_related("user").first()
    return prof.user if prof and prof.user.is_active else None


# ---------- Guess limits ----------
# Failed lookups only, so a student who connects normally never hits them. The shared DB cache makes the
# counts the same in every worker. A day is a rolling window from the first failure.
FAILS_PER_USER = 10
FAILS_PER_IP = 30
FAIL_WINDOW = 24 * 3600


def _keys(user_id, ip):
    return [f"family-join-fail:u:{user_id}", f"family-join-fail:ip:{ip or 'none'}"]


def blocked(user_id, ip):
    u, i = _keys(user_id, ip)
    got = cache.get_many([u, i])
    return got.get(u, 0) >= FAILS_PER_USER or got.get(i, 0) >= FAILS_PER_IP


def note_failure(user_id, ip):
    for key in _keys(user_id, ip):
        if not cache.add(key, 1, FAIL_WINDOW):
            try:
                cache.incr(key)
            except ValueError:  # expired between add and incr
                cache.add(key, 1, FAIL_WINDOW)
