"""Plan v1: today's items filling the daily goal, behind the `plan_v1` flag."""
from django.test import TestCase
from django.utils import timezone

from learning.models import LessonProgress, Question, ReviewItem, Skill, StudyProfile, Video
from ops.models import FeatureFlag

from . import content, plan
from .models import SkillKnowledge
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


class FlagTests(TestCase):
    def test_off_by_default_and_by_rollout(self):
        u = student(daily=20)
        self.assertEqual(plan.today(u), {"enabled": False, "items": []})
        flag_on(rollout=0)
        self.assertFalse(plan.today(u)["enabled"])
        flag_on(rollout=100)
        self.assertTrue(plan.today(u)["enabled"])

    def test_api(self):
        u = student(daily=20)
        self.client.force_login(u)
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

    def test_one_long_item_when_nothing_fits(self):
        u = student(daily=10)
        know(u, **{DEP.replace("-", "_"): 0.1})
        map_lesson(DEP, minutes=25)
        self.assertEqual([i["minutes"] for i in plan.today(u)["items"]], [25])

    def test_no_diagnostic_means_the_plan_is_the_diagnostic(self):
        u = student(daily=20, diagnostic=False)
        map_lesson(DEP)
        self.assertEqual([i["kind"] for i in plan.today(u)["items"]], ["diagnostic"])
