"""A1 edge cases: malformed and very long UTM values, and signing up again from a new source."""
import math
from datetime import date

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import RequestFactory, TestCase
from rest_framework.test import APIClient

from waitlist.models import WaitlistSignup

from . import attribution
from .models import SignupSource
from .test_attribution import LANDING, STRONG, cookie_value

User = get_user_model()
BLANK = {f: "" for f in attribution.FIELDS}
UTM = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"]


class MalformedUtmTests(TestCase):
    def test_non_text_values_are_blank(self):
        for bad in ({"a": 1}, ["tiktok"], 1.5, math.nan, math.inf, None, True, False, b"tiktok", object()):
            out = attribution.clean({name: bad for name in attribution.FIELDS})
            self.assertEqual(out, BLANK, repr(bad))

    def test_integers_become_text_and_negative_numbers_are_kept_as_text(self):
        out = attribution.clean({"ep": 4, "utm_content": -12, "utm_term": 0})
        self.assertEqual((out["ep"], out["utm_content"], out["utm_term"]), ("4", "-12", "0"))

    def test_whitespace_or_control_only_values_are_blank(self):
        for bad in ("   ", "\t\n\r", "\x00\x01\x7f", "​‏﻿", " ‮ "):
            self.assertEqual(attribution.clean({"utm_source": bad})["utm_source"], "", repr(bad))

    def test_markup_and_quotes_are_stored_as_plain_text(self):
        """Nothing is interpreted: odd text is kept as text (escaped wherever it is shown)."""
        for value in ("<script>alert(1)</script>", "'; DROP TABLE x; --", '"quoted"', "=HYPERLINK(1)", "tik tok", "TikTok"):
            self.assertEqual(attribution.clean({"utm_campaign": value})["utm_campaign"], value)

    def test_unicode_is_kept(self):
        out = attribution.clean({"utm_campaign": "école-🎉-数学", "series": "ñ"})
        self.assertEqual((out["utm_campaign"], out["series"]), ("école-🎉-数学", "ñ"))

    def test_email_like_values_anywhere_in_a_field_are_dropped(self):
        for bad in ("hi sam@example.com", "SAM@EXAMPLE.COM", "x+tag@sub.school.edu", "a@b.io-campaign"):
            self.assertEqual(attribution.clean({"utm_content": bad})["utm_content"], "", bad)
        for ok in ("@aptora", "follow@", "a@b", "launch@2027"):
            self.assertEqual(attribution.clean({"utm_content": ok})["utm_content"], ok, ok)

    def test_cookie_with_wrong_shapes_is_blank(self):
        req = RequestFactory().get("/")
        for raw in (cookie_value(None), cookie_value(5), cookie_value({"utm_source": {"nested": "x"}}),
                    "%ZZ%7B", cookie_value(LANDING)[:-3]):
            req.COOKIES[attribution.COOKIE] = raw
            self.assertEqual(attribution.from_cookie(req)["utm_source"], "", raw[:30])


