"""T2: test tools shared by the ACT runner and ACT-DX1 (time and a half, eliminator, highlighter)."""
from django.core.management import call_command
from django.test import TestCase

from learning.models import Attempt, StudyProfile
from learning.tests import load_content, make_user


class ToolsBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)

    def setUp(self):
        self.user = make_user("t2tools@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def extended(self, on=True):
        r = self.client.post("/api/auth/prefs/", {"extended_time": on}, content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)

    def sitting(self, section):
        pk = self.client.post("/api/learning/act-tests/start/", {"form": "A01", "section": section}, content_type="application/json").json()["id"]
        return pk, self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()

    def tools(self, pk, body, base="act-tests"):
        return self.client.put(f"/api/learning/{base}/{pk}/tools/", body, content_type="application/json")


class ExtendedTimeTests(ToolsBase):
    def test_runner_gives_time_and_a_half_fixed_at_start(self):
        self.extended()
        pk = self.client.post("/api/learning/act-tests/start/", {"form": "A01", "section": "math"}, content_type="application/json").json()["id"]
        intro = self.client.get(f"/api/learning/act-tests/{pk}/").json()
        self.assertTrue(intro["extended_time"])
        minutes = Attempt.objects.get(pk=pk).practice_form.form_sections.get(section__slug="act-math").time_minutes
        self.assertEqual(intro["section"]["minutes"], minutes * 3 // 2)
        self.assertEqual(intro["remaining_seconds"], int(minutes * 60 * 1.5))
        state = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()
        self.assertGreater(state["remaining_seconds"], minutes * 60 + 60)
        # Turning the setting off mid-test doesn't take the time away (or give it to a later sitting's clock).
        self.extended(False)
        self.assertGreater(self.client.get(f"/api/learning/act-tests/{pk}/").json()["remaining_seconds"], minutes * 60 + 60)

    def test_runner_standard_time_by_default(self):
        pk, state = self.sitting("math")
        self.assertFalse(state["extended_time"])
        self.assertLessEqual(state["remaining_seconds"], state["section"]["minutes"] * 60)

    def test_runner_deadline_uses_the_extended_limit(self):
        from datetime import timedelta

        from django.utils import timezone

        from learning.models import AttemptSection

        self.extended()
        pk, state = self.sitting("math")
        limit = state["section"]["minutes"] * 60
        # Past the standard limit but inside time and a half: still open, answers still save.
        AttemptSection.objects.filter(attempt_id=pk).update(started_at=timezone.now() - timedelta(seconds=limit * 2 // 3 + 60))
        q = state["questions"][0]["id"]
        self.assertEqual(self.client.put(f"/api/learning/act-tests/{pk}/answer/", {"question": q, "choice": 1}, content_type="application/json").status_code, 200)
        self.assertEqual(self.client.get(f"/api/learning/act-tests/{pk}/").json()["phase"], "section")

    def test_act_diagnostic_gives_time_and_a_half(self):
        from learning import act_dx

        self.extended()
        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        a, _ = act_dx.start(self.user)
        self.assertTrue(a.extended_time)
        state = act_dx.state_payload(a)
        module_minutes = act_dx._module(act_dx.active_dx(), a.current_module).time_minutes
        self.assertEqual(state["module"]["time_minutes"], module_minutes * 3 // 2)
        self.assertEqual(state["remaining_seconds"], int(module_minutes * 60 * 1.5))
        self.assertEqual(a.time_limit, int(module_minutes * 60 * 1.5))


class EliminatorTests(ToolsBase):
    def test_round_trip_and_clear(self):
        pk, state = self.sitting("math")
        q = state["questions"][3]["id"]
        r = self.tools(pk, {"tool": "eliminated", "question": q, "choices": [0, 2, 2]})
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q): [0, 2]})
        again = self.client.get(f"/api/learning/act-tests/{pk}/").json()
        self.assertEqual(again["tools"]["eliminated"], {str(q): [0, 2]})
        self.assertIsNone(next(x for x in again["questions"] if x["id"] == q)["choice"])  # never an answer
        self.tools(pk, {"tool": "eliminated", "question": q, "choices": []})
        self.assertEqual(self.client.get(f"/api/learning/act-tests/{pk}/").json()["tools"]["eliminated"], {})

    def test_refusals(self):
        pk, state = self.sitting("math")
        q = state["questions"][0]
        n = len(q["choices"])
        for body in (
            {"tool": "eliminated", "question": q["id"], "choices": [n]},
            {"tool": "eliminated", "question": q["id"], "choices": [-1]},
            {"tool": "eliminated", "question": q["id"], "choices": "0"},
            {"tool": "eliminated", "question": q["id"], "choices": [True]},
            {"tool": "eliminated", "question": 99999999, "choices": [0]},
            {"tool": "eliminated", "question": str(q["id"]), "choices": [0]},
            {"tool": "pen", "question": q["id"]},
        ):
            self.assertEqual(self.tools(pk, body).status_code, 400, body)
        other = make_user("t2other@example.com")
        StudyProfile.objects.get_or_create(user=other)
        self.client.force_login(other)
        self.assertEqual(self.tools(pk, {"tool": "eliminated", "question": q["id"], "choices": [0]}).status_code, 404)

    def test_not_before_start_or_after_time(self):
        from learning import act_runner

        pk = self.client.post("/api/learning/act-tests/start/", {"form": "A01", "section": "math"}, content_type="application/json").json()["id"]
        intro = self.client.get(f"/api/learning/act-tests/{pk}/").json()
        self.assertEqual(intro["tools"], {"highlights": {}, "eliminated": {}})
        state = self.client.post(f"/api/learning/act-tests/{pk}/begin/").json()
        act_runner.expire_open_section(Attempt.objects.get(pk=pk))
        self.assertEqual(self.tools(pk, {"tool": "eliminated", "question": state["questions"][0]["id"], "choices": [0]}).status_code, 400)


class HighlighterTests(ToolsBase):
    def test_highlights_persist_per_passage_and_section(self):
        pk, state = self.sitting("reading")
        ref = state["passages"][0]["ref"]
        r = self.tools(pk, {"tool": "highlights", "passage": ref, "ranges": [[1, 10, 30], [0, 0, 5], [1, 10, 30]]})
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["tools"]["highlights"], {ref: [[0, 0, 5], [1, 10, 30]]})
        # Reopening (a reload or another device) brings them back.
        self.assertEqual(self.client.get(f"/api/learning/act-tests/{pk}/").json()["tools"]["highlights"], {ref: [[0, 0, 5], [1, 10, 30]]})
        stored = Attempt.objects.get(pk=pk).tools["highlights"]
        self.assertEqual(list(stored), [f"act-reading:{ref}"])
        self.tools(pk, {"tool": "highlights", "passage": ref, "ranges": []})
        self.assertEqual(self.client.get(f"/api/learning/act-tests/{pk}/").json()["tools"]["highlights"], {})

    def test_highlight_refusals(self):
        pk, state = self.sitting("reading")
        ref = state["passages"][0]["ref"]
        for ranges in ([[0, 5, 5]], [[0, 9, 3]], [[-1, 0, 3]], [[0, 0]], [[0, 0, 200_000]], [[0, "0", 3]], [[0, 0, 1]] * 301, "x"):
            self.assertEqual(self.tools(pk, {"tool": "highlights", "passage": ref, "ranges": ranges}).status_code, 400, ranges)
        self.assertEqual(self.tools(pk, {"tool": "highlights", "passage": "nope", "ranges": [[0, 0, 3]]}).status_code, 400)


class ActDxToolsTests(ToolsBase):
    def test_act_diagnostic_tools(self):
        from learning import act_dx

        a, _ = act_dx.start(self.user)
        base = "act-diagnostic"
        q = act_dx.state_payload(a)["questions"][0]["id"]
        # Not before the module's clock starts.
        self.assertEqual(self.tools(a.pk, {"tool": "eliminated", "question": q, "choices": [1]}, base).status_code, 400)
        act_dx.begin_module(a)
        self.assertEqual(self.tools(a.pk, {"tool": "eliminated", "question": q, "choices": [1]}, base).status_code, 200)
        state = self.client.get(f"/api/learning/act-diagnostic/{a.pk}/").json()
        self.assertEqual(state["tools"]["eliminated"], {str(q): [1]})
        ref = next(p["ref"] for p in state["passages"])
        self.assertEqual(self.tools(a.pk, {"tool": "highlights", "passage": ref, "ranges": [[0, 2, 9]]}, base).status_code, 200)
        self.assertEqual(self.client.get(f"/api/learning/act-diagnostic/{a.pk}/").json()["tools"]["highlights"], {ref: [[0, 2, 9]]})
        # A question from another module is refused, and nothing is saved once time is up.
        self.assertEqual(self.tools(a.pk, {"tool": "eliminated", "question": 99999999, "choices": [0]}, base).status_code, 400)
        act_dx.expire_open_module(Attempt.objects.get(pk=a.pk))
        self.assertEqual(self.tools(a.pk, {"tool": "eliminated", "question": q, "choices": [0]}, base).status_code, 400)
