"""Regression tests for check_originality.py: planted copies must be caught.  python3 -I content/videos/test_check_originality.py"""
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
A rectangle has area x² + 9x + 20 square feet."""

PLANTS = [
    ("Solve 3(x - 4) = 2x + 5. What is x?", "3(x-4)=2x+5"),
    ("Factor x^2 - 5x - 24 completely.", "x^2-5x-24"),
    ("Which values satisfy -5x + 7 >= -18?", "-5x+7>=-18"),
    ("Simplify (4x^2 - 2x - 4) - (x^2 + 2x + 8) now.", "(4x^2-2x-4)-(x^2+2x+8)"),
    ("Graph y = x^2 - 4x + 7 in Desmos.", "y=x^2-4x+7"),
    ("Find the radius of x^2 + y^2 - 6x + 4y = 12.", "x^2+y^2-6x+4y=12"),
    ("Its area is x^2 + 9x + 20.", "x^2+9x+20"),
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
        self.assertIn("|x^2-5x-24", self.c_math)

    def test_whole_terms_only(self):
        self.assertFalse(co.in_corpus("x^2-5x-2", self.c_math))
        self.assertFalse(co.in_corpus("x^2+9x+2", self.c_math))

    def test_new_math_is_not_flagged(self):
        for text in ("Solve 3(x - 5) = 2x + 9.", "Graph y = x^2 - 6x + 11."):
            for e in co.equations(text):
                self.assertFalse(co.in_corpus(e, self.c_math), e)

    def test_directories_expand(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.md").write_text("Nothing to see here.\\n", encoding="utf-8")
            self.assertEqual(co.main([d]), 0)

    def test_missing_path_is_rejected(self):
        with self.assertRaises(SystemExit):
            co.main(["/no/such/folder"])


if __name__ == "__main__":
    unittest.main()
