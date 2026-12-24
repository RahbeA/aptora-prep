"""Regression tests for check_originality.py: planted copies must be caught.  python3 -I content/videos/test_check_originality.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_originality as co  # noqa: E402

# corpus sentences written the way the repo's banks write them (words around the math, unicode signs)
CORPUS = """Solve 3(x − 4) = 2x + 5 for x.
Which of the following is equivalent to x² − 5x − 24?
What is the solution set of −5x + 7 ≥ −18?
Simplify (4x² − 2x − 4) − (x² + 2x + 8).
The graph of y = x² − 4x + 7 is shown.
The circle x² + y² − 6x + 4y = 12 has radius r.
A rectangle has area x² + 9x + 20 square feet.
What is the sum of the solutions of |2x − 8| = 12?
Simplify: (3x²)³ = 27x⁶.
Solve |2k + 5| = 9 for k.
Solve √(m + 42) = m.
Let g(t) = (t − 4)(t + 2).
Solve 5(p − 2) = 4p + 5."""

PLANTS = [
    ("Solve 3(x - 4) = 2x + 5. What is x?", "3(x-4)=2x+5"),
    ("Factor x^2 - 5x - 24 completely.", "x^2-5x-24"),
    ("Which values satisfy -5x + 7 >= -18?", "-5x+7>=-18"),
    ("Simplify (4x^2 - 2x - 4) - (x^2 + 2x + 8) now.", "(4x^2-2x-4)-(x^2+2x+8)"),
    ("Graph y = x^2 - 4x + 7 in Desmos.", "y=x^2-4x+7"),
    ("Find the radius of x^2 + y^2 - 6x + 4y = 12.", "x^2+y^2-6x+4y=12"),
    ("Its area is x^2 + 9x + 20.", "x^2+9x+20"),
    ("Solve |2x - 8| = 12 with two cases.", "abs(2x-8)=12"),
    ("Solve abs(2x - 8) = 12 in Desmos.", "abs(2x-8)=12"),
    ("The result is (3x^2)^3 = 27x^6 here.", "(3x^2)^3=27x^6"),
]


class Plants(unittest.TestCase):
    def setUp(self):
        self.c_math = co.corpus_math(CORPUS)

    def test_every_plant_is_caught(self):
        for text, expr in PLANTS:
            with self.subTest(expr=expr):
                found = co.equations(text)
                self.assertIn(expr, found)
                self.assertTrue(co.in_corpus(expr, self.c_math), f"{expr} not found in the corpus math")

    def test_words_do_not_glue_onto_math(self):
        self.assertNotIn("equivalent", self.c_math)
        self.assertIn(co.SEP + "x^2-5x-24", self.c_math)

    def test_whole_terms_only(self):
        self.assertFalse(co.in_corpus("x^2-5x-2", self.c_math))
        self.assertFalse(co.in_corpus("x^2+9x+2", self.c_math))

    def test_new_math_is_not_flagged(self):
        for text in ("Solve 3(x - 5) = 2x + 9.", "Graph y = x^2 - 6x + 11."):
            for e in co.equations(text):
                self.assertFalse(co.in_corpus(e, self.c_math), e)

    def test_table_cells_are_not_absolute_values(self):
        for e in co.equations("| x | 0 | 1 |\n| f(x) | 2x + 3 | 5 |"):
            self.assertNotIn("abs", e)

    def test_real_corpus_decodes_python_line_breaks(self):
        c_math = co.corpus_math(co.corpus_text())
        # practice.py writes "4x \u2212 3y = 5\\n2x + 6y = 10"; the \\n must not glue an n onto 2x
        self.assertTrue(co.in_corpus("2x+6y=10", c_math))
        self.assertFalse(co.in_corpus("n2x+6y=10", c_math))

    def test_deep_catches_rearranged_and_renamed_copies(self):
        c = co.corpus_canon(CORPUS)
        for text in ("Find the radius of x^2 - 6x + y^2 + 4y = 12.",   # the ACT-DX1 circle, terms reordered
                     "Find the radius of 12 = y^2 + 4y + x^2 - 6x.",    # sides swapped
                     "Its area is n^2 + 9n + 20.",                       # renamed variable
                     "Solve 2t + 5 = 3(t - 4).",                         # renamed and sides swapped
                     "Solve |5 + 2w| = 9.",                              # reordered inside absolute value bars
                     "Solve abs(5+2w)=9 in Desmos.",
                     "Solve x = sqrt(42 + x).",                          # reordered inside a root, sides swapped
                     "Let f(x) = (x + 2)(x - 4).",                       # factors swapped
                     "Solve 5(-2 + n) = 4n + 5."):                       # reordered inside a bracket
            with self.subTest(text=text):
                self.assertTrue(any(co.canon(e) in c for e in co.deep_terms(text)), text)

    def test_deep_leaves_new_math_alone(self):
        c = co.corpus_canon(CORPUS)
        for text in ("Find the radius of x^2 - 8x + y^2 + 4y = 12.", "Its area is n^2 + 9n + 18.", "f(3) = 11"):
            with self.subTest(text=text):
                self.assertFalse(any(co.canon(e) in c for e in co.deep_terms(text)), text)

    def test_deep_leaves_changed_brackets_alone(self):
        c = co.corpus_canon(CORPUS)
        for text in ("Solve |5 + 2w| = 7.", "Let f(x) = (x + 2)(x - 5).", "Solve 5(-3 + n) = 4n + 5."):
            with self.subTest(text=text):
                self.assertFalse(any(co.canon(e) in c for e in co.deep_terms(text)), text)

    def test_college_board_stem_always_fails(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "lesson.json"
            f.write_text('{"prompt": "Which choice completes the text so that it conforms to the\\nconventions '
                         'of Standard English?"}', encoding="utf-8")
            self.assertEqual(co.banned([str(f)]), [("lesson.json", co.BANNED[0])])
            self.assertEqual(co.main([str(f)]), 1)
            f.write_text('{"prompt": "Which choice correctly completes the text?"}', encoding="utf-8")
            self.assertEqual(co.banned([str(f)]), [])
            g = Path(d) / "bank.py"
            g.write_text('PROMPT = "Which choice completes the text\\nwith the most logical transition?"', encoding="utf-8")
            self.assertEqual(co.banned([str(g)]), [("bank.py", co.BANNED[1])])

    def test_banned_stem_split_across_python_literals_fails(self):
        with tempfile.TemporaryDirectory() as d:
            g = Path(d) / "bank.py"
            g.write_text('PROMPT = (\n    "Which choice completes the text so that it conforms "\n'
                         '    \'to the conventions of \' "Standard English?"\n)\n', encoding="utf-8")
            self.assertEqual(co.banned([str(g)]), [("bank.py", co.BANNED[0])])
            g.write_text('A = "Which choice completes the text with the most " \\\n    r"logical transition?"\n',
                         encoding="utf-8")
            self.assertEqual(co.banned([str(g)]), [("bank.py", co.BANNED[1])])
            g.write_text('A = "Which choice completes the text"\nB = "with the most logical transition?"\n',
                         encoding="utf-8")
            self.assertEqual(co.banned([str(g)]), [])

    def test_banned_stem_in_csv_and_txt_fails(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("items.csv", "notes.txt"):
                f = Path(d) / name
                f.write_text('id,prompt\n1,"Which choice completes the text with the most logical transition?"\n',
                             encoding="utf-8")
                self.assertEqual(co.banned([str(f)]), [(name, co.BANNED[1])])

    def test_content_tree_has_no_banned_stems(self):
        self.assertEqual(co.banned([]), [])

    def test_deep_mode_runs(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.md").write_text("Nothing to see here.\n", encoding="utf-8")
            self.assertEqual(co.main(["--deep", d]), 0)

    def test_directories_expand(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.md").write_text("Nothing to see here.\\n", encoding="utf-8")
            self.assertEqual(co.main([d]), 0)

    def test_missing_path_is_rejected(self):
        with self.assertRaises(SystemExit):
            co.main(["/no/such/folder"])


class SatForms(unittest.TestCase):
    """The SAT forms are our own content: never the corpus, and scanned by --deep."""

    def test_forms_are_not_the_corpus(self):
        fixture = co.SAT_FORMS / "fixtures/S99/math.json"
        stem = json.loads(fixture.read_text(encoding="utf-8"))["modules"][0]["items"][1]["stem"]
        self.assertNotIn(stem, co.corpus_text())

    def test_deep_scans_the_forms(self):
        seen = []
        real = co.scan
        co.scan = lambda paths, deep=False: seen.extend(paths) or []
        try:
            co.main(["--deep"])
            self.assertTrue(any(str(co.SAT_FORMS) in p and p.endswith("math.json") for p in seen))
            seen.clear()
            co.main([])
            self.assertFalse(any(str(co.SAT_FORMS) in p for p in seen))
        finally:
            co.scan = real

    DX1 = co.CORPUS / "sat/diagnostic/sat_diagnostic_dx1.json"

    def dx1(self):
        return json.loads(self.DX1.read_text(encoding="utf-8"))

    def scan_form(self, form, name="reading_writing.json", sub=""):
        with tempfile.TemporaryDirectory(dir=co.SAT_FORMS) as d:
            f = Path(d) / sub / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(form), encoding="utf-8")
            return co.scan([str(f)], deep=True)

    @staticmethod
    def form(paragraph="Fresh text about a new topic.", stem="What does the text say?", choices=("one", "two", "three", "four"),
             explanation="", source="", directions=""):
        return {"modules": [{"directions": directions,
                             "passages": [{"source": source, "paragraphs": [paragraph]}],
                             "items": [{"stem": stem, "choices": list(choices), "explanation": explanation,
                                        "passage": "S01-RW1-P01"}]}]}

    def test_a_copied_passage_stem_or_choice_still_fails(self):
        dx = self.dx1()["modules"][0]
        para = dx["passages"][0]["paragraphs"][0]
        self.assertEqual(self.scan_form(self.form()), [])
        self.assertTrue(self.scan_form(self.form(paragraph=para)))
        long_stem = next(it["stem"] for m in self.dx1()["modules"] for it in m["items"]
                         if max(map(len, co.form_segments(it["stem"]))) > 12)  # its own content, not stock wording
        self.assertTrue(self.scan_form(self.form(stem=long_stem)), long_stem)
        self.assertTrue(self.scan_form(self.form(choices=(para, "two", "three", "four"))))

    def test_boilerplate_explanations_and_solutions_are_not_compared(self):
        para = self.dx1()["modules"][0]["passages"][0]["paragraphs"][0]
        self.assertEqual(self.scan_form(self.form(explanation=para, source=para, directions=para)), [])
        self.assertEqual(self.scan_form({"questions": [{"solver_a": {"work": para}}]}, "math.json", "solutions"), [])

    def test_stock_sat_stems_are_ignored_but_their_content_is_not(self):
        for stem in ("Which choice completes the text with the most logical and precise word or phrase?",
                     "Which choice best describes the function of the second sentence in the overall structure of the text?",
                     "Which choice most effectively uses data from the table to support Okafor's conclusion?",
                     "While researching a topic, a student has taken the following notes. The student wants to explain "
                     "how tide mills work. Which choice most effectively uses relevant information from the notes to "
                     "accomplish this goal?",
                     "Which finding, if true, would most directly support Halvorsen's hypothesis?",
                     "Which quotation from the poem most effectively illustrates the claim?"):
            self.assertEqual(self.scan_form(self.form(stem=stem)), [], stem)
        para = self.dx1()["modules"][0]["passages"][0]["paragraphs"][0]
        stem = "Which choice best states the main idea of the text? " + para
        self.assertTrue(self.scan_form(self.form(stem=stem)))

    def test_short_math_is_skipped_in_forms_only(self):
        stem = "The function f is defined by f(x) = 3x + 4. What is f(2)?"  # f(x)=3x+4 is in the ACT forms
        self.assertEqual([h for h in self.scan_form(self.form(stem=stem), "math.json") if "math" in h[1] or "deep" in h[1]], [])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "spec.md"
            f.write_text(stem, encoding="utf-8")
            self.assertIn(("spec.md", "math", "f(x)=3x+4"), co.scan([str(f)]))

    def test_stock_stems_still_count_outside_the_forms(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "spec.md"
            f.write_text("Which choice best describes the function of the second sentence in the overall structure "
                         "of the text?", encoding="utf-8")
            self.assertTrue(co.scan([str(f)]))


class CourseIds(unittest.TestCase):
    """Lesson IDs and question cross-references aren't content, but a real copied sentence next to them is."""

    IDS = "See ACT-MATH-U01-S01, BOTH-ENG-U02 and U03-S03; video ACT-ENG-U01-S01-EXP-01, slug act-math-u01-s01-check-radio."

    def test_ids_are_not_math(self):
        self.assertEqual(co.equations(self.IDS), set())
        self.assertEqual(co.deep_terms(self.IDS), set())
        self.assertNotIn("u01", co.corpus_math(self.IDS))

    def test_id_keys_are_skipped_but_text_is_kept(self):
        lesson = {"slug": "act-math-u01-s01", "skill_id": "ACT-MATH-U01-S01", "unit_id": "ACT-MATH-U01",
                  "steps": [{"kind": "check", "question": "act-math-u01-s01-check-radio", "prompt": "Read this."}],
                  "videos": ["ACT-MATH-U01-S01-EXP-01"]}
        self.assertEqual(list(co.json_strings(lesson)), ["Read this."])
        # a lesson's trap_codes maps choices to codes: IDs
        self.assertEqual(list(co.json_strings({"trap_codes": {"0": "too_narrow", "2": "extreme"}})), [])
        # the diagnostics' trap_codes maps codes to the explanations students read: text
        self.assertEqual(list(co.json_strings({"trap_codes": {"wrong_part": "Picked a part."}})), ["Picked a part."])

    def test_reader_text_nested_under_an_id_key_is_scanned(self):
        lesson = {"question": {"stem": "A nested stem.", "choices": ["One", "Two"]}, "skills": [{"note": "Hi."}]}
        self.assertEqual(list(co.json_strings(lesson)), ["A nested stem.", "One", "Two", "Hi."])

    def test_ids_never_eat_unspaced_math(self):
        cases = {
            "x=u01-s02+3": "x=u01-s02+3",  # u01 and s02 are variables here
            "2/u01-s01": "2/u01-s01",
            "act-math-u01-s01-2x+5=11": "2x+5=11",  # the ID goes, the equation after it stays
        }
        for text, math in cases.items():
            with self.subTest(text=text):
                self.assertTrue(any(math in e for e in co.equations(text)), co.equations(text))

    def test_free_text_under_an_id_key_is_scanned(self):
        self.assertEqual(list(co.json_strings({"question": "Solve 2x+5=11"})), ["Solve 2x+5=11"])
        prose = "Picked something true of a different part of the passage"
        self.assertEqual(list(co.json_strings({"trap_codes": {"0": prose, "1": "extreme"}})), [prose, "extreme"])
        self.assertEqual(list(co.json_strings({"skills": ["alg.quadratic", "Two words"]})), ["alg.quadratic", "Two words"])

    def test_a_map_with_non_numeric_keys_is_scanned(self):
        self.assertEqual(list(co.json_strings({"trap_codes": {"wrong_part": "too_narrow"}})), ["too_narrow"])

    def test_bracketed_ids_are_dropped_unless_math_lies_beyond(self):
        self.assertEqual(co.drop_course_ids("see the sprint set (u01-s02)."), f"see the sprint set ({co.SEP}).")
        for math in ("2(u01-s02)", "(u01-s02)+3", "f(u01-s02)"):
            with self.subTest(math=math):
                self.assertEqual(co.drop_course_ids(math), math)
        with tempfile.TemporaryDirectory() as d:  # games.py has "(u01-s02)" in a comment
            md = Path(d) / "spec.md"
            md.write_text("See the sprint set (U01-S02) for practice.\n", encoding="utf-8")
            self.assertEqual(co.scan([str(md)]), [])

    def test_tail_is_capped_at_four_segments(self):
        self.assertEqual(co.drop_course_ids("act-math-u01-s01-check-radio-a-b"), co.SEP)
        self.assertEqual(co.drop_course_ids("act-math-u01-s01-check-radio-a-b-c-d"), co.SEP + "-c-d")

    def test_long_id_chains_take_one_pass(self):
        chain = "/".join(["act-eng-u01"] * 20000)
        self.assertEqual(co.drop_course_ids(chain), "/".join([co.SEP] * 20000))

    def test_ids_in_paths_and_lists_are_dropped(self):
        for text in ("ACT-ENG-U01/ACT-ENG-U01-S03.json", "# BOTH-MATH-U01-S01, U04-S01: name the mistake",
                     "both-math-u01-s01-mastery-3 and act-math-u02-s03-check-q27"):
            with self.subTest(text=text):
                self.assertNotIn("u0", co.drop_course_ids(text.lower()))

    def test_real_copy_beside_ids_is_still_flagged(self):
        stem = json.loads((co.CORPUS / "act/A05/math.json").read_text(encoding="utf-8"))["items"][0]["stem"]
        copied = " ".join(stem.split()[:12])
        with tempfile.TemporaryDirectory() as d:
            md = Path(d) / "spec.md"
            md.write_text(f"{self.IDS}\n\n{copied}\n", encoding="utf-8")
            js = Path(d) / "lesson.json"
            js.write_text(json.dumps({"slug": "act-math-u01-s01", "questions": [
                {"slug": "act-math-u01-s01-check-radio", "prompt": copied}],
                "steps": [{"kind": "check", "question": "act-math-u01-s01-check-radio"}]}), encoding="utf-8")
            hits = co.scan([str(md), str(js)])
        for name in ("spec.md", "lesson.json"):
            self.assertTrue(any(h[0] == name and h[1] == "8-gram" for h in hits), (name, hits))
        self.assertFalse([h for h in hits if "u01" in h[2]], hits)


if __name__ == "__main__":
    unittest.main()
