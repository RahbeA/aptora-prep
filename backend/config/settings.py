import os
import sys
import warnings
from pathlib import Path
from urllib.parse import urlparse

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path):
    """Local development: read KEY=value lines from backend/.env. Variables already set in the real
    environment win, so hosts like Railway (which set them directly and have no .env) are unaffected.
    Skipped under `manage.py test`, so tests never depend on someone's local keys."""
    if not path.is_file() or "test" in sys.argv[1:2]:
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.removeprefix("export ").strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key and value:
            os.environ.setdefault(key, value)


_load_dotenv(BASE_DIR / ".env")


def env_list(name, default=""):
    return [v.strip() for v in os.environ.get(name, default).split(",") if v.strip()]


DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
TESTING = sys.argv[1:2] == ["test"]
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("Set DJANGO_SECRET_KEY (or DJANGO_DEBUG=1 for local work).")
    SECRET_KEY = "local-development-only-key"

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
# Vite (and Cursor's Simple Browser) run on :5173 and POST to /api, which is
# proxied to Django. Origin is then http://localhost:5173, not Django's host.
if DEBUG:
    for origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
        if origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(origin)

# Railway: trust the service's generated domain automatically, and let the
# deploy healthcheck (which calls from healthcheck.railway.app) through.
RAILWAY_PUBLIC_DOMAIN = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "")
if RAILWAY_PUBLIC_DOMAIN:
    ALLOWED_HOSTS.append(RAILWAY_PUBLIC_DOMAIN)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RAILWAY_PUBLIC_DOMAIN}")
if os.environ.get("RAILWAY_ENVIRONMENT"):
    ALLOWED_HOSTS.append("healthcheck.railway.app")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "waitlist",
    "accounts",
    "contact",
    "learning",
    "family",
    "ops",
    "actillion",
    "knowledge",
    "analytics",
    "billing",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "config.security.ContentSecurityPolicyMiddleware",
    "config.maintenance.MaintenanceMiddleware",
    "ops.middleware.ErrorCaptureMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]

def _ssl_required(database_url):
    """Require TLS for hosted Postgres; skip it for local Docker / loopback."""
    host = (urlparse(database_url).hostname or "").lower()
    return host not in {"localhost", "127.0.0.1", "::1", "postgres", "db"}


def _databases():
    url = os.environ.get("DATABASE_URL", "").strip()
    if url:
        return {
            "default": dj_database_url.parse(
                url,
                conn_max_age=60,
                conn_health_checks=True,
                ssl_require=_ssl_required(url),
            )
        }
    if not DEBUG:
        raise ImproperlyConfigured(
            "Set DATABASE_URL to a Postgres connection string. SQLite is not allowed when DJANGO_DEBUG=0."
        )
    path = os.environ.get("SQLITE_PATH", BASE_DIR / "db.sqlite3")
    warnings.warn(
        f"DATABASE_URL is unset; using SQLite at {path}. "
        "Start Postgres (`docker compose up -d`) and set DATABASE_URL so local matches production.",
        RuntimeWarning,
        stacklevel=2,
    )
    return {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": path,
            "OPTIONS": {
                "timeout": 20,
                "transaction_mode": "IMMEDIATE",
                "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",
            },
            # A file, not memory, so concurrency tests see real SQLite locking.
            "TEST": {"NAME": os.environ.get("SQLITE_TEST_PATH", str(BASE_DIR / "test_db.sqlite3"))},
        }
    }


DATABASES = _databases()
# Microsecond-exact JSON fixtures for the Postgres cutover (scripts/sqlite_to_postgres.sh).
SERIALIZATION_MODULES = {"json_exact": "ops.management.exact_json"}

