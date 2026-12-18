import json
from fractions import Fraction

from django.test import SimpleTestCase, TestCase

from actillion import engine
from actillion.loader import FIXTURE, check_prompt_data, load_puzzle, spec_from_data
from actillion.models import Answer, Prompt, Puzzle

DATA = json.loads(FIXTURE.read_text())
SPECS = {p["order"]: spec_from_data(p) for p in DATA["prompts"]}


def tier_of(order, raw):
    """Score a submission against priors only, like the very first player of the day."""
    spec = SPECS[order]
    res = engine.check(spec, raw)
    assert res.result == "ok", (raw, res)
    return engine.tier_for_share(engine.share_at_submit(0, 0, res.prior)), res


class DesignChecks(SimpleTestCase):
    """SPEC §9: every check in the design's check() behaves the same."""

    def reject(self, order, raw):
        res = engine.check(SPECS[order], raw)
        self.assertEqual(res.result, "reject", res)
        return res.message

    def test_decimal_for_a_fraction(self):
        self.assertEqual(self.reject(1, "0.75"), "that’s a decimal. write it as a/b")

    def test_wrong_fraction_value(self):
        self.assertEqual(self.reject(1, "4/3"), "4/3 = 1.333, not 0.75")

    def test_unlisted_equal_fraction_is_ace_level(self):
        tier, res = tier_of(1, "33/44")
        self.assertEqual((tier.key, res.key, res.shown), ("ace", "33/44", "33/44"))

    def test_wrong_transition_message(self):
        self.assertEqual(self.reject(2, "therefore"), "Therefore shows a result, not a contrast.")

    def test_did_you_mean_nonetheless(self):
        res = engine.check(SPECS[2], "nonethless")
        self.assertEqual((res.result, res.suggestion), ("fix", "Nonetheless"))
        # Confirm resubmits the fixed text, which is then accepted.
        tier, ok = tier_of(2, res.suggestion)
        self.assertEqual((ok.key, tier.key), ("nonetheless", "rare"))

    def test_not_prime(self):
        self.assertEqual(self.reject(3, "51"), "51 = 3 × 17, so it isn’t prime")

    def test_did_you_mean_ebullient(self):
        res = engine.check(SPECS[4], "ebulient")
        self.assertEqual((res.result, res.suggestion), ("fix", "Ebullient"))

    def test_point_off_the_line(self):
        self.assertEqual(self.reject(5, "(2,6)"), "2(2) + 1 = 5, not 6")

    def test_unlisted_point_is_ace_level(self):
        tier, res = tier_of(5, "(7, 15)")
        self.assertEqual((tier.key, res.key, res.shown), ("ace", "(7,15)", "(7, 15)"))

    def test_compound_is_not_an_element(self):
        self.assertEqual(self.reject(6, "co2"), "That’s a compound, not an element.")

    def test_square_not_big_enough(self):
        self.assertEqual(self.reject(7, "7"), "7² = 49, not more than 50")

    def test_negative_unlisted_is_ace_level(self):
        tier, res = tier_of(7, "-51")
        self.assertEqual((tier.key, res.key, res.shown), ("ace", "-51", "−51"))


class MoreChecks(SimpleTestCase):
    def test_listed_answers_score_their_prior_tier(self):
        self.assertEqual(tier_of(1, "3/4")[0].key, "common")
        self.assertEqual(tier_of(1, "75/100")[0].key, "over")
        self.assertEqual(tier_of(2, "However")[0].key, "common")
        self.assertEqual(tier_of(3, "89")[0].key, "curve")

    def test_written_form_counts_apart_for_frac_equal(self):
        self.assertEqual(tier_of(1, "6/8")[1].key, "6/8")
        self.assertEqual(tier_of(1, " 6 / 8 ")[1].key, "6/8")

    def test_points_match_by_value(self):
        self.assertEqual(tier_of(5, "(1/2, 2)")[1].key, "(0.5,2)")
        self.assertEqual(tier_of(5, "−1, −1")[1].key, "(-1,-1)")
        self.assertEqual(tier_of(5, "(-1,-1)")[1].shown, "(−1, −1)")

    def test_set_normalization(self):
        self.assertEqual(tier_of(2, "  ON   the other hand. ")[1].key, "on the other hand")
        self.assertEqual(tier_of(2, "otoh")[1].key, "on the other hand")
        self.assertEqual(tier_of(6, "the Oxygen")[1].key, "oxygen")
        self.assertEqual(tier_of(6, "O2")[1].key, "oxygen")

    def test_other_rejects(self):
        cases = [
            (1, "", "type one answer first"),
            (1, "3/0", "you can’t divide by 0"),
            (1, "three quarters", "write it as a fraction, like a/b"),
            (3, "101", "it has to be between 50 and 100"),
            (3, "49", "it has to be between 50 and 100"),
            (3, "53.5", "it has to be a whole number"),
            (2, "banana", "not on the answer key"),
            (5, "two, five", "type it like (2, 5)"),
            (7, "7.5", "it has to be an integer"),
            (7, "-7", "(−7)² = 49, not more than 50"),
        ]
        for order, raw, msg in cases:
            with self.subTest(raw=raw):
                res = engine.check(SPECS[order], raw)
                self.assertEqual((res.result, res.message), ("reject", msg))

    def test_short_typos_are_not_suggested(self):
        self.assertEqual(engine.check(SPECS[2], "yot").result, "reject")

    def test_wrong_map_wins_over_did_you_mean(self):
        self.assertEqual(engine.check(SPECS[4], "happy").message, "That’s the word itself. Go bigger.")


