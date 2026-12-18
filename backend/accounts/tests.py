import re
from datetime import date

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from .models import EmailCode

User = get_user_model()
STRONG = "Correct-Horse-42"


class AuthFlowTests(TestCase):
    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")  # Sets the csrftoken cookie, like the front end does.

    def post(self, url, **data):
        token = self.c.cookies["csrftoken"].value
        return self.c.post(url, data, format="json", HTTP_X_CSRFTOKEN=token)

    def signup(self, **over):
        data = dict(role="student", first_name="Jordan", email="Jordan@Example.com", password=STRONG, grade="11th", agree=True,
                    birth_month=3, birth_year=date.today().year - 16)
        data.update(over)
        return self.post("/api/auth/signup/", **data)

    def code_from_mail(self):
        return re.search(r"\b(\d{6})\b", mail.outbox[-1].subject).group(1)

    def test_csrf_is_required_even_when_logged_out(self):
        res = self.c.post("/api/auth/login/", {"email": "a@b.co", "password": "x"}, format="json")
        self.assertEqual(res.status_code, 403)

    def test_signup_logs_in_and_emails_a_code(self):
        res = self.signup()
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["user"]["email"], "jordan@example.com")
        self.assertFalse(res.json()["user"]["email_verified"])
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.c.get("/api/auth/me/").json()["user"]["first_name"], "Jordan")

    def test_signup_validation(self):
        res = self.signup(password="short", grade="", agree=False)
        self.assertEqual(res.status_code, 400)
        self.assertIn("agree", res.json())
        self.signup()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")
        dup = self.signup(email="jordan@example.com")
        self.assertIn("already exists", dup.json()["email"][0])

    def test_student_needs_grade_parent_does_not(self):
        self.assertIn("grade", self.signup(grade="").json())
        parent = self.signup(role="parent", grade="", email="p@example.com")
        self.assertEqual(parent.status_code, 201)
        self.assertEqual(parent.json()["user"]["role"], "parent")

    def test_verify_code(self):
        self.signup()
        code = self.code_from_mail()
        wrong = "000000" if code != "000000" else "111111"
        self.assertEqual(self.post("/api/auth/verify/", code=wrong).status_code, 400)
        res = self.post("/api/auth/verify/", code=code)
        self.assertTrue(res.json()["user"]["email_verified"])

    def test_code_locks_after_too_many_attempts(self):
        self.signup()
        code = self.code_from_mail()
        wrong = "000000" if code != "000000" else "111111"
        for _ in range(5):
            self.post("/api/auth/verify/", code=wrong)
        self.assertEqual(self.post("/api/auth/verify/", code=code).status_code, 400)
        self.post("/api/auth/verify/resend/")
        self.assertEqual(self.post("/api/auth/verify/", code=self.code_from_mail()).status_code, 200)

    def test_login_logout(self):
        self.signup()
        self.post("/api/auth/logout/")
        self.assertIsNone(self.c.get("/api/auth/me/").json()["user"])
        bad = self.post("/api/auth/login/", email="jordan@example.com", password="nope")
        self.assertEqual(bad.status_code, 400)
        ok = self.post("/api/auth/login/", email="JORDAN@example.com", password=STRONG)
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(self.c.get("/api/auth/me/").json()["user"]["email"], "jordan@example.com")

    def test_password_reset(self):
        self.signup()
        self.post("/api/auth/logout/")
        mail.outbox.clear()
        self.assertEqual(self.post("/api/auth/password/forgot/", email="nobody@example.com").json(), {"ok": True})
        self.assertEqual(len(mail.outbox), 0)
        self.post("/api/auth/password/forgot/", email="jordan@example.com")
        uid, token = re.search(r"uid=([^&\s]+)&token=([^\s]+)", mail.outbox[-1].body).groups()
        self.assertEqual(self.post("/api/auth/password/reset/check/", uid=uid, token=token).json(), {"email": "jordan@example.com"})
        self.assertEqual(self.post("/api/auth/password/reset/", uid=uid, token=token, password="New-Secret-77").status_code, 200)
        # The link is single-use.
        self.assertEqual(self.post("/api/auth/password/reset/", uid=uid, token=token, password="Other-Secret-88").status_code, 400)
        self.assertEqual(self.post("/api/auth/login/", email="jordan@example.com", password="New-Secret-77").status_code, 200)

    def test_only_a_hash_of_the_code_is_stored(self):
        self.signup()
        code = self.code_from_mail()
        self.assertNotIn(code, EmailCode.objects.get(used=False).code_hash)
