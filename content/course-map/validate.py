"""Validate the course-map CSVs against CONTENT_PLAN section 1.

Usage: python3 -I content/course-map/validate.py
Exits non-zero and prints every problem found.
"""

import collections
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

MAP_COLUMNS = [
    "skill_id", "test", "section", "unit_id", "unit_title", "skill_title", "official_category",
    "official_source", "question_count_act_forms", "has_questions", "lesson_slug", "priority",
]
PREREQ_COLUMNS = ["skill_id", "prerequisite_skill_id", "strength"]
CROSSWALK_COLUMNS = ["old_skill_slug", "new_skill_id", "notes"]
SUBSKILL_COLUMNS = ["subskill_code", "new_skill_id", "notes"]
QMAP_COLUMNS = ["question_slug", "source", "subskill_code", "old_skill_slug", "skill_id", "secondary_skill_ids", "rule"]
QMAP_SOURCES = {"form", "diagnostic", "bank", "example"}
OLD_SKILL_TOTAL = 62
# The 62 old skill slugs (backend/learning/content/catalog.py). Fixed: slugs are never renamed.
OLD_SKILLS = [
    "sat-central-ideas", "sat-inferences", "sat-command-of-evidence", "sat-quant-evidence",
    "sat-words-in-context", "sat-text-structure-purpose", "sat-cross-text", "sat-transitions",
    "sat-rhetorical-synthesis", "sat-boundaries", "sat-form-structure-sense", "sat-linear-equations",
    "sat-linear-two-var", "sat-linear-functions", "sat-systems", "sat-linear-inequalities",
    "sat-equivalent-expressions", "sat-quadratics", "sat-nonlinear-functions", "sat-ratios-rates",
    "sat-percentages", "sat-one-var-data", "sat-two-var-data", "sat-probability", "sat-inference",
    "sat-stat-claims", "sat-area-volume", "sat-lines-angles", "sat-right-triangles", "sat-trigonometry",
    "sat-circles", "act-topic-development", "act-organization", "act-concision", "act-style-tone",
    "act-sentence-boundaries", "act-possessives", "act-usage", "act-expressions", "act-linear-graphs",
    "act-quadratics", "act-functions", "act-plane-figures", "act-coordinate-geometry", "act-trig",
    "act-mean", "act-probability", "act-main-idea", "act-sequence", "act-reading-inferences",
    "act-word-meaning", "act-author-purpose", "act-arguments", "act-visual-data", "act-paired-passages",
    "act-read-tables", "act-read-trends", "act-extrapolate", "act-experimental-design", "act-controls",
    "act-hypotheses", "act-model-predictions",
]

