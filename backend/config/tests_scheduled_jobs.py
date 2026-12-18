"""F8: the scheduled jobs are safe to run twice, and the cron entry point runs them the right way."""
import datetime as dt
import io
import os
import stat
import subprocess
import tempfile
from pathlib import Path
from unittest import mock, skipUnless

from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection, connections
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

    def run_cron(self, job, fail=(), env=None, say=""):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            log = tmp / "calls.log"
            fake = tmp / "bin" / "python"
            fake.parent.mkdir()
            fake.write_text(
                "#!/bin/sh\n"
                f'echo "$*" >> "{log}"\n'
                'case " $* " in\n'
                + "".join(f'  *" {f} "*) printf "{say}"; echo "fake failure: {f}" >&2; exit 1 ;;\n' for f in fail)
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
        self.assertEqual(calls, ["manage.py migrate --check --plan", "manage.py run_cron digests"])

    def test_actillion(self):
        r, calls = self.run_cron("actillion")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(calls[1:], ["manage.py run_cron actillion"])

    def test_failed_migrate_check_stops_the_job_and_shows_why(self):
        r, calls = self.run_cron("digests", fail=["--check"])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(calls, ["manage.py migrate --check --plan"])
        self.assertIn("migrate --check --plan' failed", r.stderr)
        self.assertIn("fake failure: --check", r.stderr)  # the real reason is shown

    def test_pending_migrations_are_named_without_their_operations(self):
        plan = "Planned operations:\\nlearning.0019_new_thing\\n    Add field x to answer\\n"
        r, _ = self.run_cron("digests", fail=["--check"], say=plan)
        self.assertIn("learning.0019_new_thing", r.stderr)
        self.assertNotIn("Add field x", r.stderr)

    def test_cutover_hold_skips_everything(self):
        r, calls = self.run_cron("digests", env={"CUTOVER_HOLD": "1"})
        self.assertEqual((r.returncode, calls), (0, []))

    def test_unknown_or_missing_job(self):
        for job in ("nope", ""):
            r, calls = self.run_cron(job)
            self.assertEqual((r.returncode, calls), (2, []))


class RunCronCommandTests(TestCase):
    def test_actillion_runs_generate_even_when_nightly_fails(self):
        ran = []

        def fake(name, *args, **kwargs):
            ran.append(name)
            if name == "actillion_nightly":
                raise RuntimeError("boom")

        with mock.patch("ops.management.commands.run_cron.call_command", side_effect=fake):
            with self.assertRaises(CommandError):
                call_command("run_cron", "actillion", stdout=io.StringIO(), stderr=io.StringIO())
        self.assertEqual(ran, ["actillion_nightly", "actillion_generate"])

    @skipUnless(connection.vendor == "postgresql", "advisory locks are Postgres")
    def test_second_copy_exits_while_the_first_holds_the_lock(self):
        from ops.management.commands.run_cron import lock_key

        other = connections.create_connection("default")  # a separate session, like a second container
        try:
            with other.cursor() as cur:
                cur.execute("SELECT pg_advisory_lock(%s)", [lock_key("digests")])
            out = io.StringIO()
            with mock.patch("ops.management.commands.run_cron.call_command") as cc:
                call_command("run_cron", "digests", stdout=out)
            cc.assert_not_called()
            self.assertIn("already running", out.getvalue())
        finally:
            other.close()  # releases the lock
        with mock.patch("ops.management.commands.run_cron.call_command") as cc:
            call_command("run_cron", "digests", stdout=io.StringIO())
        cc.assert_called_once()


class DigestEmailFailureTests(FamilyBase):
    def setUp(self):
        super().setUp()
        self.connect(share={"time": True, "progress": True, "tests": True, "goals": True, "attention": True})
        self.as_(self.parent)
        self.post("/api/auth/prefs/", n_weekly=True)
        self.day = dt.date.today() + dt.timedelta(days=(6 - dt.date.today().weekday()))  # next Sunday
        DailyActivity.objects.update_or_create(user=self.student, date=self.day - dt.timedelta(days=2),
                                               defaults={"seconds": 900})
        mail.outbox.clear()

    def run_digests(self):
        out = io.StringIO()
        call_command("send_digests", date=self.day.isoformat(), stdout=out)
        return out.getvalue()

    def test_email_switched_off_claims_nothing_and_a_later_run_sends(self):
        from django.core.cache import cache
        from ops.models import SiteConfig

        SiteConfig.objects.update_or_create(pk=1, defaults={"email_enabled": False})
        cache.clear()
        self.assertIn("Email is off", self.run_digests())
        self.assertEqual((DigestLog.objects.count(), len(mail.outbox)), (0, 0))
        self.assertIn("Email is off", JobRun.objects.latest("started_at").output)
        SiteConfig.objects.filter(pk=1).update(email_enabled=True)
        cache.clear()
        self.assertIn("Sent 1 email(s).", self.run_digests())
        self.assertEqual(DigestLog.objects.count(), 1)

    def test_an_email_that_does_not_go_out_is_retried_next_run(self):
        with mock.patch("family.emails.send_mail", return_value=0), self.assertRaises(CommandError):
            self.run_digests()
        self.assertEqual(DigestLog.objects.count(), 0)  # claim released
        with mock.patch("family.emails.send_mail", side_effect=OSError("smtp down")), self.assertRaises(CommandError):
            self.run_digests()
        self.assertEqual(DigestLog.objects.count(), 0)
        self.assertIn("Sent 1 email(s).", self.run_digests())
        self.assertEqual(DigestLog.objects.count(), 1)
        self.assertIn("Sent 0 email(s).", self.run_digests())  # and only once


    def test_email_switched_off_mid_run_is_recorded_as_email_off_not_a_failure(self):
        from django.core.cache import cache
        from ops.models import SiteConfig

        def switch_off_then_send(*a, **k):  # the ops switch flips while the run is sending
            SiteConfig.objects.update_or_create(pk=1, defaults={"email_enabled": False})
            cache.clear()
            return 0

        with mock.patch("family.emails.send_mail", side_effect=switch_off_then_send):
            out = self.run_digests()  # no CommandError: email being off is not a failure
        run = JobRun.objects.latest("started_at")
        self.assertTrue(run.ok)
        self.assertIn("Email is off", run.output)
        self.assertIn("Email is off", out)
        self.assertEqual(DigestLog.objects.count(), 0)  # released, so a later run in the window sends it
        SiteConfig.objects.filter(pk=1).update(email_enabled=True)
        cache.clear()
        self.assertIn("Sent 1 email(s).", self.run_digests())

    def test_a_report_that_fails_to_build_releases_its_claim(self):
        with mock.patch("family.data.plain_report", side_effect=RuntimeError("bad data")), self.assertRaises(CommandError):
            self.run_digests()
        run = JobRun.objects.latest("started_at")
        self.assertFalse(run.ok)
        self.assertIn("RuntimeError", run.output)
        self.assertEqual(DigestLog.objects.count(), 0)
        self.assertIn("Sent 1 email(s).", self.run_digests())


class DigestCatchUpTests(FamilyBase):
    """A day where every send fails is not lost: the next days catch up, and the failed run is marked failed."""

    def setUp(self):
        super().setUp()
        self.connect(share={"time": True, "progress": True, "tests": True, "goals": True, "attention": True})
        self.as_(self.parent)
        self.post("/api/auth/prefs/", n_weekly=True, n_monthly=True, n_streak_broken=True)
        type(self.student).objects.filter(pk=self.student.pk).update(
            date_joined=dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc))
        mail.outbox.clear()

    def run_on(self, day, fail=False):
        out = io.StringIO()
        if fail:
            with mock.patch("family.emails.send_mail", return_value=0), self.assertRaises(CommandError):
                call_command("send_digests", date=day.isoformat(), stdout=out)
        else:
            call_command("send_digests", date=day.isoformat(), stdout=out)
        return out.getvalue()

    def subjects(self, word):
        return [m.subject for m in mail.outbox if word in m.subject]

    def test_failed_sunday_is_caught_up_on_monday_and_the_run_is_marked_failed(self):
        sunday = dt.date(2027, 8, 1)
        DailyActivity.objects.update_or_create(user=self.student, date=sunday - dt.timedelta(days=2), defaults={"seconds": 900})
        self.run_on(sunday, fail=True)
        run = JobRun.objects.filter(job="send_digests").latest("started_at")
        self.assertFalse(run.ok)
        self.assertIn("not sent", run.output)
        self.run_on(sunday + dt.timedelta(days=1))
        self.assertEqual(len(self.subjects("Weekly Aptora report")), 1)
        self.assertEqual(DigestLog.objects.get(kind__startswith="weekly:").period, "2027-07-26")
        self.assertTrue(JobRun.objects.filter(job="send_digests").latest("started_at").ok)
        self.run_on(sunday + dt.timedelta(days=2))
        self.assertEqual(len(self.subjects("Weekly Aptora report")), 1)

    def test_a_sent_sunday_is_not_sent_again_on_monday(self):
        sunday = dt.date(2027, 8, 1)
        DailyActivity.objects.update_or_create(user=self.student, date=sunday - dt.timedelta(days=2), defaults={"seconds": 900})
        self.run_on(sunday)
        self.run_on(sunday + dt.timedelta(days=1))
        self.assertEqual(len(self.subjects("Weekly Aptora report")), 1)

    def test_monthly_report_is_caught_up_on_days_2_and_3_only(self):
        first = dt.date(2027, 9, 1)
        DailyActivity.objects.update_or_create(user=self.student, date=first - dt.timedelta(days=5), defaults={"seconds": 900})
        self.run_on(first, fail=True)
        self.run_on(first + dt.timedelta(days=1), fail=True)
        self.run_on(first + dt.timedelta(days=2))
        self.assertEqual(len(self.subjects("Monthly Aptora report")), 1)
        self.assertEqual(DigestLog.objects.get(kind__startswith="monthly:").period, "2027-08-01")
        DigestLog.objects.filter(kind__startswith="monthly:").delete()
        self.run_on(first + dt.timedelta(days=3))
        self.assertEqual(len(self.subjects("Monthly Aptora report")), 1)  # day 4 is past the window

    def test_streak_alert_is_caught_up_at_a_four_day_gap_only(self):
        day = dt.date(2027, 8, 10)  # a Tuesday: no weekly or monthly noise
        DailyActivity.objects.filter(user=self.student).delete()
        DailyActivity.objects.create(user=self.student, date=day - dt.timedelta(days=3), seconds=900)
        self.run_on(day, fail=True)
        self.run_on(day + dt.timedelta(days=1))
        self.assertEqual(len(self.subjects("hasn't studied")), 1)
        DigestLog.objects.filter(kind__startswith="streak:").delete()
        self.run_on(day + dt.timedelta(days=2))
        self.assertEqual(len(self.subjects("hasn't studied")), 1)  # a 5-day gap is past the window
