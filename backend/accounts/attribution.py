"""First-touch attribution: where a visitor first came from.

The front end (frontend/src/lib/attribution.ts) writes the `aptora_ft` cookie on the first visit and
never overwrites it while it lives (30 days). The waitlist form posts the same values in its body;
account signup (password or Google) reads the cookie that comes with the request.

Nothing from the client is trusted: every value is stripped of control characters, capped, and
dropped if it looks like an email address, so no PII is stored. Referrer and landing path keep only
the origin and path, never a query string.
"""
import json
import logging
import re
from urllib.parse import unquote, urlsplit

logger = logging.getLogger(__name__)

COOKIE = "aptora_ft"
COOKIE_MAX_CHARS = 4096

# Field name -> longest value kept. Matches the model fields on SignupSource and WaitlistSignup.
MAX_LEN = {
    "utm_source": 100,
    "utm_medium": 100,
    "utm_campaign": 100,
    "utm_content": 100,
    "utm_term": 100,
    "ref": 64,
    "series": 64,
    "ep": 16,
    "landing_path": 200,
    "referrer": 300,
}
FIELDS = list(MAX_LEN)

# Control characters, lone UTF-16 surrogates (Postgres can't store them) and invisible
# bidi/format characters that could disguise a value in the admin.
_STRIP = re.compile(r"[\x00-\x1f\x7f\ud800-\udfff\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
_EMAIL = re.compile(r"[^\s@/]+@[^\s@/]+\.[a-z]{2,}", re.IGNORECASE)


def _has_email(value):
    # Also catch percent-encoded addresses, e.g. /u/sam%40gmail.com, even when encoded more than once.
    for _ in range(4):
        if _EMAIL.search(value):
            return True
        decoded = unquote(value, errors="replace")
        if decoded == value:
            return False
        value = decoded
    return bool(_EMAIL.search(value))


def _text(value, max_len):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return ""
    try:
        value = _STRIP.sub("", str(value)).strip()
    except ValueError:  # an int too long to turn into text
        return ""
    if _has_email(value):
        return ""
    return value[:max_len].strip()


def _referrer(value):
    value = _text(value, 2000)
    try:
        parts = urlsplit(value)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            return ""
        host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname  # keep IPv6 brackets
        host += f":{parts.port}" if parts.port else ""  # .port raises on a bad port
    except ValueError:
        return ""
    return f"{parts.scheme}://{host}{parts.path}"[: MAX_LEN["referrer"]]


def _path(value):
    value = _text(value, 2000).split("?", 1)[0].split("#", 1)[0]
    if not value.startswith("/") or value.startswith("//"):
        return ""
    return value[: MAX_LEN["landing_path"]]


def clean(data) -> dict:
    """Return every attribution field, validated and capped. Unknown keys are ignored."""
    if not isinstance(data, dict):
        data = {}
    out = {name: _text(data.get(name), size) for name, size in MAX_LEN.items()}
    out["referrer"] = _referrer(data.get("referrer"))
    out["landing_path"] = _path(data.get("landing_path"))
    return out


def from_cookie(request) -> dict:
    """The cleaned first-touch values from the request's cookie, or all blanks."""
    raw = request.COOKIES.get(COOKIE, "")
    if not raw or len(raw) > COOKIE_MAX_CHARS:
        return clean({})
    try:
        data = json.loads(unquote(raw))
    except (ValueError, TypeError):
        data = {}
    return clean(data)


def safe_from_cookie(request) -> dict:
    """from_cookie that never raises: on any error, blanks. Logs the error type only (no values)."""
    try:
        return from_cookie(request)
    except Exception as exc:
        logger.warning("Ignoring unreadable attribution cookie: %s", type(exc).__name__)
        return clean({})


def record_signup_source(user, request):
    """Store the first-touch values for a brand-new account. Call inside its creation transaction.

    Attribution must never block an account: a database error here is rolled back to a savepoint,
    logged by type only, and the account is still created (without a SignupSource). Returns None then.
    """
    from django.db import DatabaseError, transaction

    from .models import SignupSource

    values = safe_from_cookie(request)
    try:
        with transaction.atomic():
            return SignupSource.objects.create(user=user, **values)
    except DatabaseError as exc:
        logger.warning("Could not store signup source: %s", type(exc).__name__)
        return None


def source_for(user) -> str:
    """A short label for where this user came from, for analytics (Lane 1's Event.signup_source).

    utm_source if set, else "referral" for a ?ref= code, else the referrer's host, else "direct".
    "" if the account has no SignupSource (made before attribution existed, or by an admin).
    """
    from .models import SignupSource

    if user is None or not getattr(user, "pk", None):
        return ""
    src = SignupSource.objects.filter(user_id=user.pk).first()
    if src is None:
        return ""
    if src.utm_source:
        return src.utm_source
    if src.ref:
        return "referral"
    if src.referrer:
        return (urlsplit(src.referrer).hostname or "")[:100] or "direct"
    return "direct"
