"""Cutover tooling: pg_preflight, pg_check_empty, pg_verify_cutover, pg_reset_sequences, maintenance, cutover hold."""
import hashlib
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from io import StringIO
from pathlib import Path
from unittest import skipUnless

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.backends.base.base import BaseDatabaseWrapper
from django.db import connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from actillion.models import Player, Puzzle
from ops.management import cutover
from ops.models import AuditEvent, SiteConfig
from waitlist.models import WaitlistSignup

User = get_user_model()
SRC = "cutover_test_src"


def run(*args, **kwargs):
    out = StringIO()
    call_command(*args, stdout=out, stderr=out, **kwargs)
    return out.getvalue()


class CutoverCommandTests(TestCase):
    """A real SQLite file migrated to this code's schema, compared with the Postgres test database."""

    @classmethod
    def ensure_connection_patch_method(cls):
        # The SQLite alias is registered at run time, so Django's per-class database guard doesn't know it.
        guarded = super().ensure_connection_patch_method()
        real = BaseDatabaseWrapper.ensure_connection

        def patched(conn, *args, **kwargs):
            return real(conn, *args, **kwargs) if conn.alias in (SRC, cutover.SOURCE_ALIAS) else guarded(conn, *args, **kwargs)

        return patched

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tmp = Path(tempfile.mkdtemp())
        cls.migrated = cls.tmp / "migrated.sqlite3"
        # A separate process, as in the real cutover: data migrations only use the default database.
        env = {**os.environ, "DJANGO_DEBUG": "1", "SQLITE_PATH": str(cls.migrated), "DATABASE_URL": ""}
        subprocess.run([sys.executable, "manage.py", "migrate", "-v0"], cwd=settings.BASE_DIR, env=env, check=True,
                       capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cutover.close(SRC)
        shutil.rmtree(cls.tmp, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.copy = self.tmp / f"{self._testMethodName}.sqlite3"
        shutil.copy(self.migrated, self.copy)
        cutover.open_sqlite(self.copy, alias=SRC, read_only=False)
        self.addCleanup(cutover.close, SRC)

    def both(self, model, **fields):
        """Create the same row in SQLite and Postgres, with the same primary key."""
        row = model.objects.using(SRC).create(**fields)
        fields.pop("pk", None)
        model.objects.create(pk=row.pk, **fields)
        auto = _auto_now(model, row)
        if auto:
            model.objects.filter(pk=row.pk).update(**auto)
        return row

    def raw(self, sql, params=()):
        conn = sqlite3.connect(self.copy)
        conn.execute(sql, params)
        conn.commit()
        conn.close()

    # --- pg_preflight -----------------------------------------------------------------------------

    def test_preflight_refuses_a_copy_that_is_not_migrated(self):
        empty = _touch(self.tmp / "empty.sqlite3")
        with self.assertRaisesMessage(CommandError, "missing"):
            run("pg_preflight", sqlite=str(empty))

    def test_preflight_passes_clean_data(self):
        cutover.close(SRC)
        self.assertIn("Preflight OK", run("pg_preflight", sqlite=str(self.copy)))

    def test_preflight_reports_rows_postgres_would_reject(self):
        # SQLite stores these; Postgres refuses them.
        signup = WaitlistSignup.objects.using(SRC).create(first_name="Ava", email="a@example.invalid")
        puzzle = Puzzle.objects.using(SRC).create(number=1, date="2026-12-01")
        self.raw("UPDATE waitlist_waitlistsignup SET first_name = ?, role = 'robot' WHERE id = ?", ("x" * 81, signup.pk))
        self.raw("UPDATE actillion_puzzle SET number = ? WHERE id = ?", (2**40, puzzle.pk))
        cutover.close(SRC)
        out = StringIO()
        with self.assertRaises(CommandError):
            call_command("pg_preflight", sqlite=str(self.copy), stdout=out, stderr=out)
        report = out.getvalue()
        self.assertIn("length 81 > max_length 80", report)
        self.assertIn("'robot' is not a valid choice", report)
        self.assertIn("out of range", report)

    def test_preflight_never_writes_the_copy(self):
        cutover.close(SRC)
        before = self.copy.read_bytes()
        run("pg_preflight", sqlite=str(self.copy))
        self.assertEqual(self.copy.read_bytes(), before)

    # --- pg_check_empty ---------------------------------------------------------------------------

    def test_check_empty_refuses_a_database_with_tables(self):
        with self.assertRaisesMessage(CommandError, "already has"):
            run("pg_check_empty")

    # --- pg_verify_cutover ------------------------------------------------------------------------

    def test_verify_passes_when_every_row_matches(self):
        self.both(WaitlistSignup, first_name="Zoë =SUM(A1)", email="z@example.invalid", role="student")
        self.both(Player, invite_code="ABC123", display_name="Kai")
        self.both(Puzzle, number=7, date="2026-12-01", status="archived")
        self.both(User, username="owner", email="owner@example.invalid", password="x", is_superuser=True,
                  date_joined=timezone.now())
        run("pg_reset_sequences")
        out = run("pg_verify_cutover", sqlite=str(self.copy))
        self.assertIn("Rows match", out)
        self.assertIn("Sequence check OK", out)

    def test_verify_fails_on_a_missing_row(self):
        WaitlistSignup.objects.using(SRC).create(first_name="Ava", email="ava@example.invalid")
        with self.assertRaisesMessage(CommandError, "Mismatch on 1 table"):
            run("pg_verify_cutover", sqlite=str(self.copy))

    def test_verify_fails_when_a_value_differs(self):
        row = self.both(WaitlistSignup, first_name="Ava", email="ava@example.invalid", source_score="7/10")
        WaitlistSignup.objects.filter(pk=row.pk).update(source_score="8/10")
        out = StringIO()
        with self.assertRaises(CommandError):
            call_command("pg_verify_cutover", sqlite=str(self.copy), stdout=out, stderr=out)
        self.assertIn(f"waitlist_waitlistsignup: row pk={row.pk} differs in source_score", out.getvalue())

    def test_verify_fails_when_a_sequence_is_behind_until_reset(self):
        self.both(WaitlistSignup, pk=900_000, first_name="Ava", email="ava@example.invalid")
        with self.assertRaisesMessage(CommandError, "Sequences are behind"):
            run("pg_verify_cutover", sqlite=str(self.copy))
        run("pg_reset_sequences")
        self.assertIn("Sequence check OK", run("pg_verify_cutover", sqlite=str(self.copy)))
        self.assertGreater(WaitlistSignup.objects.create(first_name="New", email="n@example.invalid").pk, 900_000)

    def test_verify_is_read_only(self):
        self.both(WaitlistSignup, first_name="Ava", email="ava@example.invalid")
        run("pg_reset_sequences")
        before = WaitlistSignup.objects.count()
        run("pg_verify_cutover", sqlite=str(self.copy))
        self.assertEqual(WaitlistSignup.objects.count(), before)

    def test_verify_can_be_limited_to_some_apps(self):
        self.both(WaitlistSignup, first_name="Ava", email="ava@example.invalid")
        Player.objects.create(invite_code="ONLYPG")  # e.g. a player who arrived after the switch
        SiteConfig.objects.create(maintenance=True)  # always pk=1, so its sequence never moves
        run("pg_reset_sequences")
        with self.assertRaises(CommandError):
            run("pg_verify_cutover", sqlite=str(self.copy))
        self.assertIn("Rows match", run("pg_verify_cutover", sqlite=str(self.copy), app=["waitlist"]))

    def test_verify_reports_sqlite_tables_no_model_copies(self):
        self.raw("CREATE TABLE legacy_notes (id INTEGER PRIMARY KEY, body TEXT)")
        self.raw("INSERT INTO legacy_notes (body) VALUES ('kept?')")
        out = StringIO()
        with self.assertRaises(CommandError):
            call_command("pg_verify_cutover", sqlite=str(self.copy), stdout=out, stderr=out)
        self.assertIn("legacy_notes: sqlite=1 rows but no model copies this table", out.getvalue())


class ExactJsonFixtureTests(TestCase):
    def test_datetimes_keep_microseconds_through_dump_and_load(self):
        row = WaitlistSignup.objects.create(first_name="Ava", email="ava@example.invalid")
        exact = timezone.now().replace(microsecond=123456)
        WaitlistSignup.objects.filter(pk=row.pk).update(created_at=exact)
        path = Path(tempfile.mkdtemp()) / "dump.json_exact"
        self.addCleanup(shutil.rmtree, path.parent, True)
        run("dumpdata", "waitlist", format="json_exact", output=str(path))
        WaitlistSignup.objects.all().delete()
        run("loaddata", str(path))
        self.assertEqual(WaitlistSignup.objects.get(pk=row.pk).created_at, exact)


class ExportWaitlistCsvTests(TestCase):
    def test_matches_the_admin_export_and_round_trips(self):
        from waitlist.admin import export_csv
        from waitlist.importer import import_signups

        WaitlistSignup.objects.create(first_name="=HYPERLINK(1)", email="a@example.invalid", role="parent")
        WaitlistSignup.objects.create(first_name="'quoted", email="b@example.invalid", source_score="7/10")
        path = Path(tempfile.mkdtemp()) / "w.csv"
        self.addCleanup(shutil.rmtree, path.parent, True)
        run("export_waitlist_csv", str(path))
        data = path.read_bytes()
        self.assertEqual(data, export_csv(None, None, WaitlistSignup.objects.order_by("created_at", "id")).content)
        before = list(WaitlistSignup.objects.order_by("email").values_list("first_name", "email", "created_at"))
        WaitlistSignup.objects.all().delete()
        import_signups(data)
        after = list(WaitlistSignup.objects.order_by("email").values_list("first_name", "email", "created_at"))
        self.assertEqual(after, before)


class MaintenanceCommandTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_on_and_off(self):
        out = run("maintenance", "on", until="7:00 AM ET", message="Moving house.")
        self.assertIn("ON", out)
        c = SiteConfig.objects.get(pk=1)
        self.assertTrue(c.maintenance)
        self.assertEqual(c.maintenance_until, "7:00 AM ET")
        self.assertEqual(self.client.get("/api/waitlist/").status_code, 503)
        self.assertTrue(AuditEvent.objects.filter(action="control.maintenance").exists())

        self.assertIn("OFF", run("maintenance", "off"))
        self.assertFalse(SiteConfig.objects.get(pk=1).maintenance)
        self.assertNotEqual(self.client.get("/api/waitlist/").status_code, 503)

    def test_status_changes_nothing(self):
        self.assertIn("OFF", run("maintenance", "status"))
        self.assertFalse(AuditEvent.objects.exists())


@override_settings(CUTOVER_HOLD=True, MAINTENANCE_UNTIL="7:00 AM ET")
class CutoverHoldTests(TestCase):
    """CUTOVER_HOLD=1: the site is down without touching the database, which is still empty."""

    def test_everything_but_the_health_check_is_down_without_queries(self):
        with self.assertNumQueries(0):
            self.assertEqual(self.client.get("/healthz").status_code, 200)
            self.assertEqual(self.client.post("/api/waitlist/", {}, content_type="application/json").status_code, 503)
            self.assertEqual(self.client.get("/admin/login/").status_code, 503)
            self.assertEqual(self.client.get("/ops").status_code, 503)
            self.assertEqual(self.client.get("/api/actillion/today").status_code, 503)

    def test_status_still_answers_for_the_maintenance_page(self):
        with self.assertNumQueries(0):
            body = self.client.get("/api/status/").json()
        self.assertTrue(body["maintenance"])
        self.assertEqual(body["until"], "7:00 AM ET")


def _touch(path):
    sqlite3.connect(path).close()
    return path


def _auto_now(model, row):
    """auto_now_add fields would get a new time on create; copy the source's value instead."""
    return {
        f.attname: getattr(row, f.attname)
        for f in model._meta.concrete_fields
        if getattr(f, "auto_now_add", False) or getattr(f, "auto_now", False)
    }



@skipUnless(connection.vendor == "postgresql", "the load targets Postgres")
class SqliteToPostgresScriptTests(SimpleTestCase):
    """End to end: scripts/sqlite_to_postgres.sh from a SQLite file into a fresh, empty Postgres database."""

    def test_load_keeps_ids_with_gaps_and_microseconds(self):
        import psycopg

        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        src = tmp / "prod.sqlite3"
        on_sqlite = {**os.environ, "DJANGO_DEBUG": "1", "SQLITE_PATH": str(src), "DATABASE_URL": ""}
        subprocess.run([sys.executable, "manage.py", "migrate", "-v0"], cwd=settings.BASE_DIR, env=on_sqlite,
                       check=True, capture_output=True)
        seed = (
            "import datetime as dt; from django.contrib.auth.models import User; from waitlist.models import WaitlistSignup as W\n"
            "for pk in (1, 2, 5):\n"
            "    User.objects.create_user(pk=pk, username=f'u{pk}@example.com', email=f'u{pk}@example.com', password='x')\n"
            "w = W.objects.create(email='first@example.com', first_name='First', role='student')\n"
            "W.objects.filter(pk=w.pk).update(created_at=dt.datetime(2026, 12, 1, 9, 30, 15, 123456, tzinfo=dt.timezone.utc))\n"
        )
        subprocess.run([sys.executable, "manage.py", "shell", "-c", seed], cwd=settings.BASE_DIR, env=on_sqlite,
                       check=True, capture_output=True)

        source_sha = hashlib.sha256(src.read_bytes()).hexdigest()
        s = connection.settings_dict
        name = f"{s['NAME']}_e2e"
        server = dict(host=s["HOST"] or "localhost", port=s["PORT"] or 5432, user=s["USER"], password=s["PASSWORD"])
        with psycopg.connect(dbname="postgres", autocommit=True, **server) as admin:
            admin.execute(f'DROP DATABASE IF EXISTS "{name}"')
            admin.execute(f'CREATE DATABASE "{name}"')

        def drop():
            with psycopg.connect(dbname="postgres", autocommit=True, **server) as admin:
                admin.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')

        self.addCleanup(drop)
        url = f"postgres://{server['user']}:{server['password']}@{server['host']}:{server['port']}/{name}"
        env = {k: v for k, v in os.environ.items() if k not in ("SQLITE_PATH", "CUTOVER_HOLD")}
        env.update(PYTHON=sys.executable, DJANGO_SECRET_KEY=env.get("DJANGO_SECRET_KEY") or "test-only")
        r = subprocess.run(["sh", str(settings.BASE_DIR.parent / "scripts" / "sqlite_to_postgres.sh"), str(src), url,
                            str(tmp / "work")], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        self.assertIn("Rows match", r.stdout)
        self.assertIn("Sequence check OK", r.stdout)

        with psycopg.connect(dbname=name, **server) as pg:
            self.assertEqual([row[0] for row in pg.execute("SELECT id FROM auth_user ORDER BY id")], [1, 2, 5])
            created = pg.execute("SELECT created_at FROM waitlist_waitlistsignup").fetchone()[0]
            self.assertEqual(created.microsecond, 123456)
            # The next user gets an id above the gap's maximum, not a reused one.
            self.assertGreater(pg.execute("SELECT nextval(pg_get_serial_sequence('auth_user', 'id'))").fetchone()[0], 5)
        # The source file was never written: same bytes before and after. The load read a snapshot of it.
        self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(), source_sha)
        self.assertTrue((tmp / "work" / "source-snapshot.sqlite3").exists())
