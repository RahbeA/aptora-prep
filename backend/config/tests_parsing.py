"""A3: numbers typed by people are read as ASCII digits only.

`str.isdigit()` is True for characters like '²' that `int()` can't read, and `int()` refuses strings over
4300 digits, so `if s.isdigit(): int(s)` could turn odd input into a 500. Each site now uses
`config.parsing.ascii_int`.
"""
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from config.parsing import ascii_int
from learning.models import Domain
from learning.tests import make_user
from ops.models import AuditEvent
from ops.tests import Base, load_content

User = get_user_model()
ODD = ["²", "٣", "1²", "１２", "9" * 5000]  # superscript, Arabic-Indic, mixed, full-width, too many digits for int()


class AsciiIntTests(SimpleTestCase):
    def test_reads_ascii_digits(self):
        for raw, want in (("0", 0), ("7", 7), ("0042", 42), (" 12 ", 12), (12, 12), ("9" * 18, 10**18 - 1)):
            self.assertEqual(ascii_int(raw), want, raw)

    def test_everything_else_is_none(self):
        for raw in ODD + ["", " ", "-1", "+1", "1.0", "1e3", "1 2", "0x10", "abc", None, True, False, 1.5, -3, [1], {"a": 1}]:
            self.assertIsNone(ascii_int(raw), repr(raw)[:30])

    def test_max_digits(self):
        self.assertIsNone(ascii_int("9" * 19))
        self.assertEqual(ascii_int("123", max_digits=3), 123)
        self.assertIsNone(ascii_int("1234", max_digits=3))


class PracticeFinishTests(TestCase):
    """learning/views.py SessionFinishView: `elapsed`."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        from learning.services import get_profile

        self.user = make_user("a3@example.com")
        self.client.force_login(self.user)
        p = get_profile(self.user)
        p.onboarded = True
        p.save()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def session(self):
        return self.post("/api/learning/practice/sessions/", mode="skill", skill="sat-systems", length=5).json()["id"]

    def test_odd_elapsed_is_read_as_zero_not_a_500(self):
        for raw in ODD:
            r = self.post(f"/api/learning/practice/sessions/{self.session()}/finish/", elapsed=raw)
            self.assertEqual(r.status_code, 200, raw[:10])

    def test_plain_elapsed_still_counts(self):
        for raw in (10, "10"):
            r = self.post(f"/api/learning/practice/sessions/{self.session()}/finish/", elapsed=raw)
            self.assertEqual(r.status_code, 200)


class OpsSearchTests(Base):
    """ops/views.py GlobalSearchView, ops/admin_views.py audit search, ops/control_views.py UserSearchView."""

    def setUp(self):
        super().setUp()
        self.sign_in()
        self.student = make_user("findme@example.com")
        AuditEvent.objects.create(action="test.thing", target_id=str(self.student.pk), target_label="x")

    def test_odd_digits_are_no_match_not_a_500(self):
        for raw in ODD + ["²²"]:
            for url in ("/api/ops/search/", "/api/ops/audit/", "/api/ops/control/users/"):
                r = self.client.get(url, {"q": raw})
                self.assertEqual(r.status_code, 200, (url, raw[:10]))

    def test_an_id_still_finds_the_user_and_the_audit_entry(self):
        pk = str(self.student.pk)
        users = self.client.get("/api/ops/control/users/", {"q": pk}).json()["users"]
        self.assertIn(self.student.pk, [u["id"] for u in users])
        event = AuditEvent.objects.get(action="test.thing")
        body = self.client.get("/api/ops/audit/", {"q": str(event.pk)}).json()
        self.assertIn(event.pk, [e["id"] for e in body["items"]])
        if len(pk) >= 2:
            found = self.client.get("/api/ops/search/", {"q": pk}).json()["results"]
            self.assertTrue(any(x.get("type") == "user" for x in found))


class DomainWeightTests(TestCase):
    """ops/content.py validate() and apply() for a unit's weight."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_odd_weight_is_a_validation_error_not_a_500(self):
        from ops import content

        d = Domain.objects.filter(code__isnull=True).first()
        for raw in ODD + ["101", "-1", "1.5"]:
            errs = content.validate("domain", {"name": "Unit", "weight": raw}, key=d.slug)
            self.assertIn("Weight must be 0–100.", errs, raw[:10])
        for raw in ("0", "100", 55, None, ""):
            self.assertNotIn("Weight must be 0–100.", content.validate("domain", {"name": "Unit", "weight": raw}, key=d.slug), raw)

    def test_apply_reads_only_ascii_weights(self):
        from ops import content

        d = Domain.objects.filter(code__isnull=True).first()
        content.apply("domain", d.slug, {"name": d.name, "weight": "²"})
        d.refresh_from_db()
        self.assertIsNone(d.weight)
        content.apply("domain", d.slug, {"name": d.name, "weight": "40"})
        d.refresh_from_db()
        self.assertEqual(d.weight, 40)


class SslRedirectFlagTests(SimpleTestCase):
    def test_yes_values_turn_the_redirect_on_in_any_case(self):
        from config.security import production_settings

        for v in ("1", "true", "TRUE", "True", "yes", "YES", " yes "):
            self.assertTrue(production_settings({"SECURE_SSL_REDIRECT": v})["SECURE_SSL_REDIRECT"], v)
        self.assertTrue(production_settings({})["SECURE_SSL_REDIRECT"])  # on unless set

    def test_anything_else_is_off_and_unknown_values_warn(self):
        from config.security import production_settings

        for v in ("0", "false", "No", "off"):
            with self.assertNoLogs("config.security", "WARNING"):
                self.assertFalse(production_settings({"SECURE_SSL_REDIRECT": v})["SECURE_SSL_REDIRECT"], v)
        for v in ("on", "2", "ture", ""):
            with self.assertLogs("config.security", "WARNING") as logs:
                self.assertFalse(production_settings({"SECURE_SSL_REDIRECT": v})["SECURE_SSL_REDIRECT"], v)
            self.assertIn("SECURE_SSL_REDIRECT", logs.output[0])
