"""[T3c] A Desmos graph up to the 200k-character state limit saves over HTTP, past the site-wide 16 KB body cap.
The first test is Lane 3's (#76, tests_t3_edges.py), without its expectedFailure."""
import json

from django.core.management import call_command
from django.test import TestCase

from learning import act_runner
from learning.models import Answer, StudyProfile
from learning.tests import load_content, make_user
from learning.views import ActTestGraphView

BASE = "/api/learning/act-tests/"


def stringify(v):
    """JSON as the browser's JSON.stringify writes it: no spaces, non-ASCII kept as is."""
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def graph_of(chars):
    """A dict whose JSON.stringify is exactly `chars` characters long."""
    base = len(stringify({"x": ""}))
    g = {"x": "y" * (chars - base)}
    assert len(stringify(g)) == chars
    return g


class GraphBodyCapTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("t3c-cap@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def sitting(self, section="math"):
        r = self.client.post(f"{BASE}start/", {"form": "A01", "section": section}, content_type="application/json")
        pk = r.json()["id"]
        qs = self.client.post(f"{BASE}{pk}/begin/").json()["questions"]
        return pk, qs

    def put(self, pk, body):
        data = body if isinstance(body, (str, bytes)) else json.dumps(body)
        return self.client.put(f"{BASE}{pk}/graph/", data, content_type="application/json")

    def test_a_graph_under_the_limit_saves_over_http(self):
        pk, qs = self.sitting()
        r = self.put(pk, {"question": qs[0]["id"], "graph": graph_of(act_runner.GRAPH_MAX_CHARS - 100)})
        self.assertEqual(r.status_code, 200)

    def test_the_state_limit_still_holds_and_is_reported(self):
        pk, qs = self.sitting()
        r = self.put(pk, {"question": qs[0]["id"], "graph": graph_of(act_runner.GRAPH_MAX_CHARS)})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(stringify(Answer.objects.get(attempt_id=pk, question_id=qs[0]["id"]).response["desmos"])),
                         act_runner.GRAPH_MAX_CHARS)
        r = self.put(pk, {"question": qs[0]["id"], "graph": graph_of(act_runner.GRAPH_MAX_CHARS + 1)})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"detail": "That graph is too big to save."})

    def test_the_limit_counts_characters_like_the_frame(self):
        """JSON.stringify keeps "é" as one character; the server must count it the same way, not as \u00e9."""
        pk, qs = self.sitting()
        base = len(stringify({"x": ""}))
        graph = {"x": "é" * (act_runner.GRAPH_MAX_CHARS - base)}
        self.assertEqual(len(stringify(graph)), act_runner.GRAPH_MAX_CHARS)
        as_browser = stringify({"question": qs[0]["id"], "graph": graph}).encode()
        r = self.put(pk, as_browser)
        self.assertEqual(r.status_code, 200, r.content[:200])
        r = self.put(pk, {"question": qs[0]["id"], "graph": {"x": graph["x"] + "é"}})
        self.assertEqual(r.json(), {"detail": "That graph is too big to save."})

    def test_a_many_key_state_at_the_limit_saves(self):
        """A real state has thousands of keys and items. json.dumps' default ", " and ": " would add two characters
        per key, so a state the frame measured at exactly the limit came out about 8% over on the server."""
        pk, qs = self.sitting()
        exprs = [{"id": str(i), "type": "expression", "latex": "y=x"} for i in range(4000)]
        graph = {"version": 11, "graph": {"viewport": {"xmin": -10, "xmax": 10}}, "expressions": {"list": exprs}}
        pad = act_runner.GRAPH_MAX_CHARS - len(stringify(graph))
        self.assertGreater(pad, 0)
        graph["expressions"]["list"][0]["latex"] += "+0" * (pad // 2) + "0" * (pad % 2)
        self.assertEqual(len(stringify(graph)), act_runner.GRAPH_MAX_CHARS)
        self.assertGreater(len(json.dumps(graph, ensure_ascii=False)), act_runner.GRAPH_MAX_CHARS)  # the old count
        r = self.put(pk, stringify({"question": qs[0]["id"], "graph": graph}).encode())
        self.assertEqual(r.status_code, 200, r.content[:200])
        graph["expressions"]["list"][1]["latex"] += "0"
        r = self.put(pk, stringify({"question": qs[0]["id"], "graph": graph}).encode())
        self.assertEqual(r.json(), {"detail": "That graph is too big to save."})

    def test_a_body_over_the_view_cap_is_413_and_saves_nothing(self):
        pk, qs = self.sitting()
        r = self.put(pk, {"question": qs[0]["id"], "graph": graph_of(ActTestGraphView.MAX_BODY + 10)})
        self.assertEqual(r.status_code, 413)
        self.assertFalse(Answer.objects.filter(attempt_id=pk, response__isnull=False).exists())

    def test_bad_bodies_are_400(self):
        pk, _ = self.sitting()
        self.assertEqual(self.put(pk, "{not json").status_code, 400)
        self.assertEqual(self.put(pk, "[1, 2]").status_code, 400)
        self.assertEqual(self.put(pk, {"question": True, "graph": None}).status_code, 400)

    def test_someone_elses_sitting_is_404(self):
        pk, qs = self.sitting()
        other = make_user("t3c-other@example.com")
        StudyProfile.objects.get_or_create(user=other)
        self.client.force_login(other)
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": {"a": 1}}).status_code, 404)

    def test_the_app_knows_the_too_big_message(self):
        """DesmosCalculator shows the bar only for a 413 or this exact 400, not for time up or a closed section."""
        from pathlib import Path

        from django.conf import settings

        tsx = Path(settings.BASE_DIR).parent / "frontend/src/components/learn/DesmosCalculator.tsx"
        self.assertIn(f'GRAPH_TOO_BIG = "{act_runner.GraphTooBig.default_detail}"', tsx.read_text(encoding="utf-8"))

    def test_the_frame_shows_a_message_instead_of_dropping_a_big_graph(self):
        r = self.client.get("/api/learning/embed/desmos/")
        self.assertEqual(r.status_code, 200)
        self.assertIn('id="toolarge"', r.content.decode())
        js_text = self.client.get("/api/learning/embed/desmos.js").content.decode()
        self.assertIn("a new question's graph starts with no warning", js_text)  # hidden on load and switch
        js = self.client.get("/api/learning/embed/desmos.js").content.decode()
        self.assertIn("if (st === undefined) return;", js)  # too large: keep the last saved graph, don't clear it
        self.assertIn('d.type === "refused"', js)  # the app's save was refused: show the bar
