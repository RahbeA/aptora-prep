import datetime
import time
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from . import google
from .models import GoogleIdentity, Profile

User = get_user_model()
FB = dict(FIREBASE_PROJECT_ID="aptora-test", FIREBASE_API_KEY="k", FIREBASE_AUTH_DOMAIN="aptora-test.firebaseapp.com", FIREBASE_APP_ID="a")


def claims(uid="g-1", email="kim@gmail.com", name="Kim Lee", provider="google.com", verified=True):
    return {"sub": uid, "email": email, "email_verified": verified, "name": name, "firebase": {"sign_in_provider": provider}}


def make_key():
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(1).not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=1)).sign(key, hashes.SHA256()))
    pem_key = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    return pem_key, cert.public_bytes(serialization.Encoding.PEM).decode()


@override_settings(**FB)
class VerifyTokenTests(TestCase):
    """Exercises the real signature/audience/issuer checks with a locally generated key."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pem, cls.cert = make_key()

    def token(self, **over):
        from google.auth import crypt, jwt

        now = int(time.time())
        payload = {**claims(), "iss": "https://securetoken.google.com/aptora-test", "aud": "aptora-test",
                   "iat": now, "exp": now + 3600, "auth_time": now}
        payload.update(over)
        return jwt.encode(crypt.RSASigner.from_string(self.pem, key_id="kid1"), payload).decode()

    def verify(self, token):
        with mock.patch("google.oauth2.id_token._fetch_certs", return_value={"kid1": self.cert}):
            return google.verify(token)

    def test_valid_token(self):
        self.assertEqual(self.verify(self.token()), {"uid": "g-1", "email": "kim@gmail.com", "name": "Kim Lee"})

    def test_rejects_bad_tokens(self):
        bad = [
            self.token(aud="someone-else"),
            self.token(iss="https://securetoken.google.com/someone-else"),
            self.token(exp=int(time.time()) - 600, iat=int(time.time()) - 4000),
            self.token(email_verified=False),
            self.token(firebase={"sign_in_provider": "password"}),
            self.token(auth_time=int(time.time()) + 3600),
            self.token(sub=""),
            self.token()[:-4] + "AAAA",
            "not-a-token",
        ]
        for t in bad:
            with self.assertRaises(google.InvalidToken):
                self.verify(t)


@override_settings(**FB)
class GoogleFlowTests(TestCase):
    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def post(self, url, **data):
        return self.c.post(url, data, format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)

    def google(self, c=None, **data):
        if "role" in data:
            data = {"birth_month": 3, "birth_year": datetime.date.today().year - 16, **data}
        with mock.patch.object(google, "_decode", return_value=c or claims()):
            return self.post("/api/auth/google/", id_token="t", **data)

    def test_providers_endpoint(self):
        self.assertEqual(self.c.get("/api/auth/providers/").json()["google"]["projectId"], "aptora-test")
        with override_settings(FIREBASE_PROJECT_ID=""):
            self.assertIsNone(self.c.get("/api/auth/providers/").json()["google"])

    def test_new_user_picks_role_then_is_created_verified(self):
        res = self.google()
        self.assertEqual(res.json(), {"needs_profile": True, "email": "kim@gmail.com", "first_name": "Kim"})
        self.assertFalse(User.objects.exists())
        self.assertEqual(self.google(role="student", agree=True).status_code, 400)  # no grade
        res = self.google(role="student", grade="11th", agree=True)
        self.assertEqual(res.status_code, 201)
        u = res.json()["user"]
        self.assertTrue(u["email_verified"])
        self.assertFalse(u["has_password"])
        self.assertTrue(u["google"])
        self.assertEqual(u["first_name"], "Kim")
        self.assertEqual(self.c.get("/api/auth/me/").json()["user"]["email"], "kim@gmail.com")

    def test_returning_user_signs_in_by_uid_even_after_email_change(self):
        self.google(role="parent", agree=True)
        User.objects.filter(email="kim@gmail.com").update(email="kim@new.com", username="kim@new.com")
        self.post("/api/auth/logout/")
        res = self.google()
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["user"]["email"], "kim@new.com")

    def test_links_existing_verified_account_and_keeps_password(self):
        u = User.objects.create_user("kim@gmail.com", "kim@gmail.com", "Correct-Horse-42")
        Profile.objects.create(user=u, role="student", grade="10th", email_verified=True)
        res = self.google()
        self.assertEqual(res.status_code, 200)
        u.refresh_from_db()
        self.assertTrue(u.check_password("Correct-Horse-42"))
        self.assertEqual(GoogleIdentity.objects.get().user, u)

    def test_linking_unverified_account_drops_unproven_password(self):
        u = User.objects.create_user("kim@gmail.com", "kim@gmail.com", "Correct-Horse-42")
        Profile.objects.create(user=u, role="student", grade="10th", email_verified=False)
        self.assertEqual(self.google().status_code, 200)
        u.refresh_from_db()
        self.assertFalse(u.has_usable_password())
        self.assertTrue(u.profile.email_verified)

    def test_second_google_account_cannot_take_over(self):
        self.google(role="parent", agree=True)
        self.post("/api/auth/logout/")
        res = self.google(claims(uid="g-2"))
        self.assertEqual(res.status_code, 409)

    def test_rejects_bad_token_inactive_and_admin(self):
        with mock.patch.object(google, "_decode", side_effect=google.InvalidToken("bad")):
            self.assertEqual(self.post("/api/auth/google/", id_token="t").status_code, 400)
        u = User.objects.create_user("kim@gmail.com", "kim@gmail.com", "x", is_active=False)
        self.assertEqual(self.google().status_code, 400)
        u.is_active = True
        u.save()
        from ops.models import AdminAccount

        AdminAccount.objects.create(user=u)
        self.assertEqual(self.google().status_code, 403)

    def test_signups_paused(self):
        from ops.models import SiteConfig, config

        cfg = SiteConfig.objects.get_or_create(pk=1)[0]
        cfg.signups_open = False
        cfg.save()
        cache.clear()
        self.assertFalse(config().signups_open)
        self.assertEqual(self.google().status_code, 403)

    def test_google_only_user_sets_password_and_deletes_by_email(self):
        self.google(role="student", grade="9th", agree=True)
        res = self.post("/api/auth/account/", email="other@x.com")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(self.post("/api/auth/google/unlink/").status_code, 400)
        self.assertEqual(self.post("/api/auth/account/delete/", confirm="wrong@x.com").status_code, 400)
        res = self.post("/api/auth/password/change/", new="Correct-Horse-42")
        self.assertEqual(res.status_code, 200, res.content)
        self.assertTrue(self.c.get("/api/auth/me/").json()["user"]["has_password"])
        res = self.post("/api/auth/google/unlink/")
        self.assertFalse(res.json()["user"]["google"])
        self.assertEqual(self.post("/api/auth/account/delete/", password="Correct-Horse-42").status_code, 200)

    def test_unconfigured_returns_404(self):
        with override_settings(FIREBASE_PROJECT_ID=""):
            self.assertEqual(self.post("/api/auth/google/", id_token="t").status_code, 404)
        with override_settings(FIREBASE_APP_ID=""):
            self.assertIsNone(self.c.get("/api/auth/providers/").json()["google"])
            self.assertEqual(self.post("/api/auth/google/", id_token="t").status_code, 404)

    def test_csrf_required_and_session_rotates(self):
        bare = APIClient(enforce_csrf_checks=True)
        r = bare.post("/api/auth/google/", {"id_token": "t"}, format="json")
        self.assertEqual(r.status_code, 403)
        self.c.session.save()
        before = self.c.session.session_key
        res = self.google(role="parent", agree=True)
        self.assertEqual(res.status_code, 201)
        self.assertNotEqual(before, self.c.session.session_key)

    def test_signed_in_user_links_a_google_account(self):
        u = User.objects.create_user("pat@school.org", "pat@school.org", "Correct-Horse-42")
        Profile.objects.create(user=u, role="student", grade="10th", email_verified=True)
        self.c.force_login(u)
        with mock.patch.object(google, "_decode", return_value=claims(uid="g-9", email="pat.personal@gmail.com")):
            res = self.post("/api/auth/google/link/", id_token="t")
        self.assertTrue(res.json()["user"]["google"])
        self.c.logout()
        self.c.get("/api/auth/me/")
        res = self.google(claims(uid="g-9", email="pat.personal@gmail.com"))
        self.assertEqual(res.json()["user"]["email"], "pat@school.org")
