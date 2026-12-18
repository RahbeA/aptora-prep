"""Parent codes and invite links: a student connects by typing a parent's 6-character code or opening
the parent's invite link. Nothing is created until the student accepts and picks what to share.

The invite link carries a signed token with the parent's profile id and an HMAC of the current code,
never the code itself (signed tokens are readable). Making a new code changes the HMAC, so it turns
off the old code and every link made with it. Links also expire after INVITE_DAYS.

Guessing is limited per student and per IP (failed attempts only, see `reserve` and `release`)."""

import logging
import secrets

from django.utils.crypto import constant_time_compare, salted_hmac

from django.core import signing
from django.db import IntegrityError, transaction
from django.db.models import Q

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
    """The parent's code, making one if there is none (or a new one when rotating).

    Without `rotate` it only fills an empty code, so two first-time requests at once agree on one code: the
    one that loses the race reads back the winner's code instead of overwriting it."""
    if profile.parent_code and not rotate:
        return profile.parent_code
    for _ in range(10):
        code = _new_code()
        if code == profile.parent_code:
            continue
        rows = Profile.objects.filter(pk=profile.pk)
        if not rotate:
            rows = rows.filter(Q(parent_code__isnull=True) | Q(parent_code=""))
        try:
            with transaction.atomic():
                changed = rows.update(parent_code=code)
        except IntegrityError:  # taken by another parent: try again
            continue
        if not changed:  # another request made the code first: use that one
            profile.parent_code = Profile.objects.filter(pk=profile.pk).values_list("parent_code", flat=True).first()
            if profile.parent_code:
                return profile.parent_code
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
# Failed lookups only, so a student who connects normally never hits them. Each attempt is counted in the
# database under a row lock before the lookup (`reserve`) and given back when the code is right (`release`),
# so concurrent wrong guesses can't all slip past the cap. A window starts at the first attempt after the
# count was last at zero and lasts a day.
FAILS_PER_USER = 10
FAILS_PER_IP = 200  # high enough that one student can't lock out a school network
FAIL_WINDOW = 24 * 3600


def ip_key(ip):
    """The guess-count key for an IP: a keyed hash, so the table never stores a raw address."""
    return "iph:" + salted_hmac(SALT + ".ip", ip or "none").hexdigest()[:40]


def _limits(user_id, ip):
    return [(f"u:{user_id}", FAILS_PER_USER), (ip_key(ip), FAILS_PER_IP)]


def reserve(user_id, ip):
    """Count one attempt for this student and this IP. False (and nothing counted) if either is at its cap."""
    from datetime import timedelta

    from django.db.models import F
    from django.utils import timezone

    from .models import JoinGuessCount

    limits = dict(_limits(user_id, ip))
    now = timezone.now()
    # Rows past their window would be reset on next use anyway, so deleting them changes no limit; it keeps the
    # table to the last day's attempts.
    JoinGuessCount.objects.filter(window_start__lte=now - timedelta(seconds=FAIL_WINDOW)).delete()
    with transaction.atomic():
        JoinGuessCount.objects.bulk_create([JoinGuessCount(key=k, window_start=now) for k in limits], ignore_conflicts=True)
        rows = list(JoinGuessCount.objects.select_for_update().filter(key__in=limits).order_by("key"))
        stale = [r.pk for r in rows if r.count == 0 or r.window_start <= now - timedelta(seconds=FAIL_WINDOW)]
        if stale:
            JoinGuessCount.objects.filter(pk__in=stale).update(count=0, window_start=now)
            for r in rows:
                if r.pk in stale:
                    r.count = 0
        if any(r.count >= limits[r.key] for r in rows):
            return False
        JoinGuessCount.objects.filter(key__in=limits).update(count=F("count") + 1)
    return True


def release(user_id, ip):
    """Give back the attempt `reserve` counted: the code or link was right."""
    from django.db.models import F

    from .models import JoinGuessCount

    keys = [k for k, _ in _limits(user_id, ip)]
    JoinGuessCount.objects.filter(key__in=keys, count__gt=0).update(count=F("count") - 1)