class TierMath(SimpleTestCase):
    def test_thresholds(self):
        for share, key in [(25, "common"), (24.99, "over"), (12, "over"), (11.9, "sharp"), (4, "sharp"),
                           (3.9, "rare"), (1, "rare"), (0.99, "curve"), (0.1, "curve"), (0.09, "ace"), (0, "ace")]:
            with self.subTest(share=share):
                self.assertEqual(engine.tier_for_share(share).key, key)

    def test_share_blends_prior_into_live_counts(self):
        self.assertAlmostEqual(engine.share_at_submit(0, 0, 0.46), 46)
        # After 4,000 answers where nobody said it, the prior is washed out.
        self.assertLess(engine.share_at_submit(0, 4000, 0.46), 5)
        self.assertAlmostEqual(engine.share_at_submit(100, 100, 0), 20)

    def test_altitude_and_share_text(self):
        self.assertEqual(engine.altitude_km(700), 105)
        text = engine.share_text(142, 405, ["ace", "rare", "over", "curve", None, "rare", "curve"])
        self.assertEqual(text, "Actillion #142 \U0001f680\n405\n\U0001f451✈️\U0001f9e0\U0001f680⬛✈️\U0001f680\naptoraprep.com/actillion")


class Rules(SimpleTestCase):
    def test_exact_fractions(self):
        rule = {"eq": ["x", {"div": [3, 4]}]}
        self.assertTrue(engine.holds(rule, {"x": Fraction("0.75")}))
        self.assertTrue(engine.holds({"eq": [{"add": [0.1, 0.2]}, 0.3]}, {}))

    def test_nodes(self):
        x = lambda v: {"x": Fraction(v)}
        self.assertTrue(engine.holds({"mult": [7, "x"]}, x(49)))
        self.assertFalse(engine.holds({"mult": [7, "x"]}, x(50)))
        self.assertTrue(engine.holds({"sq": "x"}, x(81)))
        self.assertFalse(engine.holds({"sq": "x"}, x(80)))
        self.assertTrue(engine.holds({"lt": [{"abs": {"sub": ["x", 4]}}, 3]}, x(6)))
        self.assertTrue(engine.holds({"gt": [{"mod": ["x", 360]}, 0]}, x(390)))
        self.assertTrue(engine.holds({"not": {"int": "x"}}, x("1/2")))
        self.assertTrue(engine.holds({"any": [{"prime": "x"}, {"sq": "x"}]}, x(9)))
        self.assertFalse(engine.holds({"eq": [{"div": [1, "x"]}, 1]}, x(0)))  # no crash on 1/0

    def test_rules_never_execute_code(self):
        for bad in [{"__import__": "os"}, {"eq": ["x", "__import__('os')"]}, {"pow": ["x", 10**9]}, "x > 1"]:
            with self.subTest(bad=bad):
                with self.assertRaises(engine.RuleError):
                    engine.validate_rule(bad, ["x"])

    def test_explain_messages_from_the_rule(self):
        e = lambda rule, v: engine.explain(rule, {"x": Fraction(v)}, {})
        self.assertEqual(e({"mult": [7, "x"]}, 50), "50 isn’t a multiple of 7")
        self.assertEqual(e({"lt": [{"abs": {"sub": ["x", 4]}}, 3]}, 9), "|9 − 4| = 5, not less than 3")
        self.assertEqual(e({"gt": ["x", 10]}, 3), "it has to be more than 10")


class Lines(SimpleTestCase):
    def test_parse_line(self):
        for text, mb in [("y = 3x + 2", (3, 2)), ("y=-x/2+1", (Fraction(-1, 2), 1)), ("2(x + 1)", (2, 2)),
                         ("y = 3x", (3, 0)), ("x", (1, 0))]:
            with self.subTest(text=text):
                self.assertEqual(engine.parse_line(text), (Fraction(mb[0]), Fraction(mb[1])))
        for bad in ["y = x^2", "y = 1/x", "hello", "y = 3x + ", "x = 3"]:
            with self.subTest(bad=bad):
                self.assertIsNone(engine.parse_line(bad))

    def test_slope_parallel_prompt(self):
        spec = engine.PromptSpec(
            kind="expr",
            rule={"all": [{"eq": ["m", 3]}, {"ne": ["b", 2]}]},
            answers=[engine.AnswerSpec("y = 3x", "y = 3x", prior=0.4)],
        )
        self.assertEqual(engine.check(spec, "y = 2x + 1").message, "that line has slope 2, not 3")
        self.assertEqual(engine.check(spec, "y = 3x + 2").message, "that’s the same line. change the y-intercept")
        ok = engine.check(spec, "y=3x+0")
        self.assertEqual((ok.result, ok.key, ok.prior), ("ok", "y=3x", 0.4))
        self.assertEqual(engine.check(spec, "y = 3x - 7").shown, "y = 3x − 7")


class FixtureLoads(TestCase):
    def test_every_sample_prompt_is_valid(self):
        for p in DATA["prompts"]:
            check_prompt_data(p)

    def test_load_puzzle_142(self):
        puzzle = load_puzzle()
        self.assertEqual((puzzle.number, str(puzzle.date)), (142, "2026-12-12"))
        self.assertEqual(puzzle.slots.count(), 7)
        self.assertEqual(Prompt.objects.filter(status="approved").count(), 7)
        self.assertEqual(Answer.objects.filter(prompt__text__contains="prime").count(), 10)
        spec = puzzle.slots.get(order=6).prompt.spec()
        self.assertEqual(engine.check(spec, "air").message, "Air is a mix of gases, not one element.")
        self.assertEqual(Puzzle.objects.count(), 1)

    def test_a_listed_answer_that_breaks_the_rule_is_refused(self):
        bad = dict(DATA["prompts"][2], answers=[{"display": "51", "canonical": "51", "prior": 0.1}])
        with self.assertRaises(ValueError):
            check_prompt_data(bad)
