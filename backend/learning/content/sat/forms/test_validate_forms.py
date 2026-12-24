"""Tests for validate_forms.py: the S99 fixture, copied out to full module length, passes; each rule catches a
broken copy; and the checked-in forms pass (this runs inside the Django suite, so CI covers it).
python3 -I backend/learning/content/sat/forms/test_validate_forms.py"""
import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_forms as vf  # noqa: E402

FIXTURE = HERE / "fixtures" / "S99"
F = "S99"


def _rotate(it, k):
    """A copy of a multiple-choice item whose key sits at choice k (choices and trap codes move with it)."""
    it = copy.deepcopy(it)
    if it["type"] != "mcq":
        return it
    shift = (k - it["answer"]) % 4
    it["choices"] = [it["choices"][(i - shift) % 4] for i in range(4)]
    it["trap_codes"] = {str((int(c) + shift) % 4): code for c, code in it["trap_codes"].items()}
    it["answer"] = k
    return it


def expand(data):
    """The fixture's two questions a module copied out to the module length in facts.md."""
    data = copy.deepcopy(data)
    n_want = vf.COUNT[data["section"]]
    for m in data["modules"]:
        base = m["items"]
        items, mcq = [], 0
        for n in range(1, n_want + 1):
            src = base[(n - 1) % len(base)]
            it = _rotate(src, mcq % 4)
            mcq += src["type"] == "mcq"
            it["id"], it["num"] = vf.item_id(F, m["id"], n), n
            items.append(it)
        m["items"] = items
    return data


def solutions_for(data):
    qs = []
    for m in data["modules"]:
        for it in m["items"]:
            key = it["spr_answers"] if it["type"] == "spr" else it["answer"]
            ans = key[0] if it["type"] == "spr" else key
            qs.append({"id": it["id"], "key": key, "solver_a": {"answer": ans, "work": "a"},
                       "solver_b": {"answer": ans, "work": "b"}, "agree": True, "notes": ""})
    return {"form": F, "section": data["section"], "questions": qs}


class FormCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / F / "solutions").mkdir(parents=True)
        for s in vf.SECTIONS:
            self.save(s, expand(self.fixture(s)))
        shutil.copy(FIXTURE / "scoring.json", self.tmp / F / "scoring.json")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    @staticmethod
    def fixture(name):
        return json.loads((FIXTURE / f"{name}.json").read_text(encoding="utf-8"))

    def load(self, name):
        return json.loads((self.tmp / F / f"{name}.json").read_text(encoding="utf-8"))

    def save(self, name, data, solutions=True):
        (self.tmp / F / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        if solutions and name in vf.SECTIONS:
            (self.tmp / F / "solutions" / f"{name}.json").write_text(json.dumps(solutions_for(data)), encoding="utf-8")

    def errors(self):
        f = vf.Forms(self.tmp, fixture=True)
        f.run()
        return f.errors

    def assertCaught(self, *parts):
        errs = self.errors()
        self.assertTrue(any(all(p in e for p in parts) for e in errs), errs)


class Fixture(FormCase):
    def test_expanded_fixture_passes(self):
        self.assertEqual(self.errors(), [])

    def test_tiny_fixture_fails_on_module_length(self):
        for s in vf.SECTIONS:
            self.save(s, self.fixture(s))
        self.assertCaught("RW1", "has 2 questions; a module has 27")
        self.assertCaught("M1", "has 2 questions; a module has 22")

    def test_cli(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(vf.main(["--root", str(self.tmp), "--fixture"]), 0)
            self.assertEqual(vf.main(["--root", str(self.tmp)]), 1)  # S99 is not a real form code
            self.save("math", self.fixture("math"))
            self.assertEqual(vf.main(["--root", str(self.tmp), "--fixture"]), 1)

    def test_fixture_is_not_a_real_form(self):
        self.assertNotIn(F, vf.Forms().forms())

    def test_form_codes(self):
        shutil.copytree(self.tmp / F, self.tmp / "S21")
        f = vf.Forms(self.tmp)
        f.run()
        self.assertIn("S21: form codes are S01 to S20", f.errors)
        self.assertIn("S99: form codes are S01 to S20", f.errors)


class Rules(FormCase):
    def mutate(self, section, fn):
        d = self.load(section)
        fn(d)
        self.save(section, d)

    def test_time_and_count(self):
        self.mutate("reading_writing", lambda d: d["modules"][0].update(time_minutes=30))
        self.assertCaught("RW1", "time_minutes must be 32")
        self.mutate("math", lambda d: d["modules"][1]["items"].pop())
        self.assertCaught("M2E", "has 21 questions")

    def test_module_order_stage_and_tier(self):
        self.mutate("math", lambda d: d["modules"].reverse())
        self.assertCaught("modules must be ['M1', 'M2E', 'M2H']")
        self.setUp()
        self.mutate("reading_writing", lambda d: d["modules"][2].update(tier="easier"))
        self.assertCaught("RW2H", "tier must be")

    def test_routing(self):
        self.mutate("math", lambda d: d["routing"].update(hard_if_score_at_least=23))
        self.assertCaught("hard_if_score_at_least must be 9 to 17 right answers")
        for n, ok in ((8, False), (9, True), (17, True), (18, False)):
            self.mutate("math", lambda d: d["routing"].update(hard_if_score_at_least=n))
            self.assertEqual(not any("math.json: routing.hard" in e for e in self.errors()), ok, n)
        for n, ok in ((10, False), (11, True), (21, True), (22, False)):
            self.mutate("reading_writing", lambda d: d["routing"].update(hard_if_score_at_least=n))
            self.assertEqual(not any("reading_writing.json: routing.hard" in e for e in self.errors()), ok, n)
        self.mutate("math", lambda d: d["routing"].update(hard_if_score_at_least=12))
        self.mutate("math", lambda d: d["routing"].update(hard_if_score_at_least=12, easy="M2H"))
        self.assertCaught("routing must go after M1 to M2E")

    def test_section_8_tags(self):
        def broken(d):
            it = d["modules"][0]["items"][0]
            it["skill_id"] = "ACT-MATH-U01-S01"
            it["difficulty"] = 6
            it["desmos_able"] = "yes"
            it["est_seconds"] = 5
            it["test_format"] = "BOTH"
            it["secondary_skill_ids"] = ["nope"]
            it["skill"] = "algebra"
        self.mutate("math", broken)
        for part in ("skill_id 'ACT-MATH-U01-S01'", "difficulty must be", "desmos_able must be",
                     "est_seconds must be", "test_format must be SAT", "secondary_skill_ids", "skill 'algebra'"):
            self.assertCaught(f"{F}-M1-01", part)

    def test_missing_tag(self):
        self.mutate("reading_writing", lambda d: d["modules"][0]["items"][0].pop("est_seconds"))
        self.assertCaught(f"{F}-RW1-01", "missing fields ['est_seconds']")

    def test_rw_skill_must_be_rw_and_no_calculator(self):
        def broken(d):
            d["modules"][0]["items"][0]["skill_id"] = "BOTH-MATH-U01-S01"
            d["modules"][0]["items"][1]["desmos_able"] = True
        self.mutate("reading_writing", broken)
        self.assertCaught(f"{F}-RW1-01", "skill_id 'BOTH-MATH-U01-S01'")
        self.assertCaught(f"{F}-RW1-02", "desmos_able must be false on Reading and Writing")

    def test_strategy_skills_are_not_form_skills(self):
        self.mutate("math", lambda d: d["modules"][0]["items"][0].update(skill_id="SAT-MATH-U00-S01"))
        self.assertCaught(f"{F}-M1-01", "not U00/U90/U99")

    def test_trap_codes(self):
        def broken(d):
            it = d["modules"][0]["items"][0]
            wrong = next(k for k in map(str, range(4)) if int(k) != it["answer"])
            it["trap_codes"][wrong] = "not_a_trap"
            it2 = d["modules"][0]["items"][2]
            it2["trap_codes"].pop(next(iter(it2["trap_codes"])))
            it3 = d["modules"][0]["items"][4]
            it3["trap_codes"][next(iter(it3["trap_codes"]))] = "too_narrow"  # a READ trap on a MATH skill
        self.mutate("math", broken)
        self.assertCaught(f"{F}-M1-01", "unknown trap code 'not_a_trap'")
        self.assertCaught(f"{F}-M1-03", "trap_codes needs exactly the wrong choices")
        self.assertCaught(f"{F}-M1-05", "trap code 'too_narrow' doesn't fit")

    def test_spr(self):
        def broken(d):
            spr = next(it for it in d["modules"][0]["items"] if it["type"] == "spr")
            spr["spr_answers"] = ["twelve"]
            spr["common_wrong"]["5"] = "made_up_code"
            spr["choices"] = ["1", "2", "3", "4"]
        self.mutate("math", broken)
        self.assertCaught(f"{F}-M1-02", "spr_answers must list")
        self.assertCaught(f"{F}-M1-02", "common_wrong '5'", "unknown trap code")
        self.assertCaught(f"{F}-M1-02", "choices: null and answer: null")

    def spr(self, d, module=0):
        return next(it for it in d["modules"][module]["items"] if it["type"] == "spr")

    def spr_errors(self, answers, common_wrong=None):
        """Errors on the first SPR question of M1 with these accepted answers."""
        def set_answers(d):
            it = self.spr(d)
            it["spr_answers"] = answers
            it["common_wrong"] = common_wrong or {}
        self.mutate("math", set_answers)
        sid = self.spr(self.load("math"))["id"]
        return [e for e in self.errors() if sid in e]

    def test_spr_answer_box(self):
        # Bluebook: 5 characters for a positive answer, 6 for a negative one (the sign counts).
        for ok in (["15"], ["12345"], ["-12345"], ["35/2", "17.5"], [".5"], ["-3/4"], ["100/3"], ["0.125"]):
            self.assertEqual(self.spr_errors(ok), [], ok)
        for bad in (["123456"], ["-123456"], ["1/1024"], ["0.6667"], ["-1/1024"]):
            self.assertTrue(any("doesn't fit the answer box" in e for e in self.spr_errors(bad)), bad)

    def test_spr_zero_denominator(self):
        self.assertTrue(any("divides by zero" in e for e in self.spr_errors(["3/0"])))
        self.assertTrue(any("divides by zero" in e for e in self.spr_errors(["3/00"])))

    def test_spr_exact_value_only(self):
        errs = self.spr_errors(["2/3", ".6667"])
        self.assertTrue(any("'.6667' is '2/3' cut short" in e for e in errs), errs)
        self.assertTrue(any("'0.666' is '2/3' cut short" in e for e in self.spr_errors(["2/3", "0.666"])))
        self.assertEqual(self.spr_errors(["2/3"]), [])
        self.assertEqual(self.spr_errors(["5/4", "1.25"]), [])

    def test_common_wrong_is_not_a_right_answer(self):
        for wrong in ("15", "15.0", "30/2"):
            errs = self.spr_errors(["15"], {wrong: "wrong_quantity"})
            self.assertTrue(any(f"common_wrong {wrong!r} is an accepted answer" in e for e in errs), (wrong, errs))
        errs = self.spr_errors(["2/3"], {".6667": "partial_step"})
        self.assertTrue(any("common_wrong '.6667' is an accepted answer" in e for e in errs), errs)
        self.assertEqual(self.spr_errors(["2/3"], {".67": "wrong_quantity"}), [])

    def test_box_decimals(self):
        from fractions import Fraction
        self.assertEqual(vf.box_decimals(Fraction(2, 3)), {".6666", ".6667", "0.666", "0.667"})
        self.assertEqual(vf.box_decimals(Fraction(-2, 3)), {"-.6666", "-.6667", "-0.666", "-0.667"})
        self.assertEqual(vf.box_decimals(Fraction(35, 3)), {"11.66", "11.67"})
        self.assertEqual(vf.box_decimals(Fraction(35, 2)), set())

    def test_skill_matches_section(self):
        def broken(d):
            d["modules"][0]["items"][0]["skill"] = "lin.one_var"
        self.mutate("reading_writing", broken)
        self.assertCaught(f"{F}-RW1-01", "skill 'lin.one_var' belongs to the other section")
        self.mutate("math", lambda d: d["modules"][0]["items"][0].update(skill="craft.words_in_context"))
        self.assertCaught(f"{F}-M1-01", "skill 'craft.words_in_context' belongs to the other section")

    def test_secondary_skills_are_sat_or_both(self):
        self.mutate("math", lambda d: d["modules"][0]["items"][0].update(secondary_skill_ids=["ACT-MATH-U01-S01"]))
        self.assertCaught(f"{F}-M1-01", "must be SAT or BOTH skills, not ACT only")

    def test_duplicate_choices(self):
        def broken(d):
            ch = d["modules"][0]["items"][0]["choices"]
            ch[1] = " " + ch[0].upper() + " "
        self.mutate("math", broken)
        self.assertCaught(f"{F}-M1-01", "two choices are the same")

    def test_passage_must_be_a_string(self):
        self.mutate("reading_writing", lambda d: d["modules"][0]["items"][0].update(passage=[f"{F}-RW1-P01"]))
        self.assertCaught(f"{F}-RW1-01", "passage must be one passage ID")
        self.mutate("math", lambda d: d["modules"][0]["items"][0].update(passage=["x"]))
        self.assertCaught(f"{F}-M1-01", "passage must be one passage ID")

    def test_passage_source(self):
        self.mutate("reading_writing", lambda d: d["modules"][0]["passages"][0].update(source="  "))
        self.assertCaught("RW1 passage 1", "passage source is empty")

    def test_section_notes_have_no_dashes(self):
        self.mutate("math", lambda d: d.update(notes="Draft—checked once."))
        self.assertCaught(f"{F}/math.json", "an em dash outside test text")

    def test_spr_is_math_only(self):
        def broken(d):
            it = d["modules"][0]["items"][0]
            it.update(type="spr", choices=None, answer=None, spr_answers=["4"], trap_codes={})
        self.mutate("reading_writing", broken)
        self.assertCaught(f"{F}-RW1-01", "spr) are Math only")

    def test_passages(self):
        self.mutate("reading_writing", lambda d: d["modules"][0]["items"][0].update(passage=f"{F}-RW2E-P01"))
        self.assertCaught(f"{F}-RW1-01", "needs a passage from its module")
        self.setUp()
        self.mutate("reading_writing", lambda d: d["modules"][1]["passages"][0].pop("notes"))
        self.assertCaught("RW2E passage 1", "needs paragraphs, parts")

    def test_key_balance(self):
        def lopsided(d):
            for it in d["modules"][0]["items"]:
                if it["type"] == "mcq":
                    it.update(_rotate(it, 0))
        self.mutate("reading_writing", lopsided)
        self.assertCaught("RW1", "choice A is the key for 100%")

    def test_dashes(self):
        def broken(d):
            d["modules"][0]["items"][0]["explanation"] += " A pause—then more."
            d["modules"][0]["passages"][0]["paragraphs"][0] += " A pause—in the passage is fine."
        self.mutate("reading_writing", broken)
        errs = [e for e in self.errors() if "dash" in e]
        self.assertEqual(len(errs), 1, errs)
        self.assertIn("an em dash outside test text", errs[0])
        self.mutate("reading_writing", lambda d: d["modules"][0]["passages"][0]["paragraphs"].append("1990–2000"))
        self.assertCaught("an en dash")

    def test_status(self):
        self.mutate("math", lambda d: d.update(status="live"))
        self.assertCaught("status must be draft or published")


class Scoring(FormCase):
    def mutate(self, fn):
        d = self.load("scoring")
        fn(d)
        self.save("scoring", d)

    def test_estimated_flag_and_total(self):
        self.mutate(lambda d: d.update(is_estimated=False, total={"min": 400, "max": 1600}))
        self.assertCaught("is_estimated must be true")
        self.assertCaught("total must be")

    def test_tables(self):
        def broken(d):
            rw = d["sections"]["reading_writing"]["raw_to_scale"]
            rw["easier"] = rw["easier"][:-1]
            m = d["sections"]["math"]["raw_to_scale"]
            m["harder"][10], m["harder"][11] = m["harder"][11] + 10, m["harder"][11]
        self.mutate(broken)
        self.assertCaught("reading_writing easier", "needs 55 scores")
        self.assertCaught("math harder", "never go down")

    def test_tiers_compare(self):
        def broken(d):
            t = d["sections"]["math"]["raw_to_scale"]
            t["easier"] = [min(800, v + 100) for v in t["harder"]]
            t["easier"][0] = 200
        self.mutate(broken)
        self.assertCaught("math", "harder tier never scores below the easier tier")

    def test_easier_tier_tops_out_below_800(self):
        self.mutate(lambda d: d["sections"]["math"]["raw_to_scale"]["easier"].__setitem__(-1, 800))
        self.assertCaught("math", "easier tier's top score must be below 800")

    def test_tiers_differ(self):
        def same(d):
            t = d["sections"]["reading_writing"]["raw_to_scale"]
            t["easier"] = list(t["harder"])
        self.mutate(same)
        self.assertCaught("reading_writing", "easier and harder tables are the same")

    def test_method_has_no_dashes(self):
        self.mutate(lambda d: d.update(method="A base curve—shifted per form."))
        self.assertCaught("scoring.json", "an em dash in method")

    def test_perfect_harder_is_800(self):
        self.mutate(lambda d: d["sections"]["reading_writing"]["raw_to_scale"]["harder"].__setitem__(-1, 790))
        self.assertCaught("perfect raw score on the harder tier must score 800")


class Solutions(FormCase):
    def mutate(self, section, fn):
        path = self.tmp / F / "solutions" / f"{section}.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        fn(d)
        path.write_text(json.dumps(d), encoding="utf-8")

    def test_every_question_in_order(self):
        self.mutate("math", lambda d: d["questions"].pop(3))
        self.assertCaught("solutions/math.json", "questions must list every question")

    def test_key_must_match(self):
        self.mutate("reading_writing", lambda d: d["questions"][0].update(key=3))
        self.assertCaught(f"{F}-RW1-01", "is not the question's current key")

    def test_agree_needs_matching_answers(self):
        self.mutate("math", lambda d: d["questions"][1]["solver_b"].update(answer="16"))
        self.assertCaught(f"{F}-M1-02", "agree is true but")

    def test_spr_answers_compare_as_numbers(self):
        self.mutate("math", lambda d: d["questions"][1]["solver_b"].update(answer="15.0"))
        self.assertEqual(self.errors(), [])

    def test_disagreement_needs_notes_and_resolved_shape(self):
        def broken(d):
            q = d["questions"][0]
            q["agree"] = False
            q["resolved"] = {"by": "Lane 5"}
        self.mutate("reading_writing", broken)
        self.assertCaught(f"{F}-RW1-01", "a disagreement needs notes")
        self.assertCaught(f"{F}-RW1-01", "resolved must be {by, note}")

    def test_identical_solver_work(self):
        def copied(d):
            d["questions"][0]["solver_a"]["work"] = "Distribute, then  solve:\nx = 11."
            d["questions"][0]["solver_b"]["work"] = " Distribute, then solve: x = 11. "
            # Near-identical write-ups from two blind solvers are fine: only an exact copy fails.
            d["questions"][1]["solver_a"]["work"] = "Rate: 84 / 6 = 14 a minute, so 210 / 14 = 15."
            d["questions"][1]["solver_b"]["work"] = "Rate: 84 / 6 = 14 a minute, and 210 / 14 = 15."
            d["questions"][2]["solver_a"]["work"] = "Same text."
            d["questions"][2]["solver_b"]["work"] = "same text."
        self.mutate("math", copied)
        errs = [e for e in self.errors() if "work is identical" in e]
        self.assertEqual(len(errs), 1, errs)
        self.assertIn(f"{F}-M1-01", errs[0])

    def test_solutions_have_no_dashes(self):
        self.mutate("math", lambda d: d["questions"][0]["solver_a"].update(work="Distribute—then solve."))
        self.assertCaught("solutions/math.json", "an em dash in solver work")

    def test_missing_file(self):
        (self.tmp / F / "solutions" / "math.json").unlink()
        self.assertCaught("solutions/math.json", "can't read")


class RealForms(unittest.TestCase):
    """The checked-in forms pass. Writers add S01 to S20; until then there are none."""

    def test_checked_in_forms_pass(self):
        f = vf.Forms()
        f.run()
        self.assertEqual(f.errors, [], "\n".join(f.errors[:20]))


if __name__ == "__main__":
    unittest.main()