SKILL_ID = re.compile(r"^(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U(\d{2})-S(\d{2})$")
UNIT_ID = re.compile(r"^(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U(\d{2})$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FORM_QUESTION_TOTAL = 2620
TRAP_COLUMNS = ["trap_code", "test", "section", "skill_ids", "description", "example_wrong_answer",
                "why_students_fall_for_it"]
INTERACTIVE_COLUMNS = ["interactive_id", "kind", "name", "skill_ids", "placements", "test", "status", "notes"]
INTERACTIVE_KINDS = {"simulator", "game"}
PLACEMENTS = {"lesson", "practice", "unit_review", "reward"}
INTERACTIVE_STATUSES = {"ready", "needs_wiring", "needs_content", "new_needed"}
TRAP_CODE = re.compile(r"^[a-z][a-z0-9_]*$")

errors = []


def err(msg):
    errors.append(msg)


def read(name, columns):
    path = os.path.join(HERE, name)
    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        if header != columns:
            err(f"{name}: columns are {header}, expected {columns}")
        rows = []
        for n, row in enumerate(reader, start=2):
            if len(row) != len(columns):
                err(f"{name} line {n}: {len(row)} fields, expected {len(columns)}")
                continue
            rows.append(dict(zip(columns, row), _line=n))
        return rows


def check_map(rows):
    ids, slugs, priorities = set(), set(), set()
    for r in rows:
        where = f"course-map.csv line {r['_line']}"
        sid = r["skill_id"]
        m = SKILL_ID.match(sid)
        if not m:
            err(f"{where}: bad skill_id {sid!r}")
            continue
        if sid in ids:
            err(f"{where}: duplicate skill_id {sid}")
        ids.add(sid)
        test, sec, unit, _ = m.groups()
        if r["test"] != test or r["section"] != sec:
            err(f"{where}: test/section {r['test']}/{r['section']} don't match {sid}")
        if not UNIT_ID.match(r["unit_id"]) or not sid.startswith(r["unit_id"] + "-S"):
            err(f"{where}: unit_id {r['unit_id']!r} doesn't match {sid}")
        for col in ("unit_title", "skill_title", "official_category", "official_source"):
            if not r[col].strip():
                err(f"{where}: empty {col}")
            if "—" in r[col]:
                err(f"{where}: em dash in {col}")
        if not r["question_count_act_forms"].isdigit():
            err(f"{where}: question_count_act_forms must be a whole number")
        if r["has_questions"] not in ("true", "false"):
            err(f"{where}: has_questions must be true or false")
        elif r["question_count_act_forms"].isdigit() and int(r["question_count_act_forms"]) > 0 and r["has_questions"] != "true":
            err(f"{where}: has form questions but has_questions is false")
        if r["test"] == "SAT" and r["question_count_act_forms"] not in ("0", ""):
            err(f"{where}: SAT-only skill has ACT form questions")
        slug = r["lesson_slug"]
        if not SLUG.match(slug):
            err(f"{where}: lesson_slug {slug!r} is not kebab-case")
        if slug in slugs:
            err(f"{where}: duplicate lesson_slug {slug}")
        slugs.add(slug)
        if not r["priority"].isdigit() or int(r["priority"]) < 1:
            err(f"{where}: priority must be a positive whole number")
        elif r["priority"] in priorities:
            err(f"{where}: duplicate priority {r['priority']}")
        else:
            priorities.add(r["priority"])
    # unit titles consistent; Unit 0 exists for every test/section that has units
    unit_titles = {}
    for r in rows:
        t = unit_titles.setdefault(r["unit_id"], r["unit_title"])
        if t != r["unit_title"]:
            err(f"course-map.csv line {r['_line']}: unit {r['unit_id']} has two titles")
    for test, sec in {(r["test"], r["section"]) for r in rows}:
        if test in ("ACT", "SAT") and f"{test}-{sec}-U00" not in unit_titles:
            err(f"no strategy unit {test}-{sec}-U00")
    if "BOTH-MATH-U00" not in unit_titles:
        err("no Desmos Playbook unit BOTH-MATH-U00")
    total = sum(int(r["question_count_act_forms"]) for r in rows if r["question_count_act_forms"].isdigit())
    if total != FORM_QUESTION_TOTAL:
        err(f"question_count_act_forms sums to {total}, expected {FORM_QUESTION_TOTAL}")
    if priorities and sorted(int(p) for p in priorities) != list(range(1, len(rows) + 1)):
        err("priority is not a complete 1..N ranking")
    return ids


def check_prereqs(rows, ids):
    graph, seen = {}, set()
    for r in rows:
        where = f"prerequisites.csv line {r['_line']}"
        a, b = r["skill_id"], r["prerequisite_skill_id"]
        for x in (a, b):
            if x not in ids:
                err(f"{where}: {x} is not in the course map")
        if a == b:
            err(f"{where}: {a} is its own prerequisite")
        if r["strength"] not in ("hard", "soft"):
            err(f"{where}: strength must be hard or soft")
        if (a, b) in seen:
            err(f"{where}: duplicate edge {a} -> {b}")
        seen.add((a, b))
        graph.setdefault(a, []).append(b)
    # cycle check (iterative DFS)
    state = {}
    for start in sorted(graph):
        if state.get(start):
            continue
        stack = [(start, iter(graph.get(start, [])))]
        state[start] = 1
        path = [start]
        while stack:
            node, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                state[node] = 2
                stack.pop()
                path.pop()
            elif state.get(nxt) == 1:
                cyc = path[path.index(nxt):] + [nxt]
                err("prerequisite cycle: " + " -> ".join(cyc))
                return
            elif not state.get(nxt):
                state[nxt] = 1
                stack.append((nxt, iter(graph.get(nxt, []))))
                path.append(nxt)


def catalog_old_skills():
    """The fixed list of old skill slugs. When the repo's catalog.py is present, it must agree."""
    path = os.path.join(HERE, "..", "..", "backend", "learning", "content", "catalog.py")
    if not os.path.exists(path):
        return OLD_SKILLS
    ns = {}
    with open(path) as f:
        exec(compile(f.read(), path, "exec"), ns)
    slugs = []
    for section in ns["SECTIONS"]:
        for domain in section[7]:
            for skill in domain[4]:
                slugs.append(skill[0])
    if slugs != OLD_SKILLS:
        err("catalog.py skill slugs differ from OLD_SKILLS in validate.py; old slugs must never change")
    return slugs


def check_crosswalk(rows, ids):
    olds = []
    for r in rows:
        where = f"skill-crosswalk.csv line {r['_line']}"
        if r["new_skill_id"] not in ids:
            err(f"{where}: {r['new_skill_id']} is not in the course map")
        if r["old_skill_slug"] in olds:
            err(f"{where}: duplicate old_skill_slug {r['old_skill_slug']}")
        olds.append(r["old_skill_slug"])
        if not r["notes"].strip():
            err(f"{where}: empty notes")
    expected = catalog_old_skills()
    if len(expected) != OLD_SKILL_TOTAL:
        err(f"catalog.py lists {len(expected)} skills, expected {OLD_SKILL_TOTAL}")
    for o in sorted(set(expected) - set(olds)):
        err(f"skill-crosswalk.csv: old skill {o} from catalog.py is missing")
    for o in sorted(set(olds) - set(expected)):
        err(f"skill-crosswalk.csv: {o} is not an old skill in catalog.py")


def check_subskill_crosswalk(rows, ids):
    codes = set()
    for r in rows:
        where = f"subskill-crosswalk.csv line {r['_line']}"
        code = r["subskill_code"]
        if not code or ":" in code:
            err(f"{where}: bad subskill_code {code!r}")
        if code in codes:
            err(f"{where}: duplicate subskill_code {code}")
        codes.add(code)
        if r["new_skill_id"] not in ids:
            err(f"{where}: {r['new_skill_id']} is not in the course map")
        if not r["notes"].strip():
            err(f"{where}: empty notes")
    return codes


def check_question_map(skills, sub_codes):
    path = os.path.join(HERE, "question-skill-map.csv")
    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        if header != QMAP_COLUMNS:
            err(f"question-skill-map.csv: columns are {header}, expected {QMAP_COLUMNS}")
            return
        rows = [dict(zip(QMAP_COLUMNS, r)) for r in reader]
    slugs = collections.Counter(r["question_slug"] for r in rows)
    for slug, n in slugs.items():
        if n > 1:
            err(f"question-skill-map.csv: question {slug} appears {n} times")
    form = collections.Counter()
    used_codes = set()
    for n, r in enumerate(rows, start=2):
        if r["source"] not in QMAP_SOURCES:
            err(f"question-skill-map.csv line {n}: bad source {r['source']!r}")
        for x in [r["skill_id"]] + [s for s in r["secondary_skill_ids"].split(";") if s]:
            if x not in skills:
                err(f"question-skill-map.csv line {n}: {x} is not in the course map")
        if r["source"] == "form":
            form[r["skill_id"]] += 1
        if r["source"] != "example" and r["subskill_code"]:
            used_codes.add(r["subskill_code"])
    n_form = sum(form.values())
    if n_form != FORM_QUESTION_TOTAL:
        err(f"question-skill-map.csv has {n_form} form rows, expected {FORM_QUESTION_TOTAL}")
    for sid, row in skills.items():
        stated = row["question_count_act_forms"]
        if stated.isdigit() and int(stated) != form[sid]:
            err(f"course-map.csv: {sid} says {stated} form questions, question-skill-map.csv has {form[sid]}")
    for code in sorted(used_codes - sub_codes):
        err(f"subskill-crosswalk.csv: no row for subskill_code {code} used in question-skill-map.csv")


def check_prereq_rules(prereqs, skills):
    """BOTH skills may only depend on BOTH skills; ACT and SAT skills never depend on each other;
    a hard prerequisite is always ranked before its dependent."""
    for r in prereqs:
        a, b = skills.get(r["skill_id"]), skills.get(r["prerequisite_skill_id"])
        if not a or not b:
            continue
        ta, tb = a["test"], b["test"]
        if (ta == "BOTH" and tb != "BOTH") or {ta, tb} == {"ACT", "SAT"}:
            err(f"prerequisites.csv line {r['_line']}: {ta} skill {a['skill_id']} can't depend on {tb} skill {b['skill_id']}")
        if r["strength"] == "hard" and a["priority"].isdigit() and b["priority"].isdigit():
            if int(b["priority"]) > int(a["priority"]):
                err(f"prerequisites.csv line {r['_line']}: hard prerequisite {b['skill_id']} (priority {b['priority']}) "
                    f"is ranked after {a['skill_id']} (priority {a['priority']})")


def check_second_pass(ids):
    path = os.path.join(HERE, "second-pass-diff.csv")
    if not os.path.exists(path):
        return
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for n, r in enumerate(rows, start=2):
        targets = [s for s in r["skill_ids"].split(";") if s]
        if not targets:
            err(f"second-pass-diff.csv line {n}: second-pass row {r['second_pass_row']} is unresolved")
        for x in targets:
            if x not in ids:
                err(f"second-pass-diff.csv line {n}: {x} is not in the course map")
    nums = [int(r["second_pass_row"]) for r in rows]
    if nums != list(range(1, len(rows) + 1)):
        err("second-pass-diff.csv: rows are not numbered 1..N without gaps")


def db_trap_codes():
    """{code: description} for the trap codes the database loads (the diagnostics plus trap_codes.json)."""
    base = os.path.join(HERE, "..", "..", "backend", "learning", "content")
    files = [os.path.join(base, "act", "diagnostic", "act_diagnostic_dx1.json"),
             os.path.join(base, "sat", "diagnostic", "sat_diagnostic_dx1.json"), os.path.join(base, "trap_codes.json")]
    if not all(os.path.exists(f) for f in files):
        return None
    import json
    codes = {}
    for f in files:
        with open(f, encoding="utf-8") as fh:
            for k, v in (json.load(fh).get("trap_codes") or {}).items():
                codes.setdefault(k, v)
    return codes


def test_for(tests):
    """ACT or SAT when every skill belongs to that test only, otherwise BOTH."""
    tests = set(tests)
    return next(iter(tests)) if tests in ({"ACT"}, {"SAT"}) else "BOTH"


def check_traps(skills):
    """traps.csv (CONTENT_PLAN section 7): every database trap code is listed, mapped to real skills."""
    path = os.path.join(HERE, "traps.csv")
    if not os.path.exists(path):
        err("traps.csv is missing")
        return
    rows = read("traps.csv", TRAP_COLUMNS)
    codes = []
    for r in rows:
        where = f"traps.csv line {r['_line']}"
        code = r["trap_code"]
        if not TRAP_CODE.match(code):
            err(f"{where}: bad trap_code {code!r}")
        if code in codes:
            err(f"{where}: duplicate trap_code {code}")
        codes.append(code)
        ids = [s for s in r["skill_ids"].split(";") if s]
        if not ids:
            err(f"{where}: {code} has no skill_ids")
        if len(set(ids)) != len(ids):
            err(f"{where}: {code} lists a skill twice")
        missing = [s for s in ids if s not in skills]
        for s in missing:
            err(f"{where}: {s} is not in the course map")
        if ids and not missing:
            if r["test"] != test_for(skills[s]["test"] for s in ids):
                err(f"{where}: test {r['test']} doesn't match its skills (ACT, SAT, or BOTH when mixed or shared)")
            if r["section"] != skills[ids[0]]["section"]:
                err(f"{where}: section {r['section']} isn't the section of its first skill {ids[0]}")
        for col in ("description", "example_wrong_answer", "why_students_fall_for_it"):
            if not r[col].strip():
                err(f"{where}: empty {col}")
            if "\u2014" in r[col]:
                err(f"{where}: em dash in {col}")
    if codes != sorted(codes):
        err("traps.csv: rows are not sorted by trap_code")
    db = db_trap_codes()
    if db is not None:
        for c in sorted(set(db) - set(codes)):
            err(f"traps.csv: database trap code {c} is missing")
        for r in rows:
            if r["trap_code"] in db and r["description"] != db[r["trap_code"]]:
                err(f"traps.csv line {r['_line']}: description differs from the database's for {r['trap_code']}")


def check_interactives(skills):
    """interactives.csv (CONTENT_PLAN section 9): real skills, allowed values, and every skill has an interactive."""
    path = os.path.join(HERE, "interactives.csv")
    if not os.path.exists(path):
        err("interactives.csv is missing")
        return
    rows = read("interactives.csv", INTERACTIVE_COLUMNS)
    seen, covered = set(), set()
    for r in rows:
        where = f"interactives.csv line {r['_line']}"
        iid = r["interactive_id"]
        if not SLUG.match(iid.replace("_", "-")):
            err(f"{where}: bad interactive_id {iid!r}")
        if iid in seen:
            err(f"{where}: duplicate interactive_id {iid}")
        seen.add(iid)
        if r["kind"] not in INTERACTIVE_KINDS:
            err(f"{where}: kind must be simulator or game")
        if r["status"] not in INTERACTIVE_STATUSES:
            err(f"{where}: status must be one of {', '.join(sorted(INTERACTIVE_STATUSES))}")
        places = [p for p in r["placements"].split(";") if p]
        if not places or set(places) - PLACEMENTS or len(set(places)) != len(places):
            err(f"{where}: placements must be one or more of {', '.join(sorted(PLACEMENTS))}")
        ids = [x for x in r["skill_ids"].split(";") if x]
        if len(set(ids)) != len(ids):
            err(f"{where}: {iid} lists a skill twice")
        if not ids and places != ["reward"]:
            err(f"{where}: {iid} has no skill_ids (only a reward-only interactive may have none)")
        missing = [x for x in ids if x not in skills]
        for x in missing:
            err(f"{where}: {x} is not in the course map")
        expected = test_for(skills[x]["test"] for x in ids) if ids and not missing else "BOTH"
        if not missing and r["test"] != expected:
            err(f"{where}: test {r['test']} doesn't match its skills (expected {expected})")
        if not r["name"].strip() or not r["notes"].strip():
            err(f"{where}: name and notes are required")
        covered |= set(ids)
    for sid in sorted(set(skills) - covered):
        err(f"interactives.csv: skill {sid} has no interactive (add it to one, or to a new_needed row)")


def main():
    map_rows = read("course-map.csv", MAP_COLUMNS)
    ids = check_map(map_rows)
    skills = {r["skill_id"]: r for r in map_rows}
    prereqs = read("prerequisites.csv", PREREQ_COLUMNS)
    check_prereqs(prereqs, ids)
    check_prereq_rules(prereqs, skills)
    check_crosswalk(read("skill-crosswalk.csv", CROSSWALK_COLUMNS), ids)
    sub_codes = check_subskill_crosswalk(read("subskill-crosswalk.csv", SUBSKILL_COLUMNS), ids)
    check_question_map(skills, sub_codes)
    check_second_pass(ids)
    check_traps(skills)
    check_interactives(skills)
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print(f"OK: {len(ids)} skills; prerequisites (no cycles, hard prerequisites ranked first), crosswalks, "
          "question map, second-pass diff, traps and interactives all resolve")


if __name__ == "__main__":
    main()
