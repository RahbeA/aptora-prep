"""Production security defaults (HSTS, SSL redirect, CSP) and proxy-aware client IPs.

settings.py applies `production_settings()` when DEBUG is off. Tests call it directly so the
production values are checked whatever DEBUG the test run uses.
"""
import ipaddress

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


def build_csp(firebase_auth_domain: str = "") -> str:
    frames = [*FIREBASE_FRAME, *VIDEO_FRAMES, DESMOS]
    if firebase_auth_domain:
        frames.append(f"https://{firebase_auth_domain.strip().removeprefix('https://').rstrip('/')}")
    directives = {
        "default-src": ["'self'"],
        # Desmos's calculator.js compiles expressions with eval/new Function: without 'unsafe-eval' it
        # fails to start (checked in a browser with v1.11). Our own bundle doesn't need it.
        "script-src": ["'self'", "'unsafe-eval'", DESMOS, FIREBASE_SCRIPT],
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
    return "; ".join(f"{k} {' '.join(dict.fromkeys(v))}" for k, v in directives.items())


def production_settings(env, firebase_auth_domain: str = "") -> dict:
    """Settings applied when DEBUG is off. `env` is a mapping such as os.environ."""
    return {
        # Railway terminates TLS and forwards X-Forwarded-Proto.
        "SECURE_PROXY_SSL_HEADER": ("HTTP_X_FORWARDED_PROTO", "https"),
        "SECURE_SSL_REDIRECT": env.get("SECURE_SSL_REDIRECT", "1") == "1",
        # Railway's health check calls over plain HTTP inside its network.
        "SECURE_REDIRECT_EXEMPT": [r"^healthz$"],
        "SECURE_HSTS_SECONDS": int(env.get("SECURE_HSTS_SECONDS", str(60 * 60 * 24 * 365))),
        "SECURE_HSTS_INCLUDE_SUBDOMAINS": env.get("SECURE_HSTS_INCLUDE_SUBDOMAINS", "0") == "1",
        "SECURE_HSTS_PRELOAD": False,
        "SECURE_CONTENT_TYPE_NOSNIFF": True,
        "SESSION_COOKIE_SECURE": True,
        "CSRF_COOKIE_SECURE": True,
        "CONTENT_SECURITY_POLICY": build_csp(firebase_auth_domain),
        # CSP_REPORT_ONLY=1 sends the policy as Content-Security-Policy-Report-Only (for a trial run).
        "CONTENT_SECURITY_POLICY_REPORT_ONLY": env.get("CSP_REPORT_ONLY", "0") == "1",
    }


class ContentSecurityPolicyMiddleware:
    """Adds settings.CONTENT_SECURITY_POLICY to every response that doesn't set its own."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        policy = getattr(settings, "CONTENT_SECURITY_POLICY", "")
        if policy:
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
