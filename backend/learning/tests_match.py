"""Match questions show their right column shuffled per student (stable across reloads) and grade against
the original indexes."""
from types import SimpleNamespace

from django.test import SimpleTestCase

from learning import graders


def match_q(pk=7, n=4):
    return SimpleNamespace(pk=pk, kind="match", choices=[], answer=0, spr_answers=None,
                           data={"left": [f"L{i}" for i in range(n)], "right": [f"R{i}" for i in range(n)]},
                           key={"pairs": [[i, i] for i in range(n)]})  # every answer on its prompt's row, as authored


class MatchShuffleTests(SimpleTestCase):
    def test_right_column_is_shuffled_off_the_answer_rows_and_stable(self):
        q = match_q()
        a = graders.public_data(q, "user1:lesson:3:0")
        self.assertEqual(sorted(x["id"] for x in a["right"]), [0, 1, 2, 3])
        self.assertEqual({x["id"]: x["text"] for x in a["right"]}, {i: f"R{i}" for i in range(4)})
        self.assertFalse(any(pos == x["id"] for pos, x in enumerate(a["right"])))  # nothing sits on its prompt's row
        self.assertEqual(graders.public_data(q, "user1:lesson:3:0"), a)  # a reload shows the same order
        self.assertEqual(a["left"], ["L0", "L1", "L2", "L3"])
        self.assertNotIn("pairs", str(a))
        orders = {tuple(x["id"] for x in graders.public_data(q, f"user{u}:lesson:3:0")["right"]) for u in range(12)}
        self.assertGreater(len(orders), 1)  # different students, different orders

    def test_grading_uses_original_indexes(self):
        q = match_q()
        shown = graders.public_data(q, "s")["right"]
        # The student pairs each left item with the right item whose text matches, by its id.
        response = {"pairs": [[i, next(x["id"] for x in shown if x["text"] == f"R{i}")] for i in range(4)]}
        self.assertTrue(graders.is_correct(q, response))
        wrong = {"pairs": [[i, (i + 1) % 4] for i in range(4)]}
        self.assertFalse(graders.is_correct(q, wrong))
        self.assertEqual(graders.answer_label(q), "L0 → R0; L1 → R1; L2 → R2; L3 → R3")

    def test_two_items_still_swap(self):
        a = graders.public_data(match_q(n=2), "x")
        self.assertEqual([x["id"] for x in a["right"]], [1, 0])
