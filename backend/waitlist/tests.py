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
LANDING = {
    "utm_source": "tiktok", "utm_medium": "social", "utm_campaign": "launch", "utm_content": "clip-a",
    "utm_term": "act math", "ref": "MSRIVERA", "series": "beat-ace", "ep": "4", "landing_path": "/",
    "referrer": "https://www.tiktok.com/",
}
ATTR_FIELDS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "referred_by_code",
               "series", "ep", "landing_path", "referrer"]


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

    def test_stores_first_touch_attribution(self):
        """Acceptance: landed on /?utm_source=tiktok&series=beat-ace&ep=4, browsed, then joined."""
        self.post(first_name="Sam", email="sam@example.com", **LANDING)
        s = WaitlistSignup.objects.get()
        self.assertEqual(
            {f: getattr(s, f) for f in ATTR_FIELDS},
            {**{k: v for k, v in LANDING.items() if k != "ref"}, "referred_by_code": "MSRIVERA"},
        )

    def test_attribution_is_capped_not_rejected(self):
        res = self.post(first_name="Sam", email="sam@example.com", utm_source="s" * 500, ep="9" * 99,
                        utm_term="sam@example.com", referrer="https://www.google.com/search?q=sam",
                        landing_path="/x?email=sam", referred_by_code="R" * 200)
        self.assertEqual(res.status_code, 200)
        s = WaitlistSignup.objects.get()
        self.assertEqual((len(s.utm_source), s.ep, s.utm_term, len(s.referred_by_code)), (100, "9" * 16, "", 64))
        self.assertEqual((s.referrer, s.landing_path), ("https://www.google.com/search", "/x"))

    def test_lone_surrogate_or_bad_port_is_not_a_server_error(self):
        # Sent as raw JSON so the half surrogate pair reaches the server as the browser would send it.
        body = '{"first_name":"Sam","email":"sam@example.com","utm_source":"tiktok\\ud83d","series":"beat\\u200b-ace",' \
               '"referrer":"http://x.com:99999/"}'
        res = self.client.post(URL, body, content_type="application/json")
        self.assertEqual(res.status_code, 200)
        s = WaitlistSignup.objects.get()
        self.assertEqual((s.utm_source, s.series, s.referrer), ("tiktok", "beat-ace", ""))

    def test_attribution_falls_back_to_the_first_touch_cookie(self):
        from accounts.test_attribution import cookie_value

        self.client.cookies["aptora_ft"] = cookie_value(LANDING)
        self.post(first_name="Sam", email="sam@example.com")
        s = WaitlistSignup.objects.get()
        self.assertEqual((s.utm_source, s.series, s.ep, s.referred_by_code), ("tiktok", "beat-ace", "4", "MSRIVERA"))

    def test_cookie_error_never_blocks_waitlist_signup(self):
        self.client.cookies["aptora_ft"] = "x"
        with mock.patch("accounts.attribution.from_cookie", side_effect=RuntimeError("boom")):
            res = self.post(first_name="Sam", email="sam@example.com")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(WaitlistSignup.objects.get().utm_source, "")

    def test_waitlist_join_event_once_with_no_personal_data(self):
        from analytics.models import Event

        self.post(first_name="Sam", email="sam@example.com", role="student", **LANDING)
        self.post(first_name="Sam", email="sam@example.com")
        e = Event.objects.get(name="waitlist_join")
        self.assertIsNone(e.user)
        self.assertEqual((e.props["utm_source"], e.props["series"], e.props["ep"], e.props["role"]),
                         ("tiktok", "beat-ace", "4", "student"))
        self.assertNotIn("sam", str(e.props).lower())

    def test_repeat_signup_keeps_first_attribution(self):
        self.post(first_name="Sam", email="sam@example.com", **LANDING)
        self.post(first_name="Sam", email="sam@example.com", utm_source="youtube", series="a-or-b", ep="1")
        s = WaitlistSignup.objects.get()
        self.assertEqual((s.utm_source, s.series, s.ep), ("tiktok", "beat-ace", "4"))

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

    def test_team_alert_and_confirmation_go_through_django_mail(self):
        from django.core import mail

        self.post()
        by_to = {tuple(m.to): m for m in mail.outbox}
        self.assertEqual(set(by_to), {("team@example.com", "other@example.com"), ("maya@example.com",)})
        confirm = by_to[("maya@example.com",)]
        self.assertEqual(confirm.subject, "You're on the Aptora waitlist")
        self.assertIn("Hi Maya", confirm.body)
        self.assertIn("first 100 signups", confirm.body)  # the first row is a Founding 100 row
        self.assertIn("You're on the list, Maya.", confirm.alternatives[0][0])

    @override_settings(EMAIL_BACKEND="ops.mail.SwitchableBackend",
                       EMAIL_BACKEND_REAL="django.core.mail.backends.locmem.EmailBackend")
    def test_kill_switch_stops_both_emails(self):
        from django.core import mail
        from ops.models import SiteConfig

        cfg = SiteConfig.objects.get_or_create(pk=1)[0]
        cfg.email_enabled = False
        cfg.save()
        cache.clear()
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(mail.outbox, [])

    @override_settings(WAITLIST_NOTIFY_EMAILS=[])
    def test_confirmation_is_sent_without_team_recipients(self):
        from django.core import mail

        self.post()
        self.assertEqual([m.to for m in mail.outbox], [["maya@example.com"]])

    def test_after_the_first_100_no_founding_line(self):
        from django.core import mail

        from .founding import assign

        for i in range(100):
            WaitlistSignup.objects.create(first_name="F", email=f"f{i}@example.com")
        assign()
        self.post()
        confirm = next(m for m in mail.outbox if m.to == ["maya@example.com"])
        self.assertNotIn("first 100", confirm.body)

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
    "referrer", "referred_by_code", "utm_content", "utm_term", "series", "ep", "landing_path",
    "source_content", "source_score", "created_at",
]
NEW_HEADER = ",".join(FIELDS) + "\n"
TZ = [dt.timezone.utc, dt.timezone(dt.timedelta(hours=-5)), dt.timezone(dt.timedelta(hours=5, minutes=30))]


