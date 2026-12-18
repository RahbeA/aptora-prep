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
        self.assertEqual(ky, {"key": "ky_state_2027", "exam": "act", "label": "Kentucky state ACT, March 2027 (TBC)",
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

    # Review of #41: the announced day reaches students who saved the preset earlier; ACT-ness is checked one way.

    def test_a_student_who_saved_the_preset_before_the_day_existed_gets_it(self):
        self.post(exam="act", test_preset="ky_state_2027", target_score=28)
        self.assertIsNone(self.study().test_date)
        summary = "/api/learning/summary/"
        self.assertIsNone(self.client.get(summary).json()["test_date"])
        with patch.dict(test_dates.PRESETS["ky_state_2027"], {"date": date(2027, 3, 9)}), \
                patch("django.utils.timezone.localdate", return_value=date(2027, 3, 1)):
            s = self.client.get(summary).json()
            self.assertEqual((s["test_date"], s["days_left"]), ("2027-03-09", 8))
            profile = self.client.get(URL).json()
            self.assertEqual(profile["profile"]["test_date"], "2027-03-09")
            ky = next(p for p in profile["presets"] if p["key"] == "ky_state_2027")
            self.assertEqual(ky["label"], "Kentucky state ACT, March 9, 2027", "TBC drops off once the day is set")
        self.assertIsNone(self.study().test_date, "nothing had to be migrated: the day is read from PRESETS")

    def test_kentucky_needs_an_effective_act_student(self):
        self.assertEqual(self.post(exam="unsure", lead_exam="act", test_preset="ky_state_2027").status_code, 200)
        self.assertEqual(self.post(exam="both", lead_exam="act", test_preset="ky_state_2027").status_code, 200)
        self.assertIn("test_preset", self.post(exam="both", lead_exam="sat", test_preset="ky_state_2027").json())
        self.assertIn("test_preset", self.post(exam="unsure", lead_exam="", test_preset="ky_state_2027").json())

    def test_changing_the_exam_revalidates_the_saved_preset_and_score(self):
        self.assertEqual(self.post(exam="act", test_preset="ky_state_2027", current_score=24).status_code, 200)
        r = self.post(exam="sat")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.json()), {"current_score"}, "the saved ACT 24 is out of the SAT range")
        r = self.post(exam="sat", current_score=None)
        self.assertIn("test_preset", r.json(), "the saved Kentucky preset needs an ACT student")
        self.assertEqual(self.post(exam="sat", current_score=None, test_preset="not_booked").status_code, 200)

    def test_unsure_leaning_act_uses_the_act_score_range(self):
        body = self.post(exam="unsure", lead_exam="act", current_score=25, target_score=30).json()["profile"]
        self.assertEqual((body["current_score"], body["target_score"]), (25, 30))
        self.assertIn("target_score", self.post(exam="unsure", lead_exam="act", target_score=1400).json())
        self.assertIn("current_score", self.post(exam="unsure", lead_exam="act", current_score=1200, target_score=30).json())

    def test_national_must_be_a_listed_date(self):
        self.assertIn("test_date", self.post(exam="act", test_preset="national", test_date="2027-03-03").json())
        sat_day = test_dates.upcoming("sat", timezone.localdate())[0].isoformat()
        self.assertIn("test_date", self.post(exam="act", test_preset="national", test_date=sat_day).json())
        self.assertIn("test_date", self.post(exam="sat", test_date="2027-03-03").json(), "an old client's date is checked too")

    def test_sat_current_score_is_a_multiple_of_ten(self):
        self.assertIn("current_score", self.post(exam="sat", current_score=1205).json())
        self.assertEqual(self.post(exam="sat", current_score=1210).json()["profile"]["current_score"], 1210)

    def test_unsure_leaning_act_is_an_act_student_everywhere(self):
        self.post(exam="unsure", lead_exam="act")
        self.assertEqual(self.study().primary_exam, "act", "the model agrees with the serializer's ACT range")
        self.post(exam="unsure", lead_exam="sat")
        self.assertEqual(self.study().primary_exam, "sat")
        self.post(exam="both", lead_exam="act")
        self.assertEqual(self.study().primary_exam, "act")

    def test_changing_the_exam_rechecks_the_saved_target(self):
        self.assertEqual(self.post(exam="act", target_score=30).status_code, 200)
        r = self.post(exam="sat")
        self.assertEqual(r.status_code, 400)
        self.assertIn("target_score", r.json(), "a saved ACT 30 target can't sit under the SAT")
        self.assertEqual(self.post(exam="sat", target_score=1300).status_code, 200)

    def test_changing_the_exam_rechecks_a_saved_national_date(self):
        today = timezone.localdate()
        act_only = next(d for d in test_dates.upcoming("act", today) if not test_dates.is_national("sat", d))
        self.assertEqual(self.post(exam="act", test_preset="national", test_date=act_only.isoformat()).status_code, 200)
        r = self.post(exam="sat")
        self.assertEqual(r.status_code, 400)
        self.assertIn("test_date", r.json(), "an ACT-only date isn't a SAT date")
        self.assertEqual(self.post(exam="both", lead_exam="sat").status_code, 200, "Both accepts either calendar")
        self.assertEqual(self.post(school="Central High").status_code, 200, "changes that don't touch the exam aren't rechecked")

    def test_choosing_act_first_after_a_sat_setup_resets_and_finishes(self):
        # Step 2 saved a SAT target and date for a Both student; "ACT first" at step 4 must still be able to finish.
        today = timezone.localdate()
        sat_day = test_dates.upcoming("sat", today)[0]
        self.assertEqual(self.post(exam="both", target_score=1400, test_preset="national", test_date=sat_day.isoformat()).status_code, 200)
        r = self.post(lead_exam="act", finish=True)
        self.assertEqual(r.status_code, 400, "the SAT target can't stand under the ACT")
        self.assertIn("target_score", r.json())
        # The app resets the target, current score, date and preset (as an exam switch does) and shows step 2 again.
        self.assertEqual(self.post(lead_exam="act", target_score=28, current_score=None, test_preset="", test_date=None).status_code, 200)
        self.assertEqual(self.post(lead_exam="act", target_score=30, test_preset="ky_state_2027", finish=True).status_code, 200)
        s = self.study()
        self.assertTrue(s.onboarded)
        self.assertEqual((s.lead_exam, s.target_score, s.test_preset), ("act", 30, "ky_state_2027"))

    def test_backfill_marks_old_dated_profiles_national(self):
        from importlib import import_module

        from django.apps import apps

        day = test_dates.upcoming("sat", timezone.localdate())[0]
        StudyProfile.objects.filter(user=self.user).delete()
        dated = StudyProfile.objects.create(user=self.user, test_date=day)
        other = get_user_model().objects.create_user(username="nodate@aptora.test", email="nodate@aptora.test", password="Secret-pass-77")
        undated = StudyProfile.objects.create(user=other)
        third = get_user_model().objects.create_user(username="offcal@aptora.test", email="offcal@aptora.test", password="Secret-pass-77")
        off_calendar = StudyProfile.objects.create(user=third, test_date=date(2027, 2, 3))
        import_module("learning.migrations.0021_backfill_preset").backfill(apps, None)
        dated.refresh_from_db()
        undated.refresh_from_db()
        self.assertEqual(dated.test_preset, "national")
        self.assertEqual(undated.test_preset, "", "profiles with no date are left alone")
        off_calendar.refresh_from_db()
        self.assertEqual(off_calendar.test_preset, "", "a date on no national calendar isn't marked national")

    def ky_student(self):
        r = self.post(exam="act", lead_exam="act", target_score=28, daily_minutes=15, test_preset="ky_state_2027", finish=True)
        self.assertEqual(r.status_code, 200, r.content)
        return r.json()["profile"]

    def test_settings_saves_that_send_the_date_back_keep_the_kentucky_preset(self):
        # Settings sends test_date (null before the day is announced) without test_preset; that must not wipe the preset.
        self.ky_student()
        r = self.post(daily_minutes=45, test_date=None)
        self.assertEqual(r.status_code, 200, r.content)
        s = self.study()
        self.assertEqual((s.daily_minutes, s.test_preset, s.test_date), (45, "ky_state_2027", None))

    def test_once_the_kentucky_day_is_set_settings_can_still_save(self):
        self.ky_student()
        day = date(2027, 3, 9)
        with patch.dict(test_dates.PRESETS["ky_state_2027"], {"date": day}):
            body = self.client.get(URL).json()["profile"]
            self.assertEqual(body["test_date"], day.isoformat(), "the profile reports the announced day")
            # Settings echoes the preset's announced day back with no test_preset.
            r = self.post(daily_minutes=30, test_date=day.isoformat())
            self.assertEqual(r.status_code, 200, r.content)
            s = self.study()
            self.assertEqual((s.daily_minutes, s.test_preset, s.test_date), (30, "ky_state_2027", day))
            self.assertEqual(self.post(daily_minutes=60, test_date=day.isoformat()).status_code, 200, "a second save also works")
        # A real change to a national date still switches the preset.
        nat = test_dates.upcoming("act", timezone.localdate())[0]
        self.assertEqual(self.post(test_date=nat.isoformat()).status_code, 200)
        self.assertEqual(self.study().test_preset, "national")

    def test_an_unchanged_off_calendar_date_does_not_block_a_save(self):
        # Blank preset with a date on no national calendar (left by the backfill), then a form save echoing that date.
        StudyProfile.objects.get_or_create(user=self.user)
        StudyProfile.objects.filter(user=self.user).update(exam="act", lead_exam="act", target_score=28, daily_minutes=15,
                                                            test_preset="", test_date=date(2027, 2, 3), onboarded=True)
        r = self.post(daily_minutes=45, test_date="2027-02-03")
        self.assertEqual(r.status_code, 200, r.content)
        s = self.study()
        self.assertEqual((s.daily_minutes, s.test_preset, s.test_date), (45, "", date(2027, 2, 3)))
        # Changing it to another off-calendar date is still refused.
        self.assertEqual(self.post(test_date="2027-02-10").status_code, 400)

    def test_a_national_date_that_left_the_calendar_does_not_block_a_save(self):
        day = test_dates.upcoming("act", timezone.localdate())[0]
        StudyProfile.objects.get_or_create(user=self.user)
        StudyProfile.objects.filter(user=self.user).update(exam="act", lead_exam="act", target_score=28, daily_minutes=15,
                                                            test_preset="national", test_date=day, onboarded=True)
        with patch.dict(test_dates.TEST_DATES, {"act": [d for d in test_dates.TEST_DATES["act"] if d != day]}):
            r = self.post(daily_minutes=60, test_date=day.isoformat())
            self.assertEqual(r.status_code, 200, r.content)
        s = self.study()
        self.assertEqual((s.daily_minutes, s.test_preset, s.test_date), (60, "national", day))

    def test_a_date_backfilled_from_the_other_exams_calendar_does_not_block_a_save(self):
        sat_only = next(d for d in test_dates.upcoming("sat", timezone.localdate(), 50) if d not in test_dates.TEST_DATES["act"])
        StudyProfile.objects.get_or_create(user=self.user)
        StudyProfile.objects.filter(user=self.user).update(exam="act", lead_exam="act", target_score=28, daily_minutes=15,
                                                            test_preset="national", test_date=sat_only, onboarded=True)
        r = self.post(daily_minutes=30, test_date=sat_only.isoformat())
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual((self.study().daily_minutes, self.study().test_date), (30, sat_only))

    def test_an_unchanged_past_date_does_not_block_a_save(self):
        StudyProfile.objects.get_or_create(user=self.user)
        StudyProfile.objects.filter(user=self.user).update(exam="act", lead_exam="act", target_score=28, daily_minutes=15,
                                                            test_preset="national", test_date=date(2025, 6, 14), onboarded=True)
        self.assertEqual(self.post(daily_minutes=45, test_date="2025-06-14").status_code, 200)
        self.assertEqual(self.study().daily_minutes, 45)
        self.assertEqual(self.post(test_date="2025-06-07").status_code, 400, "a new past date is still refused")

    def test_an_exam_change_with_an_echoed_act_only_date_is_refused(self):
        act_only = next(d for d in test_dates.upcoming("act", timezone.localdate(), 50) if d not in test_dates.TEST_DATES["sat"])
        StudyProfile.objects.get_or_create(user=self.user)
        StudyProfile.objects.filter(user=self.user).update(exam="act", lead_exam="act", target_score=28, daily_minutes=15,
                                                            test_preset="national", test_date=act_only, onboarded=True)
        r = self.post(exam="sat", lead_exam="sat", target_score=1400, test_date=act_only.isoformat())
        self.assertEqual(r.status_code, 400, r.content)
        self.assertEqual(self.study().exam, "act")

    def test_a_kentucky_student_switching_to_the_sat_with_an_echoed_date_is_refused(self):
        self.ky_student()
        self.assertEqual(self.post(exam="sat", lead_exam="sat", target_score=1400, test_date=None).status_code, 400)
        with patch.dict(test_dates.PRESETS["ky_state_2027"], {"date": date(2027, 3, 9)}):
            self.assertEqual(self.post(exam="sat", lead_exam="sat", target_score=1400, test_date="2027-03-09").status_code, 400)
        self.assertEqual(self.study().exam, "act")
