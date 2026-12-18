import datetime as dt
from unittest import mock

from django.contrib.auth.models import Permission, User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from rest_framework.test import APIClient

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


@override_settings(
    WAITLIST_NOTIFY_EMAILS=["team@example.com", "other@example.com"],
    WAITLIST_NOTIFY_SYNC=True,
    RESEND_API_KEY="test-key",
)
class NotifyTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def post(self, **extra):
        data = {"first_name": "Maya", "email": "maya@example.com", **extra}
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(URL, data, format="json")

    def test_new_signup_emails_the_team(self):
        with mock.patch("waitlist.notify.deliver") as deliver:
            response = self.post(source_content="diagnostic_math", source_score="9/10")
        self.assertEqual(response.status_code, 200)
        deliver.assert_called_once()
        subject, body, recipients = deliver.call_args.args
        html = deliver.call_args.kwargs["html"]
        self.assertEqual(recipients, ["team@example.com", "other@example.com"])
        self.assertIn("Maya", subject)
        self.assertIn("Beat Ace math", subject)
        for part in ("maya@example.com", "9/10", "Beat Ace math"):
            self.assertIn(part, body)
            self.assertIn(part, html)
        self.assertIn("/email/ace.png", html)

    def test_html_escapes_signup_fields(self):
        with mock.patch("waitlist.notify.deliver") as deliver:
            self.post(first_name="<script>x</script>")
        html = deliver.call_args.kwargs["html"]
        self.assertNotIn("<script>x", html)
        self.assertIn("&lt;script&gt;", html)

    def test_repeat_signup_sends_nothing(self):
        with mock.patch("waitlist.notify.deliver") as deliver:
            self.post()
            self.post()
        self.assertEqual(deliver.call_count, 1)

    def test_email_failure_does_not_break_signup(self):
        with mock.patch("waitlist.notify.deliver", side_effect=OSError("down")):
            response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(WaitlistSignup.objects.filter(email="maya@example.com").exists())

    def test_sends_through_resend(self):
        with mock.patch("waitlist.notify.urllib.request.urlopen") as urlopen:
            self.post()
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.resend.com/emails")
        self.assertEqual(request.headers["Authorization"], "Bearer test-key")

    @override_settings(WAITLIST_NOTIFY_EMAILS=[])
    def test_no_recipients_no_email(self):
        with mock.patch("waitlist.notify.deliver") as deliver:
            self.post()
        deliver.assert_not_called()

    def test_newlines_in_name_stay_out_of_subject(self):
        with mock.patch("waitlist.notify.deliver") as deliver:
            self.post(first_name="Bad\r\nBcc: x@example.com")
        if deliver.called:
            self.assertNotIn("\n", deliver.call_args.args[0])


HEADER = (
    "first_name,email,role,signup_location,utm_source,utm_medium,utm_campaign,referrer,referred_by_code,"
    "source_content,source_score,created_at\n"
)
CSV = (
    HEADER
    + "Ana,Ana@Example.com,student,hero,instagram,social,,https://l.instagram.com/,,diagnostic_math,9/10,"
    "2026-12-03 04:15:41.972546+00:00\n"
    + "'=Bad,bob@example.com,parent,waitlist_section,,,,,,,,2026-12-02 21:22:11+00:00\n"
    + "Cy,not-an-email,,hero,,,,,,,,2026-12-01 10:00:00+00:00\n"
).encode()
FIELDS = [
    "first_name", "email", "role", "signup_location", "utm_source", "utm_medium", "utm_campaign",
    "referrer", "referred_by_code", "source_content", "source_score", "created_at",
]
TZ = [dt.timezone.utc, dt.timezone(dt.timedelta(hours=-5)), dt.timezone(dt.timedelta(hours=5, minutes=30))]


