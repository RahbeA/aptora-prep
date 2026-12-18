"""#77 edge cases: the email switch flipped partway through send_digests, mixed with real failures and dry runs."""
import datetime as dt
import io
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.core.management.base import CommandError

from learning.models import DailyActivity
from ops.models import AuditEvent, JobRun, SiteConfig

from .models import DigestLog
from .tests import Base


def email(on):
    SiteConfig.objects.update_or_create(pk=1, defaults={"email_enabled": on})
    cache.clear()


class DigestSwitchEdgeTests(Base):
    """Two emails are due: the parent's weekly report first, then the student's weekly email."""

    def setUp(self):
        super().setUp()
        self.connect(share={"time": True, "progress": True, "tests": True, "goals": True, "attention": True})
        for u in (self.parent, self.student):
            self.as_(u)
            self.post("/api/auth/prefs/", n_weekly=True)
        self.day = dt.date.today() + dt.timedelta(days=(6 - dt.date.today().weekday()))  # next Sunday
        DailyActivity.objects.update_or_create(user=self.student, date=self.day - dt.timedelta(days=2), defaults={"seconds": 900})
        mail.outbox.clear()

    def link_id(self):
        from .models import ParentLink

        return ParentLink.objects.get(parent=self.parent).id

    def run_digests(self, **kw):
        out = io.StringIO()
        call_command("send_digests", date=self.day.isoformat(), stdout=out, **kw)
        return out.getvalue()

    def sends(self, *outcomes):
        """Patch family.emails.send_mail so each call does the next thing: "ok", "fail", or "off" (flip the switch
        and fail, as the real send does once email is off)."""
        it = iter(outcomes)

        def fake(*a, **k):
            what = next(it)
            if what == "off":
                email(False)
            return 1 if what == "ok" else 0

        return mock.patch("family.emails.send_mail", side_effect=fake)

    def test_both_due_and_both_sent(self):
        self.assertIn("Sent 2 email(s).", self.run_digests())
        self.assertEqual(DigestLog.objects.count(), 2)

    def test_switch_off_after_the_first_email_keeps_it_and_releases_the_rest(self):
        with self.sends("ok", "off"):
            out = self.run_digests()
        run = JobRun.objects.latest("started_at")
        self.assertTrue(run.ok)
        self.assertEqual(run.sent, 1)
        self.assertIn("Email is off: 1 email(s) left", out)
        self.assertEqual(DigestLog.objects.count(), 1)  # only the one that went out stays claimed
        audit = AuditEvent.objects.filter(action="system.digest_run").latest("id")
        self.assertEqual((audit.after["sent"], audit.after["failed"], audit.after["email_off"]), (1, 0, 1))
        email(True)
        self.assertIn("Sent 1 email(s).", self.run_digests())  # only the released one
        self.assertEqual(DigestLog.objects.count(), 2)

    def test_a_real_failure_before_the_switch_still_fails_the_run(self):
        with self.sends("fail", "off"), self.assertRaises(CommandError):
            self.run_digests()
        run = JobRun.objects.latest("started_at")
        self.assertFalse(run.ok)
        self.assertIn("not sent, will retry", run.output)
        self.assertIn("email is off, will retry", run.output)
        self.assertEqual(DigestLog.objects.count(), 0)
        audit = AuditEvent.objects.filter(action="system.digest_run").latest("id")
        self.assertEqual((audit.after["failed"], audit.after["email_off"]), (1, 1))

    def test_a_dry_run_ignores_the_switch_and_claims_nothing(self):
        email(False)
        out = self.run_digests(dry_run=True)
        self.assertIn("Would send 2 email(s).", out)
        self.assertEqual((DigestLog.objects.count(), len(mail.outbox)), (0, 0))
        self.assertTrue(JobRun.objects.latest("started_at").dry_run)

    def test_a_student_email_that_fails_to_build_releases_only_its_claim(self):
        from family import data
        from family.management.commands import send_digests

        real = data.period_stats

        def stats(*a, **k):  # fails only when the student's own weekly email is being written
            if any(f.function == "student_text" for f in __import__("inspect").stack()[:3]):
                raise ValueError("bad")
            return real(*a, **k)

        with mock.patch.object(send_digests.data, "period_stats", stats), self.assertRaises(CommandError):
            self.run_digests()
        self.assertEqual(list(DigestLog.objects.values_list("kind", flat=True)), [f"weekly:{self.link_id()}"])
        self.assertIn("could not build it: ValueError", JobRun.objects.latest("started_at").output)
        self.assertIn("Sent 1 email(s).", self.run_digests())  # the student email, on the retry
