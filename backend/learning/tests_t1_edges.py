"""T1 edge cases: the clock at its exact edges, score-table bounds, and input the runner must refuse."""
from datetime import timedelta

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from learning import act_runner
from learning.models import Answer, Attempt, AttemptSection, ScoreTable, StudyProfile
from learning.tests import load_content, make_user
from learning.tests_t1 import BASE, Sitting


class PureTests(SimpleTestCase):
    def test_scale_for_clamps_raw_to_the_table(self):
        table = ScoreTable(raw_to_scale=[1, 5, 9, 36])
        self.assertEqual([act_runner.scale_for(table, r) for r in (-5, 0, 2, 3, 4, 999)], [1, 1, 9, 36, 36, 36])

    def test_scale_for_needs_a_table(self):
        for empty in ([], None):
            with self.assertRaises(ValidationError):
                act_runner.scale_for(ScoreTable(raw_to_scale=empty), 3)

    def test_composite_edges(self):
        self.assertEqual(act_runner.composite([36, 36, 36]), 36)
        self.assertEqual(act_runner.composite([1, 1, 1]), 1)
        self.assertEqual(act_runner.composite([20, 21, 21]), 21)  # 20.67
        self.assertEqual(act_runner.composite([20, 20, 21]), 20)  # 20.33
        self.assertEqual(act_runner.composite([20, 21]), 21)  # 20.5 rounds up, never to even


