"""F4 edge cases: production defaults and switches, CSP building and merging, and client_ip input."""
from django.conf import settings
from django.test import RequestFactory, SimpleTestCase, override_settings

from config.security import build_csp, client_ip, merge_csp, production_settings


def directives(policy):
    out = {}
    for part in policy.split(";"):
        words = part.split()
        if words:
            out[words[0]] = words[1:]
    return out


class ProductionSettingsTests(SimpleTestCase):
    def test_safe_defaults_with_an_empty_environment(self):
        s = production_settings({})
        self.assertTrue(s["SECURE_SSL_REDIRECT"])
        self.assertEqual(s["SECURE_HSTS_SECONDS"], 31536000)
        self.assertFalse(s["SECURE_HSTS_INCLUDE_SUBDOMAINS"])
        self.assertFalse(s["SECURE_HSTS_PRELOAD"])
        self.assertTrue(s["SESSION_COOKIE_SECURE"] and s["CSRF_COOKIE_SECURE"] and s["SECURE_CONTENT_TYPE_NOSNIFF"])
        self.assertFalse(s["CONTENT_SECURITY_POLICY_REPORT_ONLY"])
        self.assertNotIn("report-uri", s["CONTENT_SECURITY_POLICY"])

    def test_switches_need_exactly_1(self):
        for value in ("true", "yes", "on", "0", " 1", ""):
            s = production_settings({"SECURE_HSTS_INCLUDE_SUBDOMAINS": value, "CSP_REPORT_ONLY": value})
            self.assertFalse(s["SECURE_HSTS_INCLUDE_SUBDOMAINS"], value)
            self.assertFalse(s["CONTENT_SECURITY_POLICY_REPORT_ONLY"], value)
        self.assertFalse(production_settings({"SECURE_SSL_REDIRECT": "0"})["SECURE_SSL_REDIRECT"])
        # The redirect fails closed (#80): only an explicit off value ("0", "false", "no", "off") disables it.
        self.assertTrue(production_settings({"SECURE_SSL_REDIRECT": "yes"})["SECURE_SSL_REDIRECT"])
        self.assertFalse(production_settings({"SECURE_SSL_REDIRECT": "off"})["SECURE_SSL_REDIRECT"])

    def test_hsts_seconds_from_the_environment(self):
        self.assertEqual(production_settings({"SECURE_HSTS_SECONDS": "0"})["SECURE_HSTS_SECONDS"], 0)
        with self.assertRaises(ValueError):  # a typo fails at startup instead of silently turning HSTS off
            production_settings({"SECURE_HSTS_SECONDS": "a year"})

    def test_report_uri_is_trimmed(self):
        policy = production_settings({"CSP_REPORT_URI": "  https://r.example/csp  "})["CONTENT_SECURITY_POLICY"]
        self.assertEqual(directives(policy)["report-uri"], ["https://r.example/csp"])

    def test_healthcheck_is_the_only_redirect_exemption(self):
        self.assertEqual(production_settings({})["SECURE_REDIRECT_EXEMPT"], [r"^healthz$"])


class CspTests(SimpleTestCase):
    def test_site_wide_policy_has_no_unsafe_eval_and_cannot_be_framed(self):
        d = directives(build_csp())
        self.assertNotIn("'unsafe-eval'", d["script-src"])
        self.assertEqual(d["frame-ancestors"], ["'none'"])
        self.assertEqual(d["object-src"], ["'none'"])
        self.assertNotIn("*", " ".join(sum(d.values(), [])).split())

    def test_firebase_domain_is_normalized(self):
        for raw in ("aptora.firebaseapp.com", "https://aptora.firebaseapp.com/", " aptora.firebaseapp.com "):
            self.assertIn("https://aptora.firebaseapp.com", directives(build_csp(raw))["frame-src"], raw)
        self.assertEqual(directives(build_csp(""))["frame-src"], directives(build_csp())["frame-src"])

    def test_no_duplicate_sources(self):
        for name, sources in directives(build_csp("www.desmos.com")).items():
            self.assertEqual(len(sources), len(set(sources)), name)

    def test_merge_replaces_none_adds_new_directives_and_dedupes(self):
        base = build_csp()
        merged = directives(merge_csp(base, {"frame-ancestors": ["'self'"], "script-src": ["'unsafe-eval'", "'self'"],
                                             "manifest-src": ["'self'"]}))
        self.assertEqual(merged["frame-ancestors"], ["'self'"])
        self.assertEqual(merged["script-src"].count("'self'"), 1)
        self.assertIn("'unsafe-eval'", merged["script-src"])
        self.assertEqual(merged["manifest-src"], ["'self'"])
        self.assertEqual(directives(base)["frame-ancestors"], ["'none'"])  # the base string is untouched

    def test_merge_with_nothing_is_the_same_policy(self):
        base = build_csp()
        self.assertEqual(directives(merge_csp(base, {})), directives(base))


class ClientIpEdgeTests(SimpleTestCase):
    def req(self, xff=None, remote="10.0.0.1"):
        extra = {"REMOTE_ADDR": remote}
        if xff is not None:
            extra["HTTP_X_FORWARDED_FOR"] = xff
        return RequestFactory().get("/", **extra)

    def test_odd_forwarded_values(self):
        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 1}):
            self.assertEqual(client_ip(self.req(" 2001:db8::1 ")), "2001:db8::1")
            self.assertEqual(client_ip(self.req("6.6.6.6,  203.0.113.5  ")), "203.0.113.5")
            self.assertEqual(client_ip(self.req(",,,")), "10.0.0.1")
            self.assertEqual(client_ip(self.req("203.0.113.5:443")), "10.0.0.1")  # a port isn't an address
            self.assertEqual(client_ip(self.req("[2001:db8::1]")), "10.0.0.1")
            self.assertEqual(client_ip(self.req("999.1.1.1")), "10.0.0.1")
            self.assertEqual(client_ip(self.req("::ffff:203.0.113.5")), "::ffff:203.0.113.5")

    def test_more_trusted_proxies_than_hops_uses_the_left_most(self):
        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 3}):
            self.assertEqual(client_ip(self.req("203.0.113.5")), "203.0.113.5")

    def test_bad_or_missing_remote_addr(self):
        with override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": 0}):
            self.assertIsNone(client_ip(self.req(remote="not-an-ip")))
            self.assertIsNone(client_ip(self.req(remote="")))
            self.assertEqual(client_ip(self.req(remote=" 10.0.0.2 ")), "10.0.0.2")
