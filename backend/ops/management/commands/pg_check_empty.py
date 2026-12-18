"""Refuse to load into a database that already has tables, so a cutover never merges into old data."""
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from ops.management import cutover


class Command(BaseCommand):
    help = "Fail unless the target Postgres database has no tables yet."

    def handle(self, *args, **opts):
        if connection.vendor != "postgresql":
            raise CommandError(f"pg_check_empty expects Postgres (got {connection.vendor}).")
        tables = cutover.user_tables()
        if tables:
            raise CommandError(
                f"The target database already has {len(tables)} table(s) ({', '.join(tables[:5])}...). "
                "Load into a brand-new, empty database (docs/cutover-runbook.md, 'Start the load again')."
            )
        self.stdout.write(f"Target is empty: {connection.settings_dict['NAME']} on {connection.settings_dict['HOST'] or 'local socket'}.")
