"""Validate content/videos/manifest.csv and its specs against CONTENT_PLAN section 5 and the course map.

Usage:
    python3 -I content/videos/validate_manifest.py            # checks this repo's content/
    python3 -I content/videos/validate_manifest.py --root DIR # checks a copy (DIR holds course-map/ and videos/)

Exits non-zero and prints every problem found. Standard library only.
The rules this enforces are written out in content/videos/README.md.
"""

import argparse
import csv
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(HERE)  # content/

COLUMNS = [
    "video_id", "title", "type", "test", "section", "unit_id", "skill_ids", "lesson_slugs", "target_minutes",
    "priority", "depends_on", "status", "spec_path", "mux_playback_id", "updated_at",
]
TYPES = ["STRAT", "UNIT", "EXP", "WALK", "DESMOS", "TRAP"]
STATUSES = ["planned", "spec_ready", "scripted", "rendered", "uploaded", "published", "retired"]
# dashes the production rules ban, wherever they appear: em dash, en dash, a double hyphen and their HTML names
DASHES = ("\u2014", "\u2013", "--", "&mdash;", "&ndash;")
DASH_NAMES = {"\u2014": "an em dash", "\u2013": "an en dash", "--": "a double hyphen (--)",
              "&mdash;": "&mdash;", "&ndash;": "&ndash;"}
# a keyed multiple-choice answer in a spec, e.g. "Answer: B", "- Answer: C (12)", "Answer (revealed in the lesson): D."
ANSWER = re.compile(r"^\s*[-*]?\s*\**Answer(?: \([^)]*\))?:\**\s*\(?([A-D])[\).,\s]", re.M)
TABLE_RULE = re.compile(r"^\s*\|?[\s:|-]+\|?\s*$")
KEY_MIN_ITEMS, KEY_MAX_SHARE, KEY_MIN_SHARE = 8, 0.40, 0.10
HAS_MUX = {"uploaded", "published"}  # must have a Mux ID; retired may keep one
NO_MUX = {"planned", "spec_ready", "scripted", "rendered"}
MINUTES = {"STRAT": (8, 15), "UNIT": (10, 20), "EXP": (3, 6), "WALK": (2, 5), "DESMOS": (2, 5), "TRAP": (1, 2)}
SKILL_LEVEL = {"EXP", "WALK", "DESMOS", "TRAP"}  # video_id prefix is a skill
UNIT_LEVEL = {"STRAT", "UNIT"}  # video_id prefix is the unit
CROSS_UNIT = {"STRAT", "DESMOS", "TRAP"}  # skill_ids may come from other units
DESMOS_PLAYBOOK = "BOTH-MATH-U00"

