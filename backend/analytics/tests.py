from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.cache import cache
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.db import transaction
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from accounts.models import Profile
from ops.tests import make_admin
from ops.tests import Base as OpsBase

from . import track
from .events import CLIENT_EVENTS, SERVER_EVENTS
from .models import Event
from .props import MAX_BYTES, clean_props
from .sources import set_signup_source_resolver

User = get_user_model()


def student(email="kid@aptora.test"):
    u = User.objects.create_user(username=email, email=email, password="Secret-pass-77")
    Profile.objects.create(user=u, role="student", email_verified=True)
    return u


class TrackTests(TestCase):
    def test_track_writes_a_row(self):
        u = student()
        ev = track("test_complete", u, {"exam": "act", "composite": 27})
        self.assertIsNotNone(ev)
        row = Event.objects.get()
        self.assertEqual((row.name, row.user, row.role), ("test_complete", u, "student"))
        self.assertEqual(row.props, {"exam": "act", "composite": 27})
        self.assertIsNotNone(row.created_at)

    def test_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            track("test_completed", None, {})
        self.assertEqual(Event.objects.count(), 0)

    def test_anonymous_and_none_users_store_null(self):
        track("waitlist_join", None, {"role": "parent"})
        track("landing_view", AnonymousUser())
        self.assertEqual(list(Event.objects.values_list("user", "role")), [(None, ""), (None, "")])

    def test_admin_role(self):
        admin = make_admin()
        self.assertEqual(track("paywall_view", admin.user).role, "admin")

    def test_pii_keys_and_email_values_are_dropped(self):
        track("signup_complete", None, {"email": "a@b.co", "first_name": "Al", "name": "Al", "parentEmail": "x",
                                        "contact": "someone@example.com", "method": "google", "nested": {"a": 1}})
        self.assertEqual(Event.objects.get().props, {"method": "google"})

    def test_pii_keys_match_any_case_and_run_together(self):
        track("onboarding_step", None, {"studentName": "Al", "childname": "Bo", "homeAddr": "1 Main St",
                                        "Address2": "x", "step": "exam", "when": "2026-12-17 10:20:30",
                                        "contact": "(502) 555-0142", "intl": "+44 20 7946 0958"})
        self.assertEqual(Event.objects.get().props, {"step": "exam", "when": "2026-12-17 10:20:30"})

    def test_ids_birth_and_ip_addresses_are_dropped(self):
        track("onboarding_step", None, {"SSN": "x", "user_ip": "x", "userIp": "x", "client-ip": "x", "clientip": "x",
                                        "dateOfBirth": "2010-01-01", "dob_year": 2010, "src": "10.0.0.12",
                                        "v6": "2001:db8::1", "version": "v1.2.3", "id": "5025550142",
                                        "step": "exam"})
        self.assertEqual(Event.objects.get().props, {"version": "v1.2.3", "id": "5025550142", "step": "exam"})

    def test_oversize_props_are_not_stored(self):
        big = {f"k{i}": "x" * 200 for i in range(15)}
        with self.assertLogs("analytics.tracking", "WARNING"):
            self.assertIsNotNone(track("game_played", None, big))
        self.assertEqual(Event.objects.get().props, {"_props_dropped": True})

    def test_signup_source_hook(self):
        u = student()
        set_signup_source_resolver(lambda user: f"utm:tiktok/{user.pk}")
        self.addCleanup(set_signup_source_resolver, None)
        self.assertEqual(track("lesson_complete", u).signup_source, f"utm:tiktok/{u.pk}")
        set_signup_source_resolver(lambda user: 1 / 0)  # a broken resolver never blocks the event
        with self.assertLogs("analytics.sources", "ERROR"):
            self.assertEqual(track("lesson_complete", u).signup_source, "")

    def test_failure_does_not_break_callers_transaction(self):
        u = student()
        with transaction.atomic():
            with self.assertLogs("analytics.tracking", "ERROR"), mock.patch.object(
                Event.objects, "create", side_effect=RuntimeError("db down")
            ):
                self.assertIsNone(track("daily_goal_hit", u))
            self.assertEqual(User.objects.filter(pk=u.pk).count(), 1)  # transaction still usable


class SavepointTests(TransactionTestCase):
    """A real database error inside track() (Postgres JSONB refuses \\u0000) must not break the caller."""

    def test_db_error_is_contained_and_callers_writes_commit(self):
        u = student()
        with transaction.atomic():
            with self.assertLogs("analytics.tracking", "ERROR"):
                self.assertIsNone(track("daily_goal_hit", u, {"note": "bad\x00byte"}))
            ok = track("daily_goal_hit", u, {"note": "fine"})
            self.assertIsNotNone(ok)
        self.assertEqual(list(Event.objects.values_list("props", flat=True)), [{"note": "fine"}])


