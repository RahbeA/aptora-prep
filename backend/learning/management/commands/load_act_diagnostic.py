from django.core.management.base import BaseCommand, CommandError

from learning.content.act_diagnostic import import_diagnostic


class Command(BaseCommand):
    help = "Load the official ACT diagnostic (ACT-DX1)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Validate without writing.")

    def handle(self, *args, **options):
        from learning.publishing import reset_skipped_archives

        reset_skipped_archives()
        result = import_diagnostic(dry_run=options["dry_run"], stdout=self.stdout)
        if result["errors"]:
            for code, errs in result["errors"].items():
                self.stderr.write(f"{code}:")
                for err in errs:
                    self.stderr.write(f"  {err}")
            n = sum(len(v) for v in result["errors"].values())
            raise CommandError(f"{n} validation error(s)")
        mode = "dry-run" if options["dry_run"] else "load"
        state = "skipped" if result["skipped"] else ("ok" if result["loaded"] else "nothing")
        self.stdout.write(f"{mode} {state}.")
        from learning.publishing import skipped_archives_summary

        skipped_archives_summary(self.stderr)
