"""SAT practice forms: the loader (learning/content/sat_forms.py, load_sat_forms) and the adaptive runner
(learning/sat_runner.py). The form is S99, the test fixture copied out to full length (load_sat_forms --sample)."""
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, TransactionTestCase, override_settings

from learning import sat_runner
from learning.content import sat_forms
from learning.content.sat.forms import sample
from learning.models import (
    Answer,
    Attempt,
    FormModule,
    Passage,
    PracticeForm,
    PracticeFormSection,
    Question,
    ScoreTable,
    StudyProfile,
)
from learning.practice import in_practice_pool
from learning.tests import load_content, make_user, sat_student

BASE = "/api/learning/sat-tests/"


def load_s99(status="published", force=False):
    with tempfile.TemporaryDirectory() as tmp:
        sample.write(tmp, status=status)
        return sat_forms.import_forms(form="S99", root=tmp, force=force, fixture=True)


class LoaderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_loads_the_form_contract(self):
        r = load_s99()
        self.assertEqual((r["errors"], r["loaded"]), ({}, ["S99"]))
        form = PracticeForm.objects.get(code="S99")
        self.assertEqual((form.exam, form.status, form.usage), ("sat", "published", "assessment"))
        rw, math = PracticeFormSection.objects.filter(form=form).order_by("order")
        self.assertEqual((rw.section.slug, rw.time_minutes, rw.max_raw), ("sat-rw", 32, 54))
        self.assertEqual((math.section.slug, math.time_minutes, math.max_raw), ("sat-math", 35, 44))
        self.assertEqual(rw.routing, {"after": "RW1", "easy": "RW2E", "hard": "RW2H", "hard_if_score_at_least": 15})
        mods = list(FormModule.objects.filter(form_section__form=form).order_by("form_section__order", "order")
                    .values_list("code", "stage", "tier", "time_minutes"))
        self.assertEqual(mods, [("RW1", 1, "", 32), ("RW2E", 2, "easier", 32), ("RW2H", 2, "harder", 32),
                                ("M1", 1, "", 35), ("M2E", 2, "easier", 35), ("M2H", 2, "harder", 35)])
        self.assertEqual(Question.objects.filter(form_section=rw).count(), 81)
        self.assertEqual(Question.objects.filter(form_section=math).count(), 66)
        table = ScoreTable.objects.get(form_section=math, is_active=True)
        self.assertEqual(set(table.raw_to_scale), {"easier", "harder"})
        self.assertEqual((len(table.raw_to_scale["harder"]), table.raw_to_scale["harder"][-1], table.is_estimated), (45, 800, True))
        spr = Question.objects.get(source_id="s99-m1-02")
        self.assertEqual((spr.kind, spr.spr_answers, spr.choices, spr.distractors["14"]), ("spr", ["15"], [], "wrong_quantity"))
        self.assertEqual((spr.test_format, spr.desmos_able, spr.est_seconds, spr.subskill_code), ("SAT", False, 60, "data.ratios_rates"))
        mcq = Question.objects.get(source_id="s99-rw1-01")
        self.assertEqual((mcq.form_passage.ref, mcq.num, mcq.form_module.code), ("RW1-P01", 1, "RW1"))
        self.assertEqual(set(mcq.distractors.values()), {"wrong_transition"})
        notes = Passage.objects.get(form_section=rw, ref="RW2E-P01")
        self.assertTrue(notes.body["notes"] and notes.body["intro"])
        paired = Question.objects.get(source_id="s99-rw2h-01").form_passage
        self.assertEqual([p["label"] for p in paired.body["parts"]], ["Text 1", "Text 2"])

    def test_trap_codes_and_difficulty_map_from_the_files(self):
        """trap_codes (wrong choice index to code) become Question.distractors; an SPR's common_wrong does; the
        1 to 5 difficulty maps to easy (1, 2), medium (3) or hard (4, 5) as for course drafts."""
        load_s99()
        want = {}
        for section in ("reading_writing", "math"):
            data = sample.expand(json.loads((sample.FIXTURE / f"{section}.json").read_text(encoding="utf-8")))
            for m in data["modules"]:
                for it in m["items"]:
                    want[sat_forms.source_id("S99", m["id"], it["num"])] = it
        bands = {1: "easy", 2: "easy", 3: "medium", 4: "hard", 5: "hard"}
        for q in Question.objects.filter(form_section__form__code="S99"):
            it = want[q.source_id]
            traps = (it.get("common_wrong") or {}) if it["type"] == "spr" else it["trap_codes"]
            self.assertEqual(q.distractors, traps, q.source_id)
            self.assertEqual(q.difficulty, bands[it["difficulty"]], q.source_id)
            if it["type"] == "mcq":
                self.assertEqual((q.answer, q.choices), (it["answer"], it["choices"]), q.source_id)
                self.assertNotIn(str(q.answer), q.distractors)  # a trap sits on a wrong choice only
        self.assertEqual(len(want), Question.objects.filter(form_section__form__code="S99").count())

    def test_fixture_code_needs_the_fixture_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            sample.write(tmp, status="published")
            r = sat_forms.import_forms(form="S99", root=tmp)
        self.assertIn("S99: form codes are S01 to S20", r["errors"]["S99"])
        self.assertFalse(PracticeForm.objects.filter(code="S99").exists())

    def test_idempotent(self):
        load_s99()
        ids = sorted(Question.all_objects.values_list("id", flat=True))
        self.assertEqual(load_s99()["skipped"], ["S99"])
        r = load_s99(force=True)
        self.assertEqual(r["loaded"], ["S99"])
        self.assertEqual(sorted(Question.all_objects.values_list("id", flat=True)), ids)
        self.assertEqual(ScoreTable.objects.filter(form_section__form__code="S99").count(), 2)  # same tables, no new version

    def test_draft_forms_load_but_stay_hidden(self):
        load_s99(status="draft")
        form = PracticeForm.objects.get(code="S99")
        self.assertEqual(form.status, "draft")
        self.assertFalse(Question.all_objects.filter(form_section__form=form).exclude(status="draft").exists())
        self.assertEqual(sat_runner.forms(), [])
        self.assertFalse(Question.objects.filter(in_practice_pool(), form_section__form=form).exists())
        u = make_user("draft@example.com")
        with self.assertRaisesMessage(Exception, "doesn't exist"):
            sat_runner.start(u, "S99")
        # Even moved into the practice bank, a draft form's questions stay out of practice.
        PracticeForm.objects.filter(pk=form.pk).update(usage="practice")
        self.assertFalse(Question.objects.filter(in_practice_pool(), form_section__form=form).exists())

    def test_stale_questions_are_archived_and_console_edits_kept(self):
        load_s99()
        fs = PracticeFormSection.objects.get(form__code="S99", section__slug="sat-math")
        q = Question.objects.get(source_id="s99-m1-01")
        extra = Question.all_objects.create(skill=q.skill, slug="s99-m1-99", source_id="s99-m1-99", prompt="x", choices=["a"], answer=0,
                                            explanation="x", form_section=fs, form_module=q.form_module, num=99)
        Question.all_objects.filter(source_id="s99-m1-03").update(console_edited=True, explanation="Edited in the console.")
        r = load_s99(force=True)
        extra.refresh_from_db()
        self.assertTrue(extra.archived)
        self.assertEqual(Question.all_objects.get(source_id="s99-m1-03").explanation, "Edited in the console.")
        self.assertIn("s99-m1-03: edited in the console, left unchanged", r["warnings"])

    def test_changed_tables_get_a_new_version(self):
        load_s99()
        with tempfile.TemporaryDirectory() as tmp:
            folder = sample.write(tmp, status="published")
            scoring = json.loads((folder / "scoring.json").read_text())
            scoring["sections"]["math"]["raw_to_scale"]["easier"][1] = 220
            (folder / "scoring.json").write_text(json.dumps(scoring))
            self.assertEqual(sat_forms.import_forms(form="S99", root=tmp, fixture=True)["loaded"], ["S99"])
        tables = ScoreTable.objects.filter(form_section__form__code="S99", form_section__section__slug="sat-math")
        self.assertEqual(sorted(tables.values_list("version", "is_active")), [(1, False), (2, True)])

    def test_an_invalid_form_loads_nothing(self):
        r = sat_forms.import_forms(root=Path(sample.FIXTURE).parent, fixture=True)  # the two-question fixture
        self.assertTrue(r["errors"]["S99"])
        self.assertIn("a module has 27", "\n".join(r["errors"]["S99"]))
        self.assertFalse(PracticeForm.objects.filter(code="S99").exists())

    def test_command(self):
        call_command("load_sat_forms", verbosity=0)  # the real forms folder (no S## forms yet) loads cleanly
        with self.assertRaises(CommandError):
            call_command("load_sat_forms", sample=True)  # DEBUG is off in tests
        with override_settings(DEBUG=True):
            call_command("load_sat_forms", sample=True, stdout=open("/dev/null", "w"))
        self.assertEqual(PracticeForm.objects.get(code="S99").status, "published")
        with self.assertRaises(CommandError):
            call_command("load_sat_forms", form="S07")


