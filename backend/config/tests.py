import tempfile
from pathlib import Path
from urllib.parse import unquote
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.http import HttpResponse
from django.urls import URLPattern, URLResolver, get_resolver, include, path
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView

from config.security import build_csp, client_ip, csp_allow, production_settings
from config.settings import _caches


class MaintenanceTests(TestCase):
    def test_off_by_default(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)
        self.assertEqual(self.client.get("/api/status/").json()["maintenance"], False)

    @override_settings(
        MAINTENANCE_MODE=True,
        MAINTENANCE_UNTIL="6:00 AM ET",
        STORAGES={
            "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
        },
    )
    def test_on(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 503)
        self.assertEqual(self.client.get("/login").status_code, 503)
        self.assertEqual(self.client.get("/healthz").status_code, 200)
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)
        self.assertEqual(self.client.get("/api/status/").json()["until"], "6:00 AM ET")


# ---------- F4: production security defaults ----------


class _NoPermsView(APIView):
    """A view that forgot permission_classes (and throttle_classes)."""

    def get(self, request):
        return Response({"ok": True})


@csp_allow(script_src=["'unsafe-eval'"], frame_ancestors=["'self'"])
def _csp_embed(request):
    return HttpResponse("embed")


@csp_allow(script_src=["https://a.example"])
@csp_allow(script_src=["https://b.example"], img_src=["https://c.example"])
def _csp_stacked(request):
    return HttpResponse("stacked")


urlpatterns = [
    path("t/no-perms/", _NoPermsView.as_view()),
    path("t/csp-stacked/", _csp_stacked),
    path("t/csp-embed/", _csp_embed),
    path("", include("config.urls")),
]

# Every DRF endpoint anyone can call signed out. Adding one? Give it `permission_classes = [AllowAny]`
# on purpose, add it here, and tell Lane 1.
PUBLIC_API = {
    "api/actillion/today", "api/actillion/plays", "api/actillion/plays/<uuid:play_id>/rounds/<int:n>/open",
    "api/actillion/plays/<uuid:play_id>/rounds/<int:n>/answer", "api/actillion/plays/<uuid:play_id>/rounds/<int:n>/timeout",
    "api/actillion/plays/<uuid:play_id>/results", "api/actillion/leaderboards", "api/actillion/invite",
    "api/actillion/name", "api/actillion/friends", "api/actillion/inviter/<str:code>",
    "api/waitlist/",
    "api/auth/me/", "api/auth/signup/", "api/auth/login/", "api/auth/logout/", "api/auth/providers/", "api/auth/google/",
    "api/auth/password/forgot/", "api/auth/password/reset/check/", "api/auth/password/reset/",
    "api/contact/",
    "api/events/",
    "api/billing/webhook/",  # Stripe; trusted by signature (billing/views.py WebhookView)
    "api/ops/auth/login/", "api/ops/auth/logout/", "api/ops/auth/invite/",
}
# Plain Django views: DRF permissions don't apply, so each is public by design.
PUBLIC_PLAIN = {
    "healthz", "api/status/", "actillion/f/<str:code>/", "actillion/f/<str:code>", "terms.html", "privacy.html",
    r"^diagnostics/science/?$",  # redirect while ACT Science is coming soon
    r"^(?!api/|admin/|static/)(?!.*\.[a-zA-Z0-9]{1,8}/?$).*$",  # SPA pages (spa_page)
}


def _routes(patterns, prefix=""):
    for p in patterns:
        if isinstance(p, URLResolver):
            if str(p.pattern) != "admin/":  # Django admin has its own staff login
                yield from _routes(p.url_patterns, prefix + str(p.pattern))
        elif isinstance(p, URLPattern):
            yield prefix + str(p.pattern), p.callback


