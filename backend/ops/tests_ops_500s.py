"""Ops endpoints answer 400/404 for odd input instead of a 500 (review of #80)."""
from unittest import mock

from .models import FeatureFlag
from .tests import Base


class OddInputTests(Base):
    def setUp(self):
        super().setUp()
        self.sign_in()

    def test_analytics_dates_out_of_range_are_a_400(self):
        for q in ("from=0001-01-01&to=0001-01-03", "to=9999-12-31", "from=1999-12-31", "from=2020-01-01&to=2101-01-01"):
            r = self.client.get(f"/api/ops/analytics/?{q}")
            self.assertEqual(r.status_code, 400, q)
            self.assertIn("between", r.json()["detail"])
        self.assertEqual(self.client.get("/api/ops/analytics/?to=not-a-date").status_code, 200)  # unreadable: last 30 days

    def test_analytics_explicit_range_is_capped(self):
        r = self.client.get("/api/ops/analytics/?from=2000-01-01&to=2030-12-31")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(len(r.json()["series"]), 3660)
        self.assertEqual(r.json()["series"][-1]["date"], "2030-12-31")

    def test_audit_dates_out_of_range_are_a_400(self):
        for q in ("to=9999-12-31", "from=0001-01-01"):
            self.assertEqual(self.client.get(f"/api/ops/audit/?{q}").status_code, 400, q)
        self.assertEqual(self.client.get("/api/ops/audit/?from=2026-01-01&to=2026-12-31").status_code, 200)

    def test_flag_ids_must_be_ascii_digits(self):
        f = FeatureFlag.objects.create(key="odd-id-flag", enabled=False)
        arabic = "".join("٠١٢٣٤٥٦٧٨٩"[int(c)] for c in str(f.pk))
        for fid in ("x", arabic, "-1", "0", [1]):
            r = self.post("/api/ops/control/flags/", id=fid, enabled=True, reason="Testing odd ids")
            self.assertEqual(r.status_code, 404, fid)
        f.refresh_from_db()
        self.assertFalse(f.enabled)
        r = self.post("/api/ops/control/flags/", id=str(f.pk), enabled=True, reason="Turning it on")
        self.assertEqual(r.status_code, 200, r.content)

    def test_publish_hides_internal_error_messages(self):
        from learning.models import Question

        from .content import serialize

        q = Question.all_objects.filter(kind="mcq", form_section__isnull=True, diagnostic_module__isnull=True).first()
        url = f"/api/ops/content/question/{q.slug}/"
        self.assertEqual(self.post(url, data=serialize("question", q)).status_code, 200)
        with mock.patch("ops.content.apply", side_effect=ValueError("invalid literal for int() with base 10: 'internal'")):
            r = self.post(f"{url}publish/")
        self.assertEqual(r.status_code, 400)
        self.assertNotIn("internal", r.content.decode())
        self.assertIn("can't save", " ".join(r.json()["errors"]))
