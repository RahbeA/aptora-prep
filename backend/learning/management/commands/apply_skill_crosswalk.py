"""Tag every question with its course-map skill, and every legacy skill with the course-map skill it maps to.

    python manage.py apply_skill_crosswalk [--dir content/course-map] [--dry-run]

Run import_course_map first. For each question:
  1. question-skill-map.csv (by question slug) sets `map_skill` and exactly its `secondary_skills`.
     Rows with source=example are DEBUG-only questions: used when the question exists, quietly skipped if not.
  2. Otherwise `map_skill` comes from: its own skill if that is already a course-map skill, else
     subskill-crosswalk.csv (by subskill_code), else skill-crosswalk.csv (by its old skill). Recomputed on
     every run, so crosswalk fixes reach these questions too.
`test_format` is filled in (only where empty) from the exam the question was written for.
Each legacy skill in skill-crosswalk.csv gets `Skill.map_skill`.

`Question.skill` is never changed, so every existing answer keeps its skill, and the screens that use it
today (courses, practice, mastery) keep working. Answers reach the course map through `Question.map_skill`.
Running it twice changes nothing.
"""
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import Answer, CourseTest, Exam, Question, Skill

from ._content_csv import COURSE_MAP_DIR, DryRun, Tally, read_csv, split_ids

QMAP_COLUMNS = ["question_slug", "source", "subskill_code", "old_skill_slug", "skill_id", "secondary_skill_ids", "rule"]
EXAM_FORMAT = {Exam.ACT: CourseTest.ACT, Exam.SAT: CourseTest.SAT}


def read_crosswalks(root):
    qmap, examples = {}, set()
    for r in read_csv(root / "question-skill-map.csv", QMAP_COLUMNS):
        qmap[r["question_slug"]] = (r["skill_id"], split_ids(r["secondary_skill_ids"]))
        if r["source"] == "example":
            examples.add(r["question_slug"])
    by_subskill = {r["subskill_code"]: r["new_skill_id"] for r in read_csv(root / "subskill-crosswalk.csv", ["subskill_code", "new_skill_id"])}
    by_old_skill = {r["old_skill_slug"]: r["new_skill_id"] for r in read_csv(root / "skill-crosswalk.csv", ["old_skill_slug", "new_skill_id"])}
    return qmap, examples, by_subskill, by_old_skill


def question_exam(q):
    if q.form_section_id:
        return q.form_section.form.exam
    if q.diagnostic_module_id:
        return q.diagnostic_module.diagnostic.exam
    section = q.skill.domain.section
    return section.exam if section else None


def apply_crosswalk(root=COURSE_MAP_DIR, dry_run=False):
    """Returns a report dict. Raises CommandError on bad input (nothing written)."""
    qmap, examples, by_subskill, by_old_skill = read_crosswalks(root)
    codes = {s.code: s for s in Skill.objects.filter(code__isnull=False)}
    if not codes:
        raise CommandError("No course-map skills in the database. Run import_course_map first.")
    named = {sid for sid, sec in qmap.values() for sid in [sid, *sec]} | set(by_subskill.values()) | set(by_old_skill.values())
    unknown = sorted(named - set(codes))
    if unknown:
        raise CommandError(f"The crosswalks name skills that aren't in the database (run import_course_map): {', '.join(unknown)}.")

    report = {"tally": Tally(), "rules": {}, "unmapped": [], "not_in_db": []}
    try:
        with transaction.atomic():
            _apply(qmap, examples, by_subskill, by_old_skill, codes, report)
            _summarize(report)
            if dry_run:
                raise DryRun
    except DryRun:
        pass
    return report


