"""Tests for solutions_check.py: each test breaks one rule in a temp copy of a real lesson and its solutions.

Stdlib only:  python3 -I backend/learning/content/course_drafts/test_solutions_check.py
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import solutions_check as sc  # noqa: E402

LESSON = "ACT-ENG-U90/ACT-ENG-U90-S01.json"
SOL = "ACT-ENG-U90/solutions/ACT-ENG-U90-S01.json"


class SolutionsCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for rel in (LESSON, SOL):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(HERE / rel, self.tmp / rel)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def load(self, rel=SOL):
        return json.loads((self.tmp / rel).read_text(encoding="utf-8"))

    def save(self, data, rel=SOL):
        (self.tmp / rel).write_text(json.dumps(data), encoding="utf-8")

    def run_check(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sc.main(["--root", str(self.tmp)])
        return code, out.getvalue()

    def assertFails(self, needle):
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def test_real_files_pass(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sc.main(["--root", str(HERE)])
        self.assertEqual(code, 0, out.getvalue())

    def test_copy_passes(self):
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("ACT-ENG-U90", out)

    def test_bad_json(self):
        (self.tmp / SOL).write_text("{", encoding="utf-8")
        self.assertFails("can't read")

    def test_missing_question(self):
        s = self.load()
        s["questions"].pop()
        self.save(s)
        self.assertFails("questions don't match the lesson")

    def test_stale_key(self):
        lesson = self.load(LESSON)
        q = next(q for q in lesson["questions"] if q["kind"] == "mcq")
        q["answer"] = (q["answer"] + 1) % len(q["choices"])
        self.save(lesson, LESSON)
        self.assertFails("is not the lesson's current key")

    def test_agree_needs_matching_answers(self):
        s = self.load()
        lesson = self.load(LESSON)
        i = next(i for i, q in enumerate(lesson["questions"]) if q["kind"] == "mcq")
        q = s["questions"][i]
        q["solver_b"]["answer"] = (q["key"] + 1) % len(lesson["questions"][i]["choices"])
        q["agree"] = True
        self.save(s)
        self.assertFails("agree is true but")

    def test_disagreement_needs_notes(self):
        s = self.load()
        s["questions"][0]["agree"] = False
        s["questions"][0]["notes"] = ""
        self.save(s)
        self.assertFails("needs notes")

    def test_wrong_lesson_slug(self):
        s = self.load()
        s["lesson_slug"] = "something-else"
        self.save(s)
        self.assertFails("lesson_slug")

    def test_identical_work_is_counted(self):
        s = self.load()
        s["questions"][0]["solver_b"]["work"] = s["questions"][0]["solver_a"]["work"]
        s["questions"][1]["solver_b"]["work"] = s["questions"][1]["solver_a"]["work"] + " Extra reasoning."
        self.save(s)
        c = sc.Check(self.tmp)
        c.run()
        self.assertEqual(c.summary["ACT-ENG-U90"][3], 1 + sum(
            q["solver_a"]["work"] == q["solver_b"]["work"] for q in s["questions"][2:]))

    def _disagree(self):
        s = self.load()
        s["questions"][0]["agree"] = False
        s["questions"][0]["notes"] = "Solver B slipped."
        return s

    def test_resolved_disagreement_passes_and_counts(self):
        s = self._disagree()
        s["questions"][0]["resolved"] = {"by": "reviewer", "note": "The key is right."}
        self.save(s)
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("1 disagreed, 1 resolved", out)

    def test_resolved_needs_a_note(self):
        s = self._disagree()
        s["questions"][0]["resolved"] = {"by": "reviewer", "note": "  "}
        self.save(s)
        self.assertFails("resolved must be")

    def test_resolved_only_on_disagreements(self):
        s = self.load()
        s["questions"][0]["resolved"] = {"by": "reviewer", "note": "x"}
        self.save(s)
        self.assertFails("only for disagreements")

    def test_unknown_field_fails(self):
        s = self.load()
        s["questions"][0]["extra"] = 1
        self.save(s)
        self.assertFails("fields must be")

    def test_spr_numeric_match(self):
        self.assertTrue(sc.matches("spr", "0.5", ["1/2"]))
        self.assertFalse(sc.matches("spr", "2", ["20"]))

    def test_highlight_accepts_any_key_sentence(self):
        self.assertTrue(sc.matches("highlight", {"sentences": [6]}, {"sentences": [6, 7]}))
        self.assertFalse(sc.matches("highlight", {"sentences": [5]}, {"sentences": [6, 7]}))
        self.assertFalse(sc.matches("highlight", {"sentences": []}, {"sentences": [6]}))


if __name__ == "__main__":
    unittest.main()
