"""Plan v1: today's items filling the daily goal, behind the `plan_v1` flag."""
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning.management.commands.load_content import load_content
from learning.models import DailyActivity, LessonProgress, Question, ReviewItem, Skill, StudyProfile, Video
from ops.models import FeatureFlag

from . import content, goals, plan, recommender
from .models import DailyGoalHit, SkillKnowledge
from .tests import question, user
from .tests_predict import MATH_SLUGS
from .tests_recommend import DEP, PRE, know, map_lesson, one_sentence, student

_SOURCE = content.SOURCE
OTHER = "BOTH-MATH-U01-S01"  # Solving linear equations: no prerequisites of its own


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def flag_on(rollout=100):
    FeatureFlag.objects.update_or_create(key=plan.FLAG, defaults={"enabled": True, "rollout": rollout})


def total(p):
    return sum(i["minutes"] for i in p["items"])


def practice_questions(code, n=12):
    """Practice-pool questions on the legacy app skill the crosswalk maps to `code`."""
    legacy = content.legacy_skills(code)[0]
    base = question(MATH_SLUGS[0])  # makes the km-math section/domain
    skill, _ = Skill.objects.get_or_create(slug=legacy, defaults={"domain": base.skill.domain, "name": legacy})
    for i in range(n):
        Question.objects.create(skill=skill, slug=f"km-{legacy}-{i}", prompt="?", choices=["a", "b", "c", "d"],
                                answer=0, explanation="e")
    return legacy


def flag_off():
    FeatureFlag.objects.update_or_create(key=plan.FLAG, defaults={"enabled": False})


class FlagTests(TestCase):
    def test_on_by_default_off_by_ops_row_or_rollout(self):
        u = student(daily=20)
        row = FeatureFlag.objects.get(key=plan.FLAG)  # migration knowledge 0006 inserts it, on at 100%
        self.assertEqual((row.enabled, row.rollout), (True, 100))
        self.assertTrue(plan.today(u)["enabled"])
        flag_off()
        self.assertEqual(plan.today(u), {"enabled": False, "items": []})
        flag_on(rollout=0)
        self.assertFalse(plan.today(u)["enabled"])
        flag_on(rollout=100)
        self.assertTrue(plan.today(u)["enabled"])

    def test_no_row_falls_back_to_the_code_default_and_the_setting(self):
        u = student(daily=20)
        FeatureFlag.objects.filter(key=plan.FLAG).delete()
        self.assertTrue(plan.today(u)["enabled"])
        with self.settings(KNOWLEDGE_FLAG_DEFAULTS={plan.FLAG: False}):
            self.assertFalse(plan.today(u)["enabled"])
        from .flags import is_on

        self.assertFalse(is_on("some-other-flag", u))  # flags without a default stay off

    def test_migration_enables_an_existing_disabled_row(self):
        import importlib

        from django.apps import apps as live_apps

        mig = importlib.import_module("knowledge.migrations.0006_plan_v1_on")
        FeatureFlag.objects.filter(key=plan.FLAG).update(enabled=False, rollout=20, description="ops note")
        mig.enable(live_apps, None)
        row = FeatureFlag.objects.get(key=plan.FLAG)
        self.assertEqual((row.enabled, row.rollout, row.description), (True, 100, "ops note"))
        self.assertEqual(FeatureFlag.objects.filter(key=plan.FLAG).count(), 1)

    def test_api(self):
        u = student(daily=20)
        self.client.force_login(u)
        flag_off()
        self.assertEqual(self.client.get("/api/knowledge/plan/").json(), {"enabled": False, "items": []})
        flag_on()
        res = self.client.get("/api/knowledge/plan/")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()["enabled"])
        self.client.force_login(user("parent@example.com", role="parent"))
        self.assertEqual(self.client.get("/api/knowledge/plan/").status_code, 403)
        self.client.logout()
        self.assertIn(self.client.get("/api/knowledge/plan/").status_code, (401, 403))


