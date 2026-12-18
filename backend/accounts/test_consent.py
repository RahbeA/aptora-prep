import datetime
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from . import google
from .consent import TERMS_VERSION, UNDER_13, may_be_under_13
from .models import GoogleIdentity, Profile, SignupSource
from .test_google import FB, claims

User = get_user_model()
STRONG = "Correct-Horse-42"
YEAR = datetime.date.today().year


class AgeRuleTests(TestCase):
    def test_turned_away_until_the_month_after_the_13th_birthday_month(self):
        today = datetime.date(2027, 1, 15)
        self.assertTrue(may_be_under_13(2, 2014, today))  # 12
        self.assertTrue(may_be_under_13(1, 2014, today))  # turns 13 this month: maybe not yet
        self.assertFalse(may_be_under_13(12, 2013, today))  # turned 13 last month
        self.assertFalse(may_be_under_13(6, 2010, today))  # 16


class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def post(self, url, **data):
        return self.c.post(url, data, format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)

    def assert_blocked(self, res):
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json(), {"detail": UNDER_13, "code": "under_13"})


class PasswordSignupTests(Base):
    def signup(self, **over):
        data = dict(role="student", first_name="Jordan", email="jordan@example.com", password=STRONG, grade="11th",
                    agree=True, birth_month=3, birth_year=YEAR - 16)
        data.update(over)
        return self.post("/api/auth/signup/", **data)

    def test_twelve_year_old_cannot_create_an_account(self):
        self.c.cookies["aptora_ft"] = "%7B%22utm_source%22%3A%22tiktok%22%7D"
        self.assert_blocked(self.signup(birth_year=YEAR - 12, birth_month=1))
        self.assertFalse(User.objects.exists())
        self.assertFalse(Profile.objects.exists())
        self.assertFalse(SignupSource.objects.exists())
        self.assertEqual(mail.outbox, [])
        self.assertIsNone(self.c.get("/api/auth/me/").json()["user"])

    def test_parent_role_is_age_checked_too(self):
        self.assert_blocked(self.signup(role="parent", grade="", birth_year=YEAR - 11))
        self.assertFalse(User.objects.exists())

    def test_under_13_is_checked_before_anything_else(self):
        User.objects.create_user("jordan@example.com", "jordan@example.com", STRONG)
        self.assert_blocked(self.signup(birth_year=YEAR - 10, password="x", agree=False))

    def test_sixteen_year_old_signs_up_with_terms_stored(self):
        before = datetime.datetime.now(datetime.timezone.utc)
        res = self.signup()
        self.assertEqual(res.status_code, 201)
        self.assertFalse(res.json()["user"]["needs_details"])
        p = Profile.objects.get(user__email="jordan@example.com")
        self.assertEqual((p.birth_month, p.birth_year, p.terms_version), (3, YEAR - 16, TERMS_VERSION))
        self.assertGreaterEqual(p.terms_accepted_at, before)

    def test_birth_month_and_year_are_required_and_checked(self):
        res = self.signup(birth_month=None, birth_year=None)
        self.assertEqual(res.status_code, 400)
        self.assertEqual(set(res.json()) & {"birth_month", "birth_year"}, {"birth_month", "birth_year"})
        for bad in ({"birth_month": 13}, {"birth_month": 0}, {"birth_year": 1850}, {"birth_year": YEAR + 1},
                    {"birth_year": "abc"}):
            self.assertEqual(self.signup(**bad).status_code, 400, bad)
        self.assertFalse(User.objects.exists())

    def test_terms_still_required(self):
        self.assertIn("agree", self.signup(agree=False).json())

    def test_export_includes_birth_and_terms(self):
        self.signup()
        account = self.c.get("/api/auth/export/").json()["account"]
        self.assertEqual((account["birth_month"], account["birth_year"], account["terms_version"]), (3, YEAR - 16, TERMS_VERSION))
        self.assertTrue(account["terms_accepted_at"])


@override_settings(**FB)
class GoogleSignupTests(Base):
    def google(self, **data):
        with mock.patch.object(google, "_decode", return_value=claims()):
            return self.post("/api/auth/google/", id_token="t", **data)

    def test_twelve_year_old_cannot_create_an_account_with_google(self):
        self.assertTrue(self.google().json()["needs_profile"])
        self.assert_blocked(self.google(role="student", grade="8th", agree=True, birth_month=6, birth_year=YEAR - 12))
        self.assertFalse(User.objects.exists())
        self.assertFalse(GoogleIdentity.objects.exists())
        self.assertIsNone(self.c.get("/api/auth/me/").json()["user"])

    def test_google_needs_birth_before_the_account_exists(self):
        res = self.google(role="student", grade="11th", agree=True)
        self.assertEqual(res.status_code, 400)
        self.assertIn("birth_year", res.json())
        self.assertFalse(User.objects.exists())

    def test_sixteen_year_old_signs_up_with_google_and_terms_stored(self):
        res = self.google(role="student", grade="11th", agree=True, birth_month=9, birth_year=YEAR - 16)
        self.assertEqual(res.status_code, 201)
        p = Profile.objects.get(user__email="kim@gmail.com")
        self.assertEqual((p.birth_month, p.birth_year, p.terms_version), (9, YEAR - 16, TERMS_VERSION))
        self.assertIsNotNone(p.terms_accepted_at)


