"""No email ever goes to an inactive account: a closed under-13 student or a suspended parent or admin."""
from datetime import timedelta
from types import SimpleNamespace

from django.core import mail
from django.core.management import call_command
from django.utils import timezone

from accounts import prefs
from accounts.mailing import can_email, can_email_address
from accounts.models import Profile
from learning.models import DailyActivity

from . import events
from .models import DigestLog
from .tests import Base, User, make_user


def sunday():
    today = timezone.localdate()
    return today + timedelta(days=(6 - today.weekday()))


def close_under_13(user):
    """As the under-13 answer leaves it: reported in the audit log, inactive."""
    from ops.audit import record

    record(None, "user.reported_under_13", "user", user.pk, user.email, actor=user, actor_type="user")
    User.objects.filter(pk=user.pk).update(is_active=False)


def set_pref(user, key, value):
    p = Profile.objects.get(user=user)
    p.prefs = {**(p.prefs or {}), key: value}
    p.save(update_fields=["prefs"])


class InactiveEmailTests(Base):
    def run_digests(self, day=None):
        call_command("send_digests", date=(day or sunday()).isoformat(), stdout=open("/dev/null", "w"))

    def test_the_helper(self):
        self.assertTrue(can_email(self.student))
        self.assertFalse(can_email(None))
        close_under_13(self.student)
        self.assertFalse(can_email(User.objects.get(pk=self.student.pk)))
        self.assertFalse(can_email_address("JORDAN@example.com"))  # any case
        self.assertTrue(can_email_address("someone-new@example.com"))
        self.assertFalse(can_email_address(""))

    def test_a_closed_under_13_student_never_gets_your_week_on_aptora(self):
        set_pref(self.student, "n_weekly", True)  # opted in before the closure (it's off by default)
        mail.outbox.clear()
        self.run_digests()
        self.assertEqual([m.subject for m in mail.outbox if m.to == [self.student.email]], ["Your week on Aptora"])
        close_under_13(self.student)
        mail.outbox.clear()
        DigestLog.objects.all().delete()
        self.run_digests()
        self.assertEqual([m for m in mail.outbox if m.to == [self.student.email]], [])
        self.assertFalse(DigestLog.objects.filter(user=self.student).exists())  # skipped, not a failed send

    def test_no_reports_to_a_suspended_parent_or_about_a_closed_student(self):
        self.connect()
        set_pref(self.parent, "n_monthly", True)
        set_pref(self.parent, "n_streak_broken", True)
        DailyActivity.objects.create(user=self.student, date=timezone.localdate() - timedelta(days=3), seconds=600)
        User.objects.filter(pk=self.parent.pk).update(is_active=False)  # suspended
        mail.outbox.clear()
        self.run_digests()
        self.run_digests(timezone.localdate().replace(day=1))  # the monthly report day
        self.run_digests(timezone.localdate())  # the streak alert
        self.assertEqual([m for m in mail.outbox if m.to == [self.parent.email]], [])
        User.objects.filter(pk=self.parent.pk).update(is_active=True)
        close_under_13(self.student)
        mail.outbox.clear()
        DigestLog.objects.all().delete()
        self.run_digests()
        self.assertEqual([m.subject for m in mail.outbox if "report" in m.subject.lower()], [])

    def test_a_finished_test_isnt_emailed_to_a_suspended_parent(self):
        self.connect()
        self.assertTrue(prefs.get(self.parent, "n_test_done"))
        attempt = SimpleNamespace(id=1, user=self.student, exam="sat", results={"low": 1200, "high": 1300})
        mail.outbox.clear()
        events.test_completed(attempt)
        self.assertEqual(len([m for m in mail.outbox if m.to == [self.parent.email]]), 1)
        User.objects.filter(pk=self.parent.pk).update(is_active=False)
        mail.outbox.clear()
        events.test_completed(SimpleNamespace(id=2, user=self.student, exam="sat", results={"low": 1200, "high": 1300}))
        self.assertEqual(mail.outbox, [])

    def test_no_invite_to_an_address_a_closed_account_owns(self):
        close_under_13(self.student)
        mail.outbox.clear()
        self.invite()
        self.assertEqual([m for m in mail.outbox if m.to == [self.student.email]], [])

    def test_a_suspended_admin_gets_no_risk_alert(self):
        from ops.audit import record
        from ops.models import AdminAccount

        admin = make_user("ops@example.com", "parent", "Ops")
        AdminAccount.objects.create(user=admin, role="owner", prefs={"alert_risk": True})
        mail.outbox.clear()
        record(None, "user.delete", "user", 1, "x", actor_type="system", risk=True)
        self.assertEqual([m.to for m in mail.outbox], [[admin.email]])
        User.objects.filter(pk=admin.pk).update(is_active=False)
        mail.outbox.clear()
        record(None, "user.delete", "user", 1, "x", actor_type="system", risk=True)
        self.assertEqual(mail.outbox, [])

    def test_account_emails_skip_an_inactive_account(self):
        from accounts.emails import send_password_reset, send_verification_code

        close_under_13(self.student)
        closed = User.objects.get(pk=self.student.pk)
        mail.outbox.clear()
        send_verification_code(closed, "123456")
        send_password_reset(closed, "https://example.test/reset")
        self.assertEqual(mail.outbox, [])
