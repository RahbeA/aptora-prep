"""T5 (#69) edge cases: the score report's scale bounds, refusals before the end, and other students' ids."""
from django.core.management import call_command
from django.test import TestCase

from learning.models import Attempt, Question, ScoreTable, StudyProfile
from learning.tests import load_content, make_user
from learning.tests_t1 import BASE, Sitting


class ScoreReportEdgeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("t5edge@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def start(self, section=None):
        body = {"form": "A01", **({"section": section} if section else {})}
        return Sitting(self, self.client, self.client.post(f"{BASE}start/", body, content_type="application/json").json()["id"])

    def results(self, pk):
        return self.client.get(f"{BASE}{pk}/results/")

    def table(self, slug):
        return ScoreTable.objects.filter(form_section__section__slug=slug, form_section__form__code="A01", is_active=True).first()

    def sit(self, fill):
        """A full sitting: every question right ("right"), or left blank ("blank")."""
        s = self.start()
        for _ in range(3):
            if fill == "right":
                for q in s.begin()["questions"]:
                    s.answer(q["id"], Question.all_objects.get(pk=q["id"]).answer)
            else:
                s.begin()
            s.submit()
        return self.results(s.pk).json()

    # Scale bounds.
    def test_every_answer_right_is_the_top_of_each_scale(self):
        r = self.sit("right")
        self.assertEqual(r["correct"], r["total"])
        self.assertEqual(r["skills_missed"], [])
        for sec in r["sections"]:
            top = self.table(sec["slug"]).raw_to_scale[-1]
            self.assertEqual((sec["raw"], sec["scale"]), (sec["questions"], top), sec["key"])
            self.assertEqual(sec["answered"], sec["questions"])
        self.assertTrue(all(x["correct"] and x["trap"] is None for x in r["review"]))
        self.assertLessEqual(r["composite"], 36)

    def test_every_answer_blank_is_the_bottom_of_each_scale(self):
        r = self.sit("blank")
        self.assertEqual(r["correct"], 0)
        for sec in r["sections"]:
            bottom = self.table(sec["slug"]).raw_to_scale[0]
            self.assertEqual((sec["raw"], sec["scale"], sec["answered"]), (0, bottom, 0), sec["key"])
            self.assertIsNone(sec["avg_seconds"])  # no answer, no time
            self.assertGreater(sec["pace_seconds"], 0)
        self.assertGreaterEqual(r["composite"], 1)
        # Every miss is a blank, and the list stops at 12.
        self.assertTrue(0 < len(r["skills_missed"]) <= 12)
        self.assertTrue(all(m["blank"] == m["missed"] for m in r["skills_missed"]))
        self.assertTrue(all(x["choice"] is None and x["time_ms"] is None for x in r["review"]))

    # Refused before the end.
    def test_no_report_for_a_sitting_that_has_not_finished(self):
        s = self.start()
        self.assertEqual(self.results(s.pk).status_code, 409)  # not begun
        q = s.begin()["questions"][0]
        s.answer(q["id"], 0)
        self.assertEqual(self.results(s.pk).status_code, 409)  # mid-section
        s.submit()
        r = self.results(s.pk)
        self.assertEqual(r.status_code, 409)  # one of three sections done
        self.assertNotIn("review", r.json())

    def test_a_single_section_report_covers_only_that_section(self):
        s = self.start(section="math")
        s.begin()
        s.submit()
        r = self.results(s.pk).json()
        self.assertEqual([x["key"] for x in r["sections"]], ["math"])
        self.assertTrue(all(x["section"] == "math" for x in r["review"]))

    # Other students' ids.
    def test_other_ids_are_not_found(self):
        s = self.start(section="math")
        s.begin()
        s.submit()
        self.assertEqual(self.results(s.pk).status_code, 200)
        self.client.force_login(make_user("t5edge-other@example.com"))
        self.assertEqual(self.results(s.pk).status_code, 404)
        self.assertEqual(self.results(s.pk + 999_999).status_code, 404)
        # A diagnostic or other non-ACT attempt id isn't a practice test.
        other = Attempt.objects.exclude(pk=s.pk).values_list("pk", flat=True).first()
        if other:
            self.assertEqual(self.results(other).status_code, 404)

    def test_signed_out_is_refused(self):
        s = self.start(section="math")
        s.begin()
        s.submit()
        self.client.logout()
        self.assertIn(self.results(s.pk).status_code, (401, 403))
