"""Property and edge tests for merged knowledge-model behavior: BKT bounds, the game caps (per round, per day),
GAME_CEILING, and the content provider's fixture fallback. Grids and seeded random walks stand in for a
property-testing library, so the suite needs no new dependency and every failure is reproducible."""
import random
import threading
import time as clock
import uuid
from datetime import datetime, time, timedelta
from unittest.mock import patch

from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from . import bkt, content, predictor, services
from .models import SkillEvent, SkillKnowledge
from .tests import COMMAS, user

OTHER = "BOTH-ENG-U05-S02"  # a second skill, mapped to A or B in the tests that need two
P_GRID = [0.0, bkt.P_RANGE[0], 0.01, 0.05, 0.1, 0.17, 0.3, 0.5, 0.7, 0.9, 0.95, bkt.P_RANGE[1], 1.0]
DIFFICULTIES = [None, 0, 1, 2, 3, 4, 5, 9, -2, "4"]
CHOICES = [0, 1, 2, 3, 4, 5, 6, None]
WEIGHTS = [0.0, 0.25, 0.5, 1.0]
_SOURCE = content.SOURCE


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def _params():
    """Default parameters plus the edges SkillParams allows."""
    yield bkt.Params()
    for slip in bkt.SLIP_RANGE:
        for guess in (None, *bkt.GUESS_RANGE):
            for learn in (0.0, 0.15, 1.0):
                yield bkt.Params(p_slip=slip, p_guess=guess, p_learn=learn)


# ---------- BKT bounds ----------


class BktBoundsTests(SimpleTestCase):
    def test_slip_and_guess_stay_in_range_for_any_item(self):
        for params in _params():
            for d in DIFFICULTIES:
                for c in CHOICES:
                    slip, guess = bkt.item_slip_guess(params, d, c)
                    self.assertTrue(bkt.SLIP_RANGE[0] <= slip <= bkt.SLIP_RANGE[1], (params, d, c, slip))
                    self.assertTrue(bkt.GUESS_RANGE[0] <= guess <= bkt.GUESS_RANGE[1], (params, d, c, guess))
                    self.assertGreater(1 - slip, guess, (params, d, c))  # a correct answer is always evidence for

    def test_update_stays_in_p_range(self):
        lo, hi = bkt.P_RANGE
        for params in _params():
            for p in P_GRID:
                for correct in (True, False):
                    for d in (1, 3, 5):
                        for c in (0, 2, 4, 6):
                            for w in WEIGHTS:
                                new = bkt.update(p, correct, params, d, c, w)
                                self.assertTrue(lo <= new <= hi, (p, correct, params, d, c, w, new))

    def test_posterior_is_a_probability(self):
        for params in _params():
            for p in P_GRID:
                for correct in (True, False):
                    slip, guess = bkt.item_slip_guess(params, 3, 4)
                    post = bkt.posterior(p, correct, slip, guess)
                    self.assertTrue(0.0 <= post <= 1.0, (p, correct, params, post))

    def test_a_correct_answer_never_lowers_p(self):
        for params in _params():
            for p in P_GRID[1:-1]:
                for d in range(1, 6):
                    for c in (0, 2, 4, 6):
                        for w in WEIGHTS:
                            self.assertGreaterEqual(bkt.update(p, True, params, d, c, w), p, (p, params, d, c, w))

    def test_update_is_increasing_in_p(self):
        """wrong_fixed_point bisects on this: a higher p before must mean a higher (or equal) p after."""
        grid = [i / 100 for i in range(1, 100)]
        for params in _params():
            for correct in (True, False):
                for d in (1, 3, 5):
                    for c in (0, 2, 4):
                        after = [bkt.update(p, correct, params, d, c) for p in grid]
                        for a, b in zip(after, after[1:]):
                            self.assertLessEqual(a, b + 1e-12, (correct, params, d, c))

    def test_weight_moves_part_way_to_the_full_update(self):
        for p in P_GRID[1:-1]:
            for correct in (True, False):
                full = bkt.update(p, correct, choices=4)
                self.assertEqual(bkt.update(p, correct, choices=4, weight=0.0), p)
                half = bkt.update(p, correct, choices=4, weight=0.5)
                self.assertAlmostEqual(half, p + 0.5 * (full - p), places=12)
                self.assertTrue(min(p, full) <= half <= max(p, full))

    def test_random_walks_stay_bounded_and_finite(self):
        rng = random.Random(20270115)
        lo, hi = bkt.P_RANGE
        for _ in range(200):
            params = rng.choice(list(_params()))
            p = rng.uniform(lo, hi)
            for _ in range(300):
                p = bkt.update(p, rng.random() < 0.5, params, rng.choice(DIFFICULTIES), rng.choice(CHOICES),
                               rng.choice(WEIGHTS))
                self.assertTrue(lo <= p <= hi and p == p, p)  # p == p rules out NaN

    def test_fixed_point_is_inside_p_range_and_under_p_init(self):
        for d in range(1, 6):
            for c in (0, 2, 3, 4, 5, 6):
                fp = bkt.wrong_fixed_point(difficulty=d, choices=c)
                self.assertTrue(bkt.P_RANGE[0] <= fp < bkt.P_INIT, (d, c, fp))


