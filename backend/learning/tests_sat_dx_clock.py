"""SAT-DX1 hardening (T-satdx-harden): the server owns each module's clock, extended time stretches it, and the
eliminator, highlighter and Math calculator graphs are kept on the server."""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from learning import sat_dx
from learning.models import Attempt, Question
from learning.tests import load_content, make_user, sat_student

RW1_SECONDS = 8 * 60


class SatDxClockTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = sat_student(make_user("clock@example.com"))
        self.client.force_login(self.user)

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def put(self, url, **data):
        return self.client.put(url, data, content_type="application/json")

    def start(self):
        return self.post("/api/learning/diagnostic/start/").json()["id"]

    def state(self, a):
        return self.client.get(f"/api/learning/attempts/{a}/").json()

    def save(self, a, **data):
        return self.post(f"/api/learning/attempts/{a}/save/", **data)

    def backdate(self, a, seconds):
        Attempt.objects.filter(pk=a).update(module_started_at=timezone.now() - timedelta(seconds=seconds))

    def answers_for(self, a, right=True):
        out = {}
        for item in self.state(a)["questions"]:
            q = Question.objects.get(pk=item["id"])
            if right:
                out[str(q.id)] = q.spr_answers[0] if q.is_spr else q.answer
            else:
                out[str(q.id)] = "99999" if q.is_spr else (q.answer + 1) % len(q.choices)
        return out

    # ---------- the clock ----------

    def test_resume_returns_the_servers_remaining_time(self):
        a = self.start()
        self.assertEqual(self.state(a)["time_left"], RW1_SECONDS)  # not started: the full limit
        self.save(a, begin=True)
        self.backdate(a, 100)
        left = self.state(a)["time_left"]
        self.assertTrue(RW1_SECONDS - 101 <= left <= RW1_SECONDS - 100, left)
        # The client's clock is ignored, both ways.
        r = self.save(a, time_left=RW1_SECONDS)
        self.assertLessEqual(r.json()["time_left"], RW1_SECONDS - 100)
        self.save(a, time_left=3)
        self.assertGreater(self.state(a)["time_left"], 300)

    def test_answering_starts_the_clock_without_begin(self):
        a = self.start()
        qid = Attempt.objects.get(pk=a).question_ids[0]
        self.save(a, current=1)  # a position save alone doesn't start it
        self.assertIsNone(Attempt.objects.get(pk=a).module_started_at)
        self.save(a, answers={str(qid): 0})
        self.assertIsNotNone(Attempt.objects.get(pk=a).module_started_at)

    def test_late_answer_is_refused_and_the_module_submits_with_what_was_saved(self):
        a = self.start()
        right = self.answers_for(a, right=True)
        ids = list(right)
        # Four right before the deadline: enough for the harder module 2.
        self.save(a, answers={k: right[k] for k in ids[:4]}, begin=True)
        sat_dx.expire_open_module(Attempt.objects.get(pk=a))
        r = self.save(a, answers=right)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["detail"], "Time is up for this module.")
        attempt = Attempt.objects.get(pk=a)
        self.assertEqual(attempt.served_modules, ["RW1"])
        self.assertEqual(attempt.current_module, "RW2H")
        self.assertEqual(set(attempt.answers), set(ids[:4]))  # the late answers never landed
        self.assertIsNone(attempt.module_started_at)
        # Module 2 opens on its intro with its full time.
        data = self.state(a)
        self.assertEqual((data["module"]["code"], data["module"]["started"], data["time_left"]), ("RW2H", False, 8 * 60))

    def test_grace_period_still_takes_the_last_save(self):
        a = self.start()
        self.save(a, begin=True)
        self.backdate(a, RW1_SECONDS + sat_dx.GRACE_SECONDS - 3)
        qid = Attempt.objects.get(pk=a).question_ids[0]
        r = self.save(a, answers={str(qid): 1})
        self.assertEqual((r.status_code, r.json()["time_left"]), (200, 0))
        self.assertEqual(Attempt.objects.get(pk=a).answers[str(qid)], 1)

    def test_expired_module_autosubmits_on_the_next_read_and_routes_module_2(self):
        for right, route in ((True, "RW2H"), (False, "RW2E")):
            Attempt.objects.filter(user=self.user).delete()
            a = self.start()
            self.save(a, answers=self.answers_for(a, right=right), begin=True)
            sat_dx.expire_open_module(Attempt.objects.get(pk=a))
            data = self.state(a)  # the student reopens the tab after the deadline
            self.assertEqual(data["module"]["code"], route)
            self.assertFalse(data["module"]["started"])
            attempt = Attempt.objects.get(pk=a)
            self.assertEqual(attempt.served_modules, ["RW1"])
            self.assertEqual(attempt.results["seconds_before"], RW1_SECONDS)  # capped at the limit
            # A second read (or a racing submit of RW1) changes nothing.
            self.post(f"/api/learning/attempts/{a}/submit/", module="RW1")
            self.assertEqual(Attempt.objects.get(pk=a).current_module, route)

    def test_expired_last_module_grades_the_sitting(self):
        from learning.tests import _sit_sat_dx

        a = _sit_sat_dx(self.client, fill="right", stop_after=["RW1", "RW2H", "M1"])
        self.save(a, answers=self.answers_for(a, right=True), begin=True)
        sat_dx.expire_open_module(Attempt.objects.get(pk=a))
        data = self.state(a)
        self.assertEqual(data["status"], "submitted")
        res = self.client.get(f"/api/learning/attempts/{a}/results/").json()
        self.assertEqual((res["correct"], res["total"]), (28, 28))
        # Three modules sat with no time passing, the last one ran out: its full limit, counted once.
        last = Attempt.objects.get(pk=a).time_limit
        self.assertTrue(last <= res["seconds_used"] <= last + 5, res["seconds_used"])

    def test_submit_records_server_time_used(self):
        a = self.start()
        self.save(a, begin=True)
        self.backdate(a, 120)
        self.save(a, time_left=RW1_SECONDS)  # can't buy time back
        self.post(f"/api/learning/attempts/{a}/submit/", module="RW1")
        used = Attempt.objects.get(pk=a).results["seconds_before"]
        self.assertTrue(120 <= used <= 122, used)

    # ---------- extended time ----------

    def test_extended_time_multiplies_the_deadline(self):
        self.client.post("/api/auth/prefs/", {"extended_time": True}, content_type="application/json")
        a = self.start()
        attempt = Attempt.objects.get(pk=a)
        self.assertTrue(attempt.extended_time)
        self.assertEqual(attempt.time_limit, int(RW1_SECONDS * 1.5))
        data = self.state(a)
        self.assertEqual((data["time_left"], data["module"]["time_seconds"], data["module"]["time_minutes"]), (720, 720, 12))
        self.assertTrue(data["extended_time"])
        self.save(a, begin=True)
        # Past the standard limit and grace, still inside time and a half.
        self.backdate(a, RW1_SECONDS + sat_dx.GRACE_SECONDS + 60)
        self.assertEqual(self.save(a, current=1).status_code, 200)
        self.assertEqual(self.state(a)["module"]["code"], "RW1")
        self.backdate(a, 720 + sat_dx.GRACE_SECONDS + 1)
        self.assertEqual(self.save(a, current=2).status_code, 409)
        # The next module keeps time and a half.
        self.assertEqual(Attempt.objects.get(pk=a).time_limit, 720)

    def test_standard_time_without_the_setting(self):
        a = self.start()
        self.assertFalse(Attempt.objects.get(pk=a).extended_time)
        self.assertFalse(self.state(a)["extended_time"])

    # ---------- tools ----------

    def test_eliminator_and_highlighter_persist(self):
        a = self.start()
        data = self.state(a)
        q = next(x for x in data["questions"] if x["choices"] and x.get("passage_ref"))
        self.assertEqual(q["passage_ref"], f"q{q['id']}")
        url = f"/api/learning/attempts/{a}/tools/"
        # Before Start there is no open clock, so nothing to mark.
        self.assertEqual(self.put(url, tool="eliminated", question=q["id"], choices=[1]).status_code, 400)
        self.save(a, begin=True)
        r = self.put(url, tool="eliminated", question=q["id"], choices=[2, 1])
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q["id"]): [1, 2]})
        r = self.put(url, tool="highlights", passage=q["passage_ref"], ranges=[[0, 0, 5]], tab="tab-abcdefgh", seq=1)
        self.assertEqual(r.status_code, 200, r.content)
        # A reload (resume) shows both.
        tools = self.state(a)["tools"]
        self.assertEqual(tools, {"eliminated": {str(q["id"]): [1, 2]}, "highlights": {q["passage_ref"]: [[0, 0, 5]]}})
        # Out-of-range choices, other modules' questions and unknown passages are refused.
        self.assertEqual(self.put(url, tool="eliminated", question=q["id"], choices=[9]).status_code, 400)
        self.assertEqual(self.put(url, tool="eliminated", question=999999, choices=[0]).status_code, 400)
        self.assertEqual(self.put(url, tool="highlights", passage="q999999", ranges=[]).status_code, 400)
        # A late update is refused with the module submitted; the next module starts with no marks.
        sat_dx.expire_open_module(Attempt.objects.get(pk=a))
        self.assertEqual(self.put(url, tool="eliminated", question=q["id"], choices=[0]).status_code, 409)
        self.assertEqual(Attempt.objects.get(pk=a).served_modules, ["RW1"])
        self.save(a, begin=True)
        self.assertEqual(self.state(a)["tools"], {"eliminated": {}, "highlights": {}})

    def test_tools_are_private(self):
        a = self.start()
        self.save(a, begin=True)
        other = sat_student(make_user("other@example.com"))
        self.client.force_login(other)
        q = Attempt.objects.get(pk=a).question_ids[0]
        self.assertEqual(self.put(f"/api/learning/attempts/{a}/tools/", tool="eliminated", question=q, choices=[0]).status_code, 404)

    def test_calculator_graph_only_on_math_and_kept_per_question(self):
        from learning.tests import _sit_sat_dx

        a = self.start()
        data = self.state(a)
        self.assertFalse(data["module"]["calculator"])  # Reading and Writing: no calculator
        self.save(a, begin=True)
        url = f"/api/learning/attempts/{a}/graph/"
        rw_q = data["questions"][0]["id"]
        self.assertEqual(self.put(url, question=rw_q, graph={"expressions": {"list": []}}).status_code, 400)

        Attempt.objects.filter(pk=a).delete()
        a = _sit_sat_dx(self.client, fill="right", stop_after=["RW1", "RW2H"])
        data = self.state(a)
        self.assertEqual(data["module"]["code"], "M1")
        self.assertTrue(data["module"]["calculator"])
        self.save(a, begin=True)
        url = f"/api/learning/attempts/{a}/graph/"
        q = data["questions"][0]["id"]
        graph = {"version": 11, "expressions": {"list": [{"id": "1", "latex": "y=2x"}]}}
        self.assertEqual(self.put(url, question=q, graph=graph, tab="tab-abcdefgh", seq=2).status_code, 200)
        self.assertEqual(self.put(url, question=q, graph=None, tab="tab-abcdefgh", seq=1).status_code, 200)  # stale: ignored
        self.assertEqual(self.state(a)["graphs"], {str(q): graph})
        self.assertEqual(self.put(url, question=999999, graph=graph).status_code, 400)
        self.assertEqual(self.put(url, question=q, graph="nope").status_code, 400)
        # Submitting the module drops its graphs.
        self.post(f"/api/learning/attempts/{a}/submit/", module="M1")
        self.assertNotIn("graphs", Attempt.objects.get(pk=a).tools)
