"""S2 (home hub): the summary fields the goal ring and stat chips read, at their edges.

The hub (frontend/src/pages/app/Dashboard.tsx) treats a goal as met when `today_minutes >= max(1, goal_minutes)`
and divides by `level_ceiling - level_floor`. These tests hold the backend to the same rules, so the ring, the
chips and the week strip can't disagree, and nothing divides by zero.
"""
from django.test import TestCase
from django.utils import timezone

from learning.models import DailyActivity
from learning.services import XP_PER_LEVEL, get_profile
from learning.tests import load_content, make_user

URL = "/api/learning/summary/"


def goal_met(minutes, goal):
    """Dashboard.tsx goalMet()."""
    return minutes >= max(1, goal)


class HubSummaryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = make_user("hub@example.com")
        self.client.force_login(self.user)
        self.profile = get_profile(self.user)
        self.profile.onboarded = True
        self.profile.save()

    def set(self, daily_minutes=None, seconds=None, xp=None):
        if daily_minutes is not None:
            self.profile.daily_minutes = daily_minutes
        if xp is not None:
            self.profile.xp = xp
        self.profile.save()
        if seconds is not None:
            DailyActivity.objects.update_or_create(user=self.user, date=timezone.localdate(), defaults={"seconds": seconds})
        r = self.client.get(URL)
        self.assertEqual(r.status_code, 200, r.content)
        return r.json()

    def test_ring_text_and_week_agree_at_the_goal_boundary(self):
        for goal, seconds in ((20, 20 * 60 - 1), (20, 20 * 60), (20, 20 * 60 + 59), (0, 59), (0, 60), (1, 60), (90, 0)):
            s = self.set(daily_minutes=goal, seconds=seconds)
            today = next(d for d in s["week"] if d["today"])
            self.assertEqual(s["today_minutes"], seconds // 60)
            self.assertEqual(today["met"], goal_met(s["today_minutes"], s["goal_minutes"]), (goal, seconds))
            self.assertEqual(s["streak"] >= 1, today["met"], (goal, seconds))

    def test_a_zero_goal_is_never_met_by_no_study(self):
        s = self.set(daily_minutes=0, seconds=0)
        self.assertEqual(s["goal_minutes"], 0)
        self.assertFalse(next(d for d in s["week"] if d["today"])["met"])
        self.assertEqual(s["streak"], 0)

    def test_week_strip_is_seven_days_ending_today(self):
        s = self.set()
        self.assertEqual(len(s["week"]), 7)
        self.assertEqual([d["today"] for d in s["week"]], [False] * 6 + [True])
        self.assertEqual(s["week"][-1]["date"], timezone.localdate().isoformat())
        self.assertEqual(s["week"][-1]["day"], "Today")

    def test_level_band_never_divides_by_zero(self):
        for xp in (0, 1, XP_PER_LEVEL - 1, XP_PER_LEVEL, XP_PER_LEVEL + 1, 10 * XP_PER_LEVEL, 10**9):
            s = self.set(xp=xp)
            self.assertGreater(s["level_ceiling"], s["level_floor"], xp)
            self.assertTrue(s["level_floor"] <= s["xp"] < s["level_ceiling"], xp)
            self.assertEqual(s["level"], xp // XP_PER_LEVEL + 1)

    def test_minutes_over_the_goal_and_a_huge_day(self):
        s = self.set(daily_minutes=10, seconds=24 * 3600)
        self.assertEqual(s["today_minutes"], 24 * 60)
        self.assertTrue(goal_met(s["today_minutes"], s["goal_minutes"]))
