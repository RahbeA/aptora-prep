"""Check SAT practice forms (S01-S20) against the form contract in README.md in this folder.

Each form is learning/content/sat/forms/<form>/ with reading_writing.json, math.json and scoring.json, plus the
two-solver work in solutions/reading_writing.json and solutions/math.json. Module counts and times come from
content/videos/facts.md. Question tags follow CONTENT_PLAN section 8.

Stdlib only, no database:  python3 -I backend/learning/content/sat/forms/validate_forms.py [--root DIR] [FORM ...]
Exit code 1 when anything is wrong.
"""
from __future__ import annotations

import argparse
import ast
import csv
import difflib
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE.parents[1]  # backend/learning/content
REPO = CONTENT.parents[2]

sys.path.insert(0, str(CONTENT / "course_drafts"))
from solutions_check import matches  # noqa: E402

sys.path.insert(0, str(REPO / "content" / "videos"))
from validate_manifest import DASH_NAMES, DASHES  # noqa: E402

FORM_CODE = re.compile(r"^S(?:0[1-9]|1\d|20)$")  # the 20 real forms
FOLDER = re.compile(r"^S\d{2}$")
FIXTURE_FORM = "S99"  # fixtures/S99, the example form the tests use; never a real form
SECTIONS = ("reading_writing", "math")
SECTION_PREFIX = {"reading_writing": "RW", "math": "M"}
# facts.md: Reading and Writing is two 32-minute modules of 27; Math is two 35-minute modules of 22.
MODULES = {
    "reading_writing": {"RW1": (1, None), "RW2E": (2, "easier"), "RW2H": (2, "harder")},
    "math": {"M1": (1, None), "M2E": (2, "easier"), "M2H": (2, "harder")},
}
COUNT = {"reading_writing": 27, "math": 22}
# Our rule, not a College Board figure: module 1 routes to the harder module 2 at 40% to 80% right.
ROUTING_RANGE = {s: (math.ceil(0.4 * n), math.floor(0.8 * n)) for s, n in COUNT.items()}
# The category code's prefix says its section.
SKILL_SECTION = {"craft": "reading_writing", "info": "reading_writing", "conv": "reading_writing",
                 "expr": "reading_writing", "lin": "math", "adv": "math", "data": "math", "geom": "math"}
MINUTES = {"reading_writing": 32, "math": 35}
MAX_RAW = {s: 2 * COUNT[s] for s in SECTIONS}
TIERS = ("easier", "harder")
SCALE_MIN, SCALE_MAX = 200, 800

SECTION_FIELDS = {"form", "test", "section", "version", "status", "notes", "routing", "modules"}
ROUTING_FIELDS = {"after", "easy", "hard", "hard_if_score_at_least"}
MODULE_FIELDS = {"id", "section", "stage", "tier", "title", "time_minutes", "directions", "passages", "items"}
PASSAGE_FIELDS = {"id", "genre", "source", "paragraphs", "parts", "table", "notes"}
ITEM_REQUIRED = {"id", "num", "type", "stem", "choices", "answer", "explanation", "skill", "skill_id",
                 "secondary_skill_ids", "difficulty", "trap_codes", "desmos_able", "est_seconds", "test_format"}
