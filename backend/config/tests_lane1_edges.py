"""#38 (IsStudent) and #42 (Actillion invite redirect) edges not covered by their own tests."""
from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.models import Profile

User = get_user_model()
STUDENT_ONLY = ["/api/learning/summary/", "/api/knowledge/state/", "/api/family/parents/"]


class StudentOnlyAreaTests(TestCase):
    def user(self, email, role=None):
        u = User.objects.create_user(email, email, "Secret-pass-77")
        if role:
            Profile.objects.create(user=u, role=role, email_verified=True)
        return u

    def test_no_profile_and_parent_accounts_are_refused_with_a_403(self):
        for u in (self.user("admin@aptora.test"), self.user("p@example.com", "parent"),
                  User.objects.create_superuser("root@aptora.test", "root@aptora.test", "Secret-pass-77")):
            self.client.force_login(u)
            for url in STUDENT_ONLY:
                r = self.client.get(url)
                self.assertEqual(r.status_code, 403, (u.email, url))

    def test_a_student_gets_in(self):
        self.client.force_login(self.user("s@example.com", "student"))
        for url in STUDENT_ONLY:
            self.assertNotIn(self.client.get(url).status_code, (401, 403, 500), url)


class InviteRedirectEdgeTests(TestCase):
    def go(self, path):
        r = self.client.get(path)
        return r.status_code, r.get("Location"), r.cookies.get("actillion_via")

    def test_one_hop_with_or_without_the_slash(self):
        for path in ("/actillion/f/AB12/", "/actillion/f/AB12"):
            status, loc, cookie = self.go(path)
            self.assertEqual((status, loc), (302, "/actillion?from=AB12"), path)
            self.assertEqual(cookie.value, "AB12")

    def test_codes_that_are_too_long_or_not_alphanumeric_get_no_from_and_no_cookie(self):
        for code in ("A" * 17, "ab-cd", "ab%20cd", "ab.cd"):
            status, loc, cookie = self.go(f"/actillion/f/{code}")
            self.assertEqual((status, loc), (302, "/actillion"), code)
            self.assertIsNone(cookie, code)

    def test_non_ascii_letters_never_reach_the_redirect_raw(self):
        # str.isalnum() is true for "é" and "٣"; whatever the rule, the Location header must stay ASCII.
        for code in ("caf%C3%A9", "%D9%A3%D9%A3"):
            status, loc, _ = self.go(f"/actillion/f/{code}")
            self.assertEqual(status, 302, code)
            loc.encode("ascii")
            self.assertTrue(loc.startswith("/actillion"), loc)
