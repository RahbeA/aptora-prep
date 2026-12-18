"""S1: onboarding test-date presets (Kentucky state ACT), current score and school on StudyProfile."""
from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from accounts.models import Profile
from learning.content import test_dates
from learning.models import StudyProfile

URL = "/api/learning/profile/"


class ProfilePresetTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="ky@aptora.test", email="ky@aptora.test", password="Secret-pass-77")
        Profile.objects.create(user=self.user, role="student", email_verified=True)
        self.client.force_login(self.user)

    def post(self, **data):
        return self.client.post(URL, data, content_type="application/json")

    def study(self):
        return StudyProfile.objects.get(user=self.user)

    def test_get_offers_the_kentucky_preset_by_month_only(self):
        presets = self.client.get(URL).json()["presets"]
        ky = next(p for p in presets if p["key"] == "ky_state_2027")
        self.assertEqual(ky, {"key": "ky_state_2027", "exam": "act", "label": "Kentucky state ACT, March 2027 (exact date TBC)",
                              "month": "2027-03", "date": None})

    def test_a_new_act_student_can_pick_the_kentucky_preset(self):
        r = self.post(exam="act", test_preset="ky_state_2027", test_date="2027-02-27", target_score=28)
        self.assertEqual(r.status_code, 200, r.content)
        body = r.json()["profile"]
        self.assertEqual(body["test_preset"], "ky_state_2027")
        self.assertIsNone(body["test_date"], "no exact day is stored until one is announced")
        self.assertEqual(body["preset"]["month"], "2027-03")
        self.assertIsNone(self.study().test_date)

    def test_the_exact_day_comes_from_test_dates_once_set(self):
        with patch.dict(test_dates.PRESETS["ky_state_2027"], {"date": date(2027, 3, 9)}):
            body = self.post(exam="act", test_preset="ky_state_2027").json()["profile"]
        self.assertEqual(body["test_date"], "2027-03-09")

    def test_the_kentucky_preset_is_act_only(self):
        r = self.post(exam="sat", test_preset="ky_state_2027")
        self.assertEqual(r.status_code, 400)
        self.assertIn("test_preset", r.json())

    def test_not_booked_and_national(self):
        self.assertIsNone(self.post(exam="act", test_preset="not_booked", test_date="2027-04-10").json()["profile"]["test_date"])
        self.assertIn("test_date", self.post(exam="act", test_preset="national").json())
        upcoming = test_dates.upcoming("act", timezone.localdate())[0].isoformat()
        body = self.post(exam="act", test_preset="national", test_date=upcoming).json()["profile"]
        self.assertEqual((body["test_preset"], body["test_date"]), ("national", upcoming))

    def test_an_old_client_sending_only_a_date_is_national(self):
        upcoming = test_dates.upcoming("sat", timezone.localdate())[0].isoformat()
        self.assertEqual(self.post(exam="sat", test_date=upcoming).json()["profile"]["test_preset"], "national")
        self.assertEqual(self.post(exam="sat", test_date=None).json()["profile"]["test_preset"], "not_booked")

    def test_current_score_and_school_are_optional_and_checked(self):
        self.assertIn("current_score", self.post(exam="act", current_score=40).json())
        self.assertIn("current_score", self.post(exam="sat", current_score=300).json())
        body = self.post(exam="act", current_score=21, school="  Lafayette   High School ").json()["profile"]
        self.assertEqual((body["current_score"], body["school"]), (21, "Lafayette High School"))
        self.assertIn("school", self.post(exam="act", school="x" * 121).json())
        body = self.post(exam="act", current_score=None, school="").json()["profile"]
        self.assertEqual((body["current_score"], body["school"]), (None, ""))
