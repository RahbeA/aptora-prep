"""#32 (T3) Desmos graph saves: the size limit at its edge, saves after grading, and other users."""
import json
import unittest

from django.core.management import call_command
from django.test import TestCase

from learning import act_runner
from learning.models import Answer, StudyProfile
from learning.tests import load_content, make_user

BASE = "/api/learning/act-tests/"


def graph_of(chars):
    """A dict whose JSON is exactly `chars` characters long."""
    base = len(json.dumps({"x": ""}))
    g = {"x": "y" * (chars - base)}
    assert len(json.dumps(g)) == chars
    return g


class GraphEdgeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("t3edge@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def sitting(self, section="math"):
        r = self.client.post(f"{BASE}start/", {"form": "A01", "section": section}, content_type="application/json")
        pk = r.json()["id"]
        qs = self.client.post(f"{BASE}{pk}/begin/").json()["questions"]
        return pk, qs

    def put(self, pk, body):
        return self.client.put(f"{BASE}{pk}/graph/", body, content_type="application/json")

    def test_limit_in_the_runner_itself(self):
        """save_graph: exactly GRAPH_MAX_CHARS is kept, one more is refused (called directly, no HTTP)."""
        from learning.models import Attempt
        from rest_framework.exceptions import ValidationError

        pk, qs = self.sitting()
        attempt = Attempt.objects.get(pk=pk)
        act_runner.save_graph(attempt, qs[0]["id"], graph_of(act_runner.GRAPH_MAX_CHARS))
        self.assertEqual(len(json.dumps(Answer.objects.get(attempt_id=pk, question_id=qs[0]["id"]).response["desmos"])),
                         act_runner.GRAPH_MAX_CHARS)
        with self.assertRaises(ValidationError):
            act_runner.save_graph(attempt, qs[0]["id"], graph_of(act_runner.GRAPH_MAX_CHARS + 1))

    def test_a_small_graph_saves_over_http(self):
        pk, qs = self.sitting()
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": graph_of(10_000)}).status_code, 200)

    @unittest.expectedFailure
    def test_a_graph_under_the_limit_saves_over_http(self):
        """BUG: the site-wide DATA_UPLOAD_MAX_MEMORY_SIZE is 16 KB, so any graph PUT over about 16 KB is refused
        (400) before save_graph runs. The 200,000-character limit shared with the frame (desmos.js MAX_STATE)
        can't be reached, and a busy graph between 16 KB and 200 KB is silently lost."""
        pk, qs = self.sitting()
        r = self.put(pk, {"question": qs[0]["id"], "graph": graph_of(act_runner.GRAPH_MAX_CHARS - 100)})
        self.assertEqual(r.status_code, 200)

    def test_no_graph_saves_after_the_section_is_graded(self):
        pk, qs = self.sitting()
        qid = qs[0]["id"]
        self.assertEqual(self.put(pk, {"question": qid, "graph": {"a": 1}}).status_code, 200)
        r = self.client.post(f"{BASE}{pk}/submit-section/", {"section": "math"}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.put(pk, {"question": qid, "graph": {"a": 2}}).status_code, 400)
        self.assertEqual(self.put(pk, {"question": qid, "graph": None}).status_code, 400)
        self.assertEqual(Answer.objects.get(attempt_id=pk, question_id=qid).response, {"desmos": {"a": 1}})

    def test_no_graph_saves_after_time_runs_out(self):
        from learning.models import Attempt

        pk, qs = self.sitting()
        act_runner.expire_open_section(Attempt.objects.get(pk=pk))
        self.assertEqual(self.put(pk, {"question": qs[0]["id"], "graph": {"a": 1}}).status_code, 400)
        self.assertFalse(Answer.objects.filter(attempt_id=pk, response__isnull=False).exists())

    def test_another_user_cant_read_or_write_my_graph(self):
        pk, qs = self.sitting()
        qid = qs[0]["id"]
        self.put(pk, {"question": qid, "graph": {"mine": True}})
        self.client.force_login(make_user("t3edge-other@example.com"))
        self.assertEqual(self.put(pk, {"question": qid, "graph": {"theirs": True}}).status_code, 404)
        self.assertEqual(self.put(pk, {"question": qid, "graph": None}).status_code, 404)
        self.assertEqual(self.client.get(f"{BASE}{pk}/").status_code, 404)
        self.assertEqual(Answer.objects.get(attempt_id=pk, question_id=qid).response, {"desmos": {"mine": True}})

    def test_my_own_question_id_from_another_sitting_is_refused(self):
        pk, qs = self.sitting()
        other_pk, _ = self.sitting("english")
        self.assertEqual(self.put(other_pk, {"question": qs[0]["id"], "graph": {}}).status_code, 400)

    def test_clearing_keeps_other_response_keys(self):
        pk, qs = self.sitting()
        qid = qs[0]["id"]
        self.put(pk, {"question": qid, "graph": {"a": 1}})
        Answer.objects.filter(attempt_id=pk, question_id=qid).update(response={"desmos": {"a": 1}, "note": "keep"})
        self.assertEqual(self.put(pk, {"question": qid, "graph": None}).status_code, 200)
        self.assertEqual(Answer.objects.get(attempt_id=pk, question_id=qid).response, {"note": "keep"})