class ReadPathTests(SimpleTestCase):
    """Pure functions the predictor and the levels are built on."""

    def test_levels_are_monotone_with_exact_band_edges(self):
        grid = [i / 1000 for i in range(0, 1001)]
        levels = [services.level_for(p) for p in grid]
        self.assertEqual(levels, sorted(levels))
        for level, floor in services.LEVEL_FLOORS:
            self.assertEqual(services.level_for(floor), level)
            self.assertEqual(services.level_for(floor - 1e-9), level - 1)

    def test_server_choices_never_exceed_a_game_and_typed_needs_a_typed_game(self):
        for game, known in [*services.GAME_CHOICES.items(), ("unlisted-game", None)]:
            cap = known if isinstance(known, int) else (known[1] if known else services.UNKNOWN_GAME_CHOICES)
            for claimed in (None, 2, 3, 4, 5, 6):
                got = services.game_choices(game, claimed)
                self.assertTrue(2 <= got <= cap, (game, claimed, got))
            with self.assertRaises(services.RoundError):
                services.game_choices(game, 0)

    def test_p_correct_is_bounded_and_rises_with_knowledge(self):
        tags = content.QuestionTags(primary=COMMAS, secondary=(OTHER,), difficulty=3, choices=4, trap_codes={},
                                    desmos_able=False, est_seconds=None, test_format="ACT")
        slip, guess = bkt.item_slip_guess(bkt.Params(), 3, 4)
        prev = -1.0
        for i in range(0, 101):
            p = i / 100
            got = predictor.p_correct(tags, {COMMAS: p, OTHER: p}, {})
            self.assertTrue(guess - 1e-12 <= got <= 1 - slip * predictor.PREDICT_SLIP_SCALE + 1e-12, (p, got))
            self.assertGreaterEqual(got, prev)
            prev = got

    def test_to_scale_stays_on_the_table_and_rounds_half_up(self):
        table = [1, 3, 5, 8, 10, 12, 15, 18, 21, 24, 27, 30, 33, 36]
        prev = None
        for i in range(-20, 160):
            got = predictor.to_scale(table, i / 10)
            self.assertTrue(table[0] <= got <= table[-1], (i, got))
            if prev is not None:
                self.assertGreaterEqual(got, prev)
            prev = got
        self.assertEqual(predictor.to_scale(table, 3), 8)
        self.assertEqual((predictor.half_up(20.5), predictor.half_up(21.5), predictor.half_up(20.49)), (21, 22, 20))


# ---------- GAME_CEILING ----------


class GameCeilingTests(TestCase):
    def setUp(self):
        self.u = user()

    def p(self, code=COMMAS):
        return SkillKnowledge.objects.get(user=self.u, skill=code).p_known

    def set_p(self, value, code=COMMAS):
        services.observe(self.u, code, True)  # creates the row
        SkillKnowledge.objects.filter(user=self.u, skill=code).update(p_known=value)

    def test_ceiling_sits_below_mastered(self):
        mastered = dict(services.LEVEL_FLOORS)[3]
        self.assertLess(services.GAME_CEILING, mastered)
        self.assertLess(services.level_for(services.GAME_CEILING), 3)

    def test_a_correct_game_result_stops_at_the_ceiling(self):
        self.set_p(0.89)
        uncapped = bkt.update(0.89, True, choices=0, weight=services.GAME_WEIGHT)
        self.assertGreater(uncapped, services.GAME_CEILING)  # the ceiling is what holds it
        services.apply_observations(self.u, [(COMMAS, True, 3, 0, services.GAME_WEIGHT, services.GAME_CEILING)])
        self.assertEqual(self.p(), services.GAME_CEILING)

    def test_random_mixes_of_game_and_practice_evidence(self):
        """Over any sequence: a game result never lifts p above the ceiling and never lowers a p that is already
        above it unless it's wrong; practice evidence is not limited by it."""
        rng = random.Random(115)
        ceiling = services.GAME_CEILING
        for walk in range(20):
            SkillKnowledge.objects.filter(user=self.u).delete()
            self.set_p(rng.uniform(0.05, 0.99))
            for _ in range(40):
                before = self.p()
                correct = rng.random() < 0.7
                if rng.random() < 0.6:
                    services.apply_observations(self.u, [(COMMAS, correct, 3, rng.choice((0, 2, 4)),
                                                          services.GAME_WEIGHT, ceiling)])
                    after = self.p()
                    if after > before:
                        self.assertLessEqual(after, ceiling, (walk, before, correct))
                    if correct:
                        self.assertGreaterEqual(after, before if before >= ceiling else min(before, ceiling))
                else:
                    d = rng.choice((2, 3, 4))
                    services.observe(self.u, COMMAS, correct, difficulty=d, choices=4)
                    params = services.params_for([COMMAS])[COMMAS]
                    self.assertAlmostEqual(self.p(), bkt.update(before, correct, params, difficulty=d, choices=4), places=12)

    def test_record_round_applies_the_ceiling_constant(self):
        with patch.object(services, "GAME_CEILING", 0.35):
            services.record_round(self.u, "a-or-b", uuid.uuid4(), [{"skill": COMMAS, "correct": True}] * 3)
        self.assertLessEqual(self.p(), 0.35)
        self.assertAlmostEqual(self.p(), 0.35)

    def test_practice_can_pass_the_ceiling(self):
        self.set_p(services.GAME_CEILING)
        services.observe(self.u, COMMAS, True, difficulty=4, choices=4)
        self.assertGreater(self.p(), services.GAME_CEILING)