def row(**over):
    base = {
        "first_name": "Dee", "email": "dee@example.com", "role": "student", "signup_location": "hero",
        "utm_source": "", "utm_medium": "", "utm_campaign": "", "referrer": "", "referred_by_code": "",
        "source_content": "", "source_score": "", "created_at": "2026-12-01 10:00:00+00:00",
    }
    base.update(over)
    return ",".join(base[f] for f in FIELDS) + "\n"


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class ImportTests(TestCase):
    URL = "/admin/waitlist/waitlistsignup/import/"

    def setUp(self):
        self.admin = User.objects.create_superuser("admin", "a@example.com", "pw")
        self.client.force_login(self.admin)

    def upload(self, data: bytes, client=None):
        return (client or self.client).post(
            self.URL, {"csv_file": SimpleUploadedFile("w.csv", data, content_type="text/csv")}, follow=True
        )

    def test_imports_rows_keeps_dates_and_undoes_formula_guard(self):
        r = import_signups(CSV)
        self.assertEqual((r.added, r.existing, len(r.errors)), (2, 0, 1))
        ana = WaitlistSignup.objects.get(email="ana@example.com")
        self.assertEqual((ana.role, ana.utm_source, ana.source_content, ana.source_score),
                         ("student", "instagram", "diagnostic_math", "9/10"))
        self.assertEqual(ana.created_at, dt.datetime(2026, 12, 3, 4, 15, 41, 972546, tzinfo=dt.timezone.utc))
        self.assertEqual(WaitlistSignup.objects.get(email="bob@example.com").first_name, "=Bad")
        self.assertIn("Row 4", r.errors[0])

    def test_existing_emails_are_left_alone(self):
        WaitlistSignup.objects.create(first_name="Kept", email="ana@example.com")
        r = import_signups(CSV)
        self.assertEqual((r.added, r.existing), (1, 1))
        self.assertEqual(WaitlistSignup.objects.get(email="ana@example.com").first_name, "Kept")

    def test_exported_csv_round_trips_every_field(self):
        names = ["Zoë", "  spaced  ", "=SUM(A1)", "'=quoted", "'plain", "-5", "O'Brien, \"Jr\"", "two\nlines", "李"]
        for i, name in enumerate(names):
            WaitlistSignup.objects.create(
                first_name=name, email=f"p{i}@example.com", role=["student", "parent", ""][i % 3],
                signup_location=f"loc{i}", utm_source=f"src{i}", utm_medium="+m", utm_campaign="@c",
                referrer=f"https://example.com/{i}", referred_by_code=f"REF{i}",
                source_content="diagnostic_math", source_score=f"{i}/10",
            )
        for i, s in enumerate(WaitlistSignup.objects.order_by("email")):
            when = dt.datetime(2026, 11, 1 + i, 3, 4, 5, 6789 * i, tzinfo=TZ[i % 3])
            WaitlistSignup.objects.filter(pk=s.pk).update(created_at=when)
        before = {s.email: [getattr(s, f) for f in FIELDS] for s in WaitlistSignup.objects.all()}

        res = self.client.post(
            "/admin/waitlist/waitlistsignup/",
            {"action": "export_csv", "_selected_action": list(WaitlistSignup.objects.values_list("pk", flat=True))},
        )
        WaitlistSignup.objects.all().delete()
        page = self.upload(res.content)
        self.assertContains(page, f"Imported {len(names)} signups")
        after = {s.email: [getattr(s, f) for f in FIELDS] for s in WaitlistSignup.objects.all()}
        self.assertEqual(after, before)
        self.assertContains(self.client.get("/admin/waitlist/waitlistsignup/"), "Import signups from CSV")

    def test_bad_or_missing_dates_are_reported_not_replaced(self):
        data = (HEADER + row(email="a@example.com", created_at="") + row(email="b@example.com", created_at="12/03/2026 04:15")
                + row(email="c@example.com", created_at="2026-13-01 00:00:00+00:00")
                + row(email="d@example.com", created_at="2026-12-01 10:00:00")).encode()
        r = import_signups(data)
        self.assertEqual(r.added, 0)
        self.assertEqual([e.split(":")[0] for e in r.errors], ["Row 2", "Row 3", "Row 4", "Row 5"])
        self.assertIn("no created_at", r.errors[0])
        self.assertIn("time zone", r.errors[3])

    def test_problem_rows_are_reported_not_changed(self):
        data = (HEADER + row(email="") + row(email="x@example.com", first_name="") + row(email="y@example.com", role="teacher")
                + row(email="z@example.com", first_name="n" * 81) + row(email="ok@example.com")
                + row(email="OK@example.com") + row(email="a" * 250 + "@example.com")).encode()
        r = import_signups(data)
        self.assertEqual((r.added, r.duplicates, len(r.errors)), (1, 1, 5))
        self.assertFalse(WaitlistSignup.objects.exclude(email="ok@example.com").exists())

    def test_nul_and_broken_csv_do_not_crash(self):
        page = self.upload((HEADER + row(first_name="a\x00b")).encode())
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "NUL")
        page = self.upload((HEADER + row(first_name="x" * 140000)).encode())
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "nothing was imported")
        self.assertFalse(WaitlistSignup.objects.exists())

    def test_more_than_twenty_problems_says_how_many(self):
        data = (HEADER + "".join(row(email=f"bad{i}") for i in range(30))).encode()
        page = self.upload(data)
        self.assertContains(page, "30 rows had problems and were not imported (first 20 shown)")

    def test_needs_add_permission_and_csrf(self):
        staff = User.objects.create_user("staff", "s@example.com", "pw", is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="view_waitlistsignup"))
        c = Client()
        c.force_login(staff)
        self.assertEqual(c.get(self.URL).status_code, 403)
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.admin)
        res = strict.post(self.URL, {"csv_file": SimpleUploadedFile("w.csv", CSV, content_type="text/csv")})
        self.assertEqual(res.status_code, 403)
        self.assertFalse(WaitlistSignup.objects.exists())
