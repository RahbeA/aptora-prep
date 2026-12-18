"""F8: the scheduled jobs are safe to run twice, and the cron entry point runs them the right way."""
import datetime as dt
import io
import os
import stat
import subprocess
import tempfile
from pathlib import Path
from unittest import mock

from django.core import mail
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings

from actillion import content, daily
from actillion.models import DailySnapshot, Puzzle
from family.models import DigestLog
from family.tests import Base as FamilyBase
from learning.models import DailyActivity
from ops.models import JobRun

CRON = Path(__file__).resolve().parents[2] / "deploy" / "cron.sh"


def first_sunday_on_the_1st(after: dt.date) -> dt.date:
    d = after.replace(day=1)
    while not (d > after and d.weekday() == 6):
        d = (d + dt.timedelta(days=32)).replace(day=1)
    return d


class DigestRunsTwiceSendsOnce(FamilyBase):
    """A Sunday that is also the 1st: weekly, monthly, student weekly and streak alert are all due."""

    def test_second_run_sends_nothing(self):
        self.connect(share={"time": True, "progress": True, "tests": True, "goals": True, "attention": True})
        self.as_(self.parent)
        self.post("/api/auth/prefs/", n_weekly=True, n_monthly=True, n_streak_broken=True)
        self.as_(self.student)
        self.post("/api/auth/prefs/", n_weekly=True)
        day = first_sunday_on_the_1st(dt.date.today())
        DailyActivity.objects.update_or_create(user=self.student, date=day - dt.timedelta(days=3),
                                               defaults={"seconds": 1800})
        mail.outbox.clear()

        call_command("send_digests", date=day.isoformat(), stdout=io.StringIO())
        first = len(mail.outbox)
        kinds = sorted(k.split(":")[0] for k in DigestLog.objects.values_list("kind", flat=True))
        self.assertEqual(kinds, ["monthly", "streak", "student-weekly", "weekly"])
        self.assertEqual(first, 4, [m.subject for m in mail.outbox])

        out = io.StringIO()
        call_command("send_digests", date=day.isoformat(), stdout=out)
        self.assertEqual(len(mail.outbox), first)
        self.assertIn("Sent 0 email(s).", out.getvalue())
        self.assertEqual(DigestLog.objects.count(), 4)
        runs = list(JobRun.objects.filter(job="send_digests").order_by("started_at").values_list("sent", "triggered_by", "ok"))
        self.assertEqual(runs, [(4, "schedule", True), (0, "schedule", True)])


@override_settings(ACTILLION_EPOCH="2026-07-24", ANTHROPIC_API_KEY="")
class ActillionCronKeeps21Days(TestCase):
    def cron_run(self, day):
        """What deploy/cron.sh actillion does, at 00:15 ET on `day`."""
        at = dt.datetime.combine(day, dt.time(0, 15), tzinfo=daily.ET)
        with mock.patch.object(daily, "now", return_value=at):
            call_command("actillion_nightly", stdout=io.StringIO())
            call_command("actillion_generate", days=21, stdout=io.StringIO())

    def test_daily_runs_keep_three_weeks_ahead_and_rerun_is_a_no_op(self):
        start = dt.date(2026, 12, 20)
        for n in range(5):
            day = start + dt.timedelta(days=n)
            self.cron_run(day)
            self.assertEqual(content.days_scheduled_ahead(day), 21, day)
            puzzles, snaps = Puzzle.objects.count(), DailySnapshot.objects.count()
            self.cron_run(day)  # Railway retry or a manual run the same night
            self.assertEqual((Puzzle.objects.count(), DailySnapshot.objects.count()), (puzzles, snaps))
        self.assertEqual(Puzzle.objects.count(), 21 + 4)
        # Every finished day was frozen exactly once.
        self.assertEqual(DailySnapshot.objects.count(), 4)
        self.assertEqual(Puzzle.objects.values("date").distinct().count(), Puzzle.objects.count())


class CronScriptTests(SimpleTestCase):
    """deploy/cron.sh with a fake `python` that logs each manage.py call."""

    def run_cron(self, job, fail=(), env=None):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            log = tmp / "calls.log"
            fake = tmp / "bin" / "python"
            fake.parent.mkdir()
            fake.write_text(
                "#!/bin/sh\n"
                f'echo "$*" >> "{log}"\n'
                'case " $* " in\n'
                + "".join(f'  *" {f} "*) exit 1 ;;\n' for f in fail)
                + "esac\nexit 0\n"
            )
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            e = {k: v for k, v in os.environ.items() if k != "CUTOVER_HOLD"}
            e.update(PATH=f"{fake.parent}:{os.environ['PATH']}", APP_BACKEND=str(tmp), **(env or {}))
            r = subprocess.run(["sh", str(CRON), *([job] if job else [])], env=e, capture_output=True, text=True)
            calls = log.read_text().splitlines() if log.exists() else []
            return r, calls

    def test_digests(self):
        r, calls = self.run_cron("digests")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(calls, ["manage.py migrate --check", "manage.py send_digests"])

    def test_actillion_runs_nightly_then_generate(self):
        r, calls = self.run_cron("actillion")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(calls[1:], ["manage.py actillion_nightly", "manage.py actillion_generate --days 21"])

    def test_generate_still_runs_when_nightly_fails_and_the_run_is_marked_failed(self):
        r, calls = self.run_cron("actillion", fail=["actillion_nightly"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("manage.py actillion_generate --days 21", calls)
        self.assertIn("actillion_nightly failed", r.stderr)

    def test_unapplied_migrations_stop_the_job(self):
        r, calls = self.run_cron("digests", fail=["--check"])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(calls, ["manage.py migrate --check"])
        self.assertIn("unapplied migrations", r.stderr)

    def test_cutover_hold_skips_everything(self):
        r, calls = self.run_cron("digests", env={"CUTOVER_HOLD": "1"})
        self.assertEqual((r.returncode, calls), (0, []))

    def test_unknown_or_missing_job(self):
        self.assertEqual(self.run_cron("nope")[0].returncode, 2)
        self.assertEqual(self.run_cron("")[0].returncode, 2)
