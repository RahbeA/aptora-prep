"""A5 edge cases: the exact 100th and 101st rows, created_at ties, deleted rows, and has_pro for founders."""
import datetime as dt

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import TestCase, override_settings

from accounts.entitlements import has_pro, match_waitlist
from accounts.models import Profile

from .founding import FOUNDING_SPOTS, assign
from .models import FoundingSpot, WaitlistSignup
from .test_founding import BASE, make_rows

User = get_user_model()


def flagged(email):
    return WaitlistSignup.objects.get(email=email).founding_100


def account(email, verified=True, founding=False):
    u = User.objects.create_user(email, email, "Correct-Horse-42")
    Profile.objects.create(user=u, role="student", email_verified=verified, founding_100=founding)
    return u


class BoundaryTests(TestCase):
    def test_exactly_the_100th_is_in_and_the_101st_is_out(self):
        make_rows(101)
        self.assertEqual(assign(), FOUNDING_SPOTS)
        self.assertTrue(flagged("row100@example.com"))
        self.assertFalse(flagged("row101@example.com"))
        self.assertEqual(FoundingSpot.objects.count(), FOUNDING_SPOTS)

    def test_one_microsecond_decides_it(self):
        make_rows(101)
        WaitlistSignup.objects.filter(email="row101@example.com").update(
            created_at=BASE + dt.timedelta(minutes=99) - dt.timedelta(microseconds=1))
        assign()
        self.assertTrue(flagged("row101@example.com"))
        self.assertFalse(flagged("row100@example.com"))

    def test_ties_on_created_at_go_to_the_lower_id(self):
        make_rows(99)
        tied = BASE + dt.timedelta(days=1)
        ids = []
        for i in range(3):
            s = WaitlistSignup.objects.create(first_name="T", email=f"tie{i}@example.com")
            WaitlistSignup.objects.filter(pk=s.pk).update(created_at=tied)
            ids.append(s.pk)
        assign()
        self.assertEqual([flagged(f"tie{i}@example.com") for i in range(3)], [True, False, False])
        self.assertEqual(min(ids), WaitlistSignup.objects.get(email="tie0@example.com").pk)

    def test_spots_fill_one_at_a_time_up_to_exactly_100(self):
        make_rows(98)
        assign()
        make_rows(1, start=98)
        self.assertEqual(assign(), 1)
        make_rows(1, start=99)
        self.assertEqual(assign(), 1)
        make_rows(1, start=100)
        self.assertEqual(assign(), 0)
        self.assertEqual(WaitlistSignup.objects.filter(founding_100=True).count(), FOUNDING_SPOTS)
        self.assertFalse(flagged("row101@example.com"))


class DeletedRowTests(TestCase):
    def test_a_founders_pro_survives_their_waitlist_row_being_deleted(self):
        make_rows(5)
        assign()
        u = account("row2@example.com")
        match_waitlist(u)
        u.profile.refresh_from_db()
        self.assertTrue(has_pro(User.objects.get(pk=u.pk)))  # a fresh load: the profile was updated in the database
        WaitlistSignup.objects.filter(email="row2@example.com").delete()
        u.profile.refresh_from_db()
        self.assertTrue(has_pro(User.objects.get(pk=u.pk)))  # a fresh load: the profile was updated in the database
        self.assertEqual(FoundingSpot.objects.count(), 5)
        self.assertEqual(FoundingSpot.objects.filter(signup__isnull=True).count(), 1)

    def test_a_deleted_row_cant_be_matched(self):
        make_rows(5)
        assign()
        WaitlistSignup.objects.filter(email="row4@example.com").delete()
        u = account("row4@example.com")
        match_waitlist(u)
        u.profile.refresh_from_db()
        self.assertFalse(has_pro(u))

    def test_rejoining_after_a_delete_does_not_take_a_new_spot_when_full(self):
        make_rows(100)
        assign()
        WaitlistSignup.objects.filter(email="row50@example.com").delete()
        WaitlistSignup.objects.create(first_name="Back", email="row50@example.com")
        self.assertEqual(assign(), 0)
        self.assertFalse(flagged("row50@example.com"))