class ExistingAccountTests(Base):
    """Accounts made before the age gate are asked once after login, never locked out."""

    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user("old@example.com", "old@example.com", STRONG, first_name="Old")
        Profile.objects.create(user=self.user, role="student", grade="11th", email_verified=True)
        self.post("/api/auth/login/", email="old@example.com", password=STRONG, remember=True)

    def test_flagged_but_still_signed_in(self):
        me = self.c.get("/api/auth/me/").json()["user"]
        self.assertTrue(me["needs_details"])
        self.assertEqual(self.c.get("/api/auth/export/").status_code, 200)  # skipping is fine

    def test_details_are_stored(self):
        res = self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 17, agree=True)
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.json()["user"]["needs_details"])
        p = Profile.objects.get(user=self.user)
        self.assertEqual((p.birth_month, p.birth_year, p.terms_version), (2, YEAR - 17, TERMS_VERSION))

    def test_details_need_terms(self):
        self.assertIn("agree", self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 17, agree=False).json())

    def test_under_13_answer_closes_the_account_stores_nothing_and_is_audited(self):
        from ops.models import AuditEvent

        res = self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 12, agree=True)
        self.assertEqual(res.status_code, 403)
        self.assertEqual(res.json()["code"], "under_13_closed")
        self.assertIn("closed this account", res.json()["detail"])
        self.assertNotIn("haven't saved", res.json()["detail"])
        p = Profile.objects.get(user=self.user)
        self.assertEqual((p.birth_year, p.terms_accepted_at), (None, None))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())  # closed, not deleted
        self.assertTrue(AuditEvent.objects.filter(action="user.reported_under_13", target_id=str(self.user.pk)).exists())
        self.assertIsNone(self.c.get("/api/auth/me/").json()["user"])  # signed out
        res = self.post("/api/auth/login/", email="old@example.com", password=STRONG, remember=True)
        self.assertNotEqual(res.status_code, 200)

    def test_under_13_answer_signs_out_every_device(self):
        other = APIClient(enforce_csrf_checks=False)
        other.post("/api/auth/login/", {"email": "old@example.com", "password": STRONG, "remember": True}, format="json")
        self.assertIsNotNone(other.get("/api/auth/me/").json()["user"])
        self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 12, agree=True)
        self.assertIsNone(other.get("/api/auth/me/").json()["user"])
        from django.contrib.sessions.models import Session

        self.assertFalse([x for x in Session.objects.all() if x.get_decoded().get("_auth_user_id") == str(self.user.pk)])

    def test_birth_details_are_stored_once(self):
        self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 17, agree=True)
        res = self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 12, agree=True)
        self.assertEqual(res.status_code, 409)
        p = Profile.objects.get(user=self.user)
        self.assertEqual(p.birth_year, YEAR - 17)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)

    def test_new_terms_version_asks_again_for_terms_only(self):
        self.post("/api/auth/details/", birth_month=2, birth_year=YEAR - 17, agree=True)
        Profile.objects.filter(user=self.user).update(terms_version="2026-01-old")
        me = self.c.get("/api/auth/me/").json()["user"]
        self.assertTrue(me["needs_details"])
        self.assertFalse(me["needs_birth"])
        self.assertIn("agree", self.post("/api/auth/details/", agree=False).json())
        res = self.post("/api/auth/details/", birth_month=5, birth_year=YEAR - 30, agree=True)
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.json()["user"]["needs_details"])
        p = Profile.objects.get(user=self.user)
        self.assertEqual((p.birth_month, p.birth_year, p.terms_version), (2, YEAR - 17, TERMS_VERSION))  # birth unchanged

    def test_month_out_of_range_says_choose_your_month(self):
        for m in (0, 13):
            res = self.post("/api/auth/details/", birth_month=m, birth_year=YEAR - 17, agree=True)
            self.assertEqual(res.json()["birth_month"], ["Choose your birth month."], m)

    def test_details_need_login_and_csrf(self):
        anon = APIClient(enforce_csrf_checks=True)
        anon.get("/api/auth/me/")
        res = anon.post("/api/auth/details/", {"birth_month": 2, "birth_year": YEAR - 17, "agree": True}, format="json",
                        HTTP_X_CSRFTOKEN=anon.cookies["csrftoken"].value)
        self.assertEqual(res.status_code, 403)
        res = self.c.post("/api/auth/details/", {"birth_month": 2, "birth_year": YEAR - 17, "agree": True}, format="json")
        self.assertEqual(res.status_code, 403)
