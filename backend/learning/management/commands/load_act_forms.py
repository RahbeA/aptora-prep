from django.core.management.base import BaseCommand, CommandError

from learning.content.act_forms import import_forms


class Command(BaseCommand):
    help = "Load vendored ACT practice forms (A01–A20) into the learning app."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Validate without writing.")
        parser.add_argument("--form", help="Load a single form code, e.g. A01.")
        parser.add_argument("--force", action="store_true", help="Reload even when the content hash matches.")

    def handle(self, *args, **options):
        from learning.publishing import reset_skipped_archives

        reset_skipped_archives()
        result = import_forms(
            form=options.get("form"), dry_run=options["dry_run"], force=options["force"], stdout=self.stdout
        )
        if result["errors"]:
            for code, errs in result["errors"].items():
                self.stderr.write(f"{code}:")
                for err in errs:
                    self.stderr.write(f"  {err}")
            n = sum(len(v) for v in result["errors"].values())
            raise CommandError(f"{n} validation error(s) in {len(result['errors'])} form(s)")
        skipped = ", ".join(result["skipped"]) or "none"
        loaded = ", ".join(result["loaded"]) or "none"
        mode = "dry-run" if options["dry_run"] else "load"
        self.stdout.write(f"{mode} ok. loaded: {loaded}. skipped: {skipped}.")
        from learning.publishing import skipped_archives_summary

        skipped_archives_summary(self.stderr)