class HasProTests(TestCase):
    def test_founders_and_everyone_else(self):
        self.assertTrue(has_pro(account("f@example.com", founding=True)))
        self.assertFalse(has_pro(account("n@example.com")))
        self.assertFalse(has_pro(User.objects.create_user("np@example.com", "np@example.com", "x")))  # no profile
        self.assertFalse(has_pro(AnonymousUser()))
        self.assertFalse(has_pro(None))

    def test_a_founder_keeps_pro_whatever_else_changes(self):
        u = account("f2@example.com", founding=True)
        Profile.objects.filter(user=u).update(email_verified=False)
        u.refresh_from_db()
        self.assertTrue(has_pro(u))  # the flag is for good, not tied to the email staying verified

    def test_matching_twice_or_with_an_unverified_email_changes_nothing(self):
        make_rows(3)
        assign()
        u = account("row1@example.com", verified=False)
        match_waitlist(u)
        u.profile.refresh_from_db()
        self.assertFalse(has_pro(u))
        Profile.objects.filter(user=u).update(email_verified=True)
        u.refresh_from_db()
        match_waitlist(u)
        match_waitlist(u)
        u.profile.refresh_from_db()
        self.assertTrue(has_pro(User.objects.get(pk=u.pk)))  # a fresh load: the profile was updated in the database
        self.assertEqual(WaitlistSignup.objects.get(email="row1@example.com").account_id, u.pk)

    def test_a_non_founder_row_links_but_grants_nothing(self):
        make_rows(101)
        assign()
        u = account("row101@example.com")
        match_waitlist(u)
        u.profile.refresh_from_db()
        self.assertFalse(has_pro(u))
        self.assertEqual(WaitlistSignup.objects.get(email="row101@example.com").account_id, u.pk)


class AdminEmailLockTests(TestCase):
    """#66: in Django admin a waitlist row's email is read-only once it holds a Founding 100 spot or is linked."""

    def setUp(self):
        from django.contrib import admin

        self.admin = admin.site._registry[WaitlistSignup]
        self.boss = User.objects.create_superuser("boss@aptora.test", "boss@aptora.test", "Correct-Horse-42")

    def fields(self, obj):
        from django.test import RequestFactory

        req = RequestFactory().get("/")
        req.user = self.boss
        return self.admin.get_readonly_fields(req, obj)

    def test_which_rows_lock_the_email(self):
        plain = WaitlistSignup.objects.create(email="plain@example.com")
        founder = WaitlistSignup.objects.create(email="f@example.com", founding_100=True)
        linked = WaitlistSignup.objects.create(email="l@example.com", account=account("l@example.com"))
        self.assertNotIn("email", self.fields(None))  # adding a row
        self.assertNotIn("email", self.fields(plain))
        self.assertIn("email", self.fields(founder))
        self.assertIn("email", self.fields(linked))
        self.assertEqual(self.fields(founder).count("email"), 1)  # not added twice on repeat calls
        self.assertEqual(self.fields(founder).count("email"), 1)

    @override_settings(STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
                                 "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
    def test_posting_a_new_email_for_a_founder_changes_nothing(self):
        founder = WaitlistSignup.objects.create(email="f2@example.com", founding_100=True)
        self.client.force_login(self.boss)
        url = f"/admin/waitlist/waitlistsignup/{founder.pk}/change/"
        page = self.client.get(url)
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, 'name="email"')
        self.client.post(url, {"email": "thief@example.com", "first_name": "X"})
        founder.refresh_from_db()
        self.assertEqual(founder.email, "f2@example.com")


class LinkedAccountGrantTests(TestCase):
    """#66: a row already linked to an account gives that account Pro the moment the row is flagged."""

    def test_flagging_a_linked_row_flags_its_account(self):
        u = account("early@example.com")
        WaitlistSignup.objects.create(email="early@example.com", account=u)
        self.assertFalse(Profile.objects.get(user=u).founding_100)
        assign()
        self.assertTrue(flagged("early@example.com"))
        self.assertTrue(Profile.objects.get(user=u).founding_100)
        self.assertTrue(has_pro(User.objects.get(pk=u.pk)))  # a fresh load: the profile was updated in the database

    def test_an_unflagged_linked_row_leaves_its_account_alone(self):
        make_rows(FOUNDING_SPOTS)
        assign()
        u = account("late@example.com")
        WaitlistSignup.objects.create(email="late@example.com", account=u)
        assign()
        self.assertFalse(flagged("late@example.com"))
        self.assertFalse(Profile.objects.get(user=u).founding_100)
