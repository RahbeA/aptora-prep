"""One scheduled job, run by a Railway cron service through deploy/cron.sh:

    python manage.py run_cron digests      # send_digests
    python manage.py run_cron actillion    # actillion_nightly, then actillion_generate --days 21

On Postgres the job holds a session-level advisory lock while it runs, so a second copy started at the same
time (a manual run, a Railway retry) exits at once instead of racing it. Exit code 1 if any step failed.
"""
import zlib

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

JOBS = {
    "digests": [("send_digests", {})],
    # Fill the calendar even if freezing yesterday failed: an unscheduled day is worse than a late snapshot.
    "actillion": [("actillion_nightly", {}), ("actillion_generate", {"days": 21})],
}


def lock_key(job):
    return zlib.crc32(f"aptora-cron:{job}".encode())


class Command(BaseCommand):
    help = "Run one scheduled job (digests or actillion) under a per-job lock."

    def add_arguments(self, parser):
        parser.add_argument("job", choices=sorted(JOBS))

    def handle(self, *args, job, **opts):
        postgres = connection.vendor == "postgresql"
        if postgres:
            with connection.cursor() as cur:
                cur.execute("SELECT pg_try_advisory_lock(%s)", [lock_key(job)])
                if not cur.fetchone()[0]:
                    self.stdout.write(f"CRON: '{job}' is already running elsewhere. Nothing to do.")
                    return
        failed = []
        try:
            for name, kwargs in JOBS[job]:
                self.stdout.write(f"CRON: manage.py {name}")
                try:
                    call_command(name, stdout=self.stdout, stderr=self.stderr, **kwargs)
                except Exception as e:  # keep going: later steps don't depend on earlier ones
                    self.stderr.write(f"CRON ERROR: {name} failed: {type(e).__name__}: {e}")
                    failed.append(name)
        finally:
            if postgres:
                with connection.cursor() as cur:
                    cur.execute("SELECT pg_advisory_unlock(%s)", [lock_key(job)])
        if failed:
            raise CommandError(f"{', '.join(failed)} failed")
