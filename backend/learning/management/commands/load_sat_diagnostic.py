from django.core.management.base import BaseCommand, CommandError

from learning.content.sat_diagnostic import import_diagnostic


class Command(BaseCommand):
    help = "Load the official SAT diagnostic (SAT-DX1) and retire the old catalog diagnostic."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Validate without writing.")
        parser.add_argument("--force", action="store_true", help="Reload even if the content is unchanged.")

    def handle(self, *args, **options):
        from learning.publishing import reset_skipped_archives

        reset_skipped_archives()
        result = import_diagnostic(dry_run=options["dry_run"], force=options["force"], stdout=self.stdout)
        if result["errors"]:
            for err in result["errors"]:
                self.stderr.write(f"  {err}")
            raise CommandError(f"{len(result['errors'])} validation error(s)")
        mode = "dry-run" if options["dry_run"] else "load"
        state = "skipped (unchanged)" if result["skipped"] else "ok"
        self.stdout.write(f"SAT-DX1 {mode} {state}.")
        from learning.publishing import skipped_archives_summary

        skipped_archives_summary(self.stderr)
