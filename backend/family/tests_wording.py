"""#46: there's no AI tutor at launch, so no parent or student email may mention one. Renders every family
email (and the report text inside the digests) and scans what would actually be sent."""
import datetime as dt
import re

from django.core import mail

from . import data, emails
from .models import ParentLink
from .tests import Base

BANNED = re.compile(r"tutor|ask\s*ace", re.I)


class NoTutorWordingTests(Base):
    def setUp(self):
        super().setUp()
        self.connect(share={"time": True, "progress": True, "tests": True, "goals": True, "attention": True})
        self.link = ParentLink.objects.get(parent=self.parent, student=self.student)
        mail.outbox.clear()

    def test_every_family_email_is_free_of_tutor_wording(self):
        pending = ParentLink.objects.create(parent=self.parent, email="new@example.com", student_name="New")
        emails.send_invite(pending, has_account=False)
        emails.send_invite(self.link, has_account=True)
        for kind in ("weekly", "monthly"):
            text = data.plain_report(self.link, kind)
            self.assertTrue(text)
            emails.send_report(self.parent, self.student, kind, text)
        emails.send_student_weekly(self.student, "This week: 15m of study.")
        emails.send_test_done(self.parent, self.student, "SAT", 1200, 1300)
        emails.send_streak_broken(self.parent, self.student)
        self.assertEqual(len(mail.outbox), 7)
        for m in mail.outbox:
            for part in (m.subject, m.body, *(c for c, _ in getattr(m, "alternatives", []))):
                self.assertIsNone(BANNED.search(part), f"{m.subject!r}: {BANNED.search(part)}")

    def test_the_digest_run_sends_nothing_with_tutor_wording(self):
        from django.core.management import call_command

        for u in (self.parent, self.student):
            self.as_(u)
            self.post("/api/auth/prefs/", n_weekly=True)
        sunday = dt.date.today() + dt.timedelta(days=(6 - dt.date.today().weekday()))
        call_command("send_digests", date=sunday.isoformat(), stdout=__import__("io").StringIO())
        self.assertTrue(mail.outbox)
        for m in mail.outbox:
            self.assertIsNone(BANNED.search(m.subject + "\n" + m.body), m.subject)