class Sitting:
    """Drives one sitting through the API like the browser does."""

    def __init__(self, test, pk):
        self.t, self.pk = test, pk

    def state(self):
        r = self.t.client.get(f"{BASE}{self.pk}/")
        self.t.assertEqual(r.status_code, 200, r.content)
        return r.json()

    def begin(self):
        r = self.t.client.post(f"{BASE}{self.pk}/begin/")
        self.t.assertEqual(r.status_code, 200, r.content)
        return r.json()

    def answer(self, q, value, **extra):
        body = {"question": q["id"], **({"text": value} if q["spr"] else {"choice": value}), "time_ms": 30_000, **extra}
        return self.t.client.put(f"{BASE}{self.pk}/answer/", body, content_type="application/json")

    def answer_all(self, right, wrong=0):
        """Answer `right` questions right, the next `wrong` wrong, and leave the rest blank."""
        s = self.state()
        for i, q in enumerate(s["questions"]):
            if i >= right + wrong:
                break
            key = Question.objects.get(pk=q["id"])
            if q["spr"]:
                value = key.spr_answers[0] if i < right else "999"
            else:
                value = key.answer if i < right else (key.answer + 1) % 4
            r = self.answer(q, value)
            self.t.assertEqual(r.status_code, 200, r.content)

    def submit(self, module=None):
        module = module or self.state()["module"]["code"]
        r = self.t.client.post(f"{BASE}{self.pk}/submit-module/", {"module": module}, content_type="application/json")
        self.t.assertEqual(r.status_code, 200, r.content)
        return r.json()

    def results(self):
        return self.t.client.get(f"{BASE}{self.pk}/results/")


class RunnerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        load_s99()
        cls.tables = {fs.section.slug: ScoreTable.objects.get(form_section=fs, is_active=True).raw_to_scale
                      for fs in PracticeFormSection.objects.filter(form__code="S99").select_related("section")}

    def setUp(self):
        self.user = make_user("sat-runner@example.com")
        sat_student(self.user)
        self.client.force_login(self.user)

    def start(self, section=None, expect=201):
        r = self.client.post(f"{BASE}start/", {"form": "S99", **({"section": section} if section else {})}, content_type="application/json")
        self.assertEqual(r.status_code, expect, r.content)
        return Sitting(self, r.json()["id"]) if r.status_code in (200, 201) else r

    def test_catalog(self):
        r = self.client.get(BASE).json()
        self.assertEqual([f["code"] for f in r["forms"]], ["S99"])
        rw, math = r["forms"][0]["sections"]
        self.assertEqual((rw["key"], rw["minutes"], rw["questions"]), ("reading_writing", 64, 54))
        self.assertEqual((math["key"], math["minutes"], math["questions"]), ("math", 70, 44))
        self.assertIn("can_start_full", r["access"])

    def test_full_length_adaptive_flow_and_score(self):
        s = self.start()
        intro = s.state()
        self.assertEqual((intro["phase"], intro["module"]["code"], intro["started"], intro["questions"]), ("module", "RW1", False, []))
        self.assertEqual((intro["module"]["minutes"], intro["question_count"], intro["calculator"]), (32, 27, False))
        self.assertEqual([(x["section"], x["module"]) for x in intro["steps"]],
                         [("reading_writing", 1), ("reading_writing", 2), ("math", 1), ("math", 2)])
        running = s.begin()
        self.assertEqual((len(running["questions"]), running["remaining_seconds"] > 1900), (27, True))
        self.assertNotIn("answer", running["questions"][0])  # no key before grading
        s.answer_all(right=20, wrong=3)
        nxt = s.submit()
        self.assertEqual((nxt["module"]["code"], nxt["started"]), ("RW2H", False))  # 20 >= 15: the harder module 2
        s.begin()
        s.answer_all(right=10)
        m1 = s.submit()
        self.assertEqual((m1["module"]["code"], m1["section"]["key"], m1["after_break"], m1["calculator"]), ("M1", "math", True, True))
        s.begin()
        s.answer_all(right=5)
        self.assertEqual(s.submit()["module"]["code"], "M2E")  # 5 < 12: the easier module 2
        s.begin()
        s.answer_all(right=4)
        self.assertEqual(s.submit()["phase"], "done")

        r = s.results().json()
        rw = self.tables["sat-rw"]["harder"][30]
        math = self.tables["sat-math"]["easier"][9]
        self.assertEqual([(x["key"], x["raw"], x["scale"], x["tier"]) for x in r["sections"]],
                         [("reading_writing", 30, rw, "harder"), ("math", 9, math, "easier")])
        self.assertEqual((r["total_score"], r["correct"], r["total"], r["estimated"]), (rw + math, 39, 98, True))
        self.assertEqual(len(r["review"]), 98)
        first = r["review"][0]
        self.assertTrue(first["explanation"] and first["correct"] and first["time_ms"] == 30_000)
        self.assertEqual(r["sections"][0]["pace_seconds"], round(64 * 60 / 54))
        self.assertTrue(r["skills_missed"])
        a = Attempt.objects.get(pk=s.pk)
        self.assertEqual((a.status, a.served_modules), ("submitted", ["RW1", "RW2H", "M1", "M2E"]))
        self.assertEqual(Answer.objects.filter(attempt=a, correct=True).count(), 39)

    def test_routing_threshold_is_at_least(self):
        s = self.start("math")
        s.begin()
        s.answer_all(right=12)
        self.assertEqual(s.submit()["module"]["code"], "M2H")
        s2 = self.start("reading_writing")
        s2.begin()
        s2.answer_all(right=14, wrong=13)
        self.assertEqual(s2.submit()["module"]["code"], "RW2E")

    def test_section_test_scores_one_section(self):
        s = self.start("math")
        self.assertEqual(s.state()["steps"], [
            {"section": "math", "name": "Math", "module": 1, "done": False, "current": True},
            {"section": "math", "name": "Math", "module": 2, "done": False, "current": False}])
        for _ in range(2):
            s.begin()
            s.submit()
        r = s.results().json()
        self.assertEqual((r["kind"], r["total_score"], [x["key"] for x in r["sections"]]), ("section", None, ["math"]))
        self.assertEqual(r["sections"][0]["scale"], self.tables["sat-math"]["easier"][0])
        self.assertEqual(r["sections"][0]["scale"], 200)

    def test_student_produced_responses(self):
        s = self.start("math")
        qs = s.begin()["questions"]
        spr = next(q for q in qs if q["spr"] and Question.objects.get(pk=q["id"]).spr_answers == ["15"])
        self.assertEqual((spr["choices"], spr["letters"]), ([], list("ABCD")))
        # Bluebook's box: 5 characters, or 6 with a minus sign.
        for ok, code in (("12345", 200), ("-12345", 200), ("123456", 400), ("-123456", 400), ("17.5x", 400)):
            self.assertEqual(s.answer(spr, ok).status_code, code, ok)
        self.assertEqual(s.answer(spr, "30/2").status_code, 200)  # compared as a number
        self.assertEqual(s.state()["questions"][qs.index(spr)]["text"], "30/2")
        r = self.client.put(f"{BASE}{s.pk}/answer/", {"question": spr["id"], "choice": 1}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        mcq = next(q for q in qs if not q["spr"])
        self.assertEqual(self.client.put(f"{BASE}{s.pk}/answer/", {"question": mcq["id"], "text": "3"}, content_type="application/json").status_code, 400)
        wrong = next(q for q in qs if q["spr"] and q["id"] != spr["id"])
        s.answer(wrong, "9")
        s.submit()
        self.assertTrue(Answer.objects.get(attempt_id=s.pk, question_id=spr["id"]).correct)
        self.assertFalse(Answer.objects.get(attempt_id=s.pk, question_id=wrong["id"]).correct)
        s.begin()
        s.submit()
        review = {m["id"]: m for m in s.results().json()["review"]}
        self.assertEqual((review[spr["id"]]["text"], review[spr["id"]]["spr_answers"], review[spr["id"]]["correct"]), ("30/2", ["15"], True))
        self.assertEqual(review[wrong["id"]]["trap"] is not None, Question.objects.get(pk=wrong["id"]).distractors.get("9") is not None)

    def test_resume_keeps_the_clock(self):
        s = self.start()
        s.begin()
        a = Attempt.objects.get(pk=s.pk)
        Attempt.objects.filter(pk=a.pk).update(module_started_at=a.module_started_at - __import__("datetime").timedelta(minutes=10))
        again = self.start(expect=200)
        self.assertEqual(again.pk, s.pk)
        left = s.state()["remaining_seconds"]
        self.assertTrue(22 * 60 - 5 <= left <= 22 * 60, left)
        s.begin()  # pressing Start again doesn't reset it
        self.assertLessEqual(s.state()["remaining_seconds"], left)

    def test_time_up_submits_the_module(self):
        s = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0], Question.objects.get(pk=qs[0]["id"]).answer)
        sat_runner.expire_open_module(Attempt.objects.get(pk=s.pk))
        r = s.answer(qs[1], 0)
        self.assertEqual(r.status_code, 400)
        state = s.state()
        self.assertEqual((state["module"]["code"], state["started"]), ("RW2E", False))
        a = Attempt.objects.get(pk=s.pk)
        self.assertEqual((a.results["timed_out"], a.results["modules"]["RW1"]["raw"]), (["RW1"], 1))
        # A late submit for the module the server already closed changes nothing.
        self.assertEqual(s.submit("RW1")["module"]["code"], "RW2E")

    def test_extended_time(self):
        self.client.post("/api/auth/prefs/", {"extended_time": True}, content_type="application/json")
        s = self.start()
        state = s.state()
        self.assertEqual((state["extended_time"], state["module"]["minutes"], state["remaining_seconds"]), (True, 48, 48 * 60))
        self.assertEqual(self.client.get(BASE).json()["forms"][0]["sections"][0]["minutes"], 96)

    def test_tools(self):
        s = self.start()
        state = s.begin()
        q = state["questions"][0]
        r = self.client.put(f"{BASE}{s.pk}/tools/", {"tool": "eliminated", "question": q["id"], "choices": [1, 2]}, content_type="application/json")
        self.assertEqual(r.json()["tools"]["eliminated"], {str(q["id"]): [1, 2]})
        ref = q["passage_ref"]
        r = self.client.put(f"{BASE}{s.pk}/tools/", {"tool": "highlights", "passage": ref, "ranges": [[0, 0, 5]]}, content_type="application/json")
        self.assertEqual(r.json()["tools"]["highlights"], {ref: [[0, 0, 5]]})
        self.assertEqual(s.state()["tools"]["highlights"], {ref: [[0, 0, 5]]})
        r = self.client.put(f"{BASE}{s.pk}/answer/", {"question": q["id"], "choice": 0, "flagged": True}, content_type="application/json")
        self.assertTrue(s.state()["questions"][0]["flagged"])
        # The calculator is for Math only.
        r = self.client.put(f"{BASE}{s.pk}/graph/", {"question": q["id"], "graph": {"version": 1}}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        m = self.start("math")
        mq = m.begin()["questions"][0]
        r = self.client.put(f"{BASE}{m.pk}/graph/", {"question": mq["id"], "graph": {"version": 11}}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(m.state()["questions"][0]["graph"], {"version": 11})

    def test_no_questions_before_start_and_no_answers_into_other_modules(self):
        s = self.start()
        other = Question.objects.get(source_id="s99-rw2h-01")
        self.assertEqual(self.client.put(f"{BASE}{s.pk}/answer/", {"question": other.id, "choice": 0}, content_type="application/json").status_code, 400)
        s.begin()
        self.assertEqual(self.client.put(f"{BASE}{s.pk}/answer/", {"question": other.id, "choice": 0}, content_type="application/json").status_code, 400)
        self.assertEqual(s.results().status_code, 409)

    def test_other_students_and_act_endpoints_cannot_open_it(self):
        s = self.start()
        self.assertEqual(self.client.get(f"/api/learning/act-tests/{s.pk}/").status_code, 404)
        other = make_user("other-sat@example.com")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"{BASE}{s.pk}/").status_code, 404)

    def test_assessments_list_sat_tests_for_sat_students(self):
        rows = self.client.get("/api/learning/assessments/").json()["rows"]
        self.assertIn("sat-full-new", [r["key"] for r in rows])
        s = self.start("math")
        rows = self.client.get("/api/learning/assessments/").json()["rows"]
        mine = next(r for r in rows if r["key"] == f"sat-{s.pk}")
        self.assertEqual((mine["status"], mine["to"], mine["type"]), ("progress", f"/app/sat-test/{s.pk}", "Section test"))
        act = make_user("act-only@example.com")
        StudyProfile.objects.update_or_create(user=act, defaults={"exam": StudyProfile.Goal.ACT})
        self.client.force_login(act)
        keys = [r["key"] for r in self.client.get("/api/learning/assessments/").json()["rows"]]
        self.assertNotIn("sat-full-new", keys)

    def test_expire_endpoint_is_debug_only(self):
        s = self.start()
        self.assertEqual(self.client.post(f"{BASE}{s.pk}/expire/").status_code, 404)


class SatGradedHookTests(TransactionTestCase):
    def setUp(self):
        load_content()
        load_s99()
        self.user = make_user("sat-hook@example.com")
        StudyProfile.objects.get_or_create(user=self.user)

    def test_finish_records_test_complete(self):
        attempt, _ = sat_runner.start(self.user, "S99", "reading_writing")
        calls = []
        with patch("learning.hooks.apps.is_installed", return_value=True), \
                patch("learning.hooks._apply_knowledge", side_effect=lambda a: calls.append(("k", a.pk))), \
                patch("learning.hooks.track", side_effect=lambda n, u, p=None: calls.append((n, p))):
            for _ in range(2):
                attempt = sat_runner.begin(attempt)
                attempt = sat_runner.submit_module(attempt, attempt.current_module)
        self.assertEqual(calls[0], ("k", attempt.pk))
        name, props = calls[1]
        self.assertEqual(name, "test_complete")
        self.assertEqual((props["exam"], props["form"], props["kind"], props["total"], props["reading_writing"], props["reading_writing_tier"]),
                         ("sat", "S99", "section", None, 200, "easier"))
