"""Validate the course-map CSVs against CONTENT_PLAN section 1.

Usage: python3 -I content/course-map/validate.py
Exits non-zero and prints every problem found.
"""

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

SKILL_ID = re.compile(r"^(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U(\d{2})-S(\d{2})$")
UNIT_ID = re.compile(r"^(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U(\d{2})$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FORM_QUESTION_TOTAL = 2620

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


def check_crosswalk(rows, ids):
    olds = set()
    for r in rows:
        where = f"skill-crosswalk.csv line {r['_line']}"
        if r["new_skill_id"] not in ids:
            err(f"{where}: {r['new_skill_id']} is not in the course map")
        if r["old_skill_slug"] in olds:
            err(f"{where}: duplicate old_skill_slug {r['old_skill_slug']}")
        olds.add(r["old_skill_slug"])
        if not r["notes"].strip():
            err(f"{where}: empty notes")
    n_old = sum(1 for o in olds if not o.startswith("subskill:"))
    if n_old != 62:
        err(f"skill-crosswalk.csv maps {n_old} old skills, expected 62")


def check_question_map(ids):
    path = os.path.join(HERE, "question-skill-map.csv")
    if not os.path.exists(path):
        return
    with open(path, newline="") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            for x in [r["skill_id"]] + [s for s in r["secondary_skill_ids"].split(";") if s]:
                if x not in ids:
                    err(f"question-skill-map.csv line {n}: {x} is not in the course map")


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


def main():
    ids = check_map(read("course-map.csv", MAP_COLUMNS))
    check_prereqs(read("prerequisites.csv", PREREQ_COLUMNS), ids)
    check_crosswalk(read("skill-crosswalk.csv", CROSSWALK_COLUMNS), ids)
    check_question_map(ids)
    check_second_pass(ids)
    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print(f"OK: {len(ids)} skills; prerequisites, crosswalk and question map and second-pass diff all resolve; no cycles")


if __name__ == "__main__":
    main()