def _apply(qmap, examples, by_subskill, by_old_skill, codes, report):
    tally, rules = report["tally"], report["rules"]

    # Legacy skills -> course-map skill
    legacy = {s.slug: s for s in Skill.objects.filter(code__isnull=True, slug__in=by_old_skill).select_related("map_skill")}
    for slug, sid in by_old_skill.items():
        s = legacy.get(slug)
        if s is None:
            report["not_in_db"].append(f"old skill {slug}")
            continue
        if s.map_skill_id != codes[sid].id:
            s.map_skill = codes[sid]
            s.save(update_fields=["map_skill"])
            tally.add("legacy skills", "updated")
        else:
            tally.add("legacy skills", "unchanged")

    # Questions
    secondary = Question.secondary_skills.through
    have_secondary = {}
    for qid, sid in secondary.objects.values_list("question_id", "skill_id"):
        have_secondary.setdefault(qid, set()).add(sid)
    questions = list(Question.all_objects.select_related(
        "skill__domain__section", "form_section__form", "diagnostic_module__diagnostic").order_by("id"))
    seen = set()
    to_update, add_rows, drop = [], [], []
    for q in questions:
        seen.add(q.slug)
        fields = []
        want_secondary = None
        if q.slug in qmap:
            sid, sec = qmap[q.slug]
            target, rule = codes[sid], "question-skill-map.csv"
            want_secondary = {codes[x].id for x in sec if x != sid}
        elif q.skill.code:
            target, rule = q.skill, "own course-map skill"
        elif q.subskill_code in by_subskill:
            target, rule = codes[by_subskill[q.subskill_code]], "subskill-crosswalk.csv"
        elif q.skill.slug in by_old_skill:
            target, rule = codes[by_old_skill[q.skill.slug]], "skill-crosswalk.csv"
        else:
            target, rule = None, "unmapped"
            report["unmapped"].append(q.slug)
        rules[rule] = rules.get(rule, 0) + 1

        if target is not None and q.map_skill_id != target.id:
            q.map_skill = target
            fields.append("map_skill")
        if not q.test_format:
            fmt = EXAM_FORMAT.get(question_exam(q))
            if fmt:
                q.test_format = fmt
                fields.append("test_format")
        if fields:
            to_update.append(q)
            tally.add("questions", "updated")
        else:
            tally.add("questions", "unchanged")

        if want_secondary is not None:
            current = have_secondary.get(q.id, set())
            if want_secondary != current:
                add_rows += [secondary(question_id=q.id, skill_id=s) for s in want_secondary - current]
                drop += [(q.id, s) for s in current - want_secondary]
                tally.add("secondary skill sets", "updated")
            else:
                tally.add("secondary skill sets", "unchanged")

    Question.all_objects.bulk_update(to_update, ["map_skill", "test_format"], batch_size=500)
    secondary.objects.bulk_create(add_rows, batch_size=1000)
    for qid, sid in drop:
        secondary.objects.filter(question_id=qid, skill_id=sid).delete()
    report["not_in_db"] += [f"question {slug}" for slug in sorted(set(qmap) - seen - examples)]


def _summarize(report):
    report["questions"] = Question.all_objects.count()
    report["questions_tagged"] = Question.all_objects.filter(map_skill__isnull=False).count()
    report["answers"] = Answer.objects.count()
    report["answers_tagged"] = Answer.objects.filter(question__map_skill__isnull=False).count()


class Command(BaseCommand):
    help = "Tag questions (and so their answers) and legacy skills with course-map skills, from the crosswalks."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(COURSE_MAP_DIR), help="Folder with the crosswalk CSVs.")
        parser.add_argument("--dry-run", action="store_true", help="Report what would change and write nothing.")

    def handle(self, *args, **options):
        r = apply_crosswalk(Path(options["dir"]), dry_run=options["dry_run"])
        head = "Dry run: nothing written. Would make" if options["dry_run"] else "Crosswalk applied."
        self.stdout.write(f"{head} {r['tally'].changes()} change(s):")
        for line in r["tally"].lines():
            self.stdout.write(line)
        self.stdout.write("  how each question's course-map skill was found: "
                          + ", ".join(f"{n} {rule}" for rule, n in sorted(r["rules"].items())))
        self.stdout.write(f"Questions with a course-map skill: {r['questions_tagged']} of {r['questions']}.")
        self.stdout.write(f"Answers with a course-map skill (through their question): {r['answers_tagged']} of {r['answers']}. "
                          "Question.skill is never changed, so no answer loses its skill.")
        if r["not_in_db"]:
            self.stdout.write(f"In the crosswalks but not in this database (skipped): {len(r['not_in_db'])}, "
                              f"e.g. {', '.join(r['not_in_db'][:5])}.")
        if r["unmapped"]:
            self.stderr.write(f"No course-map skill found for {len(r['unmapped'])} question(s): {', '.join(r['unmapped'][:20])}")
