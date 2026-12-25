"""Recommender, LAUNCH_PLAN section 4: points x (1 - p_known), the state ladder, rotation, and behavior fixes."""
import dataclasses
from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning.management.commands.load_content import load_content
from learning.models import Answer, GameRound, LessonProgress, Section, Skill, Video

from . import content, recommender
from .models import SkillKnowledge
from .tests import question
from .tests_plan import practice_questions
from .tests_predict import ACT_MATH_PACE, MATH_SLUGS, answer, sitting
from .tests_recommend import DEP, PRE, know, lesson, map_lesson, one_sentence, student

_SOURCE = content.SOURCE
DEP_QUESTIONS = ("a01-m-04", "a01-m-36", "a02-m-12")  # question-skill-map rows whose primary is DEP
OTHER = "BOTH-MATH-U01-S01"


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def video(code, kind, lesson_slug, n=1, test="BOTH", section="MATH"):
    """A published video of `kind` (EXP, WALK, DESMOS...) for course-map skill `code`, inside `lesson_slug`."""
    v = Video.objects.create(video_id=f"{code or 'ACT-MATH-U90'}-{kind}-0{n}", title=f"{kind.title()} video", type=kind,
                             test=test, section_code=section, lesson_slugs=[lesson_slug], target_minutes=4,
                             status=Video.Status.PUBLISHED, mux_playback_id=f"pb-{kind}-{n}")
    if code:
        domain = lesson("km-domain-anchor").chapter.domain if not Skill.objects.filter(code=code).exists() else None
        skill = Skill.objects.filter(code=code).first() or Skill.objects.create(
            slug=f"km-cm-{code.lower()}", name=code, domain=domain, code=code)
        v.skills.add(skill)
    return v


def fail_checks(u, slugs=DEP_QUESTIONS[:2]):
    with patch("knowledge.signals.apply_answer"):  # keep p_known where the test put it
        for slug in slugs:
            q = question(slug)
            Answer.objects.create(user=u, question=q, choice=(q.answer + 1) % 4, correct=False, source="lesson")


def slow_math(u, n=12):
    att = sitting(u)
    with patch("knowledge.signals.apply_answer"):
        for k in range(16, 16 + n):  # real ACT Math rows, none of them DEP_QUESTIONS
            answer(u, question(f"a01-m-{k:02d}"), att, seconds=1.5 * ACT_MATH_PACE)


class AcceptanceTests(TestCase):
    def test_lesson_then_explainer_after_failed_checks_then_strategy_unit_on_slow_pacing(self):
        """LAUNCH_PLAN section 4: a seeded student gets a lesson first; after failing its checks they get the
        explainer video; with pacing_too_slow they get the section's strategy unit."""
        u = student()
        know(u, **{DEP.replace("-", "_"): 0.3})
        les = map_lesson(DEP)
        video(DEP, "EXP", les.slug)

        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["to"]), ("lesson", f"/app/lessons/{les.slug}"))

        LessonProgress.objects.create(user=u, lesson=les)
        fail_checks(u)
        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["title"]), ("video", "Watch: Exp video"))
        self.assertEqual(pick["reason"], f"You missed 2 of 2 check questions on {content.skill(DEP).title}, "
                                         "so this video explains it another way.")

        strategy = lesson("km-act-math-pacing", "Pacing the Math section")
        strategy.behaviors = ["pacing_too_slow"]
        strategy.save()
        slow_math(u)
        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["title"], pick["to"]),
                         ("strategy", "Strategy: Pacing the Math section", "/app/lessons/km-act-math-pacing"))
        self.assertEqual(pick["reason"], "Your recent ACT Math answers took longer than the test clock allows.")

        LessonProgress.objects.create(user=u, lesson=strategy, completed_at=timezone.now())
        _, _, picks = recommender.ranked(u)
        self.assertNotIn("strategy", [p.kind for p in picks])  # done: the timed set takes over for pacing
        self.assertIn("timed_set", [p.kind for p in picks])
        self.assertTrue(all(one_sentence(p.reason) for p in picks))


