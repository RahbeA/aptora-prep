"""KM-core edge cases: p_known clamping, the game caps at their exact boundaries, and GAME_CEILING."""
import math
import uuid
from datetime import datetime, time, timedelta

from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from . import bkt, services
from .models import SkillEvent, SkillKnowledge
from .tests import COMMAS, user

LO, HI = bkt.P_RANGE
PER_ROUND = services.MAX_GAME_UPDATES_PER_SKILL_PER_ROUND
PER_DAY = services.MAX_GAME_UPDATES_PER_SKILL_PER_DAY
OTHER = "BOTH-ENG-U05-S02"  # a second skill the A or B game is mapped to


class ClampTests(SimpleTestCase):
    def test_caps_are_the_documented_numbers(self):
        self.assertEqual((PER_ROUND, PER_DAY, services.GAME_CEILING), (3, 10, 0.9))
        self.assertEqual(bkt.P_RANGE, (0.001, 0.999))

    def test_p_known_stays_inside_the_range_at_the_edges(self):
        strongest = bkt.Params(p_slip=bkt.SLIP_RANGE[0], p_guess=bkt.GUESS_RANGE[0], p_learn=1.0)
        for params in (bkt.Params(), strongest):
            for p in (LO, HI):
                for correct in (True, False):
                    for difficulty in (1, 3, 5):
                        for choices in (0, 2, 4, 6):
                            new = bkt.update(p, correct, params, difficulty=difficulty, choices=choices)
                            self.assertTrue(LO <= new <= HI, (p, correct, difficulty, choices, new))

    def test_many_correct_answers_stop_at_the_top_and_many_wrong_never_reach_zero(self):
        p = bkt.P_INIT
        for _ in range(200):
            p = bkt.update(p, True, difficulty=5, choices=0)
        self.assertEqual(p, HI)
        q = bkt.P_INIT
        for _ in range(200):
            q = bkt.update(q, False, bkt.Params(p_learn=0.0), difficulty=1, choices=2)
        self.assertEqual(q, LO)  # with no learning step there's no floor above the clamp

    def test_a_stored_value_outside_the_range_is_pulled_back_in(self):
        """A row written before the clamp existed (0 or 1) comes back inside the range after one update."""
        self.assertEqual(bkt.update(1.0, True), HI)
        self.assertGreaterEqual(bkt.update(0.0, False, bkt.Params(p_learn=0.0)), LO)
        self.assertLessEqual(bkt.update(1.0, False, bkt.Params(p_learn=0.0)), HI)

    def test_weight_zero_changes_nothing_inside_the_range(self):
        for p in (LO, 0.3, 0.77, HI):
            self.assertEqual(bkt.update(p, True, weight=0.0), p)
            self.assertEqual(bkt.update(p, False, weight=0.0), p)

    def test_difficulty_and_guess_slip_are_clamped(self):
        params = bkt.Params(p_slip=bkt.SLIP_RANGE[1])
        self.assertEqual(bkt.item_slip_guess(params, 9, 4), bkt.item_slip_guess(params, 5, 4))
        self.assertEqual(bkt.item_slip_guess(params, -3, 4), bkt.item_slip_guess(params, 1, 4))
        self.assertEqual(bkt.item_slip_guess(params, None, 4), bkt.item_slip_guess(params, 3, 4))
        self.assertEqual(bkt.item_slip_guess(params, "4", 4), bkt.item_slip_guess(params, 4, 4))
        slip, guess = bkt.item_slip_guess(params, 5, 4)
        self.assertEqual(slip, bkt.SLIP_RANGE[1])  # 0.3 * 1.5 would be 0.45
        slip, guess = bkt.item_slip_guess(bkt.Params(), 1, 2)
        self.assertEqual(guess, bkt.GUESS_RANGE[1])  # 0.5 * 1.3 would be 0.65
        slip, guess = bkt.item_slip_guess(bkt.Params(p_slip=bkt.SLIP_RANGE[0]), 1, 0)
        self.assertEqual(slip, bkt.SLIP_RANGE[0])  # 0.02 * 0.5 would be 0.01

    def test_difficulty_zero_reads_as_typical(self):
        """`difficulty or 3`: 0 (unset in some rows) means a typical item, not the easiest."""
        self.assertEqual(bkt.item_slip_guess(bkt.Params(), 0, 4), bkt.item_slip_guess(bkt.Params(), 3, 4))

    def test_params_at_the_exact_range_edges_are_allowed_and_just_past_them_are_not(self):
        bkt.Params(p_init=LO, p_learn=0.0, p_slip=bkt.SLIP_RANGE[0], p_guess=bkt.GUESS_RANGE[0])
        bkt.Params(p_init=HI, p_learn=1.0, p_slip=bkt.SLIP_RANGE[1], p_guess=bkt.GUESS_RANGE[1])
        for kw in ({"p_init": HI + 1e-9}, {"p_init": LO - 1e-9}, {"p_learn": -1e-9}, {"p_slip": bkt.SLIP_RANGE[1] + 1e-9},
                   {"p_guess": bkt.GUESS_RANGE[0] - 1e-9}):
            with self.assertRaises(ValueError, msg=kw):
                bkt.Params(**kw)

    def test_nan_params_are_rejected(self):
        for kw in ({"p_init": math.nan}, {"p_learn": math.nan}, {"p_slip": math.nan}, {"p_guess": math.nan}):
            with self.assertRaises(ValueError, msg=kw):
                bkt.Params(**kw)


