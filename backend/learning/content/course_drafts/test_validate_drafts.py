"""Corruption tests for validate_drafts.py: each test breaks one rule in a temp copy of a real draft.

Stdlib only:  python3 -I backend/learning/content/course_drafts/test_validate_drafts.py
"""
import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_drafts as vd  # noqa: E402

REF = "ACT-ENG-U90/ACT-ENG-U90-S01.json"
PLAYBOOK = "BOTH-MATH-U00/BOTH-MATH-U00-S02.json"
FAKE_ACT_CODE = "fake_act_only_code"


class DraftCorruption(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for rel in (REF, PLAYBOOK):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, self.tmp / rel)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def load(self, rel=REF):
        return json.loads((self.tmp / rel).read_text(encoding="utf-8"))

    def save(self, lesson, rel=REF):
        (self.tmp / rel).write_text(json.dumps(lesson, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def errors(self):
        d = vd.Drafts(self.tmp)
        d.run()
        return d.errors

    def assertCaught(self, *needles):
        errs = "\n".join(self.errors())
        for n in needles:
            self.assertIn(n, errs)

    def run_with_fake_act_code(self):
        """Run the checks with an extra trap code listed only on an ACT-MATH skill, so these tests don't depend on
        which real codes happen to be ACT-only in traps.csv."""
        real = vd.Drafts.load_refs

        def load_refs(d):
            real(d)
            act = next(s for s, r in d.skills.items()
                       if r["test"] == "ACT" and r["section"] == "MATH" and not vd.is_strategy(r["unit_id"]))
            d.traps.add(FAKE_ACT_CODE)
            d.trap_skills[FAKE_ACT_CODE] = {act}

        return mock.patch.object(vd.Drafts, "load_refs", load_refs)

    def first(self, lesson, kind):
        return next(q for q in lesson["questions"] if q["kind"] == kind)

    def test_baseline_passes(self):
        self.assertEqual(self.errors(), [])

    def test_status_must_be_draft(self):
        l = self.load()
        l["status"] = "published"
        self.save(l)
        self.assertCaught("status must be draft")

    def test_unknown_lesson_field(self):
        l = self.load()
        l["sumary"] = "x"
        self.save(l)
        self.assertCaught("unknown field 'sumary'")

    def test_unknown_skill(self):
        l = self.load()
        l["skill_ids"] = ["ACT-ENG-U90-S77"]
        self.save(l)
        self.assertCaught("skill_ids must list course-map skill IDs")

    def test_wrong_slug(self):
        l = self.load()
        l["slug"] = "something-else"
        self.save(l)
        self.assertCaught("slug must be the course map's lesson_slug")

    def test_question_difficulty_range(self):
        l = self.load()
        self.first(l, "mcq")["difficulty"] = 7
        self.save(l)
        self.assertCaught("difficulty must be a whole number 1 to 5")

    def test_trap_code_on_right_answer(self):
        l = self.load()
        q = next(q for q in l["questions"] if q["kind"] == "mcq" and q.get("trap_codes"))
        q["trap_codes"][str(q["answer"])] = next(iter(q["trap_codes"].values()))
        self.save(l)
        self.assertCaught("trap_codes names choices that aren't wrong answers")

    def test_unknown_trap_code(self):
        l = self.load()
        q = next(q for q in l["questions"] if q["kind"] == "mcq" and q.get("trap_codes"))
        k = next(iter(q["trap_codes"]))
        q["trap_codes"][k] = "made_up_trap"
        self.save(l)
        self.assertCaught("unknown trap code 'made_up_trap'")

    def test_duplicate_question_slug(self):
        l = self.load()
        dup = copy.deepcopy(l["questions"][0])
        l["questions"].append(dup)
        self.save(l)
        self.assertCaught("is used twice")

    def test_em_dash(self):
        l = self.load()
        l["title"] = l["title"] + " — basics"
        self.save(l)
        self.assertCaught("contains an em dash")

    def test_en_dash_and_double_hyphen(self):
        l = self.load()
        l["title"] = l["title"] + " \u2013 basics"
        l["questions"][0]["explanation"] += " A--B"
        self.save(l)
        self.assertCaught("contains an en dash", "contains a double hyphen (--)")

    def test_dash_lesson_allows_em_dashes_only_in_test_text(self):
        l = self.load()
        sid = l["slug"]
        vd.DASH_LESSONS.add(sid)
        try:
            q = next(q for q in l["questions"] if q.get("kind") == "mcq")
            q["prompt"] += " The fog\u2014thick and gray\u2014rolled in."
            q["choices"][0] += "\u2014"
            self.save(l)
            self.assertEqual(self.errors(), [])
            q["explanation"] += " Use a dash\u2014here."
            self.save(l)
            self.assertCaught("contains an em dash")
            q["explanation"] = q["explanation"].replace("\u2014", " ")
            q["prompt"] += " A\u2013B"  # an en dash is never allowed
            self.save(l)
            self.assertCaught("contains an en dash")
            q["prompt"] = q["prompt"].replace("A\u2013B", "")
            idea = next(st for st in l["steps"] if st.get("kind") == "idea")
            idea["body"][0] += " a\u2014b"
            self.save(l)
            self.assertCaught("contains an em dash")
        finally:
            vd.DASH_LESSONS.discard(sid)

    def test_dash_lesson_rejects_dashes_outside_allowed_fields(self):
        sid = self.load()["slug"]
        vd.DASH_LESSONS.add(sid)
        try:
            def mcq(l):
                return next(q for q in l["questions"] if q.get("kind") == "mcq")

            def worked(l):
                return next(st for st in l["steps"] if st.get("kind") == "worked")

            def cheat(l):
                return next(st for st in l["steps"] if st.get("kind") == "cheatsheet")["sections"][0]["items"][0]

            l = self.load()
            worked(l)["setup"]["quote"] = "The fog\u2014thick and gray\u2014rolled in."
            self.save(l)
            self.assertEqual(self.errors(), [], "a worked-example quote may use em dashes")
            for name, edit in (
                ("worked step m", lambda l: worked(l)["steps"][0].__setitem__("m", "a\u2014b")),
                ("feedback", lambda l: mcq(l)["feedback"].__setitem__(next(iter(mcq(l)["feedback"])), "a\u2014b")),
                ("cheat sheet", lambda l: cheat(l).__setitem__("d", "a\u2014b")),
                ("flashcard", lambda l: l["flashcards"][0].__setitem__("back", "a\u2014b")),
            ):
                with self.subTest(name):
                    l = self.load()
                    edit(l)
                    self.save(l)
                    self.assertCaught("contains an em dash")
            l = self.load()
            mcq(l)["choices"][0] += " a--b"
            self.save(l)
            self.assertCaught("contains a double hyphen (--)")
        finally:
            vd.DASH_LESSONS.discard(sid)

    def test_dash_allowlist_keys_off_the_slug(self):
        l = self.load()
        vd.DASH_LESSONS.add(l["skill_ids"][0])  # a skill ID alone must not open the allowlist
        try:
            next(q for q in l["questions"] if q.get("kind") == "mcq")["prompt"] += " a\u2014b"
            self.save(l)
            self.assertCaught("contains an em dash")
        finally:
            vd.DASH_LESSONS.discard(l["skill_ids"][0])

    def test_em_dash_fails_outside_dash_lessons(self):
        l = self.load()
        next(q for q in l["questions"] if q.get("kind") == "mcq")["prompt"] += " a\u2014b"
        self.save(l)
        self.assertCaught("contains an em dash")

    def test_key_balance_per_unit(self):
        d = vd.Drafts(self.tmp)
        d.errors, d.keys = [], {"ACT-ENG-U90": list("AAAAAABC"), "ACT-ENG-U99": list("AAAAA")}
        d.check_key_balance()
        errs = "\n".join(d.errors)
        self.assertIn("ACT-ENG-U90: A is the key for 75% of 8", errs)
        self.assertIn("ACT-ENG-U90: D is the key for 0%", errs)
        self.assertNotIn("ACT-ENG-U99", errs)  # under 8 keys: not checked yet

    def test_key_balance_ok(self):
        d = vd.Drafts(self.tmp)
        d.errors, d.keys = [], {"ACT-ENG-U90": list("ABCDABCD")}
        d.check_key_balance()
        self.assertEqual(d.errors, [])

    def test_template_order(self):
        l = self.load()
        steps = l["steps"]
        i = next(i for i, s in enumerate(steps) if s.get("kind") == "cheatsheet")
        steps.insert(1, steps.pop(i))
        self.save(l)
        self.assertCaught("steps out of template order")

    def test_video_minutes_match_manifest(self):
        l = self.load()
        v = next(s for s in l["steps"] if s.get("kind") == "video")
        v["minutes"] = 99
        self.save(l)
        self.assertCaught("minutes must be the manifest's target_minutes")

    def test_missing_video_step(self):
        l = self.load()
        l["steps"] = [s for s in l["steps"] if s.get("kind") != "video"]
        self.save(l)
        self.assertCaught("missing video steps")

    def test_playbook_needs_desmos_step(self):
        l = self.load(PLAYBOOK)
        l["steps"] = [s for s in l["steps"] if s.get("kind") != "desmos"]
        self.save(l, PLAYBOOK)
        self.assertCaught("Desmos Playbook lessons need a desmos step")

    def test_desmos_viewport(self):
        l = self.load(PLAYBOOK)
        st = next(s for s in l["steps"] if s.get("kind") == "desmos")
        st["viewport"] = {"xmin": 5, "xmax": -5, "ymin": 0, "ymax": 1}
        self.save(l, PLAYBOOK)
        self.assertCaught("desmos viewport needs numbers")

    def test_wrong_folder(self):
        src = self.tmp / REF
        dst = self.tmp / "ACT-ENG-U99" / Path(REF).name
        dst.parent.mkdir(exist_ok=True)
        src.rename(dst)
        self.assertCaught("belongs in course_drafts/ACT-ENG-U90/")

    # trap codes from another section: a warning with lesson, question, choice and code; the run still passes
    def test_wrong_test_code_warns_and_still_passes(self):
        l = self.load(PLAYBOOK)
        q = next(q for q in l["questions"] if q["kind"] == "mcq" and q.get("trap_codes"))
        k = next(iter(q["trap_codes"]))
        q["trap_codes"][k] = FAKE_ACT_CODE  # listed only on an ACT-MATH skill; the playbook is a BOTH lesson
        self.save(l, PLAYBOOK)
        d = vd.Drafts(self.tmp)
        with self.run_with_fake_act_code():
            d.run()
        self.assertEqual(d.errors, [])
        self.assertTrue(any(f"question {q['slug']} choice {k}: trap code {FAKE_ACT_CODE!r}" in w and PLAYBOOK in w
                            for w in d.warnings), d.warnings)

    def test_key_trap_warns(self):
        l = self.load(PLAYBOOK)
        q = next(q for q in l["questions"] if isinstance(q.get("key"), dict) and q["key"].get("trap"))
        q["key"]["trap"] = FAKE_ACT_CODE
        self.save(l, PLAYBOOK)
        d = vd.Drafts(self.tmp)
        with self.run_with_fake_act_code():
            d.run()
        self.assertEqual(d.errors, [])
        self.assertTrue(any(f"question {q['slug']} choice key: trap code {FAKE_ACT_CODE!r}" in w for w in d.warnings),
                        d.warnings)

    def test_trap_step_warns(self):
        l = self.load(PLAYBOOK)
        i, st = next((i, st) for i, st in enumerate(l["steps"], 1) if st.get("kind") == "trap")
        st["code"] = FAKE_ACT_CODE
        self.save(l, PLAYBOOK)
        d = vd.Drafts(self.tmp)
        with self.run_with_fake_act_code():
            d.run()
        self.assertEqual(d.errors, [])
        self.assertTrue(any(f"step {i} (trap): trap code {FAKE_ACT_CODE!r}" in w for w in d.warnings), d.warnings)

    def test_main_exits_0_with_warnings(self):
        l = self.load(PLAYBOOK)
        q = next(q for q in l["questions"] if q["kind"] == "mcq" and q.get("trap_codes"))
        q["trap_codes"][next(iter(q["trap_codes"]))] = FAKE_ACT_CODE
        self.save(l, PLAYBOOK)
        out = io.StringIO()
        with self.run_with_fake_act_code(), contextlib.redirect_stdout(out):
            code = vd.main(["--root", str(self.tmp)])
        self.assertEqual(code, 0)
        self.assertIn("Warning: trap codes from another section", out.getvalue())


class TrapSection(unittest.TestCase):
    """A trap code must fit the lesson's section: its traps.csv row lists the skill, or a skill of the same section
    on a compatible test. Reported as a warning for now (exit 0)."""

    @classmethod
    def setUpClass(cls):
        cls.d = vd.Drafts(HERE)
        cls.d.load_refs()
        by = {}
        for sid, r in cls.d.skills.items():
            by.setdefault((r["test"], r["section"], vd.is_strategy(r["unit_id"])), []).append(sid)
        cls.both_math, cls.other_both_math = by[("BOTH", "MATH", False)][:2]
        cls.act_math = by[("ACT", "MATH", False)][0]
        cls.both_read = by[("BOTH", "READ", False)][0]
        cls.strategy_eng = by[("ACT", "ENG", True)][0]

    def setUp(self):
        self.saved = self.d.trap_skills
        self.d.trap_skills = {"math_code": {self.both_math}, "read_code": {self.both_read}, "act_code": {self.act_math}}
        self.d.warnings = []

    def tearDown(self):
        self.d.trap_skills = self.saved

    def test_listed_skill_fits(self):
        self.assertTrue(self.d.trap_fits("math_code", self.both_math))

    def test_same_section_other_skill_fits(self):
        self.assertTrue(self.d.trap_fits("math_code", self.other_both_math))
        self.assertTrue(self.d.trap_fits("math_code", self.act_math))  # a BOTH skill covers ACT

    def test_other_section_does_not_fit(self):
        self.assertFalse(self.d.trap_fits("read_code", self.both_math))
        self.d.check_trap_section("L.json question q choice 2", "read_code", self.both_math)
        self.assertEqual(len(self.d.warnings), 1)
        w = self.d.warnings[0]
        for part in ("L.json question q choice 2", "'read_code'", "BOTH-READ", f"not BOTH-MATH ({self.both_math})"):
            self.assertIn(part, w)

    def test_act_only_code_on_a_both_skill_does_not_fit(self):
        self.assertFalse(self.d.trap_fits("act_code", self.both_math))

    def test_strategy_units_may_mix_sections_but_not_tests(self):
        self.assertTrue(self.d.trap_fits("math_code", self.strategy_eng))
        self.d.trap_skills["sat_code"] = {s for s, r in self.d.skills.items() if r["test"] == "SAT"}
        self.assertTrue(self.d.trap_skills["sat_code"], "the course map has no SAT skills")
        self.assertFalse(self.d.trap_fits("sat_code", self.strategy_eng))

    def test_unknown_codes_are_left_to_the_unknown_code_error(self):
        self.assertTrue(self.d.trap_fits("made_up_trap", self.both_math))


class RealDrafts(unittest.TestCase):
    """The checked-in drafts pass: runs validate_drafts.py's checks inside the Django suite, so CI covers it."""

    def test_checked_in_drafts_pass(self):
        d = vd.Drafts()
        files = d.run()
        self.assertTrue(files, "no draft lessons found")
        self.assertEqual(d.errors, [], "\n".join(d.errors[:20]))


if __name__ == "__main__":
    unittest.main()
