"""N1-core edge cases: odd event names and props on /api/events/, and the ops Events page's `days`."""
import unittest

from django.core.cache import cache
from django.test import TestCase

from ops.tests import Base as OpsBase

from .models import Event
from .props import MAX_BYTES, MAX_KEYS, MAX_LIST, MAX_STR, clean_props
from .tests import student

URL = "/api/events/"


class EventEndpointEdgeTests(TestCase):
    def setUp(self):
        cache.clear()

    def post(self, body):
        return self.client.post(URL, body, content_type="application/json")

    def test_names_that_are_not_strings_are_a_400(self):
        for name in (None, 1, True, 1.5):
            r = self.post({"name": name})
            self.assertEqual(r.status_code, 400, repr(name))
        self.assertFalse(Event.objects.exists())

    @unittest.expectedFailure
    def test_a_list_or_object_name_is_a_400_not_a_500(self):
        """BUG: EventView checks `name in SERVER_EVENTS` to pick its error message before checking the type, and a
        list or dict can't be looked up in a dict, so {"name": ["x"]} raises TypeError (a 500)."""
        for name in (["landing_view"], {"a": 1}):
            r = self.post({"name": name})
            self.assertEqual(r.status_code, 400, repr(name))

    def test_body_that_is_not_an_object(self):
        for body in ([], ["landing_view"], "landing_view", 5):
            self.assertEqual(self.post(body).status_code, 400, repr(body))

    def test_props_that_are_not_an_object(self):
        for props in ([1, 2], "x", 5, True):
            r = self.post({"name": "landing_view", "props": props})
            self.assertEqual(r.status_code, 400, repr(props))
        self.assertEqual(self.post({"name": "landing_view", "props": None}).status_code, 201)

    def test_server_names_and_case_variants_are_refused(self):
        for name in ("test_complete", "TEST_COMPLETE", "Landing_View", " landing_view", "landing_view\n"):
            self.assertEqual(self.post({"name": name}).status_code, 400, repr(name))

    def test_signed_out_only_landing_view(self):
        self.assertEqual(self.post({"name": "onboarding_step"}).status_code, 403)
        self.client.force_login(student())
        self.assertEqual(self.post({"name": "onboarding_step"}).status_code, 201)

    def test_oversized_props_are_refused_and_nothing_is_written(self):
        r = self.post({"name": "landing_view", "props": {f"k{i}": "x" * MAX_STR for i in range(MAX_KEYS)}})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(Event.objects.exists())

    def test_dropped_keys_are_echoed_but_capped(self):
        props = {f"email{i}": "x" for i in range(40)}
        r = self.post({"name": "landing_view", "props": props})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(r.json()["dropped"]), 20)
        self.assertEqual(Event.objects.get().props, {})


class CleanPropsEdgeTests(TestCase):
    def test_key_limits(self):
        out, dropped = clean_props({f"k{i}": i for i in range(MAX_KEYS + 5)})
        self.assertEqual(len(out), MAX_KEYS)
        self.assertEqual(len(dropped), 5)
        out, dropped = clean_props({"k" * 40: 1, "k" * 41: 2})
        self.assertEqual((list(out), len(dropped)), (["k" * 40], 1))

    def test_values(self):
        out, dropped = clean_props({"s": "x" * 500, "n": float("nan"), "big": 10**30, "neg": -1, "none": None,
                                    "lst": list(range(50)), "mixed": [1, {"a": 1}], "nested": {"a": 1}})
        self.assertEqual(len(out["s"]), MAX_STR)
        self.assertEqual(out["big"], 10**30)
        self.assertIsNone(out["none"])
        self.assertEqual(len(out["lst"]), MAX_LIST)
        self.assertEqual(sorted(dropped), ["mixed", "n", "nested"])

    def test_pii_hidden_in_list_values_is_removed(self):
        out, _ = clean_props({"tags": ["ok", "sam@example.com", "+1 502 555 0142", "10.1.2.3", "fine"]})
        self.assertEqual(out["tags"], ["ok", "fine"])

    def test_pii_keys_in_any_spelling(self):
        for key in ("Email", "user_ip", "userIp", "USER-IP", "childName", "dateOfBirth", "homeAddr", "authToken"):
            out, dropped = clean_props({key: "x"})
            self.assertEqual((out, dropped), ({}, [key]), key)

    def test_size_limit_is_after_cleaning(self):
        out, _ = clean_props({"email": "x" * 5000, "ok": "y"})  # the big value is a PII key: dropped first
        self.assertEqual(out, {"ok": "y"})
        self.assertLessEqual(MAX_BYTES, 4096)


class OpsEventsDaysTests(OpsBase):
    def setUp(self):
        super().setUp()
        self.sign_in()

    def test_days_is_clamped_and_odd_values_fall_back(self):
        for raw, want in (("0", 1), ("-5", 1), ("400", 365), ("7", 7), ("abc", 30), ("²", 30), ("1.5", 30),
                          ("9" * 5000, 30), ("", 30)):
            r = self.client.get("/api/ops/events/", {"days": raw})
            self.assertEqual(r.status_code, 200, raw[:10])
            self.assertEqual(r.json()["days"], want, raw[:10])
            self.assertEqual(len(r.json()["series"]), want)
