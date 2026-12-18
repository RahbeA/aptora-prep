"""Upsert the course map (content/course-map/) into the database: units, skills, course placement and prerequisites.

    python manage.py import_course_map [--dir content/course-map] [--dry-run]

Everything is keyed on the course-map IDs: `Domain.code` = unit_id, `Skill.code` = skill_id. BOTH skills are one
row, placed in both the ACT and SAT courses through UnitPlacement. Nothing is ever deleted except prerequisite
edges between course-map skills that left prerequisites.csv. Running it twice changes nothing.
"""
import re

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import CourseTest, Domain, Section, Skill, SkillPrerequisite, UnitPlacement

from ._content_csv import COURSE_MAP_DIR, DryRun, Tally, assign, read_csv

MAP_COLUMNS = [
    "skill_id", "test", "section", "unit_id", "unit_title", "skill_title", "official_category", "official_source",
    "question_count_act_forms", "has_questions", "lesson_slug", "priority",
]
PREREQ_COLUMNS = ["skill_id", "prerequisite_skill_id", "strength"]
SKILL_ID = re.compile(r"(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U(\d{2})-S(\d{2})")

# Sections in course order, and the app course (Section slug) each one lives in.
COURSE_SECTIONS = {
    CourseTest.ACT: [("ENG", "act-english"), ("MATH", "act-math"), ("READ", "act-reading"), ("SCI", "act-science")],
    CourseTest.SAT: [("RW", "sat-rw"), ("MATH", "sat-math")],
}
STRATEGY_NUMBERS = {"00", "90", "99"}  # section strategy (U00), whole-test strategy (U90), Test Week (U99)
WHOLE_TEST_NUMBERS = {"90", "99"}


def course_section(test, section_code):
    """The section a unit sits in on this test's course. On the SAT, BOTH English and Reading go to RW."""
    if test == CourseTest.SAT and section_code in ("ENG", "READ"):
        return "RW"
    return section_code


def course_order(units, test, hard_edges=()):
    """The units on one test's course, in order: U90 first, then each section (strategy unit, the shared
    Desmos Playbook in Math, BOTH units, then test-only units, each by ID), then U99 last.

    Then units are moved, as little as possible, so no unit comes before a unit it has a hard prerequisite
    in (`hard_edges` are (unit_id, prerequisite unit_id) pairs). BOTH units come before the test's own units
    to start with, because a BOTH skill only ever depends on BOTH skills (content/course-map/sources.md).
    """
    sections = [s for s, _ in COURSE_SECTIONS[test]]
    on_course = [u for u in units.values() if u["test"] in (test, CourseTest.BOTH)
                 and course_section(test, u["section"]) in sections]

    def key(u):
        if u["number"] == "90":
            return (0,)
        if u["number"] == "99":
            return (2,)
        own = u["test"] == test
        group = 0 if own and u["number"] == "00" else 1 if u["number"] == "00" else 2 if not own else 3
        return (1, sections.index(course_section(test, u["section"])), group, u["unit_id"])

    ordered = sorted(on_course, key=key)
    # Stable topological sort: always take the earliest unit whose hard prerequisites are all placed.
    ids = {u["unit_id"] for u in ordered}
    needs = {u["unit_id"]: {b for a, b in hard_edges if a == u["unit_id"] and b in ids and b != a} for u in ordered}
    out, placed = [], set()
    while len(out) < len(ordered):
        ready = next((u for u in ordered if u["unit_id"] not in placed and needs[u["unit_id"]] <= placed), None)
        if ready is None:  # a cycle between units: keep the rest in their default order
            ready = next(u for u in ordered if u["unit_id"] not in placed)
        out.append(ready)
        placed.add(ready["unit_id"])
    # Whole-test units stay pinned: U90 first and U99 last, whatever the sort did.
    return ([u for u in out if u["number"] == "90"] + [u for u in out if u["number"] not in ("90", "99")]
            + [u for u in out if u["number"] == "99"])