# Shared cache, so throttles and cached config are the same in every gunicorn worker. The table is
# created by `createcachetable` in deploy/start.sh (and automatically for test databases).
# Local DEBUG runs keep the in-memory cache unless DJANGO_CACHE=db.
def _caches(env, debug):
    if env.get("DJANGO_CACHE", "locmem" if debug else "db") == "db":
        return {
            "default": {
                "BACKEND": "django.core.cache.backends.db.DatabaseCache",
                "LOCATION": "django_cache",
                # The default MAX_ENTRIES (300) would cull live throttle keys under normal traffic.
                "OPTIONS": {"MAX_ENTRIES": 200_000, "CULL_FREQUENCY": 10},
            }
        }
    return {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


CACHES = _caches(os.environ, DEBUG)

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{name}"}
    for name in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "America/New_York"
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# The built React site (frontend/dist) is served from the site root by WhiteNoise,
# so the landing page, /api and /admin all live on one domain.
FRONTEND_DIST = Path(os.environ.get("FRONTEND_DIST", BASE_DIR.parent / "frontend" / "dist"))
if FRONTEND_DIST.is_dir():
    WHITENOISE_ROOT = FRONTEND_DIST
WHITENOISE_INDEX_FILE = True
# Vite fingerprints everything in /assets/, so those can be cached forever.
WHITENOISE_IMMUTABLE_FILE_TEST = lambda path, url: url.startswith("/assets/")
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5173" if DEBUG else ""
)
CORS_URLS_REGEX = r"^/api/.*$"

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    # Closed by default: a view is public only if it says `permission_classes = [AllowAny]`.
    # config/tests.py lists every public endpoint; update it when you add one on purpose.
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    # Applies to views that don't set their own throttle_classes. Per IP when signed out, per user when signed in.
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    # Generous on purpose: a whole school can share one IP address.
    "DEFAULT_THROTTLE_RATES": {
        "anon": os.environ.get("ANON_THROTTLE", "10000/min" if DEBUG or TESTING else "3000/min"),
        "user": os.environ.get("USER_THROTTLE", "10000/min" if DEBUG or TESTING else "600/min"),
        "waitlist": os.environ.get("WAITLIST_THROTTLE", "60/hour"),
        "auth_login": "20/min",
        "auth_google": "20/min",
        "auth_signup": "20/hour",
        "auth_verify": "30/hour",
        "auth_email": "6/hour",
        "auth_account": "30/hour",
        "family_invite": "20/hour",
        "family_join": "60/hour",  # all join requests; failed codes also have a daily cap (family/linking.py)
        "ops_login": "20/hour",
        "ops_publish": "30/hour",  # publish or unpublish a whole unit
        "contact": "10/hour",
        "events": os.environ.get("EVENTS_THROTTLE", "120/min"),
        # Signed-out landing_view posts: lower, since each one is a row (purge_events trims old rows).
        "events_anon": os.environ.get("EVENTS_ANON_THROTTLE", "20/min"),
        "tutor": "60/hour",
        "learning": "10000/min" if DEBUG or "test" in sys.argv else "120/min",
        "actillion_burst": "10/second",
        "actillion_sustained": "200/minute",
        "actillion_ip": os.environ.get("ACTILLION_IP_THROTTLE", "6000/minute"),
    },
    # Reverse proxies in front of Django, so throttling and the audit log see the real client IP
    # (the right-most X-Forwarded-For hop that a trusted proxy added). Railway's edge is one proxy;
    # set NUM_PROXIES=2 if another proxy (e.g. Cloudflare) is put in front of it.
    "NUM_PROXIES": int(os.environ.get("NUM_PROXIES", "1" if os.environ.get("RAILWAY_ENVIRONMENT") else "0")),
}

# Actillion: puzzle #1 is played on this ET date. Number = (date - epoch).days + 1.
ACTILLION_EPOCH = os.environ.get("ACTILLION_EPOCH", "2026-07-24")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# Email alert to the team for every new waitlist signup (see waitlist/notify.py).
WAITLIST_NOTIFY_EMAILS = env_list("WAITLIST_NOTIFY_EMAILS")
WAITLIST_NOTIFY_FROM = os.environ.get("WAITLIST_NOTIFY_FROM", "Aptora Waitlist <onboarding@resend.dev>")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1") == "1"
EMAIL_TIMEOUT = 10

DATA_UPLOAD_MAX_MEMORY_SIZE = 16 * 1024

# Accounts
PASSWORD_RESET_TIMEOUT = 30 * 60  # Reset links expire after 30 minutes.
SESSION_COOKIE_AGE = 60 * 60 * 24 * 30  # "Keep me logged in" lasts 30 days.

