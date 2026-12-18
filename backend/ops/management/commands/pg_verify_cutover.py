"""Prove Postgres holds exactly what the SQLite copy held, and that new rows get fresh ids. Read-only.

    python manage.py pg_verify_cutover --sqlite /path/to/migrated-copy.sqlite3 [--app waitlist --app actillion]

For every copied table: the row counts match and every row matches field by field (by primary key).
Then every id sequence must be above the table's MAX(id). Nothing is written to either database.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from ops.management import cutover


class Command(BaseCommand):
    help = "Compare a SQLite copy with Postgres row by row and check every id sequence. Read-only."

    def add_arguments(self, parser):
        parser.add_argument("--sqlite", required=True, help="The migrated SQLite copy that was exported.")
        parser.add_argument(
            "--app", action="append", default=[],
            help="Only check these apps (repeatable). Use after start-up content loaders have added rows.",
        )

    def handle(self, *args, **opts):
        if connection.vendor != "postgresql":
            raise CommandError(f"pg_verify_cutover expects Postgres (got {connection.vendor}).")
        src = cutover.open_sqlite(opts["sqlite"])
        apps_only = set(opts["app"])
        try:
            pending = cutover.unapplied_migrations(src)
            if pending:
                raise CommandError(f"{opts['sqlite']} is not the migrated copy (missing {pending[0]}).")
            mismatches, rows, tables = [], 0, 0
            for model, table in cutover.copied_models():
                if apps_only and model._meta.app_label not in apps_only:
                    continue
                tables += 1
                problem = cutover.compare(model, src, "default")
                if problem:
                    mismatches.append(f"{table}: {problem}")
                else:
                    rows += model._base_manager.count()
            if not apps_only:
                for table, n in cutover.sqlite_tables_without_model(src):
                    mismatches.append(f"{table}: sqlite={n} rows but no model copies this table")
        finally:
            cutover.close(src)
        if mismatches:
            for line in mismatches:
                self.stderr.write(line)
            raise CommandError(f"Mismatch on {len(mismatches)} table(s). Do not switch over.")
        self.stdout.write(f"Rows match: {tables} tables, {rows} rows, compared field by field.")

        seq = cutover.sequence_problems(app_labels=apps_only)
        if seq:
            for line in seq:
                self.stderr.write(line)
            raise CommandError("Sequences are behind. Run pg_reset_sequences, then verify again.")
        self.stdout.write("Sequence check OK: every table's next id is above its MAX(id).")