# ---------- Game caps: 3 per skill per round, 10 per skill per day ----------


class GameCapTests(TestCase):
    def setUp(self):
        self.u = user()
        self.mapped = patch.object(content.FixtureProvider, "game_skills", {"a-or-b": frozenset({COMMAS, OTHER})})
        self.mapped.start()
        content.clear_cache()

    def tearDown(self):
        self.mapped.stop()
        content.clear_cache()

    def play(self, results, who=None):
        services.record_round(who or self.u, "a-or-b", uuid.uuid4(), results)

    def applied(self, code=COMMAS, who=None):
        return SkillEvent.objects.filter(user=who or self.u, skill=code, applied=True).count()

    def test_round_cap_is_per_skill(self):
        self.play([{"skill": COMMAS, "correct": True}, {"skill": OTHER, "correct": True}] * 5)
        self.assertEqual((self.applied(COMMAS), self.applied(OTHER)), (3, 3))
        self.assertEqual(SkillEvent.objects.filter(applied=False).count(), 4)

    def test_the_first_results_in_a_round_are_the_ones_applied(self):
        results = [{"skill": COMMAS, "correct": c} for c in (False, True, False, True, True)]
        self.play(results)
        flags = list(SkillEvent.objects.order_by("id").values_list("correct", "applied"))
        self.assertEqual(flags, [(False, True), (True, True), (False, True), (True, False), (True, False)])
        p = bkt.P_INIT
        for correct in (False, True, False):
            p = bkt.update(p, correct, choices=2, weight=services.GAME_WEIGHT)
        self.assertAlmostEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).p_known, p, places=9)

    def test_logged_results_do_not_use_up_the_daily_cap(self):
        seen = []
        for _ in range(5):
            self.play([{"skill": COMMAS, "correct": True}] * 15)  # 3 applied, 12 logged
            seen.append(self.applied())
        self.assertEqual(seen, [3, 6, 9, 10, 10])

    def test_daily_cap_is_per_skill_and_per_user(self):
        for _ in range(4):
            self.play([{"skill": COMMAS, "correct": True}] * 3)
        self.assertEqual(self.applied(COMMAS), services.MAX_GAME_UPDATES_PER_SKILL_PER_DAY)
        self.play([{"skill": OTHER, "correct": True}] * 3)
        self.assertEqual(self.applied(OTHER), 3)
        friend = user("friend@example.com")
        self.play([{"skill": COMMAS, "correct": True}] * 3, who=friend)
        self.assertEqual(self.applied(COMMAS, friend), 3)

    def test_daily_cap_resets_at_local_midnight(self):
        day_start = timezone.make_aware(datetime.combine(timezone.localdate(), time.min))
        for _ in range(4):
            self.play([{"skill": COMMAS, "correct": True}] * 3)
        SkillEvent.objects.update(created_at=day_start - timedelta(seconds=1))  # all yesterday, by one second
        self.play([{"skill": COMMAS, "correct": True}] * 3)
        self.assertEqual(self.applied(), 13)
        SkillEvent.objects.update(created_at=day_start)  # exactly midnight is today
        self.play([{"skill": COMMAS, "correct": True}] * 3)
        self.assertEqual(self.applied(), 13)

    def test_caps_come_from_the_constants(self):
        with patch.object(services, "MAX_GAME_UPDATES_PER_SKILL_PER_ROUND", 1), \
                patch.object(services, "MAX_GAME_UPDATES_PER_SKILL_PER_DAY", 2):
            for _ in range(3):
                self.play([{"skill": COMMAS, "correct": True}] * 4)
        self.assertEqual(self.applied(), 2)
        self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).n_obs, 2)

    def test_random_rounds_never_break_either_cap(self):
        rng = random.Random(3)
        per_round, per_day = services.MAX_GAME_UPDATES_PER_SKILL_PER_ROUND, services.MAX_GAME_UPDATES_PER_SKILL_PER_DAY
        for _ in range(12):
            results = [{"skill": rng.choice((COMMAS, OTHER)), "correct": rng.random() < 0.5}
                       for _ in range(rng.randint(1, 20))]
            self.play(results)
        for rnd in {e.round_id for e in SkillEvent.objects.all()}:
            for code in (COMMAS, OTHER):
                self.assertLessEqual(SkillEvent.objects.filter(round_id=rnd, skill=code, applied=True).count(), per_round)
        for code in (COMMAS, OTHER):
            self.assertLessEqual(self.applied(code), per_day)
            n_obs = SkillKnowledge.objects.filter(user=self.u, skill=code).values_list("n_obs", flat=True).first() or 0
            self.assertEqual(n_obs, self.applied(code))


