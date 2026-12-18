"""Production security defaults (HSTS, SSL redirect, CSP) and proxy-aware client IPs.

settings.py applies `production_settings()` when DEBUG is off. Tests call it directly so the
production values are checked whatever DEBUG the test run uses.
"""
import functools
import ipaddress
import logging

from django.conf import settings

# Everything the site loads from other origins. Keep this list short and explain each entry.
DESMOS = "https://www.desmos.com"  # Desmos API: calculator.js plus the fonts, images and data it fetches
FIREBASE_SCRIPT = "https://apis.google.com"  # Firebase Auth popup helper (gapi), Google sign-in only
FIREBASE_CONNECT = (
    "https://identitytoolkit.googleapis.com",  # Firebase Auth: exchanges the Google credential
    "https://securetoken.googleapis.com",  # Firebase Auth: ID token refresh
    "https://www.googleapis.com",
)
FIREBASE_FRAME = ("https://*.firebaseapp.com", "https://accounts.google.com")  # Firebase Auth hidden iframe
VIDEO_FRAMES = (  # lesson video blocks (learn/blocks/video.tsx)
    "https://www.youtube-nocookie.com",
    "https://player.mux.com",
    "https://iframe.videodelivery.net",
)


def build_csp(firebase_auth_domain: str = "", report_uri: str = "") -> str:
    frames = ["'self'", *FIREBASE_FRAME, *VIDEO_FRAMES, DESMOS]  # 'self': the Desmos iframe page
    if firebase_auth_domain:
        frames.append(f"https://{firebase_auth_domain.strip().removeprefix('https://').rstrip('/')}")
    directives = {
        "default-src": ["'self'"],
        # No 'unsafe-eval' site-wide. Desmos's calculator.js needs it (eval/new Function; checked in a
        # browser with v1.11), so the shared Desmos component must live in its own same-origin iframe
        # page whose view alone adds it: @csp_allow(script_src=["'unsafe-eval'"], frame_ancestors=["'self'"]).
        "script-src": ["'self'", DESMOS, FIREBASE_SCRIPT],
        # Inline style attributes come from pre-rendered React markup and the Desmos calculator.
        "style-src": ["'self'", "'unsafe-inline'", DESMOS],
        "img-src": ["'self'", "data:", "blob:", DESMOS],
        "font-src": ["'self'", "data:", DESMOS],
        "connect-src": ["'self'", DESMOS, *FIREBASE_CONNECT],
        "frame-src": frames,
        "worker-src": ["'self'", "blob:"],
        "media-src": ["'self'", "blob:"],
        "object-src": ["'none'"],
        "base-uri": ["'self'"],
        "form-action": ["'self'"],
        "frame-ancestors": ["'none'"],
    }
    if report_uri:
        directives["report-uri"] = [report_uri]
    return _join(directives)


def _join(directives: dict) -> str:
    return "; ".join(f"{k} {' '.join(dict.fromkeys(v))}" for k, v in directives.items())


def merge_csp(policy: str, extra: dict) -> str:
    """Add sources to a policy string. A directive that was 'none' is replaced, not extended."""
    directives = {}
    for part in policy.split(";"):
        words = part.split()
        if words:
            directives[words[0]] = words[1:]
    for name, sources in extra.items():
        current = [s for s in directives.get(name, []) if s != "'none'"]
        directives[name] = [*current, *sources]
    return _join(directives)


def csp_allow(**extra):
    """Per-response CSP override for one view, e.g. the Desmos iframe page:

        @csp_allow(script_src=["'unsafe-eval'"], frame_ancestors=["'self'"])
        def desmos_embed(request): ...

    Keyword names use underscores for dashes. Works on function views and on `View.as_view()` results.
    Stacked decorators merge their sources. A page meant to be framed also needs
    `django.views.decorators.clickjacking.xframe_options_sameorigin`: XFrameOptionsMiddleware sends DENY.
    """
    directives = {k.replace("_", "-"): list(v) for k, v in extra.items()}

    def decorate(view):
        @functools.wraps(view)
        def wrapped(request, *args, **kwargs):
            response = view(request, *args, **kwargs)
            extra = {k: list(v) for k, v in getattr(response, "csp_extra", {}).items()}
            for name, sources in directives.items():  # stacked decorators add up, never overwrite
                extra[name] = [*extra.get(name, []), *(s for s in sources if s not in extra.get(name, []))]
            response.csp_extra = extra
            return response

        return wrapped

    return decorate