class LadderTests(TestCase):
    def setUp(self):
        self.u = student()

    def test_finished_lesson_and_weak_gets_a_walkthrough_before_the_explainer(self):
        know(self.u, **{DEP.replace("-", "_"): 0.3})
        les = map_lesson(DEP)
        LessonProgress.objects.create(user=self.u, lesson=les, completed_at=timezone.now())
        other = lesson("km-video-home")
        video(DEP, "EXP", other.slug, n=1)
        video(DEP, "WALK", other.slug, n=2)
        self.assertEqual(recommender.next_up(self.u)["pick"]["title"], "Watch: Walk video")

    def test_passing_checks_do_not_trigger_the_explainer(self):
        know(self.u, **{DEP.replace("-", "_"): 0.3})
        les = map_lesson(DEP)
        video(DEP, "EXP", les.slug)
        LessonProgress.objects.create(user=self.u, lesson=les)
        with patch("knowledge.signals.apply_answer"):
            for slug in DEP_QUESTIONS[:2]:
                q = question(slug)
                Answer.objects.create(user=self.u, question=q, choice=q.answer, correct=True, source="lesson")
        self.assertEqual(recommender.next_up(self.u)["pick"]["title"], f"Finish: {les.title}")

    def test_middle_band_rotates_practice_and_games(self):
        know(self.u, **{OTHER.replace("-", "_"): 0.6})
        practice_questions(OTHER)
        rows = [{"id": "beat-ace", "kind": "game", "name": "Beat Ace", "skills": frozenset({OTHER}),
                 "placements": frozenset({"practice"}), "test": "BOTH", "status": "ready"}]
        content.clear_cache()
        with patch.object(content.FixtureProvider, "interactives", rows):
            self.assertEqual(recommender.next_up(self.u)["pick"]["kind"], "practice")  # neither used yet
            with patch("knowledge.signals.apply_answer"):
                q = question("a01-m-03")  # primary BOTH-MATH-U01-S01 in question-skill-map.csv
                self.assertEqual(content.question_tags(q).primary, OTHER)
                Answer.objects.create(user=self.u, question=q, choice=0, correct=True, source="practice")
            self.assertEqual(recommender.next_up(self.u)["pick"]["kind"], "game")  # practice was used last
            GameRound.objects.create(user=self.u, game="beat-ace", score=1, correct=1, answered=1)
            self.assertEqual(recommender.next_up(self.u)["pick"]["kind"], "practice")
        content.clear_cache()

    def test_from_eighty_percent_the_next_step_is_timed(self):
        know(self.u, **{DEP.replace("-", "_"): 0.85, OTHER.replace("-", "_"): 0.82})
        map_lesson(DEP)  # an unstarted lesson isn't pushed on a skill that's already strong
        _, _, picks = recommender.ranked(self.u)
        self.assertEqual([p.kind for p in picks], ["timed_set"])  # one per section, from the more valuable skill
        self.assertEqual(picks[0].start, {"mode": "timed", "subject": "act-math"})
        self.assertEqual(picks[0].reason, f"You're getting {content.skill(OTHER).title} right, so now try it against the clock.")

    def test_one_timed_set_per_section_when_pacing_also_asks_for_one(self):
        know(self.u, **{DEP.replace("-", "_"): 0.85, OTHER.replace("-", "_"): 0.82})
        slow_math(self.u)
        Section.objects.get_or_create(slug="act-math", defaults={"exam": "act", "name": "Math", "seconds_per_question": 67})
        _, _, picks = recommender.ranked(self.u)
        timed = [p for p in picks if p.kind == "timed_set"]
        self.assertEqual(len(timed), 1)
        self.assertEqual(timed[0].start, {"mode": "timed", "subject": "act-math"})
        self.assertIn("longer than the test clock allows", timed[0].reason)  # the pacing pick, with its why

    def test_history_reads_the_last_90_days_only(self):
        fail_checks(self.u, DEP_QUESTIONS[:1])
        self.assertEqual(recommender.Catalog(self.u, "ACT").checks.get(DEP), (1, 0))
        Answer.objects.filter(user=self.u).update(created_at=timezone.now() - timedelta(days=recommender.HISTORY_DAYS + 1))
        self.assertIsNone(recommender.Catalog(self.u, "ACT").checks.get(DEP))

    def test_mastered_skills_are_not_candidates(self):
        know(self.u)
        map_lesson(DEP)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick


class RankingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def test_value_is_points_times_one_minus_p_known(self):
        u = student()
        know(u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.9})
        map_lesson(DEP)
        _, basis, picks = recommender.ranked(u)
        pick = next(p for p in picks if p.skill == DEP)
        self.assertEqual(basis, "predicted_points")
        self.assertGreater(pick.extra["own_points"], 0)
        self.assertAlmostEqual(pick.value, pick.extra["own_points"] * (1 - 0.3))
        self.assertAlmostEqual(pick.points, pick.extra["own_points"])
        self.assertRegex(pick.reason, r"could add (about \d+ points?|about half a point|a little) to your predicted ACT score")

    def test_without_a_predictor_value_is_weakness(self):
        u = student(exam="sat", email="sat@example.com")
        know(u, **{OTHER.replace("-", "_"): 0.25})
        map_lesson(OTHER)
        _, basis, picks = recommender.ranked(u)
        self.assertEqual(basis, "weakness")
        self.assertAlmostEqual(next(p for p in picks if p.skill == OTHER).value, 0.75)


class BehaviorTests(TestCase):
    def setUp(self):
        self.u = student()
        know(self.u)

    def test_section_strategy_unit_beats_a_whole_test_one(self):
        whole = lesson("km-whole-pacing", "Whole-test pacing")
        whole.behaviors = ["pacing_too_slow"]
        whole.save()
        from learning.models import Chapter, Domain

        dom = Domain.objects.create(slug="km-act-math-strategy", name="Math strategy", code="ACT-MATH-U00", test="ACT",
                                    section_code="MATH", is_strategy=True, behaviors=["pacing_too_slow"])
        ch = Chapter.objects.create(domain=dom, slug="km-math-strategy-ch", name="Pacing")
        own = ch.lessons.create(slug="km-math-pacing", title="Math pacing", minutes=8, steps=[])
        slow_math(self.u)
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual(pick["to"], f"/app/lessons/{own.slug}")  # the unit's behaviors count for its lessons

    def test_desmos_underused_gets_a_desmos_video(self):
        les = lesson("km-desmos-home")
        video(None, "DESMOS", les.slug, test="ACT")
        real = content.question_tags
        att = sitting(self.u)
        with patch.object(content, "question_tags", lambda q: dataclasses.replace(real(q), desmos_able=True)), \
                patch("knowledge.signals.apply_answer"):
            for slug in MATH_SLUGS[:6]:
                answer(self.u, question(slug), att, seconds=30, response={"desmos_used": False})
            pick = recommender.next_up(self.u)["pick"]
        self.assertEqual((pick["kind"], pick["title"]), ("video", "Watch: Desmos video"))
        self.assertEqual(pick["reason"], "You used Desmos on almost none of your recent ACT Math questions where it saves time.")

    def test_a_flag_without_content_adds_nothing(self):
        slow_math(self.u)
        kinds = [p.kind for p in recommender.ranked(self.u)[2]]
        self.assertNotIn("strategy", kinds)
        self.assertIn("timed_set", kinds)


class SkillKnowledgeUntouched(TestCase):
    def test_helpers_do_not_move_knowledge(self):
        u = student()
        know(u, **{DEP.replace("-", "_"): 0.3})
        fail_checks(u)
        self.assertEqual(SkillKnowledge.objects.get(user=u, skill=DEP).p_known, 0.3)


class HabitsTests(TestCase):
    URL = "/api/knowledge/behaviors/?test=ACT"

    def setUp(self):
        self.u = student()
        know(self.u)
        self.client.force_login(self.u)

    def test_each_flag_comes_with_its_sentence_and_fix(self):
        strategy = lesson("km-act-math-pacing", "Pacing the Math section")
        strategy.behaviors = ["pacing_too_slow"]
        strategy.save()
        slow_math(self.u)
        body = self.client.get(self.URL).json()
        self.assertEqual(body["flags"], ["pacing_too_slow"])
        self.assertEqual(body["habits"], [{
            "section": "MATH", "section_name": "Math", "flag": "pacing_too_slow", "label": "Slow pacing",
            "sentence": "Your recent ACT Math answers took longer than the test clock allows.",
            "fix": {"kind": "strategy", "title": "Strategy: Pacing the Math section", "minutes": strategy.minutes,
                    "to": "/app/lessons/km-act-math-pacing", "start": None},
        }])

    def test_a_pacing_flag_without_a_unit_offers_a_timed_set(self):
        slow_math(self.u)
        fix = self.client.get(self.URL).json()["habits"][0]["fix"]
        self.assertEqual((fix["kind"], fix["title"], fix["start"]),
                         ("timed_set", "Timed set: ACT Math", {"mode": "timed", "subject": "act-math"}))

    def test_no_flags_no_habits(self):
        body = self.client.get(self.URL).json()
        self.assertEqual((body["flags"], body["habits"]), ([], []))
