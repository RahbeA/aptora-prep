"""T5: the practice-test score report (composite, sections, per-question time, skills missed, full review)."""
from django.core.management import call_command
from django.test import TestCase

from learning.models import Question, StudyProfile, TrapCode
from learning.tests import load_content, make_user
from learning.tests_t1 import BASE, Sitting


class ScoreReportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("t5@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def start(self, section=None):
        body = {"form": "A01", **({"section": section} if section else {})}
        r = self.client.post(f"{BASE}start/", body, content_type="application/json")
        return Sitting(self, self.client, r.json()["id"]), r.json()

    def key(self, qid):
        return Question.all_objects.get(pk=qid).answer

    def wrong(self, qid):
        q = Question.all_objects.get(pk=qid)
        return (q.answer + 1) % len(q.choices)

    def test_full_length_report_has_everything(self):
        s, _ = self.start()
        plan = {}
        for _section in range(3):
            qs = s.begin()["questions"]
            # First 10 right, next 5 wrong, the rest blank.
            for i, q in enumerate(qs[:15]):
                choice = self.key(q["id"]) if i < 10 else self.wrong(q["id"])
                s.answer(q["id"], choice, flagged=(i == 12))
                plan[q["id"]] = choice
            self.assertEqual(self.client.get(f"{BASE}{s.pk}/results/").status_code, 409)  # no keys before the end
            s.submit()
        r = self.client.get(f"{BASE}{s.pk}/results/").json()

        # Composite and section scores, as T1 computes them.
        self.assertIsNotNone(r["composite"])
        self.assertEqual([x["key"] for x in r["sections"]], ["english", "math", "reading"])
        for sec in r["sections"]:
            self.assertEqual((sec["raw"], sec["answered"]), (10, 15))
            self.assertEqual(sec["avg_seconds"], 4)  # every answer above took 4000 ms
            self.assertGreater(sec["pace_seconds"], 0)
            self.assertIsNotNone(sec["scale"])

        # A review row for every question, with the key, the student's answer, time and explanation.
        self.assertEqual(len(r["review"]), r["total"])
        rows = {x["id"]: x for x in r["review"]}
        for qid, choice in plan.items():
            q = Question.all_objects.get(pk=qid)
            row = rows[qid]
            self.assertEqual((row["choice"], row["answer"], row["correct"]), (choice, q.answer, choice == q.answer))
            self.assertEqual(row["time_ms"], 4000)
            self.assertEqual(row["explanation"], q.explanation)
        blank = next(x for x in r["review"] if x["id"] not in plan)
        self.assertEqual((blank["choice"], blank["correct"], blank["time_ms"]), (None, False, None))
        self.assertEqual(sum(x["flagged"] for x in r["review"]), 3)
        self.assertEqual(sum(x["correct"] for x in r["review"]), r["correct"])

        # Reading questions point at a passage sent once.
        reading = [x for x in r["review"] if x["section"] == "reading"]
        self.assertTrue(all(x["passage"] in r["passages"] for x in reading))
        self.assertTrue(all(k.startswith(("english:", "reading:", "math:")) for k in r["passages"]))

        # Skills missed: most misses first, with blanks counted, at most 12.
        sm = r["skills_missed"]
        self.assertTrue(0 < len(sm) <= 12)
        self.assertEqual(sm, sorted(sm, key=lambda m: (-m["missed"], -m["missed"] / m["total"], m["name"])))
        self.assertTrue(all(0 < m["missed"] <= m["total"] and m["blank"] <= m["missed"] for m in sm))

    def test_wrong_answer_shows_its_trap(self):
        s, _ = self.start(section="english")
        qs = s.begin()["questions"]
        q = Question.all_objects.get(pk=qs[0]["id"])
        k = str(self.wrong(q.id))
        trap = TrapCode.objects.first() or TrapCode.objects.create(code="T-TEST", description="Tempting because it sounds formal.")
        code = trap.code
        Question.all_objects.filter(pk=q.pk).update(distractors={k: code})
        s.answer(q.id, int(k))
        s.submit()
        row = next(x for x in self.client.get(f"{BASE}{s.pk}/results/").json()["review"] if x["id"] == q.id)
        self.assertFalse(row["correct"])
        self.assertEqual(row["trap"], TrapCode.objects.get(code=code).description)

    def test_other_students_cannot_see_the_report(self):
        s, _ = self.start(section="math")
        s.begin()
        s.submit()
        self.client.force_login(make_user("t5other@example.com"))
        self.assertEqual(self.client.get(f"{BASE}{s.pk}/results/").status_code, 404)