class GameCapBoundaryTests(TestCase):
    def setUp(self):
        cache.clear()
        self.u = user()

    def play(self, *results):
        rnd, created = services.record_round(self.u, "a-or-b", uuid.uuid4(),
                                             [{"skill": s, "correct": c} for s, c in results])
        self.assertTrue(created)
        return list(SkillEvent.objects.filter(round=rnd).order_by("id").values_list("skill", "applied"))

    def applied(self, skill=COMMAS):
        return SkillEvent.objects.filter(user=self.u, skill=skill, applied=True).count()

    def test_exactly_three_in_a_round_all_apply_and_the_fourth_does_not(self):
        self.assertEqual(self.play(*[(COMMAS, True)] * PER_ROUND), [(COMMAS, True)] * PER_ROUND)
        events = self.play(*[(COMMAS, True)] * (PER_ROUND + 1))
        self.assertEqual([a for _, a in events], [True] * PER_ROUND + [False])
        self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).n_obs, 2 * PER_ROUND)

    def test_wrong_answers_use_up_the_round_cap_too(self):
        events = self.play((COMMAS, False), (COMMAS, False), (COMMAS, False), (COMMAS, True))
        self.assertEqual([a for _, a in events], [True, True, True, False])

    def test_the_round_cap_is_per_skill(self):
        events = self.play(*[(COMMAS, True), (OTHER, True)] * (PER_ROUND + 1))
        applied = {s: sum(1 for skill, a in events if skill == s and a) for s in (COMMAS, OTHER)}
        self.assertEqual(applied, {COMMAS: PER_ROUND, OTHER: PER_ROUND})

    def test_exactly_ten_in_a_day_apply_and_the_eleventh_does_not(self):
        self.play(*[(COMMAS, True)] * 3)
        self.play(*[(COMMAS, True)] * 3)
        self.play(*[(COMMAS, True)] * 3)
        self.assertEqual(self.applied(), PER_DAY - 1)
        self.assertEqual(self.play((COMMAS, True)), [(COMMAS, True)])  # the 10th
        self.assertEqual(self.play((COMMAS, True)), [(COMMAS, False)])  # the 11th
        self.assertEqual(self.applied(), PER_DAY)
        self.assertEqual(self.applied(OTHER), 0)
        self.assertEqual(self.play((OTHER, True)), [(OTHER, True)])  # the daily cap is per skill too

    def test_a_round_that_crosses_the_daily_cap_applies_only_up_to_it(self):
        for _ in range(3):
            self.play(*[(COMMAS, True)] * 3)
        events = self.play(*[(COMMAS, True)] * 3)
        self.assertEqual([a for _, a in events], [True, False, False])

    def test_unapplied_events_do_not_count_toward_the_daily_cap(self):
        self.play(*[(COMMAS, True)] * 20)  # 3 applied, 17 logged only
        for _ in range(2):
            self.play(*[(COMMAS, True)] * 3)
        self.assertEqual(self.applied(), 9)
        self.assertEqual(self.play((COMMAS, True)), [(COMMAS, True)])

    def test_the_day_starts_at_local_midnight(self):
        for _ in range(3):
            self.play(*[(COMMAS, True)] * 3)
        self.play((COMMAS, True))
        self.assertEqual(self.applied(), PER_DAY)
        midnight = timezone.make_aware(datetime.combine(timezone.localdate(), time.min))
        SkillEvent.objects.filter(user=self.u).update(created_at=midnight)  # still today: counts
        self.assertEqual(self.play((COMMAS, True)), [(COMMAS, False)])
        SkillEvent.objects.filter(user=self.u).update(created_at=midnight - timedelta(microseconds=1))  # yesterday
        self.assertEqual(self.play((COMMAS, True)), [(COMMAS, True)])

    def test_other_students_do_not_use_up_my_cap(self):
        other = user("other@example.com")
        services.record_round(other, "a-or-b", uuid.uuid4(), [{"skill": COMMAS, "correct": True}] * 20)
        self.assertEqual(self.play(*[(COMMAS, True)] * 3), [(COMMAS, True)] * 3)