class LongValueTests(TestCase):
    def test_every_cap_matches_both_models(self):
        for name, size in attribution.MAX_LEN.items():
            self.assertEqual(SignupSource._meta.get_field(name).max_length, size, name)
            waitlist_name = "referred_by_code" if name == "ref" else name
            self.assertEqual(WaitlistSignup._meta.get_field(waitlist_name).max_length, size, name)

    def test_exact_cap_is_kept_and_one_more_is_cut(self):
        for name in UTM + ["ref", "series", "ep"]:
            size = attribution.MAX_LEN[name]
            self.assertEqual(attribution.clean({name: "x" * size})[name], "x" * size, name)
            self.assertEqual(attribution.clean({name: "x" * (size + 1)})[name], "x" * size, name)

    def test_a_cut_that_ends_on_a_space_is_trimmed(self):
        value = "x" * 99 + " tail"
        self.assertEqual(attribution.clean({"utm_source": value})["utm_source"], "x" * 99)

    def test_an_email_past_the_cap_still_drops_the_value(self):
        """The email check runs on the whole value, before the cap, so a cut can't hide half an address."""
        self.assertEqual(attribution.clean({"utm_term": "x" * 200 + " sam@example.com"})["utm_term"], "")

    def test_emoji_at_the_cut_never_leaves_half_a_character(self):
        out = attribution.clean({"ep": "🎉" * 40})
        self.assertEqual(out["ep"], "🎉" * 16)
        out["ep"].encode("utf-8")

    def test_long_referrer_and_path_are_cut_after_the_query_is_dropped(self):
        out = attribution.clean({"referrer": "https://example.com/" + "a" * 3000 + "?q=" + "b" * 50,
                                 "landing_path": "/" + "p" * 3000 + "?email=x"})
        self.assertEqual(len(out["referrer"]), attribution.MAX_LEN["referrer"])
        self.assertTrue(out["referrer"].startswith("https://example.com/aaa"))
        self.assertEqual(len(out["landing_path"]), attribution.MAX_LEN["landing_path"])
        self.assertNotIn("?", out["referrer"] + out["landing_path"])

    def test_cookie_length_limit_is_exact(self):
        req = RequestFactory().get("/")
        base = cookie_value({"utm_source": "tiktok", "utm_term": ""})
        pad = attribution.COOKIE_MAX_CHARS - len(base)
        at_limit = cookie_value({"utm_source": "tiktok", "utm_term": "t" * pad})
        self.assertEqual(len(at_limit), attribution.COOKIE_MAX_CHARS)
        req.COOKIES[attribution.COOKIE] = at_limit
        self.assertEqual(attribution.from_cookie(req)["utm_source"], "tiktok")
        req.COOKIES[attribution.COOKIE] = cookie_value({"utm_source": "tiktok", "utm_term": "t" * (pad + 1)})
        self.assertEqual(attribution.from_cookie(req)["utm_source"], "")


class Signups(TestCase):
    def setUp(self):
        cache.clear()
        self.c = APIClient(enforce_csrf_checks=True)
        self.c.get("/api/auth/me/")

    def signup(self, email="jordan@example.com"):
        data = dict(role="student", first_name="Jordan", email=email, password=STRONG, grade="11th", agree=True,
                    birth_month=3, birth_year=date.today().year - 16)
        return self.c.post("/api/auth/signup/", data, format="json", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)


class LongAndMalformedSignupTests(Signups):
    def test_malformed_cookie_values_still_sign_up_with_blanks(self):
        self.c.cookies[attribution.COOKIE] = cookie_value({"utm_source": ["x"], "utm_medium": {"a": 1}, "ep": 1.5,
                                                          "referrer": "javascript:alert(1)", "landing_path": "//evil"})
        self.assertEqual(self.signup().status_code, 201)
        src = SignupSource.objects.get()
        self.assertEqual({f: getattr(src, f) for f in attribution.FIELDS}, BLANK)
        self.assertEqual(attribution.source_for(src.user), "direct")

    def test_every_field_at_its_longest_is_stored_whole(self):
        longest = {name: "x" * size for name, size in attribution.MAX_LEN.items()}
        longest["landing_path"] = "/" + "p" * (attribution.MAX_LEN["landing_path"] - 1)
        longest["referrer"] = "https://example.com/" + "r" * (attribution.MAX_LEN["referrer"] - 20)
        self.c.cookies[attribution.COOKIE] = cookie_value(longest)
        self.assertEqual(self.signup().status_code, 201)
        src = SignupSource.objects.get()
        self.assertEqual({f: getattr(src, f) for f in attribution.FIELDS}, longest)


