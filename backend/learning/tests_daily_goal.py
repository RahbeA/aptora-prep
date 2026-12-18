"""record_study records `daily_goal_hit` live, the moment the study time reaches the goal."""
from unittest.mock import patch

from django.test import TestCase

from knowledge.models import DailyGoalHit
from learning import services
from learning.models import StudyProfile
from learning.tests import make_user


class RecordStudyGoalTests(TestCase):
    def test_reaching_the_goal_records_it_once(self):
        u = make_user("goal@example.com")
        StudyProfile.objects.update_or_create(user=u, defaults={"daily_minutes": 10})
        with patch("analytics.track") as track:
            for _ in range(3):
                services.record_study(u, 180)  # 9 minutes, in saves under the 300 s cap
            self.assertFalse(DailyGoalHit.objects.filter(user=u).exists())
            services.record_study(u, 60)
            self.assertEqual(DailyGoalHit.objects.filter(user=u).count(), 1)
            services.record_study(u, 120)
        self.assertEqual(DailyGoalHit.objects.filter(user=u).count(), 1)
        events = [c.args[0] for c in track.call_args_list]
        self.assertEqual(events.count("daily_goal_hit"), 1)
        props = next(c.args[2] for c in track.call_args_list if c.args[0] == "daily_goal_hit")
        self.assertEqual(props["detected"], "live")

    def test_no_time_means_no_check(self):
        u = make_user("zero@example.com")
        with patch("knowledge.goals.check_daily_goal") as check:
            services.record_study(u, 0)
        check.assert_not_called()