class GameCeilingTests(TestCase):
    def setUp(self):
        self.u = user()

    def set_p(self, p):
        SkillKnowledge.objects.update_or_create(user=self.u, skill=COMMAS, defaults={"p_known": p})

    def game(self, correct):
        return services.apply_observations(self.u, [(COMMAS, correct, 3, 2, services.GAME_WEIGHT, services.GAME_CEILING)])[COMMAS]

    def test_a_correct_game_result_stops_exactly_at_the_ceiling(self):
        self.set_p(0.89)
        self.assertEqual(self.game(True), services.GAME_CEILING)
        self.assertEqual(self.game(True), services.GAME_CEILING)  # at the ceiling: stays

    def test_just_below_the_ceiling_a_small_gain_is_kept(self):
        p = 0.5
        self.set_p(p)
        self.assertEqual(self.game(True), bkt.update(p, True, choices=2, weight=services.GAME_WEIGHT))

    def test_above_the_ceiling_a_correct_game_result_neither_raises_nor_lowers(self):
        self.set_p(0.97)
        self.assertEqual(self.game(True), 0.97)

    def test_a_wrong_game_result_still_lowers_p_above_the_ceiling(self):
        self.set_p(0.97)
        self.assertLess(self.game(False), 0.97)

    def test_the_ceiling_is_per_observation_in_a_batch(self):
        """Practice evidence in the same batch can still cross the ceiling; game evidence after it can't pull it back."""
        self.set_p(0.85)
        obs = [(COMMAS, True, 3, 2, services.GAME_WEIGHT, services.GAME_CEILING)] * 3 + [(COMMAS, True, 4, 4, 1.0)] * 4
        high = services.apply_observations(self.u, obs)[COMMAS]
        self.assertGreater(high, services.GAME_CEILING)
        self.assertEqual(self.game(True), high)

    def test_n_obs_counts_ceilinged_results(self):
        self.set_p(services.GAME_CEILING)
        self.game(True)
        self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).n_obs, 1)

    def test_game_ceiling_is_below_mastered(self):
        self.assertLess(services.level_for(services.GAME_CEILING), 3)
        self.assertEqual(services.level_for(services.LEVEL_FLOORS[0][1]), 3)


class GraphOnlyRowTests(SimpleTestCase):
    """#74: services._answered decides whether a learning.Answer row holds an answer or only a saved graph."""

    def row(self, **kw):
        from learning.models import Answer

        return Answer(**{"choice": None, "text": "", "response": None, **kw})

    def test_rows_that_hold_an_answer(self):
        for kw in ({"choice": 0}, {"choice": 3}, {"text": "4"}, {"text": " 0 "}, {"response": {"desmos": {}, "order": [1, 2]}},
                   {"response": {"pairs": {}}}, {"choice": 0, "response": {"desmos": {"v": 1}}}):
            self.assertTrue(services._answered(self.row(**kw)), kw)

    def test_rows_that_hold_only_a_graph_or_nothing(self):
        for kw in ({}, {"text": "   "}, {"response": {"desmos": {"v": 11}}}, {"response": {}}, {"response": ["desmos"]},
                   {"response": "desmos"}, {"text": None}):
            self.assertFalse(services._answered(self.row(**kw)), kw)