class T1Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("t1edge@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def start(self, section=None):
        body = {"form": "A01", **({"section": section} if section else {})}
        r = self.client.post(f"{BASE}start/", body, content_type="application/json")
        self.assertIn(r.status_code, (200, 201), r.content)
        return Sitting(self, self.client, r.json()["id"])

    def open_section(self, s):
        return AttemptSection.objects.select_related("form_section").get(attempt_id=s.pk, submitted_at__isnull=True,
                                                                         started_at__isnull=False)


class ClockEdgeTests(T1Base):
    def test_remaining_and_expiry_at_the_exact_edges(self):
        s = self.start()
        s.begin()
        asec = self.open_section(s)
        limit = asec.form_section.time_minutes * 60
        t0 = asec.started_at
        self.assertEqual(act_runner.remaining_seconds(asec, t0), limit)
        self.assertEqual(act_runner.remaining_seconds(asec, t0 + timedelta(seconds=limit)), 0)
        self.assertEqual(act_runner.remaining_seconds(asec, t0 + timedelta(seconds=limit + 500)), 0)  # never negative
        deadline = t0 + timedelta(seconds=limit + act_runner.GRACE_SECONDS)
        self.assertFalse(act_runner._expired(asec, deadline - timedelta(microseconds=1)))
        self.assertTrue(act_runner._expired(asec, deadline))

    def test_an_unstarted_section_shows_its_full_time_and_never_expires(self):
        s = self.start()
        asec = AttemptSection.objects.select_related("form_section").filter(attempt_id=s.pk).order_by("form_section__order").first()
        self.assertIsNone(asec.started_at)
        far = timezone.now() + timedelta(days=30)
        self.assertEqual(act_runner.remaining_seconds(asec, far), asec.form_section.time_minutes * 60)
        self.assertFalse(act_runner._expired(asec, far))
        self.assertEqual(s.state()["remaining_seconds"], asec.form_section.time_minutes * 60)

    def test_an_answer_inside_the_grace_period_is_kept(self):
        s = self.start()
        qs = s.begin()["questions"]
        asec = self.open_section(s)
        limit = asec.form_section.time_minutes * 60
        AttemptSection.objects.filter(pk=asec.pk).update(
            started_at=timezone.now() - timedelta(seconds=limit + act_runner.GRACE_SECONDS - 5))
        self.assertEqual(s.answer(qs[0]["id"], 1).status_code, 200)
        self.assertTrue(Answer.objects.filter(attempt_id=s.pk, question_id=qs[0]["id"], choice=1).exists())

    def test_begin_twice_keeps_the_first_start(self):
        s = self.start()
        s.begin()
        first = self.open_section(s).started_at
        s.begin()
        self.assertEqual(self.open_section(s).started_at, first)

    def test_submitting_a_section_that_isnt_open_changes_nothing(self):
        s = self.start()
        s.begin()
        before = s.state()
        for other in ("math", "act-reading", "science", "nope"):
            r = self.client.post(f"{BASE}{s.pk}/submit-section/", {"section": other}, content_type="application/json")
            self.assertEqual(r.status_code, 200)
        after = s.state()
        self.assertEqual((after["section"]["key"], after["started"]), (before["section"]["key"], True))
        self.assertFalse(AttemptSection.objects.filter(attempt_id=s.pk, submitted_at__isnull=False).exists())

    def test_submit_needs_a_section_name(self):
        s = self.start()
        for body in ({}, {"section": ""}, {"section": 3}, {"section": None}):
            r = self.client.post(f"{BASE}{s.pk}/submit-section/", body, content_type="application/json")
            self.assertEqual(r.status_code, 400, body)


class InputEdgeTests(T1Base):
    def test_answer_fields_are_validated(self):
        s = self.start()
        qs = s.begin()["questions"]
        qid = qs[0]["id"]
        url = f"{BASE}{s.pk}/answer/"
        bad = [
            {"question": qid, "choice": -1},
            {"question": qid, "choice": True},
            {"question": qid, "choice": "two"},
            {"question": qid, "choice": 1, "time_ms": -1},
            {"question": qid, "choice": 1, "time_ms": 24 * 3600 * 1000 + 1},
            {"question": qid, "choice": 1, "current": 201},
            {"question": qid, "choice": 1, "current": -1},
            {"question": "first", "choice": 1},
            {"choice": 1},
        ]
        for body in bad:
            self.assertEqual(self.client.put(url, body, content_type="application/json").status_code, 400, body)
        self.assertFalse(Answer.objects.filter(attempt_id=s.pk).exists())

    def test_clearing_an_answer_with_null(self):
        s = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0]["id"], 2)
        self.assertEqual(s.answer(qs[0]["id"], None).status_code, 200)
        self.assertIsNone(Answer.objects.get(attempt_id=s.pk, question_id=qs[0]["id"]).choice)

    def test_position_is_clamped_and_validated(self):
        s = self.start()
        qs = s.begin()["questions"]
        url = f"{BASE}{s.pk}/position/"
        self.assertEqual(self.client.put(url, {"current": 10_000}, content_type="application/json").status_code, 200)
        self.assertEqual(s.state()["current"], len(qs) - 1)
        for bad in (-1, "3", None, 1.5):
            self.assertEqual(self.client.put(url, {"current": bad}, content_type="application/json").status_code, 400, bad)

    def test_flag_toggles_on_and_off(self):
        s = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0]["id"], 1, flagged=True)
        self.assertEqual(Attempt.objects.get(pk=s.pk).marked, [qs[0]["id"]])
        s.answer(qs[0]["id"], 1, flagged=False)
        self.assertEqual(Attempt.objects.get(pk=s.pk).marked, [])

    def test_graph_only_on_math_and_never_changes_the_answer(self):
        s = self.start()
        qs = s.begin()["questions"]
        url = f"{BASE}{s.pk}/graph/"
        r = self.client.put(url, {"question": qs[0]["id"], "graph": {"x": 1}}, content_type="application/json")
        self.assertEqual(r.status_code, 400)  # English first: no calculator
        math = self.start(section="math")
        mq = math.begin()["questions"][0]["id"]
        murl = f"{BASE}{math.pk}/graph/"
        math.answer(mq, 3)
        self.assertEqual(self.client.put(murl, {"question": mq, "graph": {"expressions": [1]}}, content_type="application/json").status_code, 200)
        a = Answer.objects.get(attempt_id=math.pk, question_id=mq)
        self.assertEqual((a.choice, a.response), (3, {"desmos": {"expressions": [1]}}))
        self.assertEqual(self.client.put(murl, {"question": mq, "graph": None}, content_type="application/json").status_code, 200)
        a.refresh_from_db()
        self.assertEqual((a.choice, a.response), (3, None))
        for body in ({"question": True, "graph": {}}, {"question": str(mq), "graph": {}}, {"question": mq, "graph": [1]},
                     {"question": mq, "graph": {"big": "x" * (act_runner.GRAPH_MAX_CHARS + 1)}}):
            self.assertEqual(self.client.put(murl, body, content_type="application/json").status_code, 400, str(body)[:40])

    def test_start_rejects_unknown_forms_and_sections(self):
        for body in ({"form": "Z99"}, {"form": "A01", "section": "art"}, {"form": "A01X" * 3}, {}):
            r = self.client.post(f"{BASE}start/", body, content_type="application/json")
            self.assertEqual(r.status_code, 400, body)
        self.assertFalse(Attempt.objects.filter(user=self.user).exists())

    def test_section_start_by_key_or_slug_resumes_the_same_sitting(self):
        a = self.start(section="reading")
        b = self.start(section="act-reading")
        self.assertEqual(a.pk, b.pk)
        self.assertEqual(Attempt.objects.get(pk=a.pk).results["only"], "act-reading")

    def test_full_length_has_no_science_and_keeps_section_order(self):
        s = self.start()
        keys = [x["key"] for x in s.state()["sections"]]
        self.assertEqual(keys, ["english", "math", "reading"])

    def test_results_for_an_unfinished_sitting_and_other_students(self):
        s = self.start()
        self.assertEqual(self.client.get(f"{BASE}{s.pk}/results/").status_code, 409)  # not finished yet
        self.client.force_login(make_user("t1edge-other@example.com"))
        for path in ("", "results/"):
            self.assertEqual(self.client.get(f"{BASE}{s.pk}/{path}").status_code, 404)
        self.assertEqual(self.client.post(f"{BASE}{s.pk}/begin/").status_code, 404)
