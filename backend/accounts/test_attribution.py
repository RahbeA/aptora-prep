import json
from datetime import date
from unittest import mock
from urllib.parse import quote

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import RequestFactory, TestCase, override_settings
from rest_framework.test import APIClient

from . import attribution, google
from .models import Profile, SignupSource
from .test_google import FB, claims

User = get_user_model()
STRONG = "Correct-Horse-42"

# What the front end stores after landing on /?utm_source=tiktok&series=beat-ace&ep=4 from TikTok.
LANDING = {
    "utm_source": "tiktok", "utm_medium": "social", "utm_campaign": "launch", "utm_content": "clip-a",
    "utm_term": "act math", "ref": "MSRIVERA", "series": "beat-ace", "ep": "4", "landing_path": "/",
    "referrer": "https://www.tiktok.com/",
}


def cookie_value(data):
    """Encoded exactly like frontend/src/lib/attribution.ts writes it."""
    return quote(json.dumps(data), safe="")


class CleanTests(TestCase):
    def test_keeps_good_values(self):
        self.assertEqual(attribution.clean(LANDING), LANDING)

    def test_missing_unknown_and_wrong_types(self):
        out = attribution.clean({"utm_source": ["x"], "ep": 4, "series": True, "email": "a@b.co", "evil": "x"})
        self.assertEqual(set(out), set(attribution.FIELDS))
        self.assertEqual((out["utm_source"], out["ep"], out["series"]), ("", "4", ""))
        self.assertEqual(attribution.clean(None), {f: "" for f in attribution.FIELDS})

    def test_caps_every_value(self):
        out = attribution.clean({f: "x" * 5000 for f in attribution.FIELDS} | {
            "landing_path": "/" + "p" * 5000, "referrer": "https://example.com/" + "r" * 5000})
        for name, size in attribution.MAX_LEN.items():
            self.assertTrue(0 < len(out[name]) <= size, name)
            self.assertLessEqual(len(out[name]), SignupSource._meta.get_field(name).max_length)

    def test_strips_control_characters(self):
        self.assertEqual(attribution.clean({"utm_source": " tik\x00tok\n"})["utm_source"], "tiktok")

    def test_drops_anything_that_looks_like_an_email(self):
        out = attribution.clean({"utm_term": "jordan@example.com", "ref": "x jo@school.org",
                                 "referrer": "https://mail.example.com/u/sam@example.com/inbox"})
        self.assertEqual((out["utm_term"], out["ref"], out["referrer"]), ("", "", ""))

    def test_referrer_and_landing_path_keep_no_query_string(self):
        out = attribution.clean({"referrer": "https://www.google.com/search?q=sam+lee#x",
                                 "landing_path": "/diagnostic/math?email=x&token=y#top"})
        self.assertEqual((out["referrer"], out["landing_path"]), ("https://www.google.com/search", "/diagnostic/math"))

    def test_rejects_odd_referrers_and_paths(self):
        for bad in ("javascript:alert(1)", "ftp://x.com/", "not a url", "https:///nohost", "http://[bad"):
            self.assertEqual(attribution.clean({"referrer": bad})["referrer"], "", bad)
        for bad in ("diagnostic", "//evil.com/x", "https://evil.com/"):
            self.assertEqual(attribution.clean({"landing_path": bad})["landing_path"], "", bad)

    def test_strips_lone_surrogates_and_invisible_characters(self):
        out = attribution.clean({"utm_source": "tik\ud83dtok", "series": "\udc00beat\u200b-\u202eace\u2069", "ep": "4\ufeff"})
        self.assertEqual((out["utm_source"], out["series"], out["ep"]), ("tiktok", "beat-ace", "4"))
        for value in out.values():
            value.encode("utf-8")  # storable by Postgres

    def test_bad_port_in_referrer_is_dropped(self):
        for bad in ("http://x.com:99999/", "http://x.com:abc/", "https://x.com:-1/"):
            self.assertEqual(attribution.clean({"referrer": bad})["referrer"], "", bad)
        self.assertEqual(attribution.clean({"referrer": "http://x.com:8080/a?q=1"})["referrer"], "http://x.com:8080/a")

    def test_drops_percent_encoded_emails(self):
        out = attribution.clean({"landing_path": "/u/sam%40gmail.com", "referrer": "https://x.com/u/sam%40gmail.com",
                                 "utm_term": "sam%40gmail.com", "ref": "%E0%A4%A"})
        self.assertEqual((out["landing_path"], out["referrer"], out["utm_term"]), ("", "", ""))
        self.assertEqual(out["ref"], "%E0%A4%A")  # undecodable text is kept, not an error

    def test_drops_multiply_encoded_emails(self):
        out = attribution.clean({"utm_term": "sam%2540gmail.com", "ref": "sam%252540gmail.com", "series": "50%25-off"})
        self.assertEqual((out["utm_term"], out["ref"], out["series"]), ("", "", "50%25-off"))

    def test_ipv6_referrer_keeps_brackets(self):
        self.assertEqual(attribution.clean({"referrer": "http://[::1]:80/a?q=1"})["referrer"], "http://[::1]:80/a")
        self.assertEqual(attribution.clean({"referrer": "https://[2001:db8::1]/x"})["referrer"], "https://[2001:db8::1]/x")

    def test_huge_number_is_dropped(self):
        self.assertEqual(attribution.clean({"ep": 10**5000})["ep"], "")

    def test_from_cookie(self):
        rf = RequestFactory()
        req = rf.get("/")
        req.COOKIES[attribution.COOKIE] = cookie_value(LANDING)
        self.assertEqual(attribution.from_cookie(req), LANDING)
        blank = {f: "" for f in attribution.FIELDS}
        for raw in ("", "not-json", quote("[1,2]"), quote('"x"'), "%7B" * 3000):
            req.COOKIES[attribution.COOKIE] = raw
            self.assertEqual(attribution.from_cookie(req), blank, raw[:20])