class PermissionDefaultsTests(TestCase):
    @override_settings(ROOT_URLCONF=__name__)
    def test_view_without_permission_classes_is_closed(self):
        self.assertEqual(self.client.get("/t/no-perms/").status_code, 403)
        user = get_user_model().objects.create_user("p@aptora.test", "p@aptora.test", "Secret-pass-77")
        self.client.force_login(user)
        self.assertEqual(self.client.get("/t/no-perms/").status_code, 200)

    def test_public_endpoints_are_exactly_the_listed_ones(self):
        public_api, plain, unclear = set(), set(), set()
        for route, cb in _routes(get_resolver().url_patterns):
            cls = getattr(cb, "view_class", None) or getattr(cb, "cls", None)
            if cls is not None and issubclass(cls, APIView):
                perms = list(cls.permission_classes)
                if cls.get_permissions is not APIView.get_permissions:
                    unclear.add(f"{route}: overrides get_permissions")
                elif any(not isinstance(p, type) for p in perms):
                    unclear.add(f"{route}: composed permission (e.g. A | B) in permission_classes")
                elif not perms or any(issubclass(p, AllowAny) for p in perms):
                    public_api.add(route)
            else:
                plain.add(route)
        # These can't be judged statically; use plain permission classes or extend this test.
        self.assertEqual(unclear, set(), "Permissions this test can't classify")
        self.assertEqual(public_api, PUBLIC_API, "A DRF endpoint became public or closed; update PUBLIC_API on purpose.")
        self.assertEqual(plain, PUBLIC_PLAIN, "A plain Django view was added or removed; it is public; update PUBLIC_PLAIN.")

    def test_public_endpoints_answer_signed_out(self):
        for url in ("/healthz", "/api/status/", "/api/auth/me/", "/api/auth/providers/", "/api/actillion/today",
                    "/api/actillion/leaderboards"):
            self.assertNotIn(self.client.get(url).status_code, (401, 403), url)
        for url in ("/api/waitlist/", "/api/contact/", "/api/auth/login/"):
            self.assertNotIn(self.client.post(url, {}, content_type="application/json").status_code, (401, 403), url)
        self.assertEqual(self.client.get("/api/learning/summary/").status_code, 403)


class ThrottleBehindProxyTests(TestCase):
    def setUp(self):
        cache.clear()

    @override_settings(ROOT_URLCONF=__name__, REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 1})
    def test_two_clients_behind_one_proxy_get_separate_buckets(self):
        with mock.patch.object(_NoPermsView, "permission_classes", [AllowAny]), \
                mock.patch.object(SimpleRateThrottle, "THROTTLE_RATES", {**SimpleRateThrottle.THROTTLE_RATES, "anon": "2/min"}):
            # Railway's proxy connects from one address and appends the real client to X-Forwarded-For.
            def get(xff):
                return self.client.get("/t/no-perms/", REMOTE_ADDR="10.0.0.1", HTTP_X_FORWARDED_FOR=xff).status_code

            self.assertEqual([get("203.0.113.5"), get("203.0.113.5"), get("203.0.113.5")], [200, 200, 429])
            self.assertEqual(get("198.51.100.7"), 200)  # second client: its own bucket
            # A forged left-hand hop doesn't buy a fresh bucket.
            self.assertEqual(get("1.2.3.4, 203.0.113.5"), 429)