class PurgeEventsTests(TestCase):
    def test_purges_only_old_rows_and_is_idempotent(self):
        old, recent = track("landing_view"), track("landing_view")
        Event.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=200))
        out = StringIO()
        call_command("purge_events", "--days", "180", stdout=out)
        self.assertIn("Deleted 1 event", out.getvalue())
        self.assertEqual(list(Event.objects.values_list("pk", flat=True)), [recent.pk])
        call_command("purge_events", "--days", "180", stdout=out)
        self.assertIn("Deleted 0 event", out.getvalue())

    def test_refuses_a_tiny_window(self):
        from django.core.management.base import CommandError

        with self.assertRaises(CommandError):
            call_command("purge_events", "--days", "1", stdout=StringIO())


class CleanPropsTests(TestCase):
    def test_limits(self):
        props, dropped = clean_props({"s": "y" * 500, "l": [1, "a", {"x": 1}], "ok": True, "n": None})
        self.assertEqual(len(props["s"]), 200)
        self.assertNotIn("l", props)
        self.assertIn("l", dropped)
        self.assertEqual((props["ok"], props["n"]), (True, None))
        self.assertEqual(clean_props("nope"), ({}, []))
        self.assertGreater(MAX_BYTES, 0)


class EventEndpointTests(TestCase):
    def setUp(self):
        cache.clear()

    def post(self, body):
        return self.client.post("/api/events/", body, content_type="application/json")

    def test_anonymous_landing_view(self):
        r = self.post({"name": "landing_view", "props": {"path": "/pricing", "email": "a@b.co"}})
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()["dropped"], ["email"])
        ev = Event.objects.get()
        self.assertEqual((ev.name, ev.user, ev.props), ("landing_view", None, {"path": "/pricing"}))

    def test_unknown_and_server_only_names_rejected(self):
        for name in ("hack", "", None, "test_complete", "checkout_complete"):
            self.assertEqual(self.post({"name": name}).status_code, 400, name)
        self.assertEqual(Event.objects.count(), 0)

    def test_lists_are_disjoint(self):
        self.assertFalse(set(SERVER_EVENTS) & set(CLIENT_EVENTS))

    def test_onboarding_needs_session(self):
        self.assertEqual(self.post({"name": "onboarding_step", "props": {"step": "exam"}}).status_code, 403)
        u = student()
        self.client.force_login(u)
        r = self.post({"name": "onboarding_step", "props": {"step": "exam"}})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Event.objects.get().user, u)

    def test_signed_in_post_needs_csrf(self):
        from django.test import Client

        c = Client(enforce_csrf_checks=True)
        c.force_login(student())
        r = c.post("/api/events/", {"name": "landing_view"}, content_type="application/json")
        self.assertEqual(r.status_code, 403)

    def test_bad_props(self):
        self.assertEqual(self.post({"name": "landing_view", "props": [1, 2]}).status_code, 400)
        big = {f"k{i}": "x" * 200 for i in range(15)}
        self.assertEqual(self.post({"name": "landing_view", "props": big}).status_code, 400)

    def test_dropped_echo_is_capped(self):
        props = {f"email{i}": "x" for i in range(30)}
        r = self.post({"name": "landing_view", "props": props})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(r.json()["dropped"]), 20)

    def test_anonymous_posts_have_a_lower_scope(self):
        from rest_framework.throttling import ScopedRateThrottle

        rates = {**ScopedRateThrottle.THROTTLE_RATES, "events": "100/min", "events_anon": "2/min"}
        with mock.patch.object(ScopedRateThrottle, "THROTTLE_RATES", rates):
            codes = [self.post({"name": "landing_view"}).status_code for _ in range(3)]
            self.assertEqual(codes, [201, 201, 429])
            self.client.force_login(student())
            self.assertEqual(self.post({"name": "landing_view"}).status_code, 201)
        self.assertEqual(settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["events_anon"], "20/min")

    def test_throttled(self):
        from rest_framework.throttling import ScopedRateThrottle

        rates = {**ScopedRateThrottle.THROTTLE_RATES, "events_anon": "3/min"}
        with mock.patch.object(ScopedRateThrottle, "THROTTLE_RATES", rates):
            codes = [self.post({"name": "landing_view"}).status_code for _ in range(4)]
        self.assertEqual(codes, [201, 201, 201, 429])


class OpsEventsTests(OpsBase):
    def test_console_view(self):
        track("lesson_complete", None, {"lesson": "commas-1"})
        track("landing_view", None, {"path": "/"})
        self.assertEqual(self.client.get("/api/ops/events/").status_code, 403)
        self.sign_in()
        r = self.client.get("/api/ops/events/?days=7&name=lesson_complete")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        counts = {e["name"]: e["count"] for e in data["events"]}
        self.assertEqual((counts["lesson_complete"], counts["landing_view"], counts["checkout_complete"]), (1, 1, 0))
        self.assertEqual([e["name"] for e in data["recent"]], ["lesson_complete"])
        self.assertEqual(sum(d["n"] for d in data["series"]), 1)


class EventNameTypeTests(TestCase):
    def test_a_list_or_object_name_is_a_400_not_a_500(self):
        """EventView looked `name` up in SERVER_EVENTS before checking its type; a list or dict raised TypeError."""
        for name in (["landing_view"], {"a": 1}):
            r = self.client.post("/api/events/", {"name": name}, content_type="application/json")
            self.assertEqual(r.status_code, 400, repr(name))
            self.assertEqual(r.json()["name"], ["Unknown event."])