class AccountSignupTests(TestCase):
    """Acceptance: land on /?utm_source=tiktok&series=beat-ace&ep=4, browse, sign up: all of it is stored."""

    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def post(self, url, **data):
        return self.c.post(url, data, format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)

    def signup(self, **over):
        data = dict(role="student", first_name="Jordan", email="jordan@example.com", password=STRONG, grade="11th", agree=True,
                    birth_month=3, birth_year=date.today().year - 16)
        data.update(over)
        return self.post("/api/auth/signup/", **data)

    def test_password_signup_stores_first_touch(self):
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.assertEqual(self.signup().status_code, 201)
        src = SignupSource.objects.get(user__email="jordan@example.com")
        self.assertEqual({f: getattr(src, f) for f in attribution.FIELDS}, LANDING)
        self.assertEqual(attribution.source_for(src.user), "tiktok")

    def test_signup_without_cookie_records_direct(self):
        self.assertEqual(self.signup().status_code, 201)
        user = User.objects.get()
        self.assertEqual(SignupSource.objects.get(user=user).utm_source, "")
        self.assertEqual(attribution.source_for(user), "direct")

    def test_hostile_cookie_is_capped_not_fatal(self):
        self.c.cookies[attribution.COOKIE] = cookie_value({"utm_source": "s" * 900, "ep": "e" * 900, "utm_term": "a@b.co"})
        self.assertEqual(self.signup().status_code, 201)
        src = SignupSource.objects.get()
        self.assertEqual((len(src.utm_source), len(src.ep), src.utm_term), (100, 16, ""))

    def test_cookie_with_lone_surrogate_still_signs_up(self):
        # A JS string sliced through an emoji leaves half a surrogate pair; JSON carries it as \\ud83d.
        self.c.cookies[attribution.COOKIE] = quote('{"utm_source":"tiktok\\ud83d","series":"beat-ace"}', safe="")
        self.assertEqual(self.signup().status_code, 201)
        src = SignupSource.objects.get()
        self.assertEqual((src.utm_source, src.series), ("tiktok", "beat-ace"))

    def test_attribution_error_never_blocks_signup(self):
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        with mock.patch.object(attribution, "from_cookie", side_effect=RuntimeError("boom")), \
                self.assertLogs("accounts.attribution", "WARNING") as logs:
            self.assertEqual(self.signup().status_code, 201)
        self.assertEqual(SignupSource.objects.get().utm_source, "")
        self.assertIn("RuntimeError", logs.output[0])
        self.assertNotIn("boom", logs.output[0])

    def test_signup_source_db_error_never_blocks_signup(self):
        from django.db import DatabaseError

        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        with mock.patch.object(SignupSource.objects, "create", side_effect=DatabaseError("boom")), \
                self.assertLogs("accounts.attribution", "WARNING") as logs:
            self.assertEqual(self.signup().status_code, 201)
        self.assertTrue(User.objects.filter(email="jordan@example.com").exists())
        self.assertFalse(SignupSource.objects.exists())
        self.assertIn("DatabaseError", logs.output[0])
        self.assertNotIn("boom", logs.output[0])

    @override_settings(**FB)
    def test_google_signup_source_integrity_error_is_not_a_409(self):
        from django.db import IntegrityError

        with mock.patch.object(google, "_decode", return_value=claims()), \
                mock.patch.object(SignupSource.objects, "create", side_effect=IntegrityError("dup")):
            res = self.post("/api/auth/google/", id_token="t", role="student", grade="11th", agree=True,
                            birth_month=3, birth_year=date.today().year - 16)
        self.assertEqual(res.status_code, 201)
        self.assertTrue(User.objects.filter(email="kim@gmail.com").exists())

    def test_failed_signup_stores_nothing(self):
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.assertEqual(self.signup(password="short").status_code, 400)
        self.assertFalse(SignupSource.objects.exists())

    def test_in_data_export(self):
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.signup()
        data = self.c.get("/api/auth/export/").json()
        self.assertEqual(data["signup_source"]["series"], "beat-ace")
        self.assertEqual(data["signup_source"]["ep"], "4")

    @override_settings(**FB)
    def test_google_signup_stores_first_touch_only_on_creation(self):
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        with mock.patch.object(google, "_decode", return_value=claims()):
            self.assertEqual(self.post("/api/auth/google/", id_token="t").json()["needs_profile"], True)
            self.assertFalse(SignupSource.objects.exists())
            res = self.post("/api/auth/google/", id_token="t", role="student", grade="11th", agree=True,
                             birth_month=3, birth_year=date.today().year - 16)
        self.assertEqual(res.status_code, 201)
        src = SignupSource.objects.get(user__email="kim@gmail.com")
        self.assertEqual({f: getattr(src, f) for f in attribution.FIELDS}, LANDING)

        # Signing in again, even with a different cookie, leaves the first touch alone.
        self.post("/api/auth/logout/")
        self.c.cookies[attribution.COOKIE] = cookie_value({"utm_source": "youtube"})
        with mock.patch.object(google, "_decode", return_value=claims()):
            self.assertEqual(self.post("/api/auth/google/", id_token="t").status_code, 200)
        self.assertEqual(SignupSource.objects.get().utm_source, "tiktok")

    @override_settings(**FB)
    def test_google_linking_an_existing_account_adds_no_source(self):
        u = User.objects.create_user("kim@gmail.com", "kim@gmail.com", STRONG)
        Profile.objects.create(user=u, role="student", grade="10th", email_verified=True)
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        with mock.patch.object(google, "_decode", return_value=claims()):
            self.assertEqual(self.post("/api/auth/google/", id_token="t").status_code, 200)
        self.assertFalse(SignupSource.objects.exists())


