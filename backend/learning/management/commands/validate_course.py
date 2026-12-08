from django.core.management.base import BaseCommand, CommandError

from learning.content import course_files
from learning.content.practice import PRACTICE


class Command(BaseCommand):
    help = "Check every course file (learning/content/course) against the block and question registries. Writes nothing."

    def add_arguments(self, parser):
        parser.add_argument("--root", help="Check course files under this folder instead (e.g. ../docs/examples/course).")

    def handle(self, *args, **options):
        from pathlib import Path

        root = Path(options["root"]).resolve() if options.get("root") else course_files.COURSE_DIR
        extra = {q["slug"] for q in PRACTICE}
        if options.get("root"):  # examples may point at the real course files' questions too
            for lesson in course_files.load_all()[0]:
                extra |= {q["slug"] for q in lesson.get("questions") or []}
        lessons, problems = course_files.load_all(root=root, extra_question_slugs=extra, trap_codes=course_files.trap_codes())
        for path, errs in sorted(problems.items()):
            self.stderr.write(str(path.relative_to(root)))
            for e in errs:
                self.stderr.write(f"  {e}")
        n_q = sum(len(l.get("questions") or []) for l in lessons)
        if problems:
            raise CommandError(f"{sum(map(len, problems.values()))} problem(s) in {len(problems)} file(s).")
        self.stdout.write(f"OK: {len(lessons)} lesson file(s), {n_q} question(s).")
