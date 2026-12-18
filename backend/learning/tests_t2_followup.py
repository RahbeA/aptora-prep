"""#62 review follow-ups: extended time in the form overview and DX pacing, and tools limited to the open section."""
from learning import act_dx
from learning.act_diagnostic_scoring import Diagnostic
from learning.models import Attempt
from learning.tests_t2 import ToolsBase


class ExtendedTimeShownTests(ToolsBase):
    def minutes(self):
        forms = self.client.get("/api/learning/act-tests/").json()["forms"]
        return {s["key"]: s["minutes"] for s in next(f for f in forms if f["code"] == "A01")["sections"]}

    def test_the_form_overview_shows_the_students_own_limit(self):
        standard = self.minutes()
        self.extended()
        self.assertEqual(self.minutes(), {k: int(m * 60 * 1.5) // 60 for k, m in standard.items()})
        self.extended(False)
        self.assertEqual(self.minutes(), standard)

    def test_dx_pacing_allows_the_extended_time(self):
        dx = Diagnostic.from_db()
        responses = []
        standard = {m["module"]: m["seconds_allowed"] for m in dx.score(responses)["pacing"]["modules"]}
        extended = {m["module"]: m["seconds_allowed"] for m in dx.score(responses, time_multiplier=1.5)["pacing"]["modules"]}
        self.assertTrue(standard)
        self.assertEqual(extended, {k: int(v * 1.5) for k, v in standard.items()})

    def test_a_finished_extended_dx_stores_the_extended_allowance(self):
        self.extended()
        attempt, _ = act_dx.start(type(self.user).objects.get(pk=self.user.pk))  # fresh: the pref was saved by the API
        self.assertTrue(attempt.extended_time)
        while attempt.status == Attempt.Status.IN_PROGRESS:
            attempt = act_dx.submit_module(attempt, include_science=False, expected=attempt.current_module or None)
        dx = Diagnostic.from_db()
        for m in attempt.results["pacing"]["modules"]:
            self.assertEqual(m["seconds_allowed"], int(dx.modules[m["module"]]["time_minutes"] * 60 * 1.5))


class ToolsPayloadScopeTests(ToolsBase):
    def test_eliminations_from_an_earlier_section_are_not_sent(self):
        pk = self.client.post("/api/learning/act-tests/start/", {"form": "A01"}, content_type="application/json").json()["id"]
        first = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()
        q = first["questions"][0]["id"]
        r = self.tools(pk, {"tool": "eliminated", "question": q, "choices": [1]})
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q): [1]})
        self.client.post(f"/api/learning/act-tests/{pk}/submit-section/", {"section": first["section"]["slug"]},
                         content_type="application/json")
        second = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()
        self.assertNotEqual(second["section"]["slug"], first["section"]["slug"])
        self.assertEqual(second["tools"]["eliminated"], {})
        q2 = second["questions"][0]["id"]
        r = self.tools(pk, {"tool": "eliminated", "question": q2, "choices": [0]})
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q2): [0]})  # the update's answer is scoped too
        self.assertIn(str(q), Attempt.objects.get(pk=pk).tools["eliminated"])  # still stored

    def test_dx_sends_only_the_open_modules_eliminations(self):
        attempt, _ = act_dx.start(self.user)
        act_dx.begin_module(attempt)
        attempt.refresh_from_db()
        q = act_dx._questions(act_dx._module(act_dx.active_dx(), attempt.current_module))[0]
        act_dx.save_tools(attempt, {"tool": "eliminated", "question": q.id, "choices": [2]})
        attempt = act_dx.submit_module(Attempt.objects.get(pk=attempt.pk), expected=attempt.current_module)
        act_dx.begin_module(attempt)
        attempt.refresh_from_db()
        self.assertEqual(act_dx.state_payload(attempt)["tools"]["eliminated"], {})