class FillTests(TestCase):
    def setUp(self):
        flag_on()

    def test_twenty_daily_minutes_gets_about_twenty_minutes(self):
        """Acceptance: a student with 20 daily minutes gets about 20 minutes of items."""
        u = student(daily=20)
        know(u, **{DEP.replace("-", "_"): 0.3, OTHER.replace("-", "_"): 0.4, PRE.replace("-", "_"): 0.5})
        for code in (DEP, OTHER, PRE):
            map_lesson(code, minutes=10)
        p = plan.today(u)
        self.assertEqual((p["daily_minutes"], p["total_minutes"]), (20, total(p)))
        self.assertLessEqual(abs(total(p) - 20), 20 * plan.SLACK_SHARE)
        self.assertEqual([i["kind"] for i in p["items"]], ["lesson", "lesson"])
        self.assertTrue(all(one_sentence(i["reason"]) for i in p["items"]))

    def test_skill_practice_is_sized_by_pace(self):
        u = student(daily=20)
        know(u, **{DEP.replace("-", "_"): 0.3})
        map_lesson(DEP, minutes=10)
        slug = practice_questions(OTHER)
        SkillKnowledge.objects.filter(user=u, skill=OTHER).update(p_known=0.6)
        p = plan.today(u)
        kinds = [i["kind"] for i in p["items"]]
        self.assertEqual(kinds[0], "lesson")
        top = p["items"][-1]
        self.assertEqual(top["kind"], "practice")
        self.assertEqual(top["start"], {"mode": "skill", "skill": slug, "length": 10})
        self.assertEqual(top["minutes"], 12)  # 10 x 67 s = 11.2 min, rounded up
        self.assertLessEqual(abs(total(p) - 20), 20 * plan.SLACK_SHARE)

        # A 30-minute goal leaves 8 minutes: topped up with a 5-question set (6 min), the largest that fits.
        StudyProfile.objects.filter(user=u).update(daily_minutes=30)
        p = plan.today(u)
        self.assertEqual([(i["kind"], i["minutes"]) for i in p["items"]], [("lesson", 10), ("practice", 12), ("practice", 6)])
        self.assertEqual(p["items"][-1]["start"]["length"], 5)
        self.assertEqual(p["items"][-1]["reason"],
                         f"A 5-question set on {content.skill(OTHER).title} fills the rest of your 30-minute goal.")

    def test_due_review_uses_est_seconds(self):
        u = student(daily=20)
        know(u)
        for slug in MATH_SLUGS[:3]:
            ReviewItem.objects.create(user=u, question=question(slug), times_missed=1, last_missed_at=timezone.now())
        p = plan.today(u)
        review = next(i for i in p["items"] if i["kind"] == "review")
        self.assertEqual(review["minutes"], 4)  # 3 untagged ACT Math items at 67 s = 201 s
        self.assertEqual(review["reason"], "3 questions you missed are due for review today.")

    def test_video_target_minutes(self):
        u = student(daily=20)
        know(u, **{DEP.replace("-", "_"): 0.3})
        les = map_lesson(DEP)
        other = map_lesson(OTHER)
        LessonProgress.objects.create(user=u, lesson=les, completed_at=timezone.now())
        skill = Skill.objects.create(slug="km-cm-dep", name="Dep", domain=les.chapter.domain, code=DEP)
        v = Video.objects.create(video_id="BOTH-MATH-U05-S01-EXP-01", title="Factoring to solve", type="EXP",
                                 test="BOTH", section_code="MATH", lesson_slugs=[other.slug], target_minutes=6.2,
                                 status=Video.Status.PUBLISHED, mux_playback_id="abc123")
        v.skills.add(skill)
        p = plan.today(u)
        self.assertEqual([(i["kind"], i["minutes"]) for i in p["items"]], [("video", 7)])

    def test_bigger_goal_takes_more_items_and_skips_ones_that_overflow(self):
        u = student(daily=30)
        know(u, **{DEP.replace("-", "_"): 0.1, OTHER.replace("-", "_"): 0.5})
        map_lesson(DEP, minutes=40)
        map_lesson(OTHER, minutes=10)
        p = plan.today(u)
        self.assertEqual([i["skill"] for i in p["items"]], [OTHER])  # 40 minutes would overflow 30
        StudyProfile.objects.filter(user=u).update(daily_minutes=50)
        self.assertEqual([i["skill"] for i in plan.today(u)["items"]], [DEP, OTHER])

    def test_nothing_past_the_limit_even_when_nothing_else_fits(self):
        u = student(daily=10)
        know(u, **{DEP.replace("-", "_"): 0.1})
        map_lesson(DEP, minutes=25)
        p = plan.today(u)
        self.assertEqual((p["limit_minutes"], p["items"]), (11, []))  # floor(10 x 1.15); the 25-minute lesson is out
        self.assertEqual(recommender.next_up(u)["pick"]["minutes"], 25)  # next-up still offers its one pick

    def test_limit_is_floor_of_budget_times_1_15_and_counts_the_top_up(self):
        self.assertEqual([plan.limit_for(b) for b in (5, 10, 20, 30, 45)], [5, 11, 23, 34, 51])
        u = student(daily=20)
        know(u, **{DEP.replace("-", "_"): 0.3, OTHER.replace("-", "_"): 0.6})
        map_lesson(DEP, minutes=13)
        practice_questions(OTHER)
        p = plan.today(u)
        # 7 minutes left: a 5-question set (6 min) fits 7 + 1 and the 23-minute limit; 10 questions (12) don't
        self.assertEqual([(i["kind"], i["minutes"]) for i in p["items"]], [("lesson", 13), ("practice", 6)])
        self.assertLessEqual(p["total_minutes"], p["limit_minutes"])

    def test_top_up_rounding_never_crosses_the_limit(self):
        u = student(daily=10)
        know(u, **{DEP.replace("-", "_"): 0.3, OTHER.replace("-", "_"): 0.6})
        map_lesson(DEP, minutes=6)
        practice_questions(OTHER)
        p = plan.today(u)
        # 4 minutes left, so a 5-question set (6 min) fits 4 + 1? No: 6 > 5. And 6 + 6 > 11 anyway.
        self.assertEqual([(i["kind"], i["minutes"]) for i in p["items"]], [("lesson", 6)])
        self.assertLessEqual(p["total_minutes"], p["limit_minutes"])

    def test_gates_may_run_past_the_limit(self):
        u = student(daily=10, diagnostic=False)
        with patch.object(recommender, "_diagnostic_minutes", return_value=45):
            p = plan.today(u)
        self.assertEqual([i["kind"] for i in p["items"]], ["diagnostic"])
        self.assertGreater(p["total_minutes"], p["limit_minutes"])  # one item the student starts on purpose

    def test_budget_is_what_is_left_today(self):
        u = student(daily=30)
        know(u, **{DEP.replace("-", "_"): 0.3, OTHER.replace("-", "_"): 0.4})
        map_lesson(DEP, minutes=10), map_lesson(OTHER, minutes=10)
        self.assertEqual(plan.today(u)["budget_minutes"], 30)
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=15 * 60)
        p = plan.today(u)
        self.assertEqual((p["budget_minutes"], p["limit_minutes"]), (15, 17))
        self.assertEqual(len(p["items"]), 1)  # two 10-minute lessons no longer fit
        DailyActivity.objects.filter(user=u).update(seconds=29 * 60)
        self.assertEqual(plan.today(u)["budget_minutes"], recommender.MIN_SLOT_MINUTES)  # same floor as next-up

    def test_goal_met_means_an_empty_plan_but_next_up_still_offers_one(self):
        u = student(daily=20)
        know(u, **{DEP.replace("-", "_"): 0.3})
        map_lesson(DEP, minutes=10)
        self.assertFalse(plan.today(u)["goal_met"])
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=20 * 60)
        p = plan.today(u)
        self.assertEqual((p["goal_met"], p["items"], p["total_minutes"]), (True, [], 0))
        self.assertEqual((p["budget_minutes"], p["limit_minutes"]), (10, 11))  # the floor and its cap, for the record
        self.assertEqual(recommender.next_up(u)["pick"]["skill"], DEP)  # one optional pick
        DailyActivity.objects.filter(user=u).update(seconds=45 * 60)
        self.assertEqual(plan.today(u)["items"], [])

    def test_cap_is_measured_against_the_floored_budget(self):
        u = student(daily=30)
        know(u, **{DEP.replace("-", "_"): 0.3})
        map_lesson(DEP, minutes=11)
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=26 * 60)  # 4 left, floored to 10
        p = plan.today(u)
        self.assertEqual((p["budget_minutes"], p["limit_minutes"]), (10, 11))
        self.assertEqual([i["minutes"] for i in p["items"]], [11])  # fits floor(10 x 1.15)

    def test_zero_goal_means_five_minutes(self):
        u = student(daily=0)
        self.assertEqual(recommender.context(u).daily_minutes, goals.MIN_GOAL_MINUTES)
        self.assertEqual(recommender.next_up(u)["daily_goal"]["minutes"], 5)
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=5 * 60)
        self.assertEqual(len(goals.check_daily_goal(u)), 1)
        self.assertEqual(DailyGoalHit.objects.get(user=u).goal_minutes, 5)

    def test_no_profile_keeps_the_30_minute_default(self):
        u = user("noprofile@example.com")
        self.assertEqual(recommender.context(u).daily_minutes, 30)
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=29 * 60)
        self.assertEqual(goals.check_daily_goal(u), [])

    def test_no_diagnostic_means_the_plan_is_the_diagnostic(self):
        u = student(daily=20, diagnostic=False)
        map_lesson(DEP)
        self.assertEqual([i["kind"] for i in plan.today(u)["items"]], ["diagnostic"])


