"""Match and order questions show their movable items shuffled per student (stable across reloads) with opaque
ids, so nothing on the page says where an item sits in the key."""
from types import SimpleNamespace

from django.test import SimpleTestCase

from learning import graders


def match_q(pk=7, n=4):
    return SimpleNamespace(pk=pk, kind="match", choices=[], answer=0, spr_answers=None,
                           data={"left": [f"L{i}" for i in range(n)], "right": [f"R{i}" for i in range(n)]},
                           key={"pairs": [[i, i] for i in range(n)]})  # every answer on its prompt's row, as authored


class MatchShuffleTests(SimpleTestCase):
    def test_right_column_is_shuffled_with_opaque_ids_and_stable(self):
        q = match_q()
        a = graders.public_data(q, "user1:lesson:3:0")
        ids = [x["id"] for x in a["right"]]
        self.assertFalse(set(ids) & set(range(100)))  # never an index
        self.assertEqual(sorted(x["text"] for x in a["right"]), ["R0", "R1", "R2", "R3"])
        self.assertEqual(graders.public_data(q, "user1:lesson:3:0"), a)  # a reload shows the same order
        self.assertEqual(a["left"], ["L0", "L1", "L2", "L3"])
        self.assertNotIn("pairs", str(a))
        orders = {tuple(x["text"] for x in graders.public_data(q, f"user{u}:lesson:3:0")["right"]) for u in range(12)}
        self.assertGreater(len(orders), 1)  # different students, different orders
        # Ids don't depend on the shuffle, and differ between questions.
        self.assertEqual(sorted(ids), sorted(x["id"] for x in graders.public_data(q, "other")["right"]))
        self.assertNotEqual(sorted(ids), sorted(x["id"] for x in graders.public_data(match_q(pk=8), "s")["right"]))

    def test_pairing_rows_with_positions_or_indexes_is_not_a_free_answer(self):
        q = match_q()
        shown = graders.public_data(q, "s")["right"]
        self.assertFalse(graders.is_correct(q, {"pairs": [[i, i] for i in range(4)]}))  # raw indexes
        by_row = {"pairs": [[pos, x["id"]] for pos, x in enumerate(shown)]}
        aligned = sum(1 for pos, x in enumerate(shown) if x["text"] == f"R{pos}")
        self.assertEqual(graders.is_correct(q, by_row), aligned == 4)  # right only if the shuffle happens to align

    def test_grading_maps_ids_back(self):
        q = match_q()
        shown = graders.public_data(q, "s")["right"]
        response = {"pairs": [[i, next(x["id"] for x in shown if x["text"] == f"R{i}")] for i in range(4)]}
        self.assertTrue(graders.is_correct(q, response))
        self.assertEqual(graders.response_label(q, response), "L0 → R0; L1 → R1; L2 → R2; L3 → R3")
        self.assertEqual(graders.answer_label(q), "L0 → R0; L1 → R1; L2 → R2; L3 → R3")
        wrong = {"pairs": [[i, response["pairs"][(i + 1) % 4][1]] for i in range(4)]}
        self.assertFalse(graders.is_correct(q, wrong))

    def test_two_items_are_not_forced(self):
        firsts = {graders.public_data(match_q(n=2), f"seed{u}")["right"][0]["text"] for u in range(20)}
        self.assertEqual(firsts, {"R0", "R1"})  # either order can show, so the layout gives nothing away
        order = SimpleNamespace(pk=3, kind="order", data={"items": ["a", "b"]}, key={"order": [1, 0]}, choices=[], answer=0, spr_answers=None)
        starts = {tuple(x["text"] for x in graders.public_data(order, f"seed{u}")["items"]) for u in range(20)}
        self.assertEqual(starts, {("a", "b"), ("b", "a")})

    def test_the_shuffle_is_keyed_by_the_secret(self):
        """Question id and seed are public; without SECRET_KEY the layout can't be recomputed."""
        import hashlib
        import random

        from django.test import override_settings

        q, seeds = match_q(n=6), [f"user{u}:lesson:3:0" for u in range(10)]
        layout = lambda s: [x["text"] for x in graders.public_data(q, s)["right"]]
        mine = [layout(s) for s in seeds]
        with override_settings(SECRET_KEY="another-secret-for-this-test-only-0123456789abcdef"):
            self.assertNotEqual([layout(s) for s in seeds], mine)

        def old(seed):  # the public-value seeding this replaced
            right = [f"R{i}" for i in range(6)]
            random.Random(hashlib.sha256(f"{q.pk}:{seed}:match".encode()).hexdigest()).shuffle(right)
            return right
        self.assertNotEqual([old(s) for s in seeds], mine)

    def test_a_layout_rarely_comes_out_solved(self):
        """One re-roll when the shuffle lands on the original or solved order: rarer, but never impossible."""
        q = match_q(n=3)
        solved = sum(1 for u in range(600) if [x["text"] for x in graders.public_data(q, f"u{u}")["right"]] == ["R0", "R1", "R2"])
        self.assertLess(solved, 600 / 6 / 2)  # 1/36 expected after one re-roll, against 1/6 without
