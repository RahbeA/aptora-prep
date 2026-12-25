from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from learning.content.sat_forms import import_forms, load_sample


class Command(BaseCommand):
    help = "Load the SAT practice forms (S01-S20) from learning/content/sat/forms. Safe to run repeatedly."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Validate without writing.")
        parser.add_argument("--form", help="Load a single form code, e.g. S01.")
        parser.add_argument("--force", action="store_true", help="Reload even when the content hash matches.")
        parser.add_argument("--sample", action="store_true",
                            help="Local development only (DEBUG): load S99, the test fixture copied out to full length, as a published form.")

    def handle(self, *args, **options):
        if options["sample"]:
            if not settings.DEBUG:
                raise CommandError("--sample is for local development (DEBUG) only.")
            result = load_sample(stdout=self.stdout, force=options["force"])
        else:
            result = import_forms(form=options.get("form"), dry_run=options["dry_run"], force=options["force"], stdout=self.stdout)
        if result["errors"]:
            for code, errs in result["errors"].items():
                self.stderr.write(f"{code}:")
                for err in errs:
                    self.stderr.write(f"  {err}")
            n = sum(len(v) for v in result["errors"].values())
            raise CommandError(f"{n} validation error(s) in {len(result['errors'])} form(s)")
        for w in result["warnings"]:
            self.stdout.write(f"  warning: {w}")
        mode = "dry-run" if options["dry_run"] else "load"
        self.stdout.write(f"{mode} ok. loaded: {', '.join(result['loaded']) or 'none'}. skipped: {', '.join(result['skipped']) or 'none'}.")
