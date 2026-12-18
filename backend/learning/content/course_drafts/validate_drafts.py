"""Check draft lesson files against the course-map content contract (CONTENT_PLAN sections 4 and 8).

Draft lessons live in learning/content/course_drafts/<unit_id>/<skill_id>.json. `load_content` does not
read this folder, so nothing here reaches students. Once Lane 2's loader accepts course-map skill IDs,
these files load as they are (see README.md in this folder for the format).

Stdlib only, no database:  python3 -I backend/learning/content/course_drafts/validate_drafts.py
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parents[2]
REPO = BACKEND.parent
sys.path.insert(0, str(BACKEND))

from learning import graders  # noqa: E402
from learning.blocks import BLOCKS, Context, validate_steps  # noqa: E402
from learning import blocks as _blocks  # noqa: E402

# blocks._is_manifest_id asks the Video model, which needs Django. The check is only a pattern match,
# so use the same pattern here and keep this validator stdlib-only (manifest membership is checked below).
_MANIFEST_ID = re.compile(r"(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U\d{2}(-S\d{2})?-(STRAT|UNIT|EXP|WALK|DESMOS|TRAP)-\d{2}")
_blocks._is_manifest_id = lambda vid: isinstance(vid, str) and _MANIFEST_ID.fullmatch(vid) is not None

SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VIDEO_ID = re.compile(r"^(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U\d{2}(-S\d{2})?-[A-Z]+-\d{2}$")
BEHAVIORS = ("pacing_too_slow", "pacing_too_fast", "blanks_left", "careless_errors",
             "trap_prone", "desmos_underused", "desmos_overused", "passage_time_overrun")
LESSON_FIELDS = {"slug", "title", "minutes", "status", "unit_id", "skill_ids", "behaviors", "interactives",
                 "videos", "steps", "questions", "flashcards"}
QUESTION_FIELDS = {"slug", "kind", "skill_id", "secondary_skill_ids", "difficulty", "test_format", "desmos_able",
                   "est_seconds", "trap_codes", "prompt", "passage", "table", "choices", "answer", "spr_answers",
                   "data", "key", "explanation", "feedback"}
DESMOS_FIELDS = {"kind", "label", "title", "prompt", "expressions", "viewport", "steps", "check", "when_faster"}
DESMOS_CHECKS = {"point", "value", "expression"}
STRATEGY_UNIT = re.compile(r"-U(00|90|99)$")
VIDEO_REQUIRED = {"EXP", "WALK", "DESMOS"}
# the same dash rules as the video specs (em dash, en dash, --, &mdash;, &ndash;)
sys.path.insert(0, str(REPO / "content" / "videos"))
from validate_manifest import DASH_NAMES, DASHES  # noqa: E402

# Lessons that teach the dash itself: em dashes are allowed in the text a student reads as test content
# (passages, stems, choices, worked-example quotes, sentence parts), never in explanations, hints, feedback
# or the idea step, which describe the mark in words ("a pair of dashes").
DASH_LESSONS = {"both-eng-dashes-and-parentheses"}  # lesson slugs (BOTH-ENG-U03-S06)
DASH_FIELDS = {"passage", "prompt", "choices", "quote", "segments", "options", "sentences"}

KEY_MIN_ITEMS, KEY_MAX_SHARE, KEY_MIN_SHARE = 8, 0.40, 0.10


def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def _dash_checked_text(lesson):
    """The lesson's text that must be dash-free: everything, except, in a DASH_LESSONS lesson, the em dashes in
    DASH_FIELDS of its questions and worked examples."""
    if lesson.get("slug") not in DASH_LESSONS:
        return "\n".join(_strings(lesson))

    def walk(o, allow):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in DASH_FIELDS and allow:
                    for t in _strings(v):
                        yield t.replace("\u2014", "")
                else:
                    yield from walk(v, allow)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v, allow)
        elif isinstance(o, str):
            yield o

    parts = []
    for k, v in lesson.items():
        if k == "questions":
            parts += walk(v, True)
        elif k == "steps":
            for st in v if isinstance(v, list) else []:
                parts += walk(st, isinstance(st, dict) and st.get("kind") == "worked")
        else:
            parts += walk(v, False)
    return "\n".join(parts)


def is_strategy(unit_id):
    return bool(STRATEGY_UNIT.search(unit_id or ""))


class Drafts:
    def __init__(self, root=HERE, content=REPO / "content"):
        self.root = Path(root)
        self.content = Path(content)
        self.errors = []
        self.warnings = []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")

    # ---- reference data ----
    def load_refs(self):
        cm = list(csv.DictReader((self.content / "course-map/course-map.csv").read_text(encoding="utf-8").splitlines()))
        self.skills = {r["skill_id"]: r for r in cm}
        self.units = {r["unit_id"] for r in cm}
        trap_rows = list(csv.DictReader((self.content / "course-map/traps.csv").read_text(encoding="utf-8").splitlines()))
        self.traps = {r["trap_code"] for r in trap_rows}
        self.trap_skills = {r["trap_code"]: set(filter(None, r["skill_ids"].split(";"))) for r in trap_rows}
        self.inter = {}
        for r in csv.DictReader((self.content / "course-map/interactives.csv").read_text(encoding="utf-8").splitlines()):
            self.inter[r["interactive_id"]] = set(filter(None, r["skill_ids"].split(";")))
        self.videos = {r["video_id"]: r for r in csv.DictReader((self.content / "videos/manifest.csv").read_text(encoding="utf-8").splitlines())}
        # question slugs already used by the live course (Python bank and course files)
        from learning.content.practice import PRACTICE
        taken = {q["slug"] for q in PRACTICE}
        for f in (BACKEND / "learning/content/course").glob("*/*/*/*.json"):
            taken |= {q.get("slug") for q in json.loads(f.read_text(encoding="utf-8")).get("questions") or []}
        self.taken = taken

    # ---- trap codes must fit the section (warning for now; an error once the open PRs are clean) ----
    def trap_fits(self, code, skill_id):
        """A trap code fits a skill when its traps.csv row lists that skill, or another skill of the same section
        on a compatible test (the same test, or a BOTH skill, which covers ACT and SAT). Strategy units (U00, U90,
        U99) mix sections on purpose, so there only the test has to fit."""
        listed = self.trap_skills.get(code)
        sk = self.skills.get(skill_id)
        if listed is None or sk is None or skill_id in listed:
            return True  # unknown codes and skills are reported elsewhere
        any_section = is_strategy(sk["unit_id"])
        return any(o and (any_section or o["section"] == sk["section"]) and o["test"] in (sk["test"], "BOTH")
                   for o in (self.skills.get(s) for s in listed))

    def check_trap_section(self, where, code, skill_id):
        if not self.trap_fits(code, skill_id):
            sk = self.skills[skill_id]
            fits = sorted({f"{o['test']}-{o['section']}" for o in (self.skills.get(s) for s in self.trap_skills[code]) if o})
            self.warn(where, f"trap code {code!r} is for {', '.join(fits) or 'no listed'} skills, "
                             f"not {sk['test']}-{sk['section']} ({skill_id})")

    # ---- one question ----
    def check_question(self, where, q, lesson):
        if not isinstance(q, dict):
            return self.err(where, "is not an object")
        for f in sorted(set(q) - QUESTION_FIELDS):
            self.err(where, f"unknown field {f!r}")
        if q.get("skill_id") not in lesson.get("skill_ids", []):
            self.err(where, f"skill_id {q.get('skill_id')!r} must be one of the lesson's skill_ids")
        sec = q.get("secondary_skill_ids", [])
        if not isinstance(sec, list) or len(sec) > 2 or any(s not in self.skills or s == q.get("skill_id") for s in sec):
            self.err(where, "secondary_skill_ids must be 0 to 2 other course-map skills")
        if q.get("difficulty") not in (1, 2, 3, 4, 5):
            self.err(where, "difficulty must be a whole number 1 to 5 (3 is a typical test question)")
        tf = q.get("test_format")
        sk = self.skills.get(q.get("skill_id"))
        if tf not in ("ACT", "SAT", "BOTH"):
            self.err(where, "test_format must be ACT, SAT or BOTH")
        elif sk and sk["test"] != "BOTH" and tf != sk["test"]:
            self.err(where, f"test_format {tf} doesn't fit a {sk['test']} skill")
        if not isinstance(q.get("desmos_able"), bool):
            self.err(where, "desmos_able must be true or false")
        es = q.get("est_seconds")
        if not isinstance(es, int) or not 10 <= es <= 600:
            self.err(where, "est_seconds must be a whole number of seconds from 10 to 600")
        for f in ("prompt", "explanation"):
            if not str(q.get(f) or "").strip():
                self.err(where, f"{f} is empty")
        kind = q.get("kind") or ("spr" if q.get("spr_answers") else "mcq")
        ns = SimpleNamespace(kind=kind, choices=q.get("choices") or [], answer=q.get("answer", 0),
                             spr_answers=q.get("spr_answers"), data=q.get("data") or {}, key=q.get("key") or {},
                             pk=q.get("slug"))
        for p in graders.validate(ns):
            self.err(where, p)
        tc = q.get("trap_codes", {})
        if not isinstance(tc, dict):
            return self.err(where, "trap_codes must map a wrong choice index to a trap code")
        if kind == "mcq":
            wrong = {str(i) for i in range(len(ns.choices)) if i != ns.answer}
            if set(tc) - wrong:
                self.err(where, f"trap_codes names choices that aren't wrong answers: {sorted(set(tc) - wrong)}")
            if not is_strategy(lesson.get("unit_id")) and wrong - set(tc):
                self.err(where, f"every wrong choice needs a trap code (missing {sorted(wrong - set(tc))})")
        elif tc:
            self.err(where, "trap_codes is for multiple choice; structured kinds use key.trap")
        trap = (q.get("key") or {}).get("trap") if isinstance(q.get("key"), dict) else None
        for code in [*tc.values(), *([trap] if trap else [])]:
            if code not in self.traps:
                self.err(where, f"unknown trap code {code!r} (not in traps.csv)")
        for choice, code in [*tc.items(), *([("key", trap)] if trap else [])]:
            self.check_trap_section(f"{where} choice {choice}", code, q.get("skill_id"))

    # ---- the draft-only Desmos step (pending Lane 2 T3) ----
    def check_desmos(self, where, st):
        for f in sorted(set(st) - DESMOS_FIELDS):
            self.err(where, f"desmos step has unknown field {f!r}")
        if not str(st.get("prompt") or "").strip():
            self.err(where, "desmos step needs a prompt")
        ex = st.get("expressions")
        if not isinstance(ex, list) or any(not isinstance(e, dict) or not str(e.get("latex", "")).strip() for e in ex):
            self.err(where, "desmos expressions must be a list of {\"latex\": ...} (may be empty)")
        vp = st.get("viewport")
        if not (isinstance(vp, dict) and all(isinstance(vp.get(k), (int, float)) for k in ("xmin", "xmax", "ymin", "ymax"))
                and vp["xmin"] < vp["xmax"] and vp["ymin"] < vp["ymax"]):
            self.err(where, "desmos viewport needs numbers xmin < xmax and ymin < ymax")
        if not isinstance(st.get("steps"), list) or not st["steps"] or not all(str(s).strip() for s in st["steps"]):
            self.err(where, "desmos step needs guided steps (a list of text)")
        ck = st.get("check")
        if not isinstance(ck, dict) or ck.get("type") not in DESMOS_CHECKS or "answer" not in ck:
            self.err(where, f"desmos check needs a type ({', '.join(sorted(DESMOS_CHECKS))}) and an answer")
        elif ck["type"] == "point" and not (isinstance(ck["answer"], list) and len(ck["answer"]) == 2
                                             and all(isinstance(v, (int, float)) for v in ck["answer"])):
            self.err(where, "a point check's answer is [x, y]")
        elif ck["type"] == "value" and not isinstance(ck["answer"], (int, float)):
            self.err(where, "a value check's answer is a number")
        elif ck["type"] == "expression" and not str(ck["answer"]).strip():
            self.err(where, "an expression check's answer is the expression")
        if not str(st.get("when_faster") or "").strip():
            self.err(where, "desmos step needs when_faster: one sentence on when Desmos beats hand work and when not")

    # ---- one lesson ----
    def check_lesson(self, path, lesson):
        where = str(path.relative_to(self.root))
        for f in sorted(set(lesson) - LESSON_FIELDS):
            self.err(where, f"unknown field {f!r}")
        if lesson.get("status") != "draft":
            self.err(where, "status must be draft (only Rahbe publishes)")
        unit = lesson.get("unit_id")
        if unit not in self.units:
            return self.err(where, f"unit_id {unit!r} isn't in the course map")
        if path.parent.name != unit:
            self.err(where, f"belongs in course_drafts/{unit}/")
        ids = lesson.get("skill_ids")
        if not isinstance(ids, list) or not ids or any(s not in self.skills for s in ids):
            return self.err(where, "skill_ids must list course-map skill IDs")
        if path.stem != ids[0]:
            self.err(where, f"file name should be {ids[0]}.json (its first skill)")
        if any(self.skills[s]["unit_id"] != unit for s in ids):
            self.err(where, "every skill_id must be in the lesson's unit")
        want_slug = self.skills[ids[0]]["lesson_slug"]
        if lesson.get("slug") != want_slug:
            self.err(where, f"slug must be the course map's lesson_slug {want_slug!r}")
        if not str(lesson.get("title") or "").strip():
            self.err(where, "title is empty")
        if not isinstance(lesson.get("minutes"), int) or not 1 <= lesson["minutes"] <= 60:
            self.err(where, "minutes must be a whole number from 1 to 60")
        beh = lesson.get("behaviors", [])
        if not isinstance(beh, list) or any(b not in BEHAVIORS for b in beh):
            self.err(where, f"behaviors must come from: {', '.join(BEHAVIORS)}")
        elif is_strategy(unit) and not beh:
            self.err(where, "strategy lessons list the behaviors they fix")
        inter = lesson.get("interactives")
        if not isinstance(inter, list) or not inter:
            self.err(where, "interactives must list at least one slug from interactives.csv")
        else:
            for s in inter:
                if s not in self.inter:
                    self.err(where, f"interactive {s!r} isn't in interactives.csv")
                elif not self.inter[s] & set(ids):
                    self.err(where, f"interactive {s!r} isn't mapped to this lesson's skills in interactives.csv")
        cards = lesson.get("flashcards")
        if not isinstance(cards, list) or not 3 <= len(cards) <= 10 or any(
                not isinstance(c, dict) or set(c) - {"front", "back", "example"}
                or not str(c.get("front", "")).strip() or not str(c.get("back", "")).strip() for c in cards):
            self.err(where, "flashcards: 3 to 10 cards, each {front, back, example?}")

        qs = lesson.get("questions") or []
        own = {}
        for q in qs:
            s = q.get("slug") if isinstance(q, dict) else None
            if not s or not SLUG.match(s):
                self.err(where, f"question {s!r} needs a lowercase-hyphen slug")
                continue
            if s in own:
                self.err(where, f"question slug {s!r} is used twice")
            if s in self.taken:
                self.err(where, f"question slug {s!r} is already used by the live course")
            if s in self.all_slugs:
                self.err(where, f"question slug {s!r} is also used by {self.all_slugs[s]}")
            own[s] = q
        for s in own:
            self.all_slugs[s] = where
        for s, q in own.items():
            self.check_question(f"{where} question {s}", q, lesson)

        steps = lesson.get("steps")
        if not isinstance(steps, list) or not steps:
            return self.err(where, "add steps")
        known = [st for st in steps if isinstance(st, dict) and st.get("kind") in BLOCKS]
        ctx = Context(lambda s: s in own, trap_exists=lambda c: c in self.traps,
                      deck_exists=lambda d: False, skill_exists=lambda k: k in self.skills)
        for p in validate_steps(known, ctx):
            self.err(where, p)
        for i, st in enumerate(steps, 1):
            if not isinstance(st, dict) or (st.get("kind") not in BLOCKS and st.get("kind") != "desmos"):
                self.err(where, f"step {i} has an unknown kind {st.get('kind') if isinstance(st, dict) else st!r}")
            elif st["kind"] == "desmos":
                if not str(st.get("title") or "").strip():
                    self.err(where, f"step {i} (desmos) has no title")
                self.check_desmos(f"{where} step {i}", st)
            elif st["kind"] == "trap" and isinstance(st.get("code"), str) and lesson.get("skill_ids"):
                # the spotlight teaches the lesson as a whole: the code may fit any of its skills
                if not any(self.trap_fits(st["code"], s) for s in lesson["skill_ids"]):
                    self.check_trap_section(f"{where} step {i} (trap)", st["code"], lesson["skill_ids"][0])
            elif st["kind"] == "cards":
                self.err(where, f"step {i}: use the lesson's flashcards list; the deck is made when it loads")
        kinds = [st.get("kind") for st in steps if isinstance(st, dict)]

        # template order (section 4): trap spotlight, concept, two worked examples, checks, mastery, cheat sheet
        first = steps[0] if isinstance(steps[0], dict) else {}
        if not (first.get("kind") == "trap" or (first.get("kind") == "idea" and first.get("label") == "Trap spotlight")):
            self.err(where, "the first step is the trap spotlight (a trap step, or an idea step labeled \"Trap spotlight\" when no trap code fits)")
        core = [k for k in kinds if k in ("idea", "worked", "check", "mastery", "cheatsheet")]
        if kinds.count("worked") < 2:
            self.err(where, "needs two worked examples (easy, then test level)")
        checks = [st for st in steps if isinstance(st, dict) and st.get("kind") == "check"]
        if not 3 <= len(checks) <= 5:
            self.err(where, "needs 3 to 5 knowledge checks")
        if kinds.count("mastery") != 1 or kinds.count("cheatsheet") != 1:
            self.err(where, "needs exactly one mastery check and one cheat sheet")
        else:
            order = [k for k in core if k != "idea"]
            want = ["worked"] * kinds.count("worked") + ["check"] * len(checks) + ["mastery", "cheatsheet"]
            if order != want:
                self.err(where, "steps out of template order: worked examples, then checks, then mastery, then cheat sheet")
        check_kinds = {own[c.get("question")].get("kind", "mcq") for c in checks if c.get("question") in own}
        if len(checks) >= 3 and len(check_kinds) < 2:
            self.err(where, "knowledge checks should mix at least two question kinds")
        ref = {c.get("question") for c in checks} | {x for st in steps if isinstance(st, dict) for x in st.get("practice") or st.get("examples") or []}
        mastery = next((st for st in steps if isinstance(st, dict) and st.get("kind") == "mastery"), None)
        if mastery:
            if set(mastery.get("skills") or []) - set(ids):
                self.err(where, "mastery skills must be the lesson's skill_ids")
            pool = [q for s, q in own.items() if s not in ref and q.get("skill_id") in (mastery.get("skills") or [])]
            if len(pool) < (mastery.get("count") or 0) or (mastery.get("count") or 0) < 5:
                self.err(where, f"mastery count is 5 or more, with that many unreferenced questions as its pool ({len(pool)} found)")
            elif any(q.get("difficulty", 0) < 3 for q in pool):
                self.err(where, "mastery pool questions are at test difficulty (3 or more)")
        unused = set(own) - ref - {s for s, q in own.items() if mastery and q.get("skill_id") in (mastery.get("skills") or [])}
        if unused:
            self.err(where, f"questions not used by any step or the mastery pool: {sorted(unused)}")

        # every Desmos Playbook lesson practices in a live calculator (the Desmos lesson block)
        if unit == "BOTH-MATH-U00" and "desmos" not in kinds:
            self.err(where, "Desmos Playbook lessons need a desmos step")

        # videos: every EXP, WALK and DESMOS manifest row in this unit for these skills, and the unit's STRAT on its first lesson
        vids = [st for st in steps if isinstance(st, dict) and st.get("kind") == "video"]
        got = []
        for st in vids:
            v = st.get("video_id")
            if st.get("provider") != "mux" or v not in self.videos:
                self.err(where, f"video step {v!r} must be a manifest video_id with provider mux")
                continue
            if st.get("minutes") != int(self.videos[v]["target_minutes"]):
                self.err(where, f"video {v} minutes must be the manifest's target_minutes ({self.videos[v]['target_minutes']})")
            if not st.get("steps"):
                self.err(where, f"video {v} needs written steps for while the video is coming soon")
            got.append(v)
        need = {v for v, r in self.videos.items() if r["type"] in VIDEO_REQUIRED and r["unit_id"] == unit
                and set(r["skill_ids"].split(";")) & set(ids) and r["status"] != "retired"}
        if ids[0].endswith("-S01"):
            need |= {v for v, r in self.videos.items() if r["type"] == "STRAT" and r["unit_id"] == unit}
        if need - set(got):
            self.err(where, f"missing video steps: {sorted(need - set(got))}")
        allowed = {v for v, r in self.videos.items() if set(r["skill_ids"].split(";")) & set(ids)} | need
        if set(got) - allowed:
            self.err(where, f"video steps for other skills: {sorted(set(got) - allowed)}")
        if sorted(lesson.get("videos") or []) != sorted(got):
            self.err(where, "videos must list exactly the lesson's video step IDs")

        text = _dash_checked_text(lesson)
        for d in DASHES:
            if d in text:
                self.err(where, f"contains {DASH_NAMES[d]}; use a colon, comma, parentheses or dots")
        for q in lesson.get("questions") or []:
            if isinstance(q, dict) and q.get("kind") == "mcq" and isinstance(q.get("answer"), int):
                self.keys.setdefault(lesson.get("unit_id"), []).append("ABCDEFGH"[q["answer"]])

    def check_key_balance(self):
        """Per unit, once it has KEY_MIN_ITEMS multiple-choice keys, no letter above 40% or below 10%."""
        for unit, keys in sorted(self.keys.items()):
            if len(keys) < KEY_MIN_ITEMS:
                continue
            for letter in "ABCD":
                share = keys.count(letter) / len(keys)
                if share > KEY_MAX_SHARE or share < KEY_MIN_SHARE:
                    self.err(unit, f"{letter} is the key for {share:.0%} of {len(keys)} multiple-choice questions; "
                             f"keep each letter between {KEY_MIN_SHARE:.0%} and {KEY_MAX_SHARE:.0%} by reordering choices")

    def run(self):
        self.load_refs()
        self.keys = {}
        self.all_slugs = {}
        files = sorted(p for p in self.root.glob("*/*.json"))
        for path in files:
            try:
                lesson = json.loads(path.read_text(encoding="utf-8"))
            except ValueError as e:
                self.err(str(path.relative_to(self.root)), f"can't read: {e}")
                continue
            if not isinstance(lesson, dict):
                self.err(str(path.relative_to(self.root)), "must hold one lesson object")
                continue
            self.check_lesson(path, lesson)
        self.check_key_balance()
        return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(HERE))
    ap.add_argument("--content", default=str(REPO / "content"))
    a = ap.parse_args(argv)
    d = Drafts(a.root, a.content)
    files = d.run()
    if d.warnings:
        print("Warning: trap codes from another section (not yet an error):")
        print("\n".join(f"  {w}" for w in d.warnings))
        print(f"{len(d.warnings)} warning(s)")
    if d.errors:
        print("\n".join(d.errors))
        print(f"{len(d.errors)} problem(s) in {len(files)} draft lesson(s)")
        return 1
    n_q = sum(len(json.loads(f.read_text(encoding="utf-8")).get("questions") or []) for f in files)
    print(f"OK: {len(files)} draft lessons, {n_q} questions; contract fields, skills, trap codes, interactives, "
          "videos, template order and grading keys all check out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
