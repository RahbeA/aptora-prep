from django.core.management.base import BaseCommand, CommandError

from learning.content import course_files
from learning.content.practice import PRACTICE


class Command(BaseCommand):
    help = "Check every course file (learning/content/course) against the block and question registries. Writes nothing."

    def handle(self, *args, **options):
        lessons, problems = course_files.load_all(
            extra_question_slugs={q["slug"] for q in PRACTICE}, trap_codes=course_files.trap_codes())
        for path, errs in sorted(problems.items()):
            self.stderr.write(str(path.relative_to(course_files.COURSE_DIR)))
            for e in errs:
                self.stderr.write(f"  {e}")
        n_q = sum(len(l.get("questions") or []) for l in lessons)
        if problems:
            raise CommandError(f"{sum(map(len, problems.values()))} problem(s) in {len(problems)} file(s).")
        self.stdout.write(f"OK: {len(lessons)} lesson file(s), {n_q} question(s).")
