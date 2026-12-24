"""A small Stripe REST client (no SDK dependency) and webhook signature check.

Keys come only from environment variables. Test mode only: anything but an `sk_test_` key is refused
unless STRIPE_LIVE_OK=1, which Rahbe sets himself at launch. Nothing here logs keys, emails or bodies.
"""
import hashlib
import hmac
import http.client
import json
import logging
import os
import time
import urllib.error
import urllib.parse
import urllib.request

log = logging.getLogger(__name__)
API = "https://api.stripe.com/v1/"
PRO_LOOKUP_KEY = "aptora_pro_monthly"
PRO_AMOUNT_CENTS = 2500  # $25/month (LAUNCH_PLAN decision 4)
TOLERANCE = 300  # seconds a webhook timestamp may differ from now


class StripeError(Exception):
    """`status` is the HTTP status (None if Stripe wasn't reached); `code` is Stripe's error code, e.g. resource_missing."""

    def __init__(self, message="", status=None, code=""):
        super().__init__(message)
        self.status, self.code = status, code


def secret_key():
    return os.environ.get("STRIPE_SECRET_KEY", "").strip()


def webhook_secret():
    return os.environ.get("STRIPE_WEBHOOK_SECRET", "").strip()


def live_ok():
    return os.environ.get("STRIPE_LIVE_OK") == "1"  # exactly "1": no stripping, no "true"


def key_allowed(key=None):
    """True for a test key, or for any key once Rahbe sets STRIPE_LIVE_OK=1."""
    key = secret_key() if key is None else key
    return bool(key) and (key.startswith("sk_test_") or live_ok())


ENV_KEY = "aptora_env"


def env_marker():
    """Which deployment made a Stripe object: APP_ENV and SITE_URL. Put in the metadata of every customer,
    Checkout session and subscription we create; webhooks ignore objects without this exact marker, so
    staging and production (or two developers) sharing a Stripe test account never act on each other's."""
    from django.conf import settings

    return f"{settings.APP_ENV}|{settings.SITE_URL}"[:400]


def metadata(obj) -> dict:
    """A Stripe object's metadata, or {} when the object or its metadata isn't a dict (a signed but odd event)."""
    meta = obj.get("metadata") if isinstance(obj, dict) else None
    return meta if isinstance(meta, dict) else {}


def ours(obj):
    return isinstance(obj, dict) and metadata(obj).get(ENV_KEY) == env_marker()


def configured():
    return key_allowed() and bool(webhook_secret())


def _flatten(params, prefix=""):
    out = []
    items = params.items() if isinstance(params, dict) else enumerate(params)
    for k, v in items:
        name = f"{prefix}[{k}]" if prefix else str(k)
        if isinstance(v, (dict, list, tuple)):
            out.extend(_flatten(v, name))
        elif isinstance(v, bool):
            out.append((name, "true" if v else "false"))
        elif v is not None:
            out.append((name, str(v)))
    return out


def call(method, path, params=None, idempotency_key=None):
    """One Stripe API request. Raises StripeError (with no response body) on any failure."""
    key = secret_key()
    if not key_allowed(key):
        raise StripeError("Stripe is not configured for test mode")
    if os.environ.get("STRIPE_OFFLINE") == "1":  # e2e runs: never send a request to Stripe
        raise StripeError("STRIPE_OFFLINE is set")
    data = urllib.parse.urlencode(_flatten(params or {})).encode()
    url = API + path
    if method == "GET" and data:
        url, data = f"{url}?{data.decode()}", None
    req = urllib.request.Request(url, data=data if method != "GET" else None, method=method)
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    if idempotency_key:
        req.add_header("Idempotency-Key", idempotency_key)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:  # noqa: S310 (fixed https host)
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        code = ""
        try:
            err = json.loads(e.read().decode()).get("error") or {}
            code = str(err.get("code") or "")[:64]
        except (ValueError, AttributeError, OSError, http.client.HTTPException):  # e.g. a cut-off error body
            pass
        log.error("Stripe %s %s failed: HTTP %s %s", method, path.split("/")[0], e.code, code)
        raise StripeError(f"HTTP {e.code}", status=e.code, code=code) from None
    except (OSError, http.client.HTTPException, ValueError) as e:
        # OSError covers URLError, timeouts and dropped connections (ConnectionResetError); HTTPException a
        # malformed or cut-off response (RemoteDisconnected, IncompleteRead). Any of them is a failed call.
        log.error("Stripe %s %s failed: %s", method, path.split("/")[0], type(e).__name__)
        raise StripeError(type(e).__name__) from None


def pro_price_id():
    """STRIPE_PRICE_PRO, or the active price with lookup key aptora_pro_monthly (see stripe_test_setup)."""
    price = os.environ.get("STRIPE_PRICE_PRO", "").strip()
    if price:
        return price
    found = call("GET", "prices", {"lookup_keys": [PRO_LOOKUP_KEY], "active": True, "limit": 1}).get("data") or []
    if not found:
        raise StripeError("No Pro price; run manage.py stripe_test_setup")
    return found[0]["id"]


def verify_signature(payload: bytes, header: str, secret: str, now=None) -> bool:
    """Stripe's scheme: header `t=<unix>,v1=<hex>[,v1=...]`, HMAC-SHA256 of `<t>.<payload>` with the endpoint secret."""
    if not (payload is not None and header and secret):
        return False
    t, sigs = None, []
    for part in header.split(","):
        k, _, v = part.strip().partition("=")
        if k == "t":
            t = v
        elif k == "v1":
            sigs.append(v)
    if not t or not t.isdigit() or not sigs:
        return False
    if abs((time.time() if now is None else now) - int(t)) > TOLERANCE:
        return False
    expected = hmac.new(secret.encode(), f"{t}.".encode() + payload, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(expected, s) for s in sigs)


def sign(payload: bytes, secret: str, t=None) -> str:
    """The header Stripe would send. For tests and local tools only."""
    t = int(time.time()) if t is None else t
    return f"t={t},v1=" + hmac.new(secret.encode(), f"{t}.".encode() + payload, hashlib.sha256).hexdigest()
