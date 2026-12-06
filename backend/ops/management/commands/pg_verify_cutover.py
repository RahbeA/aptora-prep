"""Compare row counts with a SQLite copy and prove the next insert does not collide."""
import sqlite3
from pathlib import Path

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, models
from django.db.models import Max

from waitlist.models import WaitlistSignup

SKIP_TABLES = {
    "django_migrations",
    "django_session",
    "django_admin_log",
    "django_content_type",
    "auth_permission",
    "auth_group",
    "auth_group_permissions",
    "auth_user_user_permissions",
    "auth_user_groups",
}


def sqlite_counts(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    tables = [
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
    ]
    out = {}
    for name in tables:
        if name in SKIP_TABLES:
            continue
        out[name] = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
    conn.close()
    return out


class Command(BaseCommand):
    help = "Compare SQLite vs Postgres row counts and check sequence assignment."

    def add_arguments(self, parser):
        parser.add_argument("--sqlite", required=True, help="Path to the SQLite copy that was exported.")

    def handle(self, *args, **opts):
        if connection.vendor != "postgresql":
            raise CommandError(f"pg_verify_cutover expects Postgres (got {connection.vendor}).")
        src = Path(opts["sqlite"])
        if not src.is_file():
            raise CommandError(f"SQLite file not found: {src}")

        sqlite = sqlite_counts(src)
        mismatches = []
        seen = set()
        for model in apps.get_models(include_auto_created=True):
            table = model._meta.db_table
            if table in SKIP_TABLES:
                continue
            seen.add(table)
            pg = model._default_manager.count() if not hasattr(model, "all_objects") else model.all_objects.count()
            sq = sqlite.get(table, 0)
            if pg != sq:
                mismatches.append(f"{table}: sqlite={sq} postgres={pg}")
        for table, sq in sqlite.items():
            if table not in seen and sq:
                mismatches.append(f"{table}: sqlite={sq} postgres=(no Django model counted)")
        if mismatches:
            for line in mismatches:
                self.stderr.write(line)
            raise CommandError(f"Row-count mismatch on {len(mismatches)} table(s).")
        self.stdout.write(f"Row counts match ({len(sqlite)} sqlite tables checked).")

        auto = next((f for f in WaitlistSignup._meta.concrete_fields if f.primary_key), None)
        if not isinstance(auto, models.AutoField) and not isinstance(auto, models.BigAutoField):
            raise CommandError("waitlist.WaitlistSignup pk is not an auto field.")
        mx = WaitlistSignup.objects.aggregate(m=Max("id"))["m"] or 0
        probe = WaitlistSignup.objects.create(
            first_name="seqcheck", email="seqcheck-temp@example.invalid"
        )
        ok = probe.id > mx
        self.stdout.write(f"Next waitlist insert id={probe.id} (max was {mx}).")
        probe.delete()
        if not ok:
            raise CommandError("Next insert collided with an existing primary key. Sequences are wrong.")
        self.stdout.write("Sequence check OK.")
