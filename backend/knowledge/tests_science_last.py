"""The recommender never picks ACT Science (coming soon), even when it's the weakest skill."""
from unittest.mock import patch

from django.test import TestCase

from . import content, recommender, services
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


def slow(ratio):
    return {"items": 20, "flags": {"pacing_too_slow": {"time_ratio": ratio}}}


class ScienceBehaviorFlagTests(TestCase):
    """A Science habit never drives a strategy pick, a timed set or a Progress habit."""

    def setUp(self):
        self.u = student("sci-flag@example.com")
        know(self.u, **{OTHER.replace("-", "_"): 0.3})
        map_lesson(OTHER)

    def flags(self, sections):
        return patch.object(recommender, "behavior_flags", return_value={"sections": sections})

    def test_a_science_pacing_flag_is_never_a_pick(self):
        with self.flags({"SCI": slow(3.0)}):
            _ctx, _basis, picks = recommender.ranked(self.u)
        self.assertTrue(picks)
        self.assertFalse([p for p in picks if "Science" in (p.reason or "") or "Science" in p.title])
        self.assertFalse([p for p in picks if p.extra.get("behavior")])

    def test_the_timed_set_goes_to_the_next_section(self):
        with self.flags({"SCI": slow(3.0), "ENG": slow(1.6)}):
            _ctx, _basis, picks = recommender.ranked(self.u)
        timed = [p for p in picks if p.kind == "timed_set" and "took" in (p.reason or "")]
        self.assertEqual([p.start["subject"] for p in timed], ["act-english"])

    def test_progress_habits_skip_science(self):
        out = recommender.habits(self.u, "ACT", {"sections": {"SCI": slow(3.0), "ENG": slow(1.6)}})
        self.assertEqual([h["section"] for h in out], ["ENG"])
        self.assertNotIn("Science", str(out))

    def test_a_science_strategy_lesson_never_fixes_a_habit(self):
        from learning.models import Chapter, Domain, Lesson, Section

        sci, _ = Section.objects.get_or_create(slug="act-science", defaults={"exam": "act", "name": "Science"})
        dom = Domain.objects.create(slug="km-sci-strat", section=sci, name="Science strategy", section_code="SCI",
                                    is_strategy=True)
        ch = Chapter.objects.create(slug="km-sci-strat-ch", domain=dom, name="Pacing")
        Lesson.objects.create(chapter=ch, slug="km-sci-pacing", title="Science pacing", minutes=10, steps=[],
                              behaviors=["pacing_too_slow"])
        with self.flags({"ENG": slow(1.6)}):
            _ctx, _basis, picks = recommender.ranked(self.u)
        self.assertFalse([p for p in picks if p.to == "/app/lessons/km-sci-pacing"])
        out = recommender.habits(self.u, "ACT", {"sections": {"ENG": slow(1.6)}})
        self.assertNotIn("km-sci-pacing", str(out))


class ScienceTopUpTests(TestCase):
    def test_the_plan_top_up_never_picks_science(self):
        from types import SimpleNamespace

        from . import plan

        u = student("sci-topup@example.com")
        know(u, **{SCI.replace("-", "_"): 0.05, OTHER.replace("-", "_"): 0.3})
        ctx = recommender.context(u)
        legacy = {s for c in content.skills() for s in content.legacy_skills(c)}
        self.assertTrue(set(content.legacy_skills(SCI)))
        pick = plan._top_up(ctx, SimpleNamespace(practice=legacy), services.p_known_map(u), 30, 40, set())
        self.assertIsNotNone(pick)
        self.assertNotEqual(content.skill(pick.skill).section, "SCI")
