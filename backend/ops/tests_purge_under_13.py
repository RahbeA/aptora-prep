"""purge_under_13: dry run by default; --delete removes closed under-13 accounts and their data, nothing else."""
import datetime
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Notification, Profile
from accounts.test_consent import STRONG
from analytics.models import Event
from contact.models import ContactMessage
from family.models import ParentLink
from ops.audit import record
from ops.models import AdminAccount, AuditEvent
from waitlist.models import WaitlistSignup

User = get_user_model()


def make(email, role="student"):
    u = User.objects.create_user(email, email, STRONG, first_name="K")
    Profile.objects.create(user=u, role=role, grade="11th" if role == "student" else "", email_verified=True)
    return u


def close_as_under_13(email):
    """The real path: sign in, then answer the details prompt with a 12-year-old's birth year."""
    c = APIClient()
    assert c.post("/api/auth/login/", {"email": email, "password": STRONG}, format="json").status_code == 200
    year = datetime.date.today().year
    r = c.post("/api/auth/details/", {"birth_month": 1, "birth_year": year - 12, "agree": True}, format="json")
    assert r.json()["code"] == "under_13_closed", r.content


def run(*args):
    out = StringIO()
    call_command("purge_under_13", *args, stdout=out)
    return out.getvalue()


class PurgeUnderThirteenTests(TestCase):
    def setUp(self):
        cache.clear()
        self.kid = make("kid@example.com")
        self.parent = make("parent@example.com", role="parent")
        self.other = make("other@example.com")
        Notification.objects.create(user=self.kid, key="k", category="reminder", title="Hi")
        Event.objects.create(user=self.kid, name="landing_view")
        Event.objects.create(user=self.other, name="landing_view")
        WaitlistSignup.objects.create(first_name="K", email="kid@example.com")
        WaitlistSignup.objects.create(first_name="O", email="other@example.com")
        ParentLink.objects.create(parent=self.parent, student_name="Kid", email="KID@example.com")
        ParentLink.objects.create(parent=self.parent, student_name="Other", email="other@example.com")
        ContactMessage.objects.create(name="K", email="kid@example.com", message="hello")
        close_as_under_13("kid@example.com")

    def test_dry_run_is_the_default_and_changes_nothing(self):
        out = run()
        self.assertIn(f"Would delete user {self.kid.pk} <kid@example.com>", out)
        self.assertIn("1 analytics events, 1 waitlist signups, 1 parent invites to this email, 1 contact messages", out)
        self.assertIn("Dry run: 1 under-13 account(s)", out)
        self.assertTrue(User.objects.filter(pk=self.kid.pk).exists())
        self.assertEqual((Event.objects.count(), WaitlistSignup.objects.count(), ParentLink.objects.count(),
                          ContactMessage.objects.count()), (2, 2, 2, 1))

    def test_delete_removes_the_account_and_its_data_only(self):
        pk = self.kid.pk
        out = run("--delete")
        self.assertIn("Deleted 1 under-13 account(s).", out)
        self.assertFalse(User.objects.filter(pk=pk).exists())
        self.assertFalse(Profile.objects.filter(user_id=pk).exists())
        self.assertFalse(Notification.objects.filter(user_id=pk).exists())
        self.assertEqual(list(Event.objects.values_list("user_id", flat=True)), [self.other.pk])
        self.assertEqual(list(WaitlistSignup.objects.values_list("email", flat=True)), ["other@example.com"])
        self.assertEqual(list(ParentLink.objects.values_list("email", flat=True)), ["other@example.com"])
        self.assertFalse(ContactMessage.objects.exists())
        self.assertTrue(User.objects.filter(pk=self.parent.pk).exists())
        ev = AuditEvent.objects.get(action="user.purge_under_13")
        self.assertEqual((ev.target_id, ev.target_label, ev.actor_type, ev.risk), (str(pk), "", "system", True))
        self.assertIn("Dry run: 0 under-13 account(s)", run())  # idempotent

    def test_skips_reactivated_suspended_and_admin_accounts(self):
        User.objects.filter(pk=self.kid.pk).update(is_active=True)  # reactivated since
        suspended = make("suspended@example.com")
        User.objects.filter(pk=suspended.pk).update(is_active=False)  # closed for another reason
        admin = make("admin@example.com")
        AdminAccount.objects.create(user=admin)
        record(None, "user.reported_under_13", "user", admin.pk, admin.email, actor_type="system")
        User.objects.filter(pk=admin.pk).update(is_active=False)
        staff = make("staff@example.com")
        record(None, "user.reported_under_13", "user", staff.pk, staff.email, actor_type="system")
        User.objects.filter(pk=staff.pk).update(is_active=False, is_staff=True)
        self.assertIn("Deleted 0 under-13 account(s).", run("--delete"))
        self.assertEqual(User.objects.filter(pk__in=[self.kid.pk, suspended.pk, admin.pk, staff.pk]).count(), 4)