def row(**over):
    base = {
        "first_name": "Dee", "email": "dee@example.com", "role": "student", "signup_location": "hero",
        "utm_source": "", "utm_medium": "", "utm_campaign": "", "referrer": "", "referred_by_code": "",
        "utm_content": "", "utm_term": "", "series": "", "ep": "", "landing_path": "",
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
                utm_content=f"=clip{i}", utm_term="-act math", series=["beat-ace", "'a-or-b", ""][i % 3],
                ep=str(i), landing_path=f"/diagnostic/{i}",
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

    def test_csv_from_before_attribution_columns_still_imports(self):
        r = import_signups(CSV)  # HEADER has no utm_content, utm_term, series, ep or landing_path
        self.assertEqual(r.added, 2)
        ana = WaitlistSignup.objects.get(email="ana@example.com")
        self.assertEqual((ana.series, ana.ep, ana.landing_path), ("", "", ""))

    def test_new_attribution_columns_import_and_are_length_checked(self):
        data = (NEW_HEADER + row(email="a@example.com", series="beat-ace", ep="4", landing_path="/", utm_content="c",
                                 utm_term="t") + row(email="b@example.com", ep="9" * 17)).encode()
        r = import_signups(data)
        self.assertEqual((r.added, len(r.errors)), (1, 1))
        self.assertIn("ep is longer than 16", r.errors[0])
        a = WaitlistSignup.objects.get()
        self.assertEqual((a.series, a.ep, a.landing_path, a.utm_content, a.utm_term), ("beat-ace", "4", "/", "c", "t"))

    def test_bad_or_missing_dates_are_reported_not_replaced(self):
        data = (NEW_HEADER + row(email="a@example.com", created_at="") + row(email="b@example.com", created_at="12/03/2026 04:15")
                + row(email="c@example.com", created_at="2026-13-01 00:00:00+00:00")
                + row(email="d@example.com", created_at="2026-12-01 10:00:00")).encode()
        r = import_signups(data)
        self.assertEqual(r.added, 0)
        self.assertEqual([e.split(":")[0] for e in r.errors], ["Row 2", "Row 3", "Row 4", "Row 5"])
        self.assertIn("no created_at", r.errors[0])
        self.assertIn("time zone", r.errors[3])

    def test_problem_rows_are_reported_not_changed(self):
        data = (NEW_HEADER + row(email="") + row(email="x@example.com", first_name="") + row(email="y@example.com", role="teacher")
                + row(email="z@example.com", first_name="n" * 81) + row(email="ok@example.com")
                + row(email="OK@example.com") + row(email="a" * 250 + "@example.com")).encode()
        r = import_signups(data)
        self.assertEqual((r.added, r.duplicates, len(r.errors)), (1, 1, 5))
        self.assertFalse(WaitlistSignup.objects.exclude(email="ok@example.com").exists())

    def test_nul_and_broken_csv_do_not_crash(self):
        page = self.upload((NEW_HEADER + row(first_name="a\x00b")).encode())
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "NUL")
        page = self.upload((NEW_HEADER + row(first_name="x" * 140000)).encode())
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "nothing was imported")
        self.assertFalse(WaitlistSignup.objects.exists())

    def test_more_than_twenty_problems_says_how_many(self):
        data = (NEW_HEADER + "".join(row(email=f"bad{i}") for i in range(30))).encode()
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