def parse_map(root):
    rows = read_csv(root / "course-map.csv", MAP_COLUMNS)
    prereqs = read_csv(root / "prerequisites.csv", PREREQ_COLUMNS)
    errors, units, skills = [], {}, {}
    for i, r in enumerate(rows, 2):
        m = SKILL_ID.fullmatch(r["skill_id"])
        where = f"course-map.csv line {i} ({r['skill_id'] or 'no skill_id'})"
        if not m:
            errors.append(f"{where}: skill_id doesn't follow <TEST>-<SEC>-U<nn>-S<nn>.")
            continue
        test, sec, unit_no, skill_no = m.groups()
        if r["skill_id"] in skills:
            errors.append(f"{where}: duplicate skill_id.")
        if r["unit_id"] != r["skill_id"][:-4]:
            errors.append(f"{where}: unit_id {r['unit_id']} doesn't match the skill_id.")
        if (r["test"], r["section"]) != (test, sec):
            errors.append(f"{where}: test/section {r['test']}/{r['section']} don't match the skill_id.")
        if not r["skill_title"] or len(r["skill_title"]) > 120:
            errors.append(f"{where}: skill_title must be 1 to 120 characters.")
        if not r["unit_title"] or len(r["unit_title"]) > 80:
            errors.append(f"{where}: unit_title must be 1 to 80 characters.")
        if r["priority"] and not re.fullmatch(r"[0-9]+", r["priority"]):  # ASCII only: isdigit() takes "²", which int() refuses
            errors.append(f"{where}: priority must be a whole number.")
        unit = units.setdefault(r["unit_id"], {"unit_id": r["unit_id"], "title": r["unit_title"], "test": test,
                                               "section": sec, "number": unit_no})
        if unit["title"] != r["unit_title"]:
            errors.append(f"{where}: unit {r['unit_id']} has two titles ({unit['title']!r}, {r['unit_title']!r}).")
        skills[r["skill_id"]] = {**r, "number": skill_no, "unit_number": unit_no}

    edges = {}
    for i, r in enumerate(prereqs, 2):
        where = f"prerequisites.csv line {i}"
        if r["skill_id"] not in skills or r["prerequisite_skill_id"] not in skills:
            errors.append(f"{where}: {r['skill_id']} -> {r['prerequisite_skill_id']} names a skill not in course-map.csv.")
        elif r["strength"] not in SkillPrerequisite.Strength.values:
            errors.append(f"{where}: strength must be hard or soft.")
        elif r["skill_id"] == r["prerequisite_skill_id"]:
            errors.append(f"{where}: a skill can't be its own prerequisite.")
        elif (r["skill_id"], r["prerequisite_skill_id"]) in edges:
            errors.append(f"{where}: duplicate edge.")
        else:
            edges[(r["skill_id"], r["prerequisite_skill_id"])] = r["strength"]
    if errors:
        raise CommandError("The course map has problems; nothing was imported:\n" + "\n".join(errors))
    return units, skills, edges


def import_course_map(root=COURSE_MAP_DIR, dry_run=False):
    """Returns (tally, notes). Raises CommandError on bad input (nothing written)."""
    units, skills, edges = parse_map(root)
    tally, notes = Tally(), []
    try:
        with transaction.atomic():
            _apply(units, skills, edges, tally, notes)
            if dry_run:
                raise DryRun
    except DryRun:
        pass
    return tally, notes


