"""A5 acceptance: signing up with waitlist row #37's email grants Pro with no payment; row #101's doesn't."""
import datetime
import re
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from waitlist.founding import assign
from waitlist.models import WaitlistSignup
from waitlist.test_founding import make_rows

from . import google
from .entitlements import has_pro
from .models import Profile
from .test_google import FB, claims

User = get_user_model()
STRONG = "Correct-Horse-42"
YEAR = datetime.date.today().year


class FoundingAccountTests(TestCase):
    def setUp(self):
        cache.clear()
        make_rows(120)
        assign()
        self.c = self.client_()

    def client_(self):
        c = APIClient(enforce_csrf_checks=True)
        c.get("/api/auth/me/")
        return c

    def post(self, url, c=None, **data):
        c = c or self.c
        return c.post(url, data, format="json", HTTP_X_CSRFTOKEN=c.cookies["csrftoken"].value)

    def signup_and_verify(self, email, c=None):
        res = self.post("/api/auth/signup/", c, role="student", first_name="Sam", email=email, password=STRONG,
                        grade="11th", agree=True, birth_month=3, birth_year=YEAR - 16)
        self.assertEqual(res.status_code, 201)
        self.assertFalse(res.json()["user"]["pro"])  # not before the email is proven
        code = re.search(r"\b(\d{6})\b", mail.outbox[-1].subject).group(1)
        return self.post("/api/auth/verify/", c, code=code).json()["user"]

    def test_row_37_gets_pro_row_101_does_not(self):
        user = self.signup_and_verify("ROW37@Example.com")  # case-insensitive match
        self.assertTrue(user["pro"])
        self.assertTrue(user["founding_100"])
        self.assertEqual(WaitlistSignup.objects.get(email="row37@example.com").account.email, "row37@example.com")
        other = self.signup_and_verify("row101@example.com", self.client_())
        self.assertFalse(other["pro"])
        self.assertEqual(WaitlistSignup.objects.get(email="row101@example.com").account.email, "row101@example.com")

    def test_no_waitlist_row_no_pro(self):
        self.assertFalse(self.signup_and_verify("new@example.com")["pro"])

    @override_settings(**FB)
    def test_google_signup_with_row_37_gets_pro(self):
        with mock.patch.object(google, "_decode", return_value=claims(email="row37@example.com")):
            res = self.post("/api/auth/google/", id_token="t", role="student", grade="11th", agree=True,
                            birth_month=3, birth_year=YEAR - 16)
        self.assertEqual(res.status_code, 201)
        self.assertTrue(res.json()["user"]["pro"])

    def test_existing_verified_account_gets_it_at_login(self):
        u = User.objects.create_user("row12@example.com", "row12@example.com", STRONG)
        Profile.objects.create(user=u, role="student", email_verified=True)
        self.assertFalse(has_pro(u))
        res = self.post("/api/auth/login/", email="row12@example.com", password=STRONG, remember=True)
        self.assertTrue(res.json()["user"]["pro"])

    def test_unverified_login_gets_nothing(self):
        u = User.objects.create_user("row12@example.com", "row12@example.com", STRONG)
        Profile.objects.create(user=u, role="student", email_verified=False)
        self.post("/api/auth/login/", email="row12@example.com", password=STRONG, remember=True)
        u.profile.refresh_from_db()
        self.assertFalse(u.profile.founding_100)
        self.assertIsNone(WaitlistSignup.objects.get(email="row12@example.com").account)

    def test_one_row_grants_one_account(self):
        first = User.objects.create_user("row3@example.com", "row3@example.com", STRONG)
        Profile.objects.create(user=first, role="student", email_verified=True)
        self.post("/api/auth/login/", email="row3@example.com", password=STRONG, remember=True)
        # The first account moves to another address; a second account then verifies row #3's email.
        User.objects.filter(pk=first.pk).update(email="moved@example.com", username="moved@example.com")
        second = self.signup_and_verify("row3@example.com", self.client_())
        self.assertFalse(second["pro"])
        first.profile.refresh_from_db()
        self.assertTrue(first.profile.founding_100)  # kept for good

    def test_match_failure_never_breaks_login(self):
        u = User.objects.create_user("row12@example.com", "row12@example.com", STRONG)
        Profile.objects.create(user=u, role="student", email_verified=True)
        with mock.patch("waitlist.models.WaitlistSignup.objects.select_for_update", side_effect=RuntimeError("x")), \
                self.assertLogs("accounts.entitlements", "WARNING"):
            res = self.post("/api/auth/login/", email="row12@example.com", password=STRONG, remember=True)
        self.assertEqual(res.status_code, 200)