class SourceForTests(TestCase):
    def make(self, **fields):
        user = User.objects.create_user(f"u{User.objects.count()}@example.com")
        SignupSource.objects.create(user=user, **fields)
        return user

    def test_labels(self):
        self.assertEqual(attribution.source_for(self.make(utm_source="tiktok", ref="X")), "tiktok")
        self.assertEqual(attribution.source_for(self.make(ref="MSRIVERA")), "referral")
        self.assertEqual(attribution.source_for(self.make(referrer="https://www.google.com/search")), "www.google.com")
        self.assertEqual(attribution.source_for(self.make()), "direct")
        self.assertEqual(attribution.source_for(User.objects.create_user("old@example.com")), "")
        self.assertEqual(attribution.source_for(None), "")


class AnalyticsTests(TestCase):
    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def post(self, url, **data):
        return self.c.post(url, data, format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)

    def test_signup_complete_event_carries_signup_source(self):
        from analytics.models import Event

        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.post("/api/auth/signup/", role="student", first_name="Jordan", email="jordan@example.com", password=STRONG,
                  grade="11th", agree=True, birth_month=3, birth_year=date.today().year - 16)
        e = Event.objects.get(name="signup_complete")
        self.assertEqual((e.user.email, e.role, e.signup_source, e.props), ("jordan@example.com", "student", "tiktok",
                                                                           {"method": "password", "role": "student"}))

    @override_settings(**FB)
    def test_google_signup_complete_event(self):
        from analytics.models import Event

        with mock.patch.object(google, "_decode", return_value=claims()):
            self.post("/api/auth/google/", id_token="t", role="parent", agree=True, birth_month=3, birth_year=date.today().year - 40)
            self.post("/api/auth/logout/")
            self.post("/api/auth/google/", id_token="t")  # signing in again is not a signup
        e = Event.objects.get(name="signup_complete")
        self.assertEqual((e.props, e.signup_source), ({"method": "google", "role": "parent"}, "direct"))

    def test_blocked_signup_records_nothing(self):
        from analytics.models import Event

        self.post("/api/auth/signup/", role="student", first_name="Kid", email="kid@example.com", password=STRONG,
                  grade="8th", agree=True, birth_month=12, birth_year=date.today().year - 12)
        self.assertFalse(Event.objects.exists())