class ProductionHeadersTests(TestCase):
    PROD = production_settings({}, "aptora-demo.firebaseapp.com")

    @override_settings(DEBUG=False, **PROD)
    def test_non_debug_response_has_hsts_and_csp(self):
        r = self.client.get("/api/status/", secure=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Strict-Transport-Security"], "max-age=31536000")
        csp = r["Content-Security-Policy"]
        self.assertIn("script-src 'self' https://www.desmos.com https://apis.google.com;", csp)
        self.assertNotIn("unsafe-eval", csp)
        self.assertNotIn("'unsafe-inline'", csp.split("script-src")[1].split(";")[0])  # no inline scripts
        self.assertIn("https://aptora-demo.firebaseapp.com", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")

    @override_settings(DEBUG=False, **PROD)
    def test_http_redirects_to_https_except_healthcheck(self):
        r = self.client.get("/api/status/")
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r["Location"].startswith("https://"))
        self.assertEqual(self.client.get("/healthz").status_code, 200)
        # Railway's proxy marks HTTPS with X-Forwarded-Proto.
        self.assertEqual(self.client.get("/api/status/", HTTP_X_FORWARDED_PROTO="https").status_code, 200)

    def test_report_only_switch(self):
        self.assertTrue(production_settings({"CSP_REPORT_ONLY": "1"})["CONTENT_SECURITY_POLICY_REPORT_ONLY"])
        with override_settings(CONTENT_SECURITY_POLICY="default-src 'self'", CONTENT_SECURITY_POLICY_REPORT_ONLY=True):
            r = self.client.get("/healthz")
        self.assertIn("Content-Security-Policy-Report-Only", r.headers)
        self.assertNotIn("Content-Security-Policy", r.headers)

    @override_settings(DEBUG=False, ROOT_URLCONF=__name__, **PROD)
    def test_per_view_override_adds_sources_to_that_response_only(self):
        r = self.client.get("/t/csp-embed/", secure=True)
        csp = r["Content-Security-Policy"]
        self.assertIn("script-src 'self' https://www.desmos.com https://apis.google.com 'unsafe-eval';", csp)
        self.assertIn("frame-ancestors 'self'", csp)  # 'none' is replaced, not extended
        self.assertNotIn("'none' 'self'", csp)
        self.assertNotIn("unsafe-eval", self.client.get("/t/no-perms/", secure=True)["Content-Security-Policy"])

    @override_settings(DEBUG=False, ROOT_URLCONF=__name__, **PROD)
    def test_stacked_overrides_merge(self):
        csp = self.client.get("/t/csp-stacked/", secure=True)["Content-Security-Policy"]
        self.assertIn("https://apis.google.com https://b.example https://a.example;", csp)
        self.assertIn("img-src 'self' data: blob: https://www.desmos.com https://c.example;", csp)

    def test_report_uri(self):
        self.assertNotIn("report-uri", production_settings({})["CONTENT_SECURITY_POLICY"])
        csp = production_settings({"CSP_REPORT_URI": "https://example.invalid/csp"})["CONTENT_SECURITY_POLICY"]
        self.assertTrue(csp.endswith("; report-uri https://example.invalid/csp"))

    def test_csp_never_contains_a_desmos_key(self):
        self.assertNotIn("apiKey", build_csp("x.firebaseapp.com"))


class DevRoutesTests(TestCase):
    def setUp(self):
        self.dist = Path(tempfile.mkdtemp())
        (self.dist / "app.html").write_text("<!doctype html><div id=root></div>")

    def test_dev_routes_404_in_production(self):
        with override_settings(DEBUG=False, FRONTEND_DIST=self.dist):
            for url in ("/dev/game-kit", "/dev/design-system", "/dev/states", "/dev/course-kit", "/dev"):
                self.assertEqual(self.client.get(url).status_code, 404, url)
            self.assertEqual(self.client.get("/signup").status_code, 200)
            self.assertEqual(self.client.get("/developers").status_code, 200)  # only the /dev/ tree is gated

    def test_dev_routes_served_in_debug(self):
        with override_settings(DEBUG=True, FRONTEND_DIST=self.dist):
            self.assertEqual(self.client.get("/dev/game-kit").status_code, 200)


class TrailingSlashTests(TestCase):
    """SPA pages have one canonical form, without a trailing slash; the other form 301s to it."""

    def setUp(self):
        self.dist = Path(tempfile.mkdtemp())
        (self.dist / "app.html").write_text("<!doctype html><div id=root></div>")
        (self.dist / "_pages").mkdir()
        (self.dist / "_pages" / "actillion.html").write_text("<!doctype html>actillion")
        self.settings_ctx = override_settings(FRONTEND_DIST=self.dist)
        self.settings_ctx.enable()
        self.addCleanup(self.settings_ctx.disable)

    def location(self, url):
        # Set PATH_INFO the way a WSGI server does (percent-decoded, latin-1), so "//evil.com/" stays a path
        # instead of being read as a host by the test client.
        path, _, query = url.partition("?")
        r = self.client.get("/", PATH_INFO=unquote(path, encoding="latin-1"), QUERY_STRING=query)
        return r.status_code, r.headers.get("Location")

    def test_slash_form_redirects_permanently_and_keeps_the_query(self):
        self.assertEqual(self.location("/actillion/"), (301, "/actillion"))
        self.assertEqual(self.location("/diagnostics/math/?utm_source=x&ref=abc"),
                         (301, "/diagnostics/math?utm_source=x&ref=abc"))
        self.assertEqual(self.location("/about//"), (301, "/about"))

    def test_only_get_and_head_redirect(self):
        self.assertEqual(self.client.head("/actillion/").status_code, 301)
        self.assertNotEqual(self.client.post("/actillion/").status_code, 301)

    def test_canonical_forms_are_served(self):
        self.assertEqual(self.client.get("/actillion").status_code, 200)
        self.assertEqual(self.client.get("/diagnostics/math?utm_source=x").status_code, 200)
        self.assertEqual(self.client.get("/").status_code in (200, 404), True)  # "/" is WhiteNoise's; never redirected

    def test_invite_links_are_untouched(self):
        status, where = self.location("/actillion/f/abc123/")
        self.assertEqual(status, 302)
        self.assertTrue(where.startswith("/actillion?from=abc123"), where)

    def test_no_open_redirects(self):
        # Paths that end like a file name (".com/") never reach spa_page: they 404. The rest must redirect
        # to a path on this site.
        for url in ("//evil.com/", "///evil.com/", "/\\evil.com/", "/%5Cevil.com/", "/%09/evil.com/",
                    "/%2F%2Fevil.com/", "/\\/evil.com/", "/ /evil.com/",
                    "//evil/", "///evil/", "/\\evil/", "/%5C%5Cevil/", "/%09/evil/", "/%2F%2Fevil/", "/\\/evil/"):
            status, where = self.location(url)
            self.assertIn(status, (301, 404), url)
            if status == 301:
                self.assertTrue(where.startswith("/"), (url, where))
                self.assertNotIn(where[1:2], ("/", "\\", "\t", " "), (url, where))
        self.assertEqual(self.location("//evil/"), (301, "/evil"))
        self.assertEqual(self.location("/\\/evil/"), (301, "/%5C/evil"))

    def test_encoded_characters_stay_encoded(self):
        self.assertEqual(self.location("/p%C3%A1gina/"), (301, "/p%C3%A1gina"))
        self.assertEqual(self.location("/a%3Fb/?c=1"), (301, "/a%3Fb?c=1"))


class ClientIpTests(SimpleTestCase):
    def req(self, xff=None, remote="10.0.0.1"):
        extra = {"REMOTE_ADDR": remote}
        if xff is not None:
            extra["HTTP_X_FORWARDED_FOR"] = xff
        return RequestFactory().get("/", **extra)

    def test_without_proxies_xff_is_ignored(self):
        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 0}):
            self.assertEqual(client_ip(self.req("6.6.6.6")), "10.0.0.1")

    def test_right_most_trusted_hop(self):
        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 1}):
            self.assertEqual(client_ip(self.req("203.0.113.5")), "203.0.113.5")
            self.assertEqual(client_ip(self.req("6.6.6.6, 203.0.113.5")), "203.0.113.5")  # forged left hop ignored
            self.assertEqual(client_ip(self.req("not-an-ip")), "10.0.0.1")
            self.assertEqual(client_ip(self.req("")), "10.0.0.1")
            self.assertIsNone(client_ip(None))
        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 2}):
            self.assertEqual(client_ip(self.req("6.6.6.6, 203.0.113.5, 172.16.0.9")), "203.0.113.5")

    def test_audit_log_uses_it(self):
        from ops.audit import client_ip as audit_ip

        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 1}):
            self.assertEqual(audit_ip(self.req("6.6.6.6, 203.0.113.5")), "203.0.113.5")


class CacheSettingsTests(SimpleTestCase):
    def test_db_cache_keeps_enough_entries_for_throttles(self):
        cfg = _caches({}, debug=False)["default"]
        self.assertEqual(cfg["BACKEND"], "django.core.cache.backends.db.DatabaseCache")
        self.assertEqual(cfg["OPTIONS"], {"MAX_ENTRIES": 200_000, "CULL_FREQUENCY": 10})
        self.assertIn("LocMemCache", _caches({}, debug=True)["default"]["BACKEND"])
        self.assertIn("DatabaseCache", _caches({"DJANGO_CACHE": "db"}, debug=True)["default"]["BACKEND"])


class ScienceDiagnosticRedirectTests(TestCase):
    def test_the_science_mini_diagnostic_redirects_to_the_list(self):
        for url in ("/diagnostics/science", "/diagnostics/science/"):
            r = self.client.get(url + "?utm_source=x")
            self.assertEqual((r.status_code, r["Location"]), (302, "/diagnostics?utm_source=x"), url)