def cross_exam_skills(items, exam):
    """Slugs in `start.skill`, a practice `to` URL (`/app/practice?skill=...`) or a lesson URL (`/app/lessons/<slug>`),
    and the ones among them that belong to the other exam."""
    from urllib.parse import parse_qs, urlparse

    other = "sat-" if exam == "act" else "act-"
    slugs = []
    for i in items:
        if (i.get("start") or {}).get("skill"):
            slugs.append(i["start"]["skill"])
        url = urlparse(i.get("to") or "")
        if url.path == "/app/practice":
            slugs += parse_qs(url.query).get("skill", [])
        elif url.path.startswith("/app/lessons/"):
            slugs.append(url.path.rsplit("/", 1)[-1])
    return slugs, [s for s in slugs if s.startswith(other)]


class RealContentTests(TestCase):
    """The acceptance check on the shapes the app really has: legacy lessons and practice questions from
    `load_content`, an ACT form, and skills at their crosswalked legacy tags (no hand-made fixtures)."""

    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        flag_on()

    def test_twenty_daily_minutes_gets_about_twenty_minutes_on_real_content(self):
        for exam in ("act", "sat"):
            u = student(f"real-{exam}@example.com", exam=exam, daily=20)
            know(u, default=0.3)
            p = plan.today(u)
            self.assertTrue(p["items"], exam)
            self.assertLessEqual(p["total_minutes"], plan.limit_for(20), exam)
            self.assertGreaterEqual(p["total_minutes"], 20 - plan.TOP_UP_MIN_MINUTES, exam)
            self.assertTrue(all(one_sentence(i["reason"]) for i in p["items"]), exam)
            other = "/sat" if exam == "act" else "/act"
            self.assertFalse([i for i in p["items"] if other in (i.get("to") or "")], exam)
            # start.skill and practice URLs too, over the plan and every ranked pick it could draw from
            ranked = [pk.as_dict() for pk in recommender.ranked(u)[2]]
            slugs, leaks = cross_exam_skills(p["items"] + ranked, exam)
            self.assertTrue(slugs, exam)  # the check has something to look at
            self.assertTrue(all(s.startswith(f"{exam}-") for s in slugs), (exam, slugs))
            self.assertFalse(leaks, exam)
