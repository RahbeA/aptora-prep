import datetime as dt

from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from .founding import FOUNDING_SPOTS, assign
from .importer import import_signups
from .models import WaitlistSignup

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
        WaitlistSignup.objects.filter(email="row5@example.com").delete()  # a spot opens up...
        WaitlistSignup.objects.filter(email="row1@example.com").update(created_at=BASE + dt.timedelta(days=9))
        self.assertEqual(assign(), 1)  # ...and the next row fills it; nobody loses a flag
        self.assertTrue(WaitlistSignup.objects.get(email="row1@example.com").founding_100)
        self.assertEqual(WaitlistSignup.objects.filter(founding_100=True).count(), FOUNDING_SPOTS)
        # Once full, an earlier signup arriving later (e.g. a late import) does not take a spot.
        s = WaitlistSignup.objects.create(first_name="Late", email="late@example.com")
        WaitlistSignup.objects.filter(pk=s.pk).update(created_at=BASE - dt.timedelta(days=30))
        self.assertEqual(assign(), 0)
        self.assertFalse(WaitlistSignup.objects.get(email="late@example.com").founding_100)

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
