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
        self.assertIn(f"Would delete user {self.kid.pk}, joined ", out)
        self.assertNotIn("@", out)  # never an email, in a dry run or a delete
        self.assertIn("1 analytics events, 1 waitlist signups, 1 parent invites to this email, 1 contact messages", out)
        self.assertIn("Dry run: 1 under-13 account(s)", out)
        self.assertTrue(User.objects.filter(pk=self.kid.pk).exists())
        self.assertEqual((Event.objects.count(), WaitlistSignup.objects.count(), ParentLink.objects.count(),
                          ContactMessage.objects.count()), (2, 2, 2, 1))

    def test_delete_removes_the_account_and_its_data_only(self):
        pk = self.kid.pk
        out = run("--delete")
        self.assertIn("Deleted 1 under-13 account(s).", out)
        self.assertNotIn("@", out)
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
        root = make("root@example.com")
        record(None, "user.reported_under_13", "user", root.pk, root.email, actor_type="system")
        User.objects.filter(pk=root.pk).update(is_active=False, is_superuser=True)
        self.assertIn("Deleted 0 under-13 account(s).", run("--delete"))
        self.assertEqual(User.objects.filter(pk__in=[self.kid.pk, suspended.pk, admin.pk, staff.pk, root.pk]).count(), 5)

    def test_skips_an_account_unsuspended_after_its_report_and_suspended_again(self):
        record(None, "user.unsuspend", "user", self.kid.pk, "", actor_type="system")
        record(None, "user.suspend", "user", self.kid.pk, "", actor_type="system")  # closed again, for another reason
        self.assertIn("Dry run: 0 under-13 account(s)", run())
        self.assertIn("Deleted 0 under-13 account(s).", run("--delete"))
        self.assertTrue(User.objects.filter(pk=self.kid.pk).exists())

    def test_a_parents_founding_row_with_the_childs_email_stays(self):
        WaitlistSignup.objects.filter(email="kid@example.com").update(account=self.parent, founding_100=True)
        run("--delete")
        row = WaitlistSignup.objects.get(email="kid@example.com")
        self.assertEqual((row.account_id, row.founding_100), (self.parent.pk, True))

    def test_the_childs_own_waitlist_row_goes_even_under_another_email(self):
        WaitlistSignup.objects.filter(email="kid@example.com").update(email="kid-old@example.com", account=self.kid)
        run("--delete")
        self.assertFalse(WaitlistSignup.objects.filter(email__startswith="kid").exists())

    def test_rows_under_an_earlier_email_on_record_go_too(self):
        # The report's audit label keeps the email the account had then; the account has changed it since.
        User.objects.filter(pk=self.kid.pk).update(email="kid-new@example.com", username="kid-new@example.com")
        ContactMessage.objects.create(name="K", email="kid-new@example.com", message="again")
        run("--delete")
        self.assertFalse(ContactMessage.objects.exists())
        self.assertEqual(list(WaitlistSignup.objects.values_list("email", flat=True)), ["other@example.com"])
        self.assertEqual(list(ParentLink.objects.values_list("email", flat=True)), ["other@example.com"])

    def test_an_account_that_changes_after_listing_is_rechecked_before_deleting(self):
        from ops.management.commands import purge_under_13 as cmd

        User.objects.filter(pk=self.kid.pk).update(is_active=True)
        self.assertFalse(cmd.Command().purge(self.kid.pk))
        self.assertTrue(User.objects.filter(pk=self.kid.pk).exists())

    def test_a_parents_gmail_linked_by_the_child_keeps_the_parents_rows(self):
        # Shared laptop: the child linked the parent's Google account.
        from accounts.models import GoogleIdentity

        GoogleIdentity.objects.create(user=self.kid, uid="kid-uid", email="Mum@Gmail.com")
        mum = make("mum@gmail.com", role="parent")
        ContactMessage.objects.create(name="Mum", email="mum@gmail.com", message="question")
        WaitlistSignup.objects.create(first_name="Mum", email="mum@gmail.com", founding_100=True)
        out = run("--delete")
        self.assertIn("Deleted 1 under-13 account(s).", out)
        self.assertTrue(ContactMessage.objects.filter(email="mum@gmail.com").exists())
        self.assertTrue(WaitlistSignup.objects.filter(email="mum@gmail.com", founding_100=True).exists())
        self.assertTrue(User.objects.filter(pk=mum.pk).exists())

    def test_an_old_email_someone_else_signed_up_with_later_keeps_their_rows(self):
        # The child changed email (the report's audit label keeps the old one); a parent then signed up with it.
        User.objects.filter(pk=self.kid.pk).update(email="kid-new@example.com", username="kid-new@example.com")
        WaitlistSignup.objects.filter(email="kid@example.com").update(account=None)
        newcomer = make("kid@example.com", role="parent")
        ContactMessage.objects.filter(email="kid@example.com").update(name="Parent")
        run("--delete")
        self.assertFalse(User.objects.filter(pk=self.kid.pk).exists())
        self.assertTrue(ContactMessage.objects.filter(email="kid@example.com").exists())
        self.assertTrue(WaitlistSignup.objects.filter(email="kid@example.com").exists())
        self.assertTrue(User.objects.filter(pk=newcomer.pk).exists())

    def test_another_accounts_google_email_is_not_matched(self):
        from accounts.models import GoogleIdentity

        sib = make("sibling@example.com")
        GoogleIdentity.objects.create(user=sib, uid="sib-uid", email="KID@example.com")
        run("--delete")
        self.assertTrue(ContactMessage.objects.filter(email="kid@example.com").exists())

    def test_skips_an_account_that_signed_in_after_its_report(self):
        # Reactivated outside ops (e.g. the Django admin), used, then closed again: no unsuspend event, but a sign-in.
        from django.utils import timezone

        User.objects.filter(pk=self.kid.pk).update(last_login=timezone.now() + timezone.timedelta(seconds=5))
        self.assertIn("Dry run: 0 under-13 account(s)", run())

    def test_help_says_audit_events_are_kept(self):
        from ops.management.commands import purge_under_13 as cmd

        self.assertIn("Audit events are kept", cmd.Command.help)