ITEM_OPTIONAL = {"passage", "table", "spr_answers", "common_wrong", "tags"}
SCORING_FIELDS = {"form", "test", "is_estimated", "method", "total", "sections"}
STATUSES = ("draft", "published")
SOL_TOP = {"form", "section", "questions"}
SOL_Q = {"id", "key", "solver_a", "solver_b", "agree", "notes"}
SOL_OPTIONAL = {"resolved"}
STRATEGY_UNIT = re.compile(r"-U(00|90|99)$")
# A student-produced response: an integer, decimal or fraction, optionally negative ("540.8", "-3/4", ".5").
SPR_ANSWER = re.compile(r"^-?(?:\d+(?:\.\d+)?|\.\d+|\d+/\d+)$")
# facts.md (Bluebook directions): up to 5 characters for a positive answer, 6 for a negative one (with the sign).
SPR_MAX_POSITIVE, SPR_MAX_NEGATIVE = 5, 6
# Solver A and B work this alike (after case, spacing and punctuation) is one solver's work twice.
SOLVER_MAX_SIMILARITY = 0.85
# Em dashes may appear in the text a student reads as test content (a punctuation question needs them),
# never in explanations or directions; en dashes and the other dash forms never.
TEST_TEXT = {"paragraphs", "parts", "stem", "choices", "notes"}
KEY_MIN_ITEMS, KEY_MAX_SHARE = 8, 0.40


def item_id(form, module, num):
    return f"{form}-{module}-{num:02d}"


def passage_id(form, module, num):
    return f"{form}-{module}-P{num:02d}"


ITEM_ID = re.compile(r"^(S\d{2})-(RW1|RW2E|RW2H|M1|M2E|M2H)-(\d{2})$")
PASSAGE_ID = re.compile(r"^(S\d{2})-(RW1|RW2E|RW2H|M1|M2E|M2H)-P(\d{2})$")


