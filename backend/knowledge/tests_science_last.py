"""The recommender never picks ACT Science (coming soon), even when it's the weakest skill."""
from django.test import TestCase

from . import content, recommender
from .tests_recommend import know, map_lesson, student

_SOURCE = content.SOURCE
SCI = "ACT-SCI-U01-S01"
OTHER = "BOTH-MATH-U05-S01"


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


class ScienceNotRecommendedTests(TestCase):
    def test_weak_science_is_never_the_pick(self):
        u = student("sci-rec@example.com")
        know(u, **{SCI.replace("-", "_"): 0.05})
        map_lesson(SCI)
        _ctx, _basis, picks = recommender.ranked(u)
        self.assertFalse([p for p in picks if p.skill and content.skill(p.skill).section == "SCI"])
        self.assertFalse([p for p in picks if (p.start or {}).get("subject") == "act-science"])

    def test_other_weak_skills_still_come_up(self):
        u = student("sci-rec2@example.com")
        know(u, **{SCI.replace("-", "_"): 0.05, OTHER.replace("-", "_"): 0.3})
        map_lesson(SCI)
        map_lesson(OTHER)
        pick = recommender.next_up(u)["pick"]
        self.assertEqual(pick["skill"], OTHER)

    def test_cold_start_values_skip_science(self):
        _basis, values = recommender.cold_start_values("ACT")
        self.assertFalse([c for c in values if content.skill(c).section == "SCI"])
        self.assertTrue([c for c in values if content.skill(c).section == "ENG"])
