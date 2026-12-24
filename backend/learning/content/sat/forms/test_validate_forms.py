"""Tests for validate_forms.py: the S99 fixture, copied out to full module length, passes; each rule catches a
broken copy; and the checked-in forms pass (this runs inside the Django suite, so CI covers it).
python3 -I -m unittest backend/learning/content/sat/forms/test_validate_forms.py"""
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
        f = vf.Forms(self.tmp)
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
            self.assertEqual(vf.main(["--root", str(self.tmp)]), 0)
            self.save("math", self.fixture("math"))
            self.assertEqual(vf.main(["--root", str(self.tmp)]), 1)

    def test_fixture_is_not_a_real_form(self):
        self.assertNotIn(F, vf.Forms().forms())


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
        self.assertCaught("hard_if_score_at_least must be a number of right answers, 1 to 22")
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
        self.mutate("math", lambda d: d["questions"][1]["solver_b"].update(answer="13"))
        self.assertCaught(f"{F}-M1-02", "agree is true but")

    def test_spr_answers_compare_as_numbers(self):
        self.mutate("math", lambda d: d["questions"][1]["solver_b"].update(answer="12.0"))
        self.assertEqual(self.errors(), [])

    def test_disagreement_needs_notes_and_resolved_shape(self):
        def broken(d):
            q = d["questions"][0]
            q["agree"] = False
            q["resolved"] = {"by": "Lane 5"}
        self.mutate("reading_writing", broken)
        self.assertCaught(f"{F}-RW1-01", "a disagreement needs notes")
        self.assertCaught(f"{F}-RW1-01", "resolved must be {by, note}")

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
