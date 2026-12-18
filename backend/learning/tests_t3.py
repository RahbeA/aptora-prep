"""T3: the Desmos calculator frame page and its CSP."""
import re

from django.test import TestCase, override_settings

from config.security import build_csp
from learning.tests import make_user


def directive(policy, name):
    for part in policy.split(";"):
        words = part.split()
        if words and words[0] == name:
            return words[1:]
    return None


@override_settings(CONTENT_SECURITY_POLICY=build_csp(), CONTENT_SECURITY_POLICY_REPORT_ONLY=False)
class DesmosFrameTests(TestCase):
    def setUp(self):
        self.client.force_login(make_user("t3@example.com"))

    def test_signed_out_gets_nothing(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/learning/embed/desmos/").status_code, 403)
        self.assertEqual(self.client.get("/api/learning/embed/desmos.js").status_code, 403)

    def test_only_the_frame_page_allows_eval_and_same_origin_framing(self):
        r = self.client.get("/api/learning/embed/desmos/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "text/html; charset=utf-8")
        csp = r["Content-Security-Policy"]
        self.assertIn("'unsafe-eval'", directive(csp, "script-src"))
        self.assertIn("https://www.desmos.com", directive(csp, "script-src"))
        self.assertNotIn("'unsafe-inline'", directive(csp, "script-src"))
        self.assertEqual(directive(csp, "frame-ancestors"), ["'self'"])
        self.assertEqual(r["X-Frame-Options"], "SAMEORIGIN")
        # The page loads its script from this origin, and has no inline script.
        html = r.content.decode()
        self.assertIn('<script src="/api/learning/embed/desmos.js"></script>', html)
        self.assertEqual(len(re.findall(r"<script\b", html)), 1)

        # Everything else keeps the strict policy.
        other = self.client.get("/api/learning/summary/")["Content-Security-Policy"]
        self.assertNotIn("'unsafe-eval'", directive(other, "script-src"))
        self.assertEqual(directive(other, "frame-ancestors"), ["'none'"])
        self.assertIn("'self'", directive(other, "frame-src"))

    def test_script_is_same_origin_js_and_holds_no_key(self):
        r = self.client.get("/api/learning/embed/desmos.js")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r["Content-Type"].startswith("text/javascript"))
        js = r.content.decode()
        self.assertNotIn("'unsafe-eval'", directive(r["Content-Security-Policy"], "script-src"))
        # The key only ever arrives by postMessage; nothing that looks like a key is in the file.
        self.assertIsNone(re.search(r"[0-9a-f]{32}", js))
        self.assertIn("event.origin !== origin || event.source !== window.parent", js)
        self.assertIn("window.parent.postMessage(msg, origin)", js)

    def test_frame_is_get_only(self):
        self.assertEqual(self.client.post("/api/learning/embed/desmos/").status_code, 405)
