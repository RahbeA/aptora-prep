"""Load the example course files from docs/examples into the local database, to try every kind in the app.

Local only: refuses unless DJANGO_DEBUG is on. Never run in production (deploy/start.sh doesn't), and the
examples aren't lessons for students.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.content import course_files
from learning.content.practice import PRACTICE
from learning.models import Chapter, Lesson, Question, Skill

EXAMPLES = Path(settings.BASE_DIR).parent / "docs" / "examples" / "course"


@transaction.atomic
def load_examples(root=EXAMPLES):
    """Upsert every example lesson and question by slug. Returns (lessons, questions)."""
    known = {q["slug"] for q in PRACTICE} | set(Question.all_objects.exclude(slug__startswith="ex-").values_list("slug", flat=True))
    lessons, problems = course_files.load_all(root=root, extra_question_slugs=known, trap_codes=course_files.trap_codes())
    if problems:
        raise ValueError("\n".join(f"{p.name}: {e}" for p, es in problems.items() for e in es))
    skills = {s.slug: s for s in Skill.objects.all()}
    qs = [q for lesson in lessons for q in lesson.get("questions") or []]
    for i, q in enumerate(qs):
        Question.all_objects.update_or_create(slug=q["slug"], defaults=course_files.question_defaults(q, skills[q["skill"]], 5000 + i))
    for lesson in lessons:
        chapter = Chapter.objects.get(slug=f"ch-{lesson['chapter']}")
        obj, _ = Lesson.all_objects.update_or_create(slug=lesson["slug"], defaults={
            "chapter": chapter, "title": lesson["title"], "minutes": lesson["minutes"], "steps": lesson["steps"],
            "order": 90})
        obj.skills.set([skills[s] for s in lesson["skills"]])
    return len(lessons), len(qs)


class Command(BaseCommand):
    help = "Load docs/examples course files into the local database (DJANGO_DEBUG only)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Examples are for local development only. Set DJANGO_DEBUG=1.")
        try:
            n_l, n_q = load_examples()
        except ValueError as e:
            raise CommandError(str(e))
        self.stdout.write(f"Loaded {n_l} example lesson(s) and {n_q} question(s).")