def sat_skill_codes():
    """The SAT category codes (craft.words_in_context, lin.systems, ...) SAT-DX1 uses, read from sat_diagnostic.py
    without importing it (it needs Django)."""
    tree = ast.parse((CONTENT / "sat_diagnostic.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "SKILL_MAP" for t in node.targets):
            return set(ast.literal_eval(node.value))
    raise RuntimeError("SKILL_MAP not found in sat_diagnostic.py")


def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def _dash_text(o, allow_em=False):
    """Text to check for dashes: em dashes are dropped from TEST_TEXT fields."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _dash_text(v, allow_em or k in TEST_TEXT)
    elif isinstance(o, list):
        for v in o:
            yield from _dash_text(v, allow_em)
    elif isinstance(o, str):
        yield o.replace("—", "") if allow_em else o


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def spr_value(text):
    """An SPR answer string as an exact Fraction, or None (not a number, or a zero denominator)."""
    if not isinstance(text, str) or not SPR_ANSWER.match(text):
        return None
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def spr_fits(text):
    """Whether the answer fits Bluebook's box: 5 characters, or 6 with a minus sign."""
    return len(text) <= (SPR_MAX_NEGATIVE if text.startswith("-") else SPR_MAX_POSITIVE)


def box_decimals(value):
    """The decimals a student may enter for an exact value that doesn't fit the box: the value truncated or
    rounded at the last digit that fits, with or without a leading 0 (2/3: .6666, .6667, 0.666, 0.667).
    The same rule as learning.graders.Spr."""
    neg, a = value < 0, abs(value)
    width = SPR_MAX_NEGATIVE - 1 if neg else SPR_MAX_POSITIVE  # characters left for digits and the point
    whole = math.floor(a)
    out = set()
    for lead in (("", "0") if whole == 0 else (str(whole),)):
        places = width - len(lead) - 1
        if places < 1:
            continue
        for n in {math.floor(a * 10**places), math.floor(a * 10**places + Fraction(1, 2))}:
            w, f = divmod(n, 10**places)
            if Fraction(n, 10**places) == a or (str(w) if w else lead) != lead:
                continue  # exact (so not cut short), or rounding carried into the whole number
            out.add(f"{'-' if neg else ''}{lead}.{str(f).rjust(places, '0')}")
    return out


def _same_work(a, b):
    norm = lambda t: " ".join(re.sub(r"[^\w\s]", " ", t.lower()).split())  # noqa: E731
    a, b = norm(a), norm(b)
    return a == b or difflib.SequenceMatcher(None, a, b).ratio() >= SOLVER_MAX_SIMILARITY


class Forms:
    def __init__(self, root=HERE, content=REPO / "content", fixture=False):
        self.root = Path(root)
        self.content = Path(content)
        self.fixture = fixture  # allow the S99 test fixture
        self.errors = []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    # ---- reference data ----
    def load_refs(self):
        cm = list(csv.DictReader((self.content / "course-map/course-map.csv").read_text(encoding="utf-8").splitlines()))
        self.skills = {r["skill_id"]: r for r in cm}
        traps = list(csv.DictReader((self.content / "course-map/traps.csv").read_text(encoding="utf-8").splitlines()))
        self.trap_skills = {r["trap_code"]: set(filter(None, r["skill_ids"].split(";"))) for r in traps}
        self.sat_codes = sat_skill_codes()

    def skill_fits(self, skill_id, section):
        """A form question's course-map skill: an SAT or BOTH skill of the section, never a strategy unit's."""
        sk = self.skills.get(skill_id)
        if not sk or STRATEGY_UNIT.search(sk["unit_id"]) or sk["test"] not in ("SAT", "BOTH"):
            return False
        return sk["section"] in (("RW", "ENG", "READ") if section == "reading_writing" else ("MATH",))

    def trap_fits(self, code, skill_id):
        """The same rule as validate_drafts: the trap's traps.csv row lists the skill, or a skill of the same
        section on a compatible test (SAT, or BOTH, which covers ACT and SAT)."""
        listed = self.trap_skills.get(code) or set()
        sk = self.skills.get(skill_id)
        if sk is None or skill_id in listed:
            return True
        return any(o and o["section"] == sk["section"] and o["test"] in (sk["test"], "BOTH")
                   for o in (self.skills.get(s) for s in listed))

    def check_trap(self, where, code, skill_id):
        if code not in self.trap_skills:
            self.err(where, f"unknown trap code {code!r} (not in traps.csv)")
        elif not self.trap_fits(code, skill_id):
            self.err(where, f"trap code {code!r} doesn't fit {skill_id}'s section")

    # ---- one question ----
    def check_item(self, where, it, section, module, form, passages):
        if not isinstance(it, dict):
            return self.err(where, "is not an object")
        missing = ITEM_REQUIRED - set(it)
        if missing:
            self.err(where, f"missing fields {sorted(missing)}")
        extra = set(it) - ITEM_REQUIRED - ITEM_OPTIONAL
        if extra:
            self.err(where, f"unknown fields {sorted(extra)}")
        kind = it.get("type")
        if kind not in ("mcq", "spr"):
            return self.err(where, "type must be mcq or spr")
        if kind == "spr" and section != "math":
            self.err(where, "student-produced responses (spr) are Math only")
        pid = it.get("passage")
        if "passage" in it and not isinstance(pid, str):
            self.err(where, "passage must be one passage ID (a string)")
        elif section == "reading_writing":
            if pid not in passages:
                self.err(where, "every Reading and Writing question needs a passage from its module")
        elif "passage" in it and pid not in passages:
            self.err(where, f"passage {pid!r} is not in module {module}")
        if not isinstance(it.get("stem"), str) or not it.get("stem", "").strip():
            self.err(where, "stem is empty")
        if not isinstance(it.get("explanation"), str) or not it.get("explanation", "").strip():
            self.err(where, "explanation is empty")
        sid = it.get("skill_id")
        code = it.get("skill")
        if code not in self.sat_codes:
            self.err(where, f"skill {code!r} must be an SAT category code from sat_diagnostic.SKILL_MAP")
        elif SKILL_SECTION.get(code.split(".")[0]) != section:
            self.err(where, f"skill {code!r} belongs to the other section (craft, info, conv and expr are Reading "
                            "and Writing; lin, adv, data and geom are Math)")
        if not self.skill_fits(sid, section):
            self.err(where, f"skill_id {sid!r} must be a course-map SAT or BOTH skill of this section (not U00/U90/U99)")
        sec = it.get("secondary_skill_ids")
        if (not isinstance(sec, list) or len(sec) > 2 or len(set(sec)) != len(sec) or sid in sec
                or any(not isinstance(s, str) or s not in self.skills for s in sec)):
            self.err(where, "secondary_skill_ids must be 0 to 2 other course-map skills")
        elif any(self.skills[s]["test"] not in ("SAT", "BOTH") for s in sec):
            self.err(where, "secondary_skill_ids must be SAT or BOTH skills, not ACT only")
        if not _int(it.get("difficulty")) or not 1 <= it["difficulty"] <= 5:
            self.err(where, "difficulty must be a whole number 1 to 5 (3 is a typical test question)")
        if it.get("test_format") != "SAT":
            self.err(where, "test_format must be SAT")
        if not isinstance(it.get("desmos_able"), bool):
            self.err(where, "desmos_able must be true or false")
        elif it["desmos_able"] and section != "math":
            self.err(where, "desmos_able must be false on Reading and Writing (no calculator)")
        if not _int(it.get("est_seconds")) or not 10 <= it["est_seconds"] <= 600:
            self.err(where, "est_seconds must be a whole number of seconds from 10 to 600")
        tc = it.get("trap_codes")
        if not isinstance(tc, dict):
            return self.err(where, "trap_codes must map a wrong choice index to a trap code")
        if kind == "mcq":
            ch = it.get("choices")
            if not isinstance(ch, list) or len(ch) != 4 or not all(isinstance(c, str) and c.strip() for c in ch):
                return self.err(where, "a multiple-choice question has exactly 4 non-empty choices")
            if len({" ".join(c.lower().split()) for c in ch}) != 4:
                self.err(where, "two choices are the same")
            if not _int(it.get("answer")) or not 0 <= it["answer"] <= 3:
                return self.err(where, "answer must be the index of the right choice, 0 to 3")
            wrong = {str(i) for i in range(4) if i != it["answer"]}
            if set(tc) != wrong:
                self.err(where, f"trap_codes needs exactly the wrong choices {sorted(wrong)}")
            if "spr_answers" in it or "common_wrong" in it:
                self.err(where, "spr_answers and common_wrong are for student-produced responses only")
        else:
            if it.get("choices") is not None or it.get("answer") is not None:
                self.err(where, "a student-produced response has choices: null and answer: null")
            sa = it.get("spr_answers")
            if not isinstance(sa, list) or not sa or not all(isinstance(a, str) and SPR_ANSWER.match(a) for a in sa):
                self.err(where, "spr_answers must list the accepted answers as strings like \"540.8\" or \"-3/4\"")
                sa = []
            self.check_spr_answers(where, sa)
            if tc:
                self.err(where, "trap_codes is {} on a student-produced response; use common_wrong")
            cw = it.get("common_wrong", {})
            if not isinstance(cw, dict):
                self.err(where, "common_wrong must map a wrong answer to a trap code")
                cw = {}
            keys = [v for v in map(spr_value, sa) if v is not None]
            for ans, code in cw.items():
                v = spr_value(ans)
                if ans in sa or (v is not None and v in keys) or any(ans in box_decimals(k) for k in keys):
                    self.err(where, f"common_wrong {ans!r} is an accepted answer (the runner grades it right)")
                self.check_trap(f"{where} common_wrong {ans!r}", code, sid)
        for k, code in tc.items():
            self.check_trap(f"{where} choice {k}", code, sid)
        if "table" in it:
            self.check_table(where, it["table"])

    def check_spr_answers(self, where, sa):
        """Each answer fits the box and is an exact value; rounded copies of another answer are left out,
        because the runner accepts those anyway."""
        vals = {}
        for a in sa:
            if "/" in a and not a.split("/")[1].strip("0"):
                self.err(where, f"spr_answers {a!r} divides by zero")
                continue
            if not spr_fits(a):
                self.err(where, f"spr_answers {a!r} doesn't fit the answer box ({SPR_MAX_POSITIVE} characters, "
                                f"{SPR_MAX_NEGATIVE} for a negative answer); give a form that fits, or pick numbers "
                                "whose answer can be entered")
            v = spr_value(a)
            if v is not None:
                vals[a] = v
        for a, v in vals.items():
            for b, w in vals.items():
                if v != w and b in box_decimals(v):
                    self.err(where, f"spr_answers {b!r} is {a!r} cut short; list the exact value only "
                                    "(the runner accepts truncated and rounded entries)")

    def check_table(self, where, t):
        if (not isinstance(t, dict) or not isinstance(t.get("headers"), list) or not isinstance(t.get("rows"), list)
                or any(not isinstance(r, list) or len(r) != len(t["headers"]) for r in t["rows"])):
            self.err(where, "table must be {headers: [...], rows: [[...], ...]} with a cell per header")

    def check_passage(self, where, p):
        if not isinstance(p, dict) or not {"id", "genre", "source"} <= set(p) or set(p) - PASSAGE_FIELDS:
            return self.err(where, f"a passage has id, genre and source, then paragraphs or parts (fields {sorted(PASSAGE_FIELDS)})")
        for f in ("genre", "source"):
            if not isinstance(p.get(f), str) or not p[f].strip():
                self.err(where, f"passage {f} is empty")
        has_paras = isinstance(p.get("paragraphs"), list) and p["paragraphs"] and all(isinstance(x, str) for x in p["paragraphs"])
        parts = p.get("parts")
        has_parts = (isinstance(parts, list) and len(parts) >= 2 and all(
            isinstance(x, dict) and isinstance(x.get("label"), str) and isinstance(x.get("paragraphs"), list) and x["paragraphs"]
            for x in parts))
        has_notes = isinstance(p.get("notes"), list) and p["notes"] and all(isinstance(x, str) for x in p["notes"])
        if not (has_paras or has_parts or has_notes):
            self.err(where, "a passage needs paragraphs, parts (paired texts, each {label, paragraphs}) or notes")
        if "table" in p:
            self.check_table(where, p["table"])

    # ---- one section file ----
    def check_section(self, form, section, data):
        where = f"{form}/{section}.json"
        if not isinstance(data, dict):
            return self.err(where, "is not an object"), []
        if set(data) != SECTION_FIELDS:
            self.err(where, f"fields must be exactly {sorted(SECTION_FIELDS)}")
        if data.get("form") != form or data.get("test") != "SAT" or data.get("section") != section:
            self.err(where, f"form, test and section must be {form!r}, 'SAT' and {section!r}")
        if not _int(data.get("version")) or data["version"] < 1:
            self.err(where, "version must be a whole number from 1")
        if data.get("status") not in STATUSES:
            self.err(where, "status must be draft or published (only Rahbe publishes)")
        want = MODULES[section]
        stage1 = next(m for m, (st, _) in want.items() if st == 1)
        easy = next(m for m, (_, t) in want.items() if t == "easier")
        hard = next(m for m, (_, t) in want.items() if t == "harder")
        r = data.get("routing")
        if not isinstance(r, dict) or set(r) != ROUTING_FIELDS:
            self.err(where, f"routing must be exactly {sorted(ROUTING_FIELDS)}")
        else:
            if (r["after"], r["easy"], r["hard"]) != (stage1, easy, hard):
                self.err(where, f"routing must go after {stage1} to {easy} (easier) or {hard} (harder)")
            lo, hi = ROUTING_RANGE[section]
            if not _int(r["hard_if_score_at_least"]) or not lo <= r["hard_if_score_at_least"] <= hi:
                self.err(where, f"routing.hard_if_score_at_least must be {lo} to {hi} right answers "
                                f"(40% to 80% of module 1's {COUNT[section]})")
        mods = data.get("modules")
        if not isinstance(mods, list) or [m.get("id") if isinstance(m, dict) else None for m in mods] != list(want):
            self.err(where, f"modules must be {list(want)}, in that order")
            return []
        items = []
        for m in mods:
            mid = m["id"]
            mw = f"{where} {mid}"
            if set(m) != MODULE_FIELDS:
                self.err(mw, f"fields must be exactly {sorted(MODULE_FIELDS)}")
            stage, tier = want[mid]
            if m.get("section") != section or m.get("stage") != stage or m.get("tier") != tier:
                self.err(mw, f"section, stage and tier must be {section!r}, {stage} and {tier!r}")
            if m.get("time_minutes") != MINUTES[section]:
                self.err(mw, f"time_minutes must be {MINUTES[section]} (content/videos/facts.md)")
            for f in ("title", "directions"):
                if not isinstance(m.get(f), str) or not m.get(f, "").strip():
                    self.err(mw, f"{f} is empty")
            passages = {}
            for i, p in enumerate(m.get("passages") or [], 1):
                pw = f"{mw} passage {i}"
                self.check_passage(pw, p)
                pid = p.get("id") if isinstance(p, dict) else None
                if pid != passage_id(form, mid, i):
                    self.err(pw, f"id must be {passage_id(form, mid, i)}")
                if isinstance(pid, str):
                    passages[pid] = p
            mitems = m.get("items")
            if not isinstance(mitems, list):
                self.err(mw, "items must be a list")
                continue
            if len(mitems) != COUNT[section]:
                self.err(mw, f"has {len(mitems)} questions; a module has {COUNT[section]} (content/videos/facts.md)")
            used = set()
            for n, it in enumerate(mitems, 1):
                iw = f"{mw} question {n}"
                if isinstance(it, dict):
                    if it.get("id") != item_id(form, mid, n) or it.get("num") != n:
                        self.err(iw, f"id and num must be {item_id(form, mid, n)} and {n}")
                    iw = f"{where} {it.get('id')}"
                    if isinstance(it.get("passage"), str):
                        used.add(it["passage"])
                self.check_item(iw, it, section, mid, form, passages)
                items.append(it)
            unused = sorted(set(passages) - used, key=str)
            if unused:
                self.err(mw, f"passages no question uses: {unused}")
            self.check_key_balance(mw, mitems)
        # The section's own notes are for reviewers; a passage's notes are test text.
        text = "\n".join([*_dash_text({k: v for k, v in data.items() if k != "notes"}), *_strings(data.get("notes"))])
        self.check_dashes(where, text, "outside test text (passages, stems, choices)")
        return items

    def check_dashes(self, where, text, place):
        for d in DASHES:
            if d in text:
                self.err(where, f"has {DASH_NAMES[d]} {place}; use a colon, comma or parentheses")

    def check_key_balance(self, where, items):
        keys = [it.get("answer") for it in items if isinstance(it, dict) and it.get("type") == "mcq"]
        if len(keys) < KEY_MIN_ITEMS:
            return
        for k in range(4):
            share = keys.count(k) / len(keys)
            if share > KEY_MAX_SHARE:
                self.err(where, f"choice {'ABCD'[k]} is the key for {share:.0%} of multiple-choice questions (at most {KEY_MAX_SHARE:.0%})")

    # ---- scoring ----
    def check_scoring(self, form, data):
        where = f"{form}/scoring.json"
        if not isinstance(data, dict) or set(data) != SCORING_FIELDS:
            return self.err(where, f"fields must be exactly {sorted(SCORING_FIELDS)}")
        if data["form"] != form or data["test"] != "SAT":
            self.err(where, f"form and test must be {form!r} and 'SAT'")
        self.check_dashes(where, "\n".join(_strings(data.get("method"))), "in method")
        if data["is_estimated"] is not True:
            self.err(where, "is_estimated must be true until the tables are equated against real results")
        if not isinstance(data["method"], str) or not data["method"].strip():
            self.err(where, "method must say how the tables were made")
        if data["total"] != {"min": 400, "max": 1600, "rule": "sum of the two section scores"}:
            self.err(where, 'total must be {"min": 400, "max": 1600, "rule": "sum of the two section scores"}')
        secs = data["sections"]
        if not isinstance(secs, dict) or set(secs) != set(SECTIONS):
            return self.err(where, f"sections must be exactly {list(SECTIONS)}")
        for s in SECTIONS:
            sw = f"{where} {s}"
            sec = secs[s]
            if not isinstance(sec, dict) or set(sec) != {"max_raw", "raw_to_scale"}:
                self.err(sw, "must be {max_raw, raw_to_scale}")
                continue
            if sec["max_raw"] != MAX_RAW[s]:
                self.err(sw, f"max_raw must be {MAX_RAW[s]} (module 1 plus module 2)")
            tables = sec["raw_to_scale"]
            if not isinstance(tables, dict) or set(tables) != set(TIERS):
                self.err(sw, "raw_to_scale must have an easier and a harder table (by the module 2 tier)")
                continue
            ok = True
            for tier in TIERS:
                t = tables[tier]
                tw = f"{sw} {tier}"
                if (not isinstance(t, list) or len(t) != MAX_RAW[s] + 1
                        or not all(_int(v) and SCALE_MIN <= v <= SCALE_MAX and v % 10 == 0 for v in t)):
                    self.err(tw, f"needs {MAX_RAW[s] + 1} scores (raw 0 to {MAX_RAW[s]}), each a multiple of 10 from 200 to 800")
                    ok = False
                    continue
                if any(b < a for a, b in zip(t, t[1:])):
                    self.err(tw, "scores must never go down as the raw score goes up")
                if t[0] != SCALE_MIN:
                    self.err(tw, "raw 0 must score 200")
            if ok:
                if tables["harder"][-1] != SCALE_MAX:
                    self.err(sw, "a perfect raw score on the harder tier must score 800")
                # Our rule for these tables, not a College Board figure: the easier tier can't reach 800.
                if tables["easier"][-1] >= SCALE_MAX:
                    self.err(sw, "the easier tier's top score must be below 800 (our rule: a perfect easier "
                                 "module 2 still scores below a perfect harder one)")
                if tables["easier"] == tables["harder"]:
                    self.err(sw, "the easier and harder tables are the same; the tier must change the score")
                if any(h < e for e, h in zip(tables["easier"], tables["harder"])):
                    self.err(sw, "at the same raw score the harder tier never scores below the easier tier")

    # ---- solutions ----
    def check_solutions(self, form, section, items):
        where = f"{form}/solutions/{section}.json"
        path = self.root / form / "solutions" / f"{section}.json"
        try:
            sol = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            return self.err(where, f"can't read: {e}")
        if not isinstance(sol, dict) or set(sol) != SOL_TOP:
            return self.err(where, f"top-level fields must be exactly {sorted(SOL_TOP)}")
        if sol["form"] != form or sol["section"] != section:
            self.err(where, f"form and section must be {form!r} and {section!r}")
        self.check_dashes(where, "\n".join(_strings(sol)), "in solver work or notes")
        sqs = sol["questions"] if isinstance(sol["questions"], list) else []
        want = [it.get("id") for it in items if isinstance(it, dict)]
        have = [q.get("id") if isinstance(q, dict) else None for q in sqs]
        if want != have:
            self.err(where, "questions must list every question of the section, in module order "
                            f"(missing {sorted(set(want) - set(have), key=str)}, extra {sorted(set(have) - set(want), key=str)})")
        by_id = {it.get("id"): it for it in items if isinstance(it, dict)}
        for sq in sqs:
            if not isinstance(sq, dict):
                self.err(where, "every question entry must be an object")
                continue
            qw = f"{where} {sq.get('id')}"
            if not SOL_Q <= set(sq) <= SOL_Q | SOL_OPTIONAL:
                self.err(qw, f"fields must be {sorted(SOL_Q)}, plus optionally {sorted(SOL_OPTIONAL)}")
                continue
            it = by_id.get(sq["id"])
            if it is None:
                continue
            kind = it.get("type")
            key = it.get("spr_answers") if kind == "spr" else it.get("answer")
            if sq["key"] != key:
                self.err(qw, f"key {sq['key']!r} is not the question's current key {key!r}")
            for s in ("solver_a", "solver_b"):
                v = sq[s]
                if not isinstance(v, dict) or set(v) != {"answer", "work"}:
                    self.err(qw, f"{s} must be {{answer, work}}")
                elif not isinstance(v["work"], str) or not v["work"].strip():
                    self.err(qw, f"{s} has no work")
            if all(isinstance(sq[s], dict) and isinstance(sq[s].get("work"), str) for s in ("solver_a", "solver_b")):
                if _same_work(sq["solver_a"]["work"], sq["solver_b"]["work"]):
                    self.err(qw, "solver_a and solver_b work is the same or nearly so; the two solvers must "
                                 "solve independently")
            if not isinstance(sq["agree"], bool) or not isinstance(sq["notes"], str):
                self.err(qw, "agree must be true or false and notes a string")
                continue
            if sq["agree"]:
                if not all(isinstance(sq[s], dict) and matches(kind, sq[s].get("answer"), key) for s in ("solver_a", "solver_b")):
                    self.err(qw, "agree is true but a solver's answer doesn't match the key")
            elif not sq["notes"].strip():
                self.err(qw, "a disagreement needs notes")
            if "resolved" in sq:
                r = sq["resolved"]
                if sq["agree"]:
                    self.err(qw, "resolved is only for disagreements (agree: false)")
                elif (not isinstance(r, dict) or set(r) != {"by", "note"}
                      or not all(isinstance(r[k], str) and r[k].strip() for k in ("by", "note"))):
                    self.err(qw, "resolved must be {by, note} with non-empty text")

    # ---- one form ----
    def check_form(self, form):
        folder = self.root / form
        items_by_section = {}
        for name in (*SECTIONS, "scoring"):
            path = folder / f"{name}.json"
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                self.err(f"{form}/{name}.json", f"can't read: {e}")
                continue
            if name == "scoring":
                self.check_scoring(form, data)
            else:
                items_by_section[name] = self.check_section(form, name, data)
        for section, items in items_by_section.items():
            self.check_solutions(form, section, items)
        ids = [it.get("id") for items in items_by_section.values() for it in items if isinstance(it, dict)]
        dupes = sorted({i for i in ids if ids.count(i) > 1}, key=str)
        if dupes:
            self.err(form, f"duplicate question ids {dupes}")

    def forms(self):
        return sorted(p.name for p in self.root.iterdir() if p.is_dir() and FOLDER.match(p.name))

    def run(self, forms=None):
        self.load_refs()
        forms = list(forms) if forms else self.forms()
        for form in forms:
            if not (FORM_CODE.match(form) or (self.fixture and form == FIXTURE_FORM)):
                self.err(form, "form codes are S01 to S20")
                continue
            self.check_form(form)
        return forms


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("forms", nargs="*", help="form codes to check (default: every S## folder)")
    ap.add_argument("--root", default=str(HERE))
    ap.add_argument("--content", default=str(REPO / "content"))
    ap.add_argument("--fixture", action="store_true", help=f"also allow the {FIXTURE_FORM} test fixture")
    a = ap.parse_args(argv)
    f = Forms(a.root, a.content, fixture=a.fixture)
    forms = f.run(a.forms)
    if f.errors:
        print("\n".join(f.errors))
        print(f"{len(f.errors)} problem(s) in {len(forms)} form(s)")
        return 1
    print(f"OK: {len(forms)} SAT form(s): modules, timing, routing, tags, trap codes, keys, scoring and solutions check out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