log = logging.getLogger(__name__)
ON, OFF = {"1", "true", "yes", "on"}, {"0", "false", "no", "off"}


def env_flag(env, name: str, default: str = "1") -> bool:
    """A yes/no setting that fails closed: only "0", "false", "no" or "off" (any case) turn it off. Empty or unset
    uses `default`. Any other value turns it on and logs a warning, since it was probably a typo."""
    raw = str(env.get(name) or "").strip().lower() or str(default).strip().lower()
    if raw not in ON | OFF:
        log.warning("%s=%r isn't a recognized yes/no value; treating it as on", name, raw[:20])
    return raw not in OFF


def production_settings(env, firebase_auth_domain: str = "") -> dict:
    """Settings applied when DEBUG is off. `env` is a mapping such as os.environ."""
    return {
        # Railway terminates TLS and forwards X-Forwarded-Proto.
        "SECURE_PROXY_SSL_HEADER": ("HTTP_X_FORWARDED_PROTO", "https"),
        "SECURE_SSL_REDIRECT": env_flag(env, "SECURE_SSL_REDIRECT"),
        # Railway's health check calls over plain HTTP inside its network.
        "SECURE_REDIRECT_EXEMPT": [r"^healthz$"],
        "SECURE_HSTS_SECONDS": int(env.get("SECURE_HSTS_SECONDS", str(60 * 60 * 24 * 365))),
        "SECURE_HSTS_INCLUDE_SUBDOMAINS": env.get("SECURE_HSTS_INCLUDE_SUBDOMAINS", "0") == "1",
        "SECURE_HSTS_PRELOAD": False,
        "SECURE_CONTENT_TYPE_NOSNIFF": True,
        "SESSION_COOKIE_SECURE": True,
        "CSRF_COOKIE_SECURE": True,
        # CSP_REPORT_URI (optional) adds a report-uri directive, e.g. for a CSP_REPORT_ONLY trial.
        "CONTENT_SECURITY_POLICY": build_csp(firebase_auth_domain, env.get("CSP_REPORT_URI", "").strip()),
        # CSP_REPORT_ONLY=1 sends the policy as Content-Security-Policy-Report-Only (for a trial run).
        "CONTENT_SECURITY_POLICY_REPORT_ONLY": env.get("CSP_REPORT_ONLY", "0") == "1",
    }


class ContentSecurityPolicyMiddleware:
    """Adds settings.CONTENT_SECURITY_POLICY to every response that doesn't set its own,
    plus any per-view additions from @csp_allow."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        policy = getattr(settings, "CONTENT_SECURITY_POLICY", "")
        if policy:
            extra = getattr(response, "csp_extra", None)
            if extra:
                policy = merge_csp(policy, extra)
            header = (
                "Content-Security-Policy-Report-Only"
                if getattr(settings, "CONTENT_SECURITY_POLICY_REPORT_ONLY", False)
                else "Content-Security-Policy"
            )
            response.headers.setdefault(header, policy)
        return response


def _valid_ip(value):
    try:
        return str(ipaddress.ip_address(value.strip()))
    except ValueError:
        return None


def client_ip(request):
    """The client's address, trusting only the proxies we run behind.

    Each trusted proxy (NUM_PROXIES, 1 on Railway) appends the address it received the request
    from, so the real client is the NUM_PROXIES-th entry from the right. Anything to the left of it
    was sent by the client and can be forged. Same rule as DRF's throttling (`get_ident`).
    """
    if request is None:
        return None
    remote = _valid_ip(request.META.get("REMOTE_ADDR", "") or "")
    num_proxies = settings.REST_FRAMEWORK.get("NUM_PROXIES") or 0
    fwd = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if num_proxies <= 0 or not fwd:
        return remote
    hops = [h for h in fwd.split(",") if h.strip()]
    if not hops:
        return remote
    return _valid_ip(hops[-min(num_proxies, len(hops))]) or remote
