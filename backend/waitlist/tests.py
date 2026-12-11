from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from .admin import spreadsheet_safe
from .importer import import_signups
from .models import WaitlistSignup

URL = "/api/waitlist/"


class WaitlistTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True)

    def post(self, **data):
        return self.client.post(URL, data, format="json")

    def test_saves_signup_and_lowercases_email(self):
        res = self.post(first_name="Sam", email="Sam@Example.com", role="student", utm_source="tiktok")
        self.assertEqual((res.status_code, res.json()), (200, {"ok": True}))
        signup = WaitlistSignup.objects.get()
        self.assertEqual(
            (signup.email, signup.role, signup.utm_source), ("sam@example.com", "student", "tiktok")
        )

    def test_duplicate_looks_identical_and_stores_once(self):
        first = self.post(first_name="Sam", email="sam@example.com")
        second = self.post(first_name="Other", email="SAM@example.com", role="parent")
        self.assertEqual(first.json(), second.json())
        self.assertEqual(first.status_code, second.status_code)
        self.assertEqual(WaitlistSignup.objects.count(), 1)
        self.assertEqual(WaitlistSignup.objects.get().first_name, "Sam")

    def test_records_source_content(self):
        self.post(first_name="Sam", email="sam@example.com", source_content="diagnostic_math", source_score="7/10")
        signup = WaitlistSignup.objects.get()
        self.assertEqual((signup.source_content, signup.source_score), ("diagnostic_math", "7/10"))

    def test_repeat_signup_fills_blank_source_but_keeps_first(self):
        self.post(first_name="Sam", email="sam@example.com")
        self.post(first_name="Sam", email="sam@example.com", source_content="diagnostic_reading", source_score="9/10")
        self.post(first_name="Sam", email="sam@example.com", source_content="diagnostic_english", source_score="3/10")
        signup = WaitlistSignup.objects.get()
        self.assertEqual((signup.source_content, signup.source_score), ("diagnostic_reading", "9/10"))

    def test_rejects_bad_source_content(self):
        res = self.post(first_name="A", email="a@b.co", source_content="<script>")
        self.assertEqual(res.status_code, 400)

    def test_rejects_bad_input(self):
        for data in (
            {"first_name": "", "email": "a@b.co"},
            {"first_name": "A", "email": "nope"},
            {"first_name": "A"},
            {"first_name": "A", "email": "a@b.co", "role": "admin"},
        ):
            self.assertEqual(self.post(**data).status_code, 400, data)
        self.assertEqual(WaitlistSignup.objects.count(), 0)

    def test_honeypot_is_not_reported_as_success(self):
        res = self.post(first_name="Bot", email="bot@example.com", company="x")
        self.assertEqual(res.status_code, 400)
        self.assertFalse(res.json()["ok"])

    def test_read_is_not_allowed(self):
        self.assertEqual(self.client.get(URL).status_code, 405)

    def test_throttled_eventually(self):
        codes = [self.post(first_name="A", email=f"a{i}@b.co").status_code for i in range(61)]
        self.assertEqual(codes[-1], 429)

    def test_csv_cells_cannot_be_formulas(self):
        self.assertEqual(spreadsheet_safe("=1+1"), "'=1+1")
        self.assertEqual(spreadsheet_safe("Sam"), "Sam")


CSV = (
    "first_name,email,role,signup_location,utm_source,utm_medium,utm_campaign,referrer,referred_by_code,created_at\n"
    "Ana,Ana@Example.com,student,hero,instagram,social,,https://l.instagram.com/,,2026-12-03 04:15:41.972546+00:00\n"
    "'=Bad,bob@example.com,parent,waitlist_section,,,,,,2026-12-02 21:22:11+00:00\n"
    "Cy,not-an-email,,hero,,,,,,\n"
).encode()


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class ImportTests(TestCase):
    def test_imports_rows_keeps_dates_and_undoes_formula_guard(self):
        added, skipped, errors = import_signups(CSV)
        self.assertEqual((added, skipped, len(errors)), (2, 0, 1))
        ana = WaitlistSignup.objects.get(email="ana@example.com")
        self.assertEqual((ana.role, ana.utm_source, ana.created_at.day), ("student", "instagram", 3))
        self.assertEqual(WaitlistSignup.objects.get(email="bob@example.com").first_name, "=Bad")

    def test_existing_emails_are_left_alone(self):
        WaitlistSignup.objects.create(first_name="Kept", email="ana@example.com")
        added, skipped, _ = import_signups(CSV)
        self.assertEqual((added, skipped), (1, 1))
        self.assertEqual(WaitlistSignup.objects.get(email="ana@example.com").first_name, "Kept")

    def test_exported_csv_round_trips(self):
        import_signups(CSV)
        admin_user = User.objects.create_superuser("admin", "a@example.com", "pw")
        self.client.force_login(admin_user)
        res = self.client.post(
            "/admin/waitlist/waitlistsignup/",
            {"action": "export_csv", "_selected_action": list(WaitlistSignup.objects.values_list("pk", flat=True))},
        )
        WaitlistSignup.objects.all().delete()
        upload = SimpleUploadedFile("w.csv", res.content, content_type="text/csv")
        res = self.client.post("/admin/waitlist/waitlistsignup/import/", {"csv_file": upload}, follow=True)
        self.assertContains(res, "Imported 2 signups")
        self.assertEqual(WaitlistSignup.objects.get(email="bob@example.com").first_name, "=Bad")
        self.assertContains(self.client.get("/admin/waitlist/waitlistsignup/"), "Import signups from CSV")