def _apply(units, skills, edges, tally, notes):
    sections = {s.slug: s for s in Section.objects.all()}
    unit_edges = {(skills[a]["unit_id"], skills[b]["unit_id"]) for (a, b), strength in edges.items() if strength == "hard"}
    orders = {test: course_order(units, test, unit_edges) for test in COURSE_SECTIONS}
    home_order = {u["unit_id"]: i for test in (CourseTest.SAT, CourseTest.ACT) for i, u in enumerate(orders[test])}

    # Units
    domains = {d.code: d for d in Domain.objects.filter(code__in=units)}
    taken = dict(Domain.objects.filter(slug__in=[u.lower() for u in units]).exclude(code__in=units).values_list("slug", "id"))
    if taken:
        raise CommandError(f"Unit slugs already used by other units: {', '.join(sorted(taken))}.")
    for code, u in units.items():
        values = {"slug": code.lower(), "name": u["title"], "section": None, "test": u["test"], "section_code": u["section"],
                  "is_strategy": u["number"] in STRATEGY_NUMBERS, "is_whole_test": u["number"] in WHOLE_TEST_NUMBERS,
                  "order": home_order[code]}
        d = domains.get(code)
        if d is None:
            domains[code] = Domain.objects.create(code=code, **values)
            tally.add("units", "created")
        elif assign(d, values):
            d.save()
            tally.add("units", "updated")
        else:
            tally.add("units", "unchanged")

    # Placement of each unit on each test's course
    existing = {(p.test, p.unit.code): p for p in UnitPlacement.objects.filter(unit__code__isnull=False).select_related("unit", "section")}
    wanted = set()
    for test, ordered in orders.items():
        slug_for = dict(COURSE_SECTIONS[test])
        for i, u in enumerate(ordered):
            wanted.add((test, u["unit_id"]))
            values = {"order": i, "section": sections.get(slug_for[course_section(test, u["section"])])}
            p = existing.get((test, u["unit_id"]))
            if p is None:
                UnitPlacement.objects.create(test=test, unit=domains[u["unit_id"]], **values)
                tally.add("placements", "created")
            elif assign(p, values):
                p.save()
                tally.add("placements", "updated")
            else:
                tally.add("placements", "unchanged")
    stale = [p.id for key, p in existing.items() if key not in wanted]
    if stale:
        UnitPlacement.objects.filter(id__in=stale).delete()
        tally.add("placements", "deleted", len(stale))

    # Skills
    rows = {s.code: s for s in Skill.objects.filter(code__in=skills).select_related("domain")}
    taken = dict(Skill.objects.filter(slug__in=[s.lower() for s in skills]).exclude(code__in=skills).values_list("slug", "id"))
    if taken:
        raise CommandError(f"Skill slugs already used by other skills: {', '.join(sorted(taken))}.")
    for code, r in skills.items():
        unit = units[r["unit_id"]]
        values = {"slug": code.lower(), "name": r["skill_title"], "domain": domains[r["unit_id"]], "order": int(r["number"]),
                  "test": r["test"], "section_code": r["section"], "is_whole_test": unit["number"] in WHOLE_TEST_NUMBERS,
                  "priority": int(r["priority"]) if r["priority"] else None, "lesson_slug": r["lesson_slug"]}
        s = rows.get(code)
        if s is None:
            rows[code] = Skill.objects.create(code=code, **values)
            tally.add("skills", "created")
        elif assign(s, values):
            s.save()
            tally.add("skills", "updated")
        else:
            tally.add("skills", "unchanged")

    # Prerequisites between course-map skills: exactly prerequisites.csv
    have = {(p.skill.code, p.prerequisite.code): p for p in SkillPrerequisite.objects.filter(
        skill__code__isnull=False).select_related("skill", "prerequisite")}
    for key, strength in edges.items():
        p = have.get(key)
        if p is None:
            SkillPrerequisite.objects.create(skill=rows[key[0]], prerequisite=rows[key[1]], strength=strength)
            tally.add("prerequisites", "created")
        elif p.strength != strength:
            p.strength = strength
            p.save(update_fields=["strength"])
            tally.add("prerequisites", "updated")
        else:
            tally.add("prerequisites", "unchanged")
    gone = [p.id for key, p in have.items() if key not in edges]
    if gone:
        SkillPrerequisite.objects.filter(id__in=gone).delete()
        tally.add("prerequisites", "deleted", len(gone))

    extra_units = sorted(Domain.objects.filter(code__isnull=False).exclude(code__in=units).values_list("code", flat=True))
    extra_skills = sorted(Skill.objects.filter(code__isnull=False).exclude(code__in=skills).values_list("code", flat=True))
    if extra_units or extra_skills:
        notes.append(f"In the database but no longer in the map (left in place): {', '.join(extra_units + extra_skills)}.")
    missing = sorted({slug for test in COURSE_SECTIONS for _, slug in COURSE_SECTIONS[test]} - set(sections))
    if missing:
        notes.append(f"No app course (Section) yet for: {', '.join(missing)}. Their placements have no section; run load_content and import again.")


class Command(BaseCommand):
    help = "Upsert course-map units, skills, course placement and prerequisites from content/course-map/."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(COURSE_MAP_DIR), help="Folder with course-map.csv and prerequisites.csv.")
        parser.add_argument("--dry-run", action="store_true", help="Report what would change and write nothing.")

    def handle(self, *args, **options):
        from pathlib import Path

        tally, notes = import_course_map(Path(options["dir"]), dry_run=options["dry_run"])
        head = "Dry run: nothing written. Would make" if options["dry_run"] else "Course map imported."
        self.stdout.write(f"{head} {tally.changes()} change(s):")
        for line in tally.lines() + notes:
            self.stdout.write(line)
