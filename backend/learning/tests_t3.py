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


class RunnerGraphTests(TestCase):
    """The Math calculator's graph is kept per question on the server, apart from the answer."""

    @classmethod
    def setUpTestData(cls):
        from django.core.management import call_command

        from learning.tests import load_content

        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        from learning.models import StudyProfile

        self.user = make_user("t3graph@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def sitting(self, section):
        r = self.client.post("/api/learning/act-tests/start/", {"form": "A01", "section": section}, content_type="application/json")
        pk = r.json()["id"]
        qs = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()["questions"]
        return pk, qs

    def put(self, pk, body):
        return self.client.put(f"/api/learning/act-tests/{pk}/graph/", body, content_type="application/json")

    def test_graph_round_trips_per_question_and_leaves_the_answer_alone(self):
        pk, qs = self.sitting("math")
        q12, q13 = qs[11]["id"], qs[12]["id"]
        self.client.put(f"/api/learning/act-tests/{pk}/answer/", {"question": q12, "choice": 2}, content_type="application/json")
        graph = {"version": 11, "expressions": {"list": [{"id": "1", "type": "expression", "latex": "y=2x+1"}]}}
        self.assertEqual(self.put(pk, {"question": q12, "graph": graph}).status_code, 200)
        state = {q["id"]: q for q in self.client.get(f"/api/learning/act-tests/{pk}/").json()["questions"]}
        self.assertEqual(state[q12]["graph"], graph)
        self.assertEqual(state[q12]["choice"], 2)
        self.assertIsNone(state[q13]["graph"])
        self.assertIsNone(state[q13]["choice"])
        self.assertEqual(self.put(pk, {"question": q12, "graph": None}).status_code, 200)
        self.assertIsNone({q["id"]: q for q in self.client.get(f"/api/learning/act-tests/{pk}/").json()["questions"]}[q12]["graph"])

    def test_graph_refused_outside_math_too_big_or_foreign(self):
        pk, qs = self.sitting("english")
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": {}}).status_code, 400)
        pk, qs = self.sitting("math")
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": {"x": "y" * 200_001}}).status_code, 400)
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": "nope"}).status_code, 400)
        self.assertEqual(self.put(pk, {"question": 999999, "graph": {}}).status_code, 400)
        self.assertEqual(self.put(pk, {"question": "1", "graph": {}}).status_code, 400)
        self.client.force_login(make_user("other@example.com"))
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": {}}).status_code, 404)


class DesmosFollowUpTests(TestCase):
    """#32 review follow-ups: the lesson says whether it shows the calculator, and the frame saves on unload."""

    @classmethod
    def setUpTestData(cls):
        from learning.tests import load_content

        load_content()

    def setUp(self):
        from learning.models import StudyProfile

        self.user = make_user("t3f@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def test_lessons_say_whether_they_are_math(self):
        from learning.models import Lesson

        math = Lesson.objects.filter(chapter__domain__section__slug__endswith="math").first()
        other = Lesson.objects.exclude(chapter__domain__section__slug__endswith="math").first()
        self.assertTrue(self.client.get(f"/api/learning/lessons/{math.slug}/").json()["math"])
        self.assertFalse(self.client.get(f"/api/learning/lessons/{other.slug}/").json()["math"])

    def test_the_frame_saves_its_graph_as_it_unloads(self):
        js = self.client.get("/api/learning/embed/desmos.js").content.decode()
        self.assertIn('window.addEventListener("pagehide", flush)', js)