# ---------- Content provider fallback ----------


class ProviderFallbackTests(SimpleTestCase):
    """Which provider gets chosen, not what it reads: DatabaseProvider.load() (all K0 tables, read eagerly) is
    stubbed, so these stay database-free."""

    def setUp(self):
        self._source = content.SOURCE
        content.SOURCE = "db"
        content.clear_cache()
        loader = patch.object(content.DatabaseProvider, "load")
        loader.start()
        self.addCleanup(loader.stop)

    def tearDown(self):
        content.SOURCE = self._source
        content.clear_cache()

    def test_db_source_uses_the_database_when_it_is_ready(self):
        with patch.object(content.DatabaseProvider, "available", return_value=True):
            self.assertIsInstance(content.provider(), content.DatabaseProvider)

    def test_db_source_falls_back_when_the_database_is_not_ready(self):
        with patch.object(content.DatabaseProvider, "available", return_value=False):
            self.assertIsInstance(content.provider(), content.FixtureProvider)

    def test_fixtures_source_never_asks_the_database(self):
        content.SOURCE = "fixtures"
        with patch.object(content.DatabaseProvider, "available", side_effect=AssertionError("asked")) as available:
            self.assertIsInstance(content.provider(), content.FixtureProvider)
        available.assert_not_called()

    def test_a_database_error_means_fixtures(self):
        from learning.models import Skill

        if not any(f.name == "code" for f in Skill._meta.get_fields()):
            self.skipTest("K0 not merged: available() returns before querying")
        with patch.object(Skill.objects, "filter", side_effect=DatabaseError("down")):
            self.assertFalse(content.DatabaseProvider.available())
            self.assertIsInstance(content.provider(), content.FixtureProvider)

    def test_the_choice_is_cached_for_the_window(self):
        with patch.object(content.DatabaseProvider, "available", return_value=False) as available:
            first = content.provider()
            for _ in range(5):
                self.assertIs(content.provider(), first)
            self.assertEqual(available.call_count, 1)
            later = content._cached["at"] + content.CACHE_SECONDS + 1
            with patch("knowledge.content.time.monotonic", return_value=later):
                self.assertIsNot(content.provider(), first)
            self.assertEqual(available.call_count, 2)

    def test_a_fallback_recovers_once_the_database_is_ready(self):
        with patch.object(content.DatabaseProvider, "available", return_value=False):
            self.assertIsInstance(content.provider(), content.FixtureProvider)
        later = content._cached["at"] + content.CACHE_SECONDS + 1
        with patch.object(content.DatabaseProvider, "available", return_value=True), \
                patch("knowledge.content.time.monotonic", return_value=later):
            self.assertIsInstance(content.provider(), content.DatabaseProvider)

    def test_concurrent_callers_rebuild_once(self):
        calls = []

        def slow_available():
            calls.append(1)
            clock.sleep(0.05)
            return False

        got = []
        with patch.object(content.DatabaseProvider, "available", side_effect=slow_available):
            threads = [threading.Thread(target=lambda: got.append(content.provider())) for _ in range(8)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(len(calls), 1)
        self.assertEqual(len({id(p) for p in got}), 1)

    def test_fallback_still_answers_the_interface(self):
        with patch.object(content.DatabaseProvider, "available", return_value=False):
            self.assertTrue(content.is_skill(COMMAS))
            self.assertIn(COMMAS, content.game_skills("a-or-b"))
            self.assertEqual(len(content.skills()), len(content.FixtureProvider().skills))