class RepeatSignupSourceTests(Signups):
    def test_a_second_signup_with_the_same_email_keeps_the_first_source(self):
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.assertEqual(self.signup().status_code, 201)
        self.c.post("/api/auth/logout/", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)
        self.c.get("/api/auth/me/")
        self.c.cookies[attribution.COOKIE] = cookie_value({"utm_source": "youtube", "series": "a-or-b"})
        self.assertNotEqual(self.signup().status_code, 201)
        self.assertEqual(SignupSource.objects.count(), 1)
        self.assertEqual((SignupSource.objects.get().utm_source, SignupSource.objects.get().series), ("tiktok", "beat-ace"))

    def test_recording_twice_for_one_user_keeps_the_first_and_does_not_raise(self):
        user = User.objects.create_user("sam@example.com", "sam@example.com", STRONG)
        req = RequestFactory().get("/")
        req.COOKIES[attribution.COOKIE] = cookie_value(LANDING)
        first = attribution.record_signup_source(user, req)
        req.COOKIES[attribution.COOKIE] = cookie_value({"utm_source": "youtube"})
        with self.assertLogs("accounts.attribution", "WARNING") as logs:
            self.assertIsNone(attribution.record_signup_source(user, req))
        self.assertIn("IntegrityError", logs.output[0])
        self.assertEqual(SignupSource.objects.get(user=user).pk, first.pk)
        self.assertEqual(SignupSource.objects.get(user=user).utm_source, "tiktok")

    def test_two_accounts_from_the_same_browser_each_get_the_cookie_source(self):
        """The first-touch cookie belongs to the browser, so a sibling signing up on it shares the source."""
        self.c.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.assertEqual(self.signup().status_code, 201)
        self.c.post("/api/auth/logout/", HTTP_X_CSRFTOKEN=self.c.cookies["csrftoken"].value)
        self.c.get("/api/auth/me/")
        self.assertEqual(self.signup("riley@example.com").status_code, 201)
        self.assertEqual(sorted(SignupSource.objects.values_list("utm_source", flat=True)), ["tiktok", "tiktok"])

    def test_source_for_labels_in_order(self):
        user = User.objects.create_user("lee@example.com", "lee@example.com", STRONG)
        src = SignupSource.objects.create(user=user, utm_source="tiktok", ref="MSRIVERA", referrer="https://www.google.com/")
        self.assertEqual(attribution.source_for(user), "tiktok")
        SignupSource.objects.filter(pk=src.pk).update(utm_source="")
        self.assertEqual(attribution.source_for(user), "referral")
        SignupSource.objects.filter(pk=src.pk).update(ref="")
        self.assertEqual(attribution.source_for(user), "www.google.com")
        SignupSource.objects.filter(pk=src.pk).update(referrer="https://[::1]/x")
        self.assertEqual(attribution.source_for(user), "::1")
        SignupSource.objects.filter(pk=src.pk).update(referrer="")
        self.assertEqual(attribution.source_for(user), "direct")
        self.assertEqual(attribution.source_for(None), "")
        self.assertEqual(attribution.source_for(User(email="unsaved@example.com")), "")


class WaitlistMalformedTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def join(self, email="pat@example.com", **extra):
        return self.client.post("/api/waitlist/", {"email": email, "first_name": "Pat", **extra}, format="json")

    def test_malformed_and_long_utms_never_cost_a_signup(self):
        res = self.join(utm_source=["x"], utm_medium={"a": 1}, utm_campaign="c" * 5000, utm_term="t@example.com", ep=True)
        self.assertEqual(res.status_code, 200, res.content)  # new and repeat joins look the same
        row = WaitlistSignup.objects.get()
        self.assertEqual((row.utm_source, row.utm_medium, len(row.utm_campaign), row.utm_term, row.ep), ("", "", 100, "", ""))

    def test_a_blank_body_falls_back_to_the_cookie_but_a_partial_body_does_not_mix(self):
        self.client.cookies[attribution.COOKIE] = cookie_value(LANDING)
        self.assertEqual(self.join(utm_source="  ").status_code, 200)
        self.assertEqual(WaitlistSignup.objects.get().utm_source, "tiktok")
        self.assertEqual(self.join("sky@example.com", utm_campaign="spring").status_code, 200)
        row = WaitlistSignup.objects.get(email="sky@example.com")
        self.assertEqual((row.utm_campaign, row.utm_source), ("spring", ""))

    def test_a_repeat_join_from_a_new_source_keeps_the_first(self):
        self.assertEqual(self.join(utm_source="tiktok", series="beat-ace").status_code, 200)
        self.join(utm_source="youtube", series="a-or-b", referred_by_code="NEWCODE")
        row = WaitlistSignup.objects.get()
        self.assertEqual((row.utm_source, row.series, row.referred_by_code), ("tiktok", "beat-ace", ""))
        self.assertEqual(WaitlistSignup.objects.count(), 1)
