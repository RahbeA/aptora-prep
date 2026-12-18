"""Report SQLite rows that Postgres would reject, before any export.

    python manage.py pg_preflight --sqlite /path/to/copy.sqlite3

The copy must already be migrated to this code's schema (scripts/sqlite_to_postgres.sh does that on a
second copy). Without --sqlite it reads the default database, which must be SQLite.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import DEFAULT_DB_ALIAS, connections

from ops.management import cutover


class Command(BaseCommand):
    help = "Check a SQLite copy for values Postgres would reject (broken FKs, NUL bytes, long strings, bad choices, big ints)."

    def add_arguments(self, parser):
        parser.add_argument("--sqlite", help="SQLite copy to check (opened read-only). Default: the default database.")

    def handle(self, *args, **opts):
        alias = cutover.open_sqlite(opts["sqlite"]) if opts["sqlite"] else DEFAULT_DB_ALIAS
        try:
            if connections[alias].vendor != "sqlite":
                raise CommandError(f"pg_preflight reads a SQLite copy (got {connections[alias].vendor}).")
            pending = cutover.unapplied_migrations(alias)
            if pending:
                raise CommandError(
                    f"The SQLite copy is missing {len(pending)} migration(s) of this code (first: {pending[0]}). "
                    "Migrate a second copy first; scripts/sqlite_to_postgres.sh does this for you."
                )
            problems = cutover.preflight_problems(alias)
        finally:
            if opts["sqlite"]:
                cutover.close(alias)
        if problems:
            for line in problems:
                self.stderr.write(line)
            raise CommandError(f"Preflight failed: {len(problems)} problem(s). Fix them in the copy before exporting.")
        self.stdout.write("Preflight OK: no broken FKs, NUL bytes, over-length strings, bad choices or out-of-range integers.")