VIDEO_ID = re.compile(r"^((ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U(\d{2}))(-S\d{2})?-([A-Z]+)-(\d{2})$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUMBER = re.compile(r"^\d+(\.\d+)?$")
TRAP_CODE = re.compile(r"`([a-z][a-z0-9_]*)`")

SPEC_KEYS = ["video_id", "title", "type", "test", "section", "unit_id", "skill_ids", "target_minutes", "priority",
             "visual_style"]
SPEC_HEADINGS = ["Goal", "Concepts", "Prerequisites", "Outline", "Script notes", "Worked examples", "Traps to call out",
                 "Visuals", "Desmos segment", "Practice prompt", "Accuracy checklist"]
STYLES = {"MATH": "blueprint-lab", "ENG": "paper-studio", "READ": "paper-studio", "RW": "paper-studio",
          "SCI": "clean-white"}


def is_strategy_unit(unit_id):
    """Section 3 strategy units: each section's U00 (BOTH-MATH-U00 is the Desmos Playbook), U90 and U99."""
    return unit_id.endswith(("-U00", "-U90", "-U99"))


def split(v):
    return [x for x in v.split(";") if x]


def _int(v):
    """Priority as a number (an unparseable value sorts last; the row check reports it)."""
    try:
        return int(v)
    except (TypeError, ValueError):
        return 99


class Validator:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.repo = os.path.dirname(self.root)  # spec_path is relative to the repo root
        self.errors = []

    def err(self, msg):
        self.errors.append(msg)

    # ---- inputs ----
    def load_course_map(self):
        path = os.path.join(self.root, "course-map", "course-map.csv")
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.skills = {r["skill_id"]: r for r in rows}
        self.units = {}
        for r in rows:
            self.units.setdefault(r["unit_id"], []).append(r["skill_id"])
        self.slugs = {r["lesson_slug"]: r["skill_id"] for r in rows}
        traps = os.path.join(self.root, "course-map", "traps.csv")
        self.trap_codes = set()
        if os.path.exists(traps):
            with open(traps, newline="", encoding="utf-8") as f:
                self.trap_codes = {r["trap_code"] for r in csv.DictReader(f)}

    def load_manifest(self):
        path = os.path.join(self.root, "videos", "manifest.csv")
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader, [])
            if header != COLUMNS:
                self.err(f"manifest.csv: columns are {header}, expected exactly {COLUMNS}")
                return []
            rows = []
            for n, row in enumerate(reader, start=2):
                if len(row) != len(COLUMNS):
                    self.err(f"manifest.csv line {n}: {len(row)} fields, expected {len(COLUMNS)}")
                    continue
                rows.append(dict(zip(COLUMNS, row), _line=n))
        return rows

    # ---- per-row checks ----
    def check_row(self, r, ids):
        where = f"manifest.csv line {r['_line']} ({r['video_id']})"
        vid, typ, unit = r["video_id"], r["type"], r["unit_id"]
        m = VIDEO_ID.match(vid)
        if not m:
            self.err(f"{where}: video_id doesn't match <skill_id or unit_id>-<TYPE>-<2 digits>")
            return
        id_unit, id_test, id_sec, _, id_skill, id_type, num = m.groups()
        prefix = id_unit + (id_skill or "")
        if num == "00":
            self.err(f"{where}: video number starts at 01")
        if typ not in TYPES:
            self.err(f"{where}: type {typ!r} must be one of {', '.join(TYPES)}")
        elif id_type != typ:
            self.err(f"{where}: video_id says {id_type} but type is {typ}")

        # unit: exists in the course map, and the video_id's unit part is this row's unit
        if unit not in self.units:
            self.err(f"{where}: unit_id {unit!r} is not a unit in course-map.csv")
        if id_unit != unit:
            self.err(f"{where}: video_id unit {id_unit} doesn't match unit_id {unit}")
        if id_unit not in self.units:
            self.err(f"{where}: video_id unit {id_unit} is not a unit in course-map.csv")
        if typ in SKILL_LEVEL:
            if not id_skill:
                self.err(f"{where}: a {typ} video_id starts with a skill_id, not a unit_id")
            elif prefix not in self.skills:
                self.err(f"{where}: video_id skill {prefix} is not in course-map.csv")
            elif self.skills[prefix]["unit_id"] != unit:
                self.err(f"{where}: skill {prefix} belongs to unit {self.skills[prefix]['unit_id']}, not {unit}")
        if typ in UNIT_LEVEL and id_skill:
            self.err(f"{where}: a {typ} video_id starts with the unit_id itself, not a skill")
        if typ == "STRAT" and not is_strategy_unit(unit):
            self.err(f"{where}: STRAT videos belong to strategy units (U00, U90, U99), not {unit}")
        if typ == "DESMOS" and r["section"] != "MATH":
            self.err(f"{where}: DESMOS videos are math videos")

        # test and section agree with the course map (the unit's test and section)
        if unit in self.units:
            u0 = self.skills[self.units[unit][0]]
            if r["test"] != u0["test"]:
                self.err(f"{where}: test {r['test']} doesn't match the course map's {u0['test']} for {unit}")
            if r["section"] != u0["section"]:
                self.err(f"{where}: section {r['section']} doesn't match the course map's {u0['section']} for {unit}")
        if r["test"] not in ("ACT", "SAT", "BOTH"):
            self.err(f"{where}: test must be ACT, SAT or BOTH")
        if r["section"] not in ("ENG", "MATH", "READ", "SCI", "RW"):
            self.err(f"{where}: section must be ENG, MATH, READ, SCI or RW")

        # skill_ids
        sk = split(r["skill_ids"])
        if not sk:
            self.err(f"{where}: skill_ids is empty")
        if len(set(sk)) != len(sk):
            self.err(f"{where}: skill_ids lists a skill twice")
        for s in sk:
            if s not in self.skills:
                self.err(f"{where}: skill {s} is not in course-map.csv")
            elif typ not in CROSS_UNIT and self.skills[s]["unit_id"] != unit:
                self.err(f"{where}: skill {s} is in unit {self.skills[s]['unit_id']}; a {typ} video only "
                         f"lists skills from its own unit {unit}")
        if typ in SKILL_LEVEL and id_skill and sk and sk[0] != prefix:
            self.err(f"{where}: the first skill_id must be the video's own skill {prefix}")
        if typ == "EXP" and sk != [prefix]:
            self.err(f"{where}: an EXP video explains exactly one skill, {prefix}")
        if typ == "UNIT" and unit in self.units and set(sk) != set(self.units[unit]):
            self.err(f"{where}: a UNIT video lists every skill in {unit} and nothing else")
        if typ == "STRAT" and unit in self.units and not set(self.units[unit]) <= set(sk):
            self.err(f"{where}: a STRAT video lists every skill in its strategy unit {unit}")

        # lesson_slugs exist and belong to the row's skills
        ls = split(r["lesson_slugs"])
        if not ls:
            self.err(f"{where}: lesson_slugs is empty")
        if len(set(ls)) != len(ls):
            self.err(f"{where}: lesson_slugs lists a lesson twice")
        for s in ls:
            if s not in self.slugs:
                self.err(f"{where}: lesson_slug {s} is not in course-map.csv")
            elif self.slugs[s] not in sk:
                self.err(f"{where}: lesson_slug {s} is the lesson for {self.slugs[s]}, which isn't in skill_ids")

        # title
        t = r["title"]
        if not t.strip():
            self.err(f"{where}: title is empty")
        if len(t) >= 70:
            self.err(f"{where}: title is {len(t)} characters; it must be under 70")
        for d in DASHES:
            if d in t:
                self.err(f"{where}: title has {DASH_NAMES[d]}; use a colon, comma or parentheses")

        # target_minutes and priority
        tm = r["target_minutes"]
        if not NUMBER.match(tm):
            self.err(f"{where}: target_minutes {tm!r} is not a number")
        elif typ in MINUTES:
            lo, hi = MINUTES[typ]
            if not lo <= float(tm) <= hi:
                self.err(f"{where}: target_minutes {tm} is outside the {typ} range {lo} to {hi}")
        if r["priority"] not in ("1", "2", "3", "4"):
            self.err(f"{where}: priority must be 1, 2, 3 or 4")

        # status, spec_path, mux_playback_id, updated_at
        st, sp, mux, up = r["status"], r["spec_path"], r["mux_playback_id"], r["updated_at"]
        if not st:
            self.err(f"{where}: status is empty; a row with no spec yet is status=planned")
        elif st not in STATUSES:
            self.err(f"{where}: status {st!r} must be one of {', '.join(STATUSES)}")
        if st == "planned":
            if sp:
                self.err(f"{where}: a planned row (no spec yet) has an empty spec_path")
            if up:
                self._check_date(where, st, up)
        elif st:
            if not sp and st != "retired":  # a retired row may never have had a spec
                self.err(f"{where}: status {st} needs a spec_path")
            self._check_date(where, st, up)
        if st in NO_MUX and mux:
            self.err(f"{where}: mux_playback_id stays empty until the video is uploaded")
        if st in HAS_MUX and not mux:
            self.err(f"{where}: status {st} needs a mux_playback_id")
        if sp:
            want = f"content/videos/specs/{vid}.md"
            if sp != want:
                self.err(f"{where}: spec_path must be {want}")
            elif not os.path.isfile(os.path.join(self.repo, sp)):
                self.err(f"{where}: spec_path {sp} doesn't exist")

    def _check_date(self, where, st, up):
        if not DATE.match(up):
            self.err(f"{where}: status {st} needs updated_at as an ISO date (YYYY-MM-DD)")
            return
        try:
            datetime.date.fromisoformat(up)
        except ValueError:
            self.err(f"{where}: updated_at {up} is not a real date")

    # ---- whole-manifest checks ----
    def check_depends(self, rows, by_id):
        graph = {}
        for r in rows:
            where = f"manifest.csv line {r['_line']} ({r['video_id']})"
            deps = split(r["depends_on"])
            if len(set(deps)) != len(deps):
                self.err(f"{where}: depends_on lists a video twice")
            for d in deps:
                if d == r["video_id"]:
                    self.err(f"{where}: a video can't depend on itself")
                elif d not in by_id:
                    self.err(f"{where}: depends_on {d} is not a video in the manifest")
                elif _int(by_id[d]["priority"]) > _int(r["priority"]):
                    self.err(f"{where}: depends on {d}, which has a lower priority ({by_id[d]['priority']}) "
                             "and would block it")
            graph[r["video_id"]] = [d for d in deps if d in by_id]
        state = {}
        for start in graph:
            if state.get(start):
                continue
            stack, path = [(start, iter(graph[start]))], [start]
            state[start] = 1
            while stack:
                node, it = stack[-1]
                nxt = next(it, None)
                if nxt is None:
                    state[node] = 2
                    stack.pop()
                    path.pop()
                elif state.get(nxt) == 1:
                    self.err("depends_on cycle: " + " -> ".join(path[path.index(nxt):] + [nxt]))
                    return
                elif not state.get(nxt):
                    state[nxt] = 1
                    stack.append((nxt, iter(graph[nxt])))
                    path.append(nxt)

    def check_sort(self, rows):
        keys = [(r["priority"], r["test"], r["section"], r["unit_id"], r["video_id"]) for r in rows]
        for a, b, r in zip(keys, keys[1:], rows[1:]):
            if b < a:
                self.err(f"manifest.csv line {r['_line']}: out of order; sort by priority, test, section, "
                         "unit_id, then video_id")
                return

    def check_coverage(self, rows):
        live = [r for r in rows if r["status"] != "retired"]
        count = {}
        for r in live:
            key = (r["type"], r["video_id"].rsplit("-", 2)[0])  # (type, skill or unit prefix)
            count[key] = count.get(key, 0) + 1
        for u in sorted(self.units):
            n = count.get(("UNIT", u), 0)
            if n != 1:
                self.err(f"coverage: unit {u} has {n} UNIT videos; it needs exactly one")
            if is_strategy_unit(u):
                n = count.get(("STRAT", u), 0)
                if n != 1:
                    self.err(f"coverage: strategy unit {u} has {n} STRAT videos; it needs exactly one")
        for s in sorted(self.skills):
            n = count.get(("EXP", s), 0)
            if n != 1:
                self.err(f"coverage: skill {s} has {n} EXP videos; it needs exactly one")
        for s in sorted(self.units.get(DESMOS_PLAYBOOK, [])):
            if count.get(("DESMOS", s), 0) < 1:
                self.err(f"coverage: Desmos Playbook technique {s} has no DESMOS video")

    def check_key_balance(self):
        """Per section, once it has KEY_MIN_ITEMS keyed answers, no letter above 40% or below 10%."""
        for sec, keys in sorted(self.keys.items()):
            n = len(keys)
            if n < KEY_MIN_ITEMS:
                continue
            for letter in "ABCD":
                share = sum(1 for _, k in keys if k == letter) / n
                if share > KEY_MAX_SHARE or share < KEY_MIN_SHARE:
                    self.err(f"specs ({sec}): {letter} is the key for {share:.0%} of {n} keyed answers; "
                             f"keep each letter between {KEY_MIN_SHARE:.0%} and {KEY_MAX_SHARE:.0%} by reordering choices")

    def check_specs(self, rows):
        spec_dir = os.path.join(self.root, "videos", "specs")
        by_path = {}
        for r in rows:
            if r["spec_path"]:
                by_path.setdefault(r["spec_path"], []).append(r)
        files = sorted(f for f in os.listdir(spec_dir) if not f.startswith(".")) if os.path.isdir(spec_dir) else []
        for f in files:
            rel = f"content/videos/specs/{f}"
            if not f.endswith(".md"):
                self.err(f"specs/{f}: spec files are <video_id>.md")
                continue
            owners = by_path.get(rel, [])
            if len(owners) != 1:
                self.err(f"specs/{f}: has {len(owners)} manifest rows pointing to it; it needs exactly one")
                continue
            self.check_spec(os.path.join(spec_dir, f), owners[0])

    def check_spec(self, path, row):
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        # front matter fences (---) and markdown table rules (|---|---|) are structure, not dashes in the text
        body = "\n".join(x for x in text.split("\n") if x.strip() != "---" and not TABLE_RULE.match(x))
        for d in DASHES:
            if d in body:
                self.err(f"specs/{name}: has {DASH_NAMES[d]}; use a colon, comma or parentheses")
        for m in ANSWER.finditer(text):
            self.keys.setdefault(row["section"], []).append((name, m.group(1)))
        lines = text.split("\n")
        if not lines or lines[0].strip() != "---" or "---" not in [x.strip() for x in lines[1:]]:
            self.err(f"specs/{name}: must start with a --- front matter block")
            return
        end = [x.strip() for x in lines[1:]].index("---") + 1
        meta, keys = {}, []
        for ln in lines[1:end]:
            if ":" not in ln:
                self.err(f"specs/{name}: front matter line {ln!r} is not key: value")
                continue
            k, v = ln.split(":", 1)
            keys.append(k.strip())
            meta[k.strip()] = v.strip()
        if keys != SPEC_KEYS:
            self.err(f"specs/{name}: front matter keys are {keys}, expected {SPEC_KEYS}")
        for k in ("video_id", "title", "type", "test", "section", "unit_id", "target_minutes", "priority"):
            if k in meta and meta[k] != row[k]:
                self.err(f"specs/{name}: {k} is {meta[k]!r} but the manifest says {row[k]!r}")
        if "skill_ids" in meta:
            v = meta["skill_ids"]
            got = [x.strip() for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") and v.endswith("]") else None
            if got != split(row["skill_ids"]):
                self.err(f"specs/{name}: skill_ids {v} don't match the manifest's [{', '.join(split(row['skill_ids']))}]")
        style = meta.get("visual_style")
        if style is not None:
            sec = row["section"]
            allowed = {"clean-white"} if (row["type"] == "STRAT" or row["unit_id"].endswith(("-U90", "-U99"))) \
                else {STYLES.get(sec)}
            if row["unit_id"].endswith("-U00") and row["type"] != "STRAT":
                allowed |= {"clean-white"}
            if style not in allowed:
                self.err(f"specs/{name}: visual_style {style!r} should be {' or '.join(sorted(allowed))}")
        heads = [ln[3:].strip() for ln in lines[end + 1:] if ln.startswith("## ")]
        if heads != SPEC_HEADINGS:
            self.err(f"specs/{name}: headings are {heads}, expected exactly {SPEC_HEADINGS} in that order")
        if "Traps to call out" in heads and self.trap_codes:
            body = text.split("## Traps to call out", 1)[1].split("\n## ", 1)[0]
            for code in TRAP_CODE.findall(body):
                if code not in self.trap_codes:
                    self.err(f"specs/{name}: trap code `{code}` is not in traps.csv")

    def run(self):
        self.load_course_map()
        rows = self.load_manifest()
        if not rows and self.errors:
            return self.errors
        seen = {}
        for r in rows:
            if r["video_id"] in seen:
                self.err(f"manifest.csv line {r['_line']}: duplicate video_id {r['video_id']} "
                         f"(first on line {seen[r['video_id']]})")
            else:
                seen[r["video_id"]] = r["_line"]
        by_id = {r["video_id"]: r for r in rows}
        for r in rows:
            self.check_row(r, seen)
        self.check_depends(rows, by_id)
        self.check_sort(rows)
        self.check_coverage(rows)
        self.keys = {}
        self.check_specs(rows)
        self.check_key_balance()
        self.rows = rows
        return self.errors


def validate(root=DEFAULT_ROOT):
    return Validator(root).run()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=DEFAULT_ROOT, help="the content/ directory to check (default: this repo's)")
    args = ap.parse_args(argv)
    v = Validator(args.root)
    errors = v.run()
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(" -", e)
        return 1
    rows = v.rows
    specs = sum(1 for r in rows if r["spec_path"])
    print(f"OK: {len(rows)} videos, {specs} with specs; columns, IDs, units, skills, lessons, enums, "
          "dependencies, sort order, specs and coverage all check out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
