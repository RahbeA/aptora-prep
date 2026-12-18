import datetime as dt

from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from .founding import FOUNDING_SPOTS, assign
from .importer import import_signups
from .models import FoundingSpot, WaitlistSignup

BASE = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)


def make_rows(n, start=0):
    """n signups, row i created i minutes after BASE (so row #1 is the earliest)."""
    for i in range(start, start + n):
        s = WaitlistSignup.objects.create(first_name="R", email=f"row{i + 1}@example.com")
        WaitlistSignup.objects.filter(pk=s.pk).update(created_at=BASE + dt.timedelta(minutes=i))


class FoundingTests(TestCase):
    def test_first_100_by_created_at_are_flagged(self):
        make_rows(120)
        # Make the newest row look like the oldest: order is by created_at, not id.
        WaitlistSignup.objects.filter(email="row120@example.com").update(created_at=BASE - dt.timedelta(days=1))
        self.assertEqual(assign(), FOUNDING_SPOTS)
        flagged = set(WaitlistSignup.objects.filter(founding_100=True).values_list("email", flat=True))
        self.assertIn("row120@example.com", flagged)
        self.assertIn("row37@example.com", flagged)
        self.assertNotIn("row100@example.com", flagged)
        self.assertNotIn("row101@example.com", flagged)
        self.assertEqual(assign(), 0)

    def test_frozen(self):
        make_rows(101)
        assign()
        WaitlistSignup.objects.filter(email="row5@example.com").delete()  # a flagged row goes away...
        WaitlistSignup.objects.filter(email="row1@example.com").update(created_at=BASE + dt.timedelta(days=9))
        self.assertEqual(assign(), 0)  # ...but its spot stays used, so #101 is not promoted
        self.assertFalse(WaitlistSignup.objects.get(email="row101@example.com").founding_100)
        self.assertTrue(WaitlistSignup.objects.get(email="row1@example.com").founding_100)  # nobody loses a flag
        self.assertEqual(WaitlistSignup.objects.filter(founding_100=True).count(), FOUNDING_SPOTS - 1)
        self.assertEqual(FoundingSpot.objects.count(), FOUNDING_SPOTS)
        self.assertEqual(FoundingSpot.objects.filter(signup__isnull=True).count(), 1)
        # Once full, an earlier signup arriving later (e.g. a late import) does not take a spot.
        s = WaitlistSignup.objects.create(first_name="Late", email="late@example.com")
        WaitlistSignup.objects.filter(pk=s.pk).update(created_at=BASE - dt.timedelta(days=30))
        self.assertEqual(assign(), 0)
        self.assertFalse(WaitlistSignup.objects.get(email="late@example.com").founding_100)

    def test_deleting_before_full_does_not_give_back_the_spot(self):
        make_rows(10)
        assign()
        WaitlistSignup.objects.filter(email="row3@example.com").delete()
        make_rows(95, start=10)
        self.assertEqual(assign(), 90)  # 10 + 90 = 100 spots granted, one of them to a deleted row
        self.assertEqual(WaitlistSignup.objects.filter(founding_100=True).count(), 99)
        self.assertTrue(WaitlistSignup.objects.get(email="row100@example.com").founding_100)
        self.assertFalse(WaitlistSignup.objects.get(email="row101@example.com").founding_100)

    def test_spots_are_not_deletable_in_admin(self):
        from django.contrib.admin.sites import site

        ma = site._registry[FoundingSpot]
        self.assertFalse(ma.has_delete_permission(None))
        self.assertFalse(ma.has_add_permission(None))

    def test_data_migration_backfills_existing_flags(self):
        import importlib

        from django.apps import apps

        mig = importlib.import_module("waitlist.migrations.0005_founding_spot")
        make_rows(5)
        WaitlistSignup.objects.filter(email="row2@example.com").update(founding_100=True)  # flagged before 0005
        mig.assign_existing(apps, None)
        self.assertEqual(FoundingSpot.objects.count(), 5)
        self.assertEqual(WaitlistSignup.objects.filter(founding_100=True).count(), 5)
        mig.assign_existing(apps, None)  # idempotent
        self.assertEqual(FoundingSpot.objects.count(), 5)

    def test_data_migration_has_its_own_frozen_grant(self):
        import importlib

        from . import founding

        mig = importlib.import_module("waitlist.migrations.0005_founding_spot")
        self.assertIsNot(mig.grant, founding.grant)
        self.assertEqual(mig.grant.__module__, mig.__name__)

    def test_grant_gives_pro_to_an_already_linked_account(self):
        from django.contrib.auth import get_user_model

        from accounts.models import Profile

        make_rows(2)
        u = get_user_model().objects.create_user("row1@example.com", "row1@example.com", "Secret-pass-77")
        Profile.objects.create(user=u, role="student", email_verified=True)
        WaitlistSignup.objects.filter(email="row1@example.com").update(account=u)
        self.assertEqual(assign(), 2)
        self.assertTrue(Profile.objects.get(user=u).founding_100)

    def test_email_is_read_only_once_founding_or_linked(self):
        from django.contrib.admin.sites import site
        from django.contrib.auth import get_user_model

        ma = site._registry[WaitlistSignup]
        plain = WaitlistSignup.objects.create(first_name="A", email="a@example.com")
        self.assertNotIn("email", ma.get_readonly_fields(None, plain))
        self.assertNotIn("email", ma.get_readonly_fields(None, None))
        founding = WaitlistSignup.objects.create(first_name="B", email="b@example.com", founding_100=True)
        self.assertIn("email", ma.get_readonly_fields(None, founding))
        u = get_user_model().objects.create_user("c@example.com", "c@example.com", "Secret-pass-77")
        linked = WaitlistSignup.objects.create(first_name="C", email="c@example.com", account=u)
        self.assertIn("email", ma.get_readonly_fields(None, linked))

    def test_new_signups_fill_the_spots_as_they_arrive(self):
        cache.clear()
        make_rows(99)
        client = APIClient()
        for email in ("a@example.com", "b@example.com"):
            self.assertEqual(client.post("/api/waitlist/", {"first_name": "N", "email": email}, format="json").status_code, 200)
        self.assertTrue(WaitlistSignup.objects.get(email="a@example.com").founding_100)
        self.assertFalse(WaitlistSignup.objects.get(email="b@example.com").founding_100)

    def test_csv_import_assigns_and_ignores_a_founding_column(self):
        data = (
            "first_name,email,created_at,founding_100\n"
            "Ana,ana@example.com,2026-11-01 10:00:00+00:00,False\n"
        ).encode()
        self.assertEqual(import_signups(data).added, 1)
        self.assertTrue(WaitlistSignup.objects.get().founding_100)

    def test_management_command(self):
        from io import StringIO

        from django.core.management import call_command

        make_rows(3)
        out = StringIO()
        call_command("assign_founding_100", stdout=out)
        self.assertIn("Newly flagged: 3", out.getvalue())