# Maintenance mode (see config/maintenance.py). MAINTENANCE_UNTIL is free text, e.g. "6:00 AM ET".
MAINTENANCE_MODE = os.environ.get("MAINTENANCE_MODE", "0") == "1"
MAINTENANCE_UNTIL = os.environ.get("MAINTENANCE_UNTIL", "")
MAINTENANCE_MESSAGE = os.environ.get("MAINTENANCE_MESSAGE", "")
# Database cutover only (docs/cutover-runbook.md): the site is down and nothing reads the database, which may
# still be empty. Only /healthz, /api/status/ and static files answer. deploy/start.sh skips migrate and loaders.
CUTOVER_HOLD = os.environ.get("CUTOVER_HOLD", "0") == "1"

# Ask Ace (AI tutor). Leave AI_API_KEY empty until a provider is chosen: the tutor then says it isn't
# connected yet, and everything that doesn't need AI keeps working. See learning/tutor.py.
AI_PROVIDER = os.environ.get("AI_PROVIDER", "")
AI_API_KEY = os.environ.get("AI_API_KEY", "")
AI_MODEL = os.environ.get("AI_MODEL", "")
# Ask Ace is off for launch. With FEATURE_TUTOR unset, every tutor endpoint answers 404, matching the hidden
# UI (VITE_FEATURE_TUTOR). Set FEATURE_TUTOR=1 and VITE_FEATURE_TUTOR=1 together to turn it back on.
FEATURE_TUTOR = os.environ.get("FEATURE_TUTOR", "0") == "1"

# Where Contact page messages are emailed (they are always saved in the admin too).
CONTACT_NOTIFY_EMAIL = os.environ.get("CONTACT_NOTIFY_EMAIL", "")

# Email. Set RESEND_API_KEY (recommended on Railway) or EMAIL_HOST for SMTP (Railway Pro only).
# With neither, messages (verification codes, reset links) print to the server console / Railway logs.
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "Aptora <no-reply@aptoraprep.com>")
# Shown as a badge in the admin console: production, staging or development.
APP_ENV = os.environ.get("APP_ENV", "development" if DEBUG else "production")
# Absolute links in emails sent outside a request (scheduled digests).
SITE_URL = os.environ.get("SITE_URL", "https://aptoraprep.com").rstrip("/")
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
if RESEND_API_KEY:
    # HTTPS API: works on every Railway plan (Hobby blocks SMTP).
    EMAIL_BACKEND = "config.resend_email.ResendBackend"
elif os.environ.get("EMAIL_HOST"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = os.environ["EMAIL_HOST"]
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1") == "1"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
# Every message goes through the admin console's on/off switch, then to the real backend.
EMAIL_BACKEND_REAL = EMAIL_BACKEND
EMAIL_BACKEND = "ops.mail.SwitchableBackend"

# Google sign-in through Firebase Authentication. Firebase only proves the Google identity;
# the backend verifies its ID token and starts a normal Django session. The web config values
# are public by design (they ship to every browser) and are served from /api/auth/providers/.
FIREBASE_PROJECT_ID = os.environ.get("FIREBASE_PROJECT_ID", "")
FIREBASE_API_KEY = os.environ.get("FIREBASE_API_KEY", "")
FIREBASE_AUTH_DOMAIN = os.environ.get("FIREBASE_AUTH_DOMAIN", "")
FIREBASE_APP_ID = os.environ.get("FIREBASE_APP_ID", "")
# The Google popup reports back to this window; "same-origin" (Django's default) would cut it off.
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin-allow-popups"

if not DEBUG:
    # HSTS, HTTPS redirect, secure cookies and the Content-Security-Policy (config/security.py).
    from config.security import production_settings

    globals().update(production_settings(os.environ, FIREBASE_AUTH_DOMAIN))
    if TESTING and "SECURE_SSL_REDIRECT" not in os.environ:
        SECURE_SSL_REDIRECT = False  # the test client speaks plain HTTP; config/tests.py checks the redirect

# Diagnostic-seeded starting knowledge (knowledge/seed.py): only ACT diagnostics submitted at or after this ISO
# date/time seed. Unset = off. Set it to the deploy time so existing students' estimates don't move.
KNOWLEDGE_SEED_SINCE = os.environ.get("KNOWLEDGE_SEED_SINCE", "")
