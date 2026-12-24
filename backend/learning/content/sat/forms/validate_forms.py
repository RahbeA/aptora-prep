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
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE.parents[1]  # backend/learning/content
REPO = CONTENT.parents[2]

sys.path.insert(0, str(CONTENT / "course_drafts"))
from solutions_check import matches  # noqa: E402

sys.path.insert(0, str(REPO / "content" / "videos"))
from validate_manifest import DASH_NAMES, DASHES  # noqa: E402

FORM_CODE = re.compile(r"^S\d{2}$")
SECTIONS = ("reading_writing", "math")
SECTION_PREFIX = {"reading_writing": "RW", "math": "M"}
# facts.md: Reading and Writing is two 32-minute modules of 27; Math is two 35-minute modules of 22.
MODULES = {
    "reading_writing": {"RW1": (1, None), "RW2E": (2, "easier"), "RW2H": (2, "harder")},
    "math": {"M1": (1, None), "M2E": (2, "easier"), "M2H": (2, "harder")},
}
COUNT = {"reading_writing": 27, "math": 22}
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
SPR_MAX_CHARS = 6  # the runner's typed-answer box, as in SAT-DX1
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


class Forms:
    def __init__(self, root=HERE, content=REPO / "content"):
        self.root = Path(root)
        self.content = Path(content)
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
        if section == "reading_writing":
            if it.get("passage") not in passages:
                self.err(where, "every Reading and Writing question needs a passage from its module")
        elif "passage" in it and it["passage"] not in passages:
            self.err(where, f"passage {it['passage']!r} is not in module {module}")
        if not isinstance(it.get("stem"), str) or not it.get("stem", "").strip():
            self.err(where, "stem is empty")
        if not isinstance(it.get("explanation"), str) or not it.get("explanation", "").strip():
            self.err(where, "explanation is empty")
        sid = it.get("skill_id")
        if it.get("skill") not in self.sat_codes:
            self.err(where, f"skill {it.get('skill')!r} must be an SAT category code from sat_diagnostic.SKILL_MAP")
        if not self.skill_fits(sid, section):
            self.err(where, f"skill_id {sid!r} must be a course-map SAT or BOTH skill of this section (not U00/U90/U99)")
        sec = it.get("secondary_skill_ids")
        if (not isinstance(sec, list) or len(sec) > 2 or len(set(sec)) != len(sec) or sid in sec
                or any(s not in self.skills for s in sec)):
            self.err(where, "secondary_skill_ids must be 0 to 2 other course-map skills")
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
            elif any(len(a) > SPR_MAX_CHARS for a in sa):
                self.err(where, f"spr_answers must fit the {SPR_MAX_CHARS}-character answer box")
            if tc:
                self.err(where, "trap_codes is {} on a student-produced response; use common_wrong")
            cw = it.get("common_wrong", {})
            if not isinstance(cw, dict):
                self.err(where, "common_wrong must map a wrong answer to a trap code")
                cw = {}
            for ans, code in cw.items():
                if isinstance(sa, list) and ans in sa:
                    self.err(where, f"common_wrong {ans!r} is an accepted answer")
                self.check_trap(f"{where} common_wrong {ans!r}", code, sid)
        for k, code in tc.items():
            self.check_trap(f"{where} choice {k}", code, sid)
        if "table" in it:
            self.check_table(where, it["table"])

    def check_table(self, where, t):
        if (not isinstance(t, dict) or not isinstance(t.get("headers"), list) or not isinstance(t.get("rows"), list)
                or any(not isinstance(r, list) or len(r) != len(t["headers"]) for r in t["rows"])):
            self.err(where, "table must be {headers: [...], rows: [[...], ...]} with a cell per header")

    def check_passage(self, where, p):
        if not isinstance(p, dict) or not {"id", "genre", "source"} <= set(p) or set(p) - PASSAGE_FIELDS:
            return self.err(where, f"a passage has id, genre and source, then paragraphs or parts (fields {sorted(PASSAGE_FIELDS)})")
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
            if not _int(r["hard_if_score_at_least"]) or not 1 <= r["hard_if_score_at_least"] <= COUNT[section]:
                self.err(where, f"routing.hard_if_score_at_least must be a number of right answers, 1 to {COUNT[section]}")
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
                    used.add(it.get("passage"))
                self.check_item(iw, it, section, mid, form, passages)
                items.append(it)
            unused = sorted(set(passages) - used, key=str)
            if unused:
                self.err(mw, f"passages no question uses: {unused}")
            self.check_key_balance(mw, mitems)
        text = "\n".join(_dash_text(data))
        for d in DASHES:
            if d in text:
                self.err(where, f"has {DASH_NAMES[d]} outside test text (passages, stems, choices); "
                                "use a colon, comma or parentheses")
        return items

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
        return sorted(p.name for p in self.root.iterdir() if p.is_dir() and FORM_CODE.match(p.name))

    def run(self, forms=None):
        self.load_refs()
        forms = list(forms) if forms else self.forms()
        for form in forms:
            if not FORM_CODE.match(form):
                self.err(form, "form codes are S01 to S20")
                continue
            self.check_form(form)
        return forms


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("forms", nargs="*", help="form codes to check (default: every S## folder)")
    ap.add_argument("--root", default=str(HERE))
    ap.add_argument("--content", default=str(REPO / "content"))
    a = ap.parse_args(argv)
    f = Forms(a.root, a.content)
    forms = f.run(a.forms)
    if f.errors:
        print("\n".join(f.errors))
        print(f"{len(f.errors)} problem(s) in {len(forms)} form(s)")
        return 1
    print(f"OK: {len(forms)} SAT form(s): modules, timing, routing, tags, trap codes, keys, scoring and solutions check out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
