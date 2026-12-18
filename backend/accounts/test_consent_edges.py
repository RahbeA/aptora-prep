"""A2 edge cases: the under-13 line on the exact days around a 13th birthday, and a deactivated user signing in."""
import datetime
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APIClient

from .consent import may_be_under_13
from .models import Profile
from .test_consent import STRONG

User = get_user_model()
ET = timezone.get_default_timezone()


def at(y, m, d, hh=12, mm=0):
    return datetime.datetime(y, m, d, hh, mm, tzinfo=ET)


class BirthdayBoundaryTests(TestCase):
    """With only a month, the birthday is taken as the month's last day: let in from the 1st of the next month."""

    def test_last_day_of_the_13th_birthday_month_and_the_next_day(self):
        self.assertTrue(may_be_under_13(1, 2014, datetime.date(2027, 1, 1)))
        self.assertTrue(may_be_under_13(1, 2014, datetime.date(2027, 1, 31)))
        self.assertFalse(may_be_under_13(1, 2014, datetime.date(2027, 2, 1)))

    def test_across_new_year(self):
        self.assertTrue(may_be_under_13(12, 2013, datetime.date(2026, 12, 31)))
        self.assertFalse(may_be_under_13(12, 2013, datetime.date(2027, 1, 1)))

    def test_february_and_leap_years(self):
        self.assertTrue(may_be_under_13(2, 2015, datetime.date(2028, 2, 29)))  # leap day, still the birthday month
        self.assertFalse(may_be_under_13(2, 2015, datetime.date(2028, 3, 1)))

    def test_very_old_and_this_month(self):
        self.assertFalse(may_be_under_13(1, 1907, datetime.date(2027, 1, 15)))
        self.assertTrue(may_be_under_13(1, 2027, datetime.date(2027, 1, 15)))


class SignupOnTheBoundaryTests(TestCase):
    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def signup(self, now, month, year, email="kid@example.com"):
        with mock.patch("django.utils.timezone.now", return_value=now):
            return self.c.post("/api/auth/signup/", dict(role="student", first_name="Kid", email=email, password=STRONG,
                                                         grade="9th", agree=True, birth_month=month, birth_year=year),
                               format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)

    def test_blocked_on_the_last_evening_of_the_month_let_in_just_after_midnight_eastern(self):
        r = self.signup(at(2027, 1, 31, 23, 59), 1, 2014)
        self.assertEqual((r.status_code, r.json().get("code")), (400, "under_13"))
        self.assertFalse(User.objects.exists())
        # 00:01 on Feb 1 in New York is still Jan 31 in some US time zones; the server's local date decides.
        r = self.signup(at(2027, 2, 1, 0, 1), 1, 2014)
        self.assertEqual(r.status_code, 201, r.content)

    def test_birth_year_limits(self):
        now = at(2027, 6, 1)
        self.assertEqual(self.signup(now, 1, 2027 - 120, "old@example.com").status_code, 201)
        r = self.signup(now, 1, 2027 - 121, "older@example.com")
        self.assertEqual(r.status_code, 400)
        self.assertNotEqual(r.json().get("code"), "under_13")

    def test_a_future_month_is_a_date_error_not_the_under_13_message(self):
        r = self.signup(at(2027, 6, 1), 7, 2027)
        self.assertEqual(r.status_code, 400)
        self.assertNotEqual(r.json().get("code"), "under_13")
        self.assertFalse(User.objects.exists())


class DeactivatedLoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("closed@example.com", "closed@example.com", STRONG)
        Profile.objects.create(user=self.user, role="student", grade="11th", email_verified=True)
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def post(self, url, **data):
        return self.c.post(url, data, format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)

    def deactivate(self):
        User.objects.filter(pk=self.user.pk).update(is_active=False)

    def test_right_and_wrong_password_look_the_same(self):
        self.deactivate()
        right = self.post("/api/auth/login/", email="closed@example.com", password=STRONG, remember=True)
        wrong = self.post("/api/auth/login/", email="closed@example.com", password="Wrong-pass-99", remember=True)
        nobody = self.post("/api/auth/login/", email="nobody@example.com", password=STRONG, remember=True)
        self.assertEqual(right.status_code, 400)
        self.assertEqual(right.json(), wrong.json())
        self.assertEqual(right.json(), nobody.json())
        self.assertIsNone(self.c.get("/api/auth/me/").json()["user"])

    def test_email_case_does_not_get_around_it(self):
        self.deactivate()
        r = self.post("/api/auth/login/", email="  CLOSED@Example.com ", password=STRONG, remember=True)
        self.assertEqual(r.status_code, 400)

    def test_an_open_session_ends_when_the_account_is_closed(self):
        self.assertEqual(self.post("/api/auth/login/", email="closed@example.com", password=STRONG, remember=True).status_code, 200)
        self.assertIsNotNone(self.c.get("/api/auth/me/").json()["user"])
        self.deactivate()
        self.assertIsNone(self.c.get("/api/auth/me/").json()["user"])
        self.assertIn(self.c.get("/api/auth/export/").status_code, (401, 403))

    def test_no_reset_email_and_an_old_reset_link_does_not_reopen_it(self):
        token = default_token_generator.make_token(self.user)
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        self.deactivate()
        mail.outbox.clear()
        self.assertEqual(self.post("/api/auth/password/forgot/", email="closed@example.com").status_code, 200)
        self.assertEqual(mail.outbox, [])
        self.post("/api/auth/password/reset/", uid=uid, token=token, password="Brand-new-pass-88")
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        r = self.post("/api/auth/login/", email="closed@example.com", password="Brand-new-pass-88", remember=True)
        self.assertEqual(r.status_code, 400)

    def test_reactivated_account_can_sign_in_again(self):
        self.deactivate()
        User.objects.filter(pk=self.user.pk).update(is_active=True)
        self.assertEqual(self.post("/api/auth/login/", email="closed@example.com", password=STRONG, remember=True).status_code, 200)


class UnderThirteenClosureSessionTests(TestCase):
    """#66: the under-13 answer signs the account out everywhere, and only that account."""

    def login(self, email):
        c = APIClient()
        r = c.post("/api/auth/login/", {"email": email, "password": STRONG, "remember": True}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        return c

    def setUp(self):
        cache.clear()
        for email in ("kid@example.com", "bystander@example.com"):
            u = User.objects.create_user(email, email, STRONG, first_name="K")
            Profile.objects.create(user=u, role="student", grade="11th", email_verified=True)
        self.kid = User.objects.get(email="kid@example.com")

    def test_three_devices_all_signed_out_and_another_account_untouched(self):
        from django.contrib.sessions.models import Session

        devices = [self.login("kid@example.com") for _ in range(3)]
        bystander = self.login("bystander@example.com")
        year = datetime.date.today().year
        r = devices[0].post("/api/auth/details/", {"birth_month": 2, "birth_year": year - 12, "agree": True}, format="json")
        self.assertEqual((r.status_code, r.json()["code"]), (403, "under_13_closed"))
        for c in devices:
            self.assertIsNone(c.get("/api/auth/me/").json()["user"])
        self.assertIsNotNone(bystander.get("/api/auth/me/").json()["user"])
        owners = [s.get_decoded().get("_auth_user_id") for s in Session.objects.all()]
        self.assertNotIn(str(self.kid.pk), owners)
        self.assertIn(str(User.objects.get(email="bystander@example.com").pk), owners)
        # And it can't simply sign back in.
        again = APIClient().post("/api/auth/login/", {"email": "kid@example.com", "password": STRONG}, format="json")
        self.assertNotEqual(again.status_code, 200)
        self.kid.refresh_from_db()
        self.assertFalse(self.kid.is_active)
