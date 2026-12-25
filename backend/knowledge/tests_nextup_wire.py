"""W-nextup-wire: the home hub, lesson ends and ACT-DX1 results read the live knowledge model.

- next-up moves off a weak skill once practice fixes it (it reads live knowledge, not the diagnostic snapshot);
- plan v1 is on by default and fills the daily goal;
- with little or no published content, next-up and the plan still offer a real page, never nothing;
- the endpoints are students-only and only ever read the student's own data;
- ACT-DX1 "Likely priorities" link to the pick that works on them.
"""
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning.management.commands.load_content import load_content
from learning.models import Answer, Attempt, DailyActivity, Question, Skill

from . import content, plan, recommender, services
from .models import SkillKnowledge
from .tests import question, user
from .tests_recommend import know, map_lesson, one_sentence, student

_SOURCE = content.SOURCE
WEAK = "BOTH-MATH-U08-S01"  # its fixture questions: a01-m-01, a01-m-14, a01-m-35
WEAK_SLUGS = ("a01-m-01", "a01-m-14", "a01-m-35")
OTHER = "BOTH-MATH-U01-S01"  # Solving linear equations: no prerequisites of its own
APP_PATHS = ("/app/lessons/", "/app/practice", "/app/review", "/app/games/", "/app/act-diagnostic", "/app/assessments",
             "/app/act-tests", "/app/act-test/", "/app/courses")


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def p_of(u, code):
    return SkillKnowledge.objects.get(user=u, skill=code).p_known


def real_page(item):
    return bool(item.get("to")) and item["to"].startswith(APP_PATHS)


class LiveKnowledgeTests(TestCase):
    """Acceptance: a seeded student with a diagnostic, then practice that fixes the weak skill."""

    def setUp(self):
        self.u = student(daily=20)
        know(self.u, **{WEAK.replace("-", "_"): 0.5, OTHER.replace("-", "_"): 0.6})
        self.dx = Attempt.objects.get(user=self.u, kind=Attempt.Kind.DIAGNOSTIC)
        self.qs = [question(s) for s in WEAK_SLUGS]
        for q in self.qs:  # the diagnostic: every WEAK question missed
            Answer.objects.create(user=self.u, question=q, attempt=self.dx, choice=1, correct=False,
                                  source=Answer.Source.DIAGNOSTIC)
        services.apply_attempt(self.dx)
        self.weak_lesson, self.other_lesson = map_lesson(WEAK), map_lesson(OTHER)
        self.client.force_login(self.u)

    def test_next_up_moves_off_a_skill_once_practice_fixes_it(self):
        self.assertLess(p_of(self.u, WEAK), 0.5)  # the diagnostic lowered it
        before = self.client.get("/api/knowledge/next-up/").json()["pick"]
        self.assertEqual((before["skill"], before["to"]), (WEAK, f"/app/lessons/{self.weak_lesson.slug}"))
        self.assertTrue(one_sentence(before["reason"]))
        self.assertIn(WEAK, [i.get("skill") for i in self.client.get("/api/knowledge/plan/").json()["items"]])

        # Practice through the live path (post_save on Answer), never touching SkillKnowledge directly.
        for n in range(60):
            if p_of(self.u, WEAK) >= recommender.CANDIDATE_BELOW:
                break
            Answer.objects.create(user=self.u, question=self.qs[n % 3], choice=0, correct=True,
                                  source=Answer.Source.PRACTICE)
        self.assertGreaterEqual(p_of(self.u, WEAK), recommender.CANDIDATE_BELOW)

        after = self.client.get("/api/knowledge/next-up/").json()["pick"]
        self.assertEqual((after["skill"], after["to"]), (OTHER, f"/app/lessons/{self.other_lesson.slug}"))
        items = self.client.get("/api/knowledge/plan/").json()["items"]
        self.assertNotIn(WEAK, [i.get("skill") for i in items])
        self.assertEqual(items[0]["skill"], OTHER)


class PlanDefaultTests(TestCase):
    def test_plan_v1_is_on_by_default_and_fills_daily_minutes(self):
        u = student(daily=20)
        codes = [c for c, i in content.skills().items()
                 if i.section_on("ACT") == "MATH" and not i.whole_test and not content.hard_prerequisites(c)][:3]
        know(u, **{c.replace("-", "_"): 0.3 for c in codes})
        for c in codes:
            map_lesson(c, minutes=10)
        self.client.force_login(u)
        p = self.client.get("/api/knowledge/plan/").json()  # no flag set up by the test: the default
        self.assertTrue(p["enabled"])
        self.assertEqual(p["daily_minutes"], 20)
        self.assertGreaterEqual(p["total_minutes"], 20 - 20 * plan.SLACK_SHARE)
        self.assertLessEqual(p["total_minutes"], plan.limit_for(20))
        self.assertTrue(all(real_page(i) and one_sentence(i["reason"]) for i in p["items"]))


class LittleContentTests(TestCase):
    """Almost nothing is published at launch: the card and the plan still offer a real page."""

    def setUp(self):
        self.u = student(daily=20)
        know(self.u, default=0.3)  # every skill a candidate, but there are no lessons, videos or practice
        self.ready = patch.object(content, "ready_interactives", return_value=[])  # and no ready games
        self.ready.start()
        self.addCleanup(self.ready.stop)
        self.client.force_login(self.u)

    def test_no_content_at_all_offers_the_course_page(self):
        pick = self.client.get("/api/knowledge/next-up/").json()["pick"]
        self.assertEqual((pick["kind"], pick["to"], pick["fallback"]), ("course", "/app/courses", True))
        self.assertTrue(one_sentence(pick["reason"]))
        p = self.client.get("/api/knowledge/plan/").json()
        self.assertEqual(p["items"], [pick])  # the plan is never empty while the goal is open

    def test_practice_questions_alone_give_mixed_practice(self):
        section_skill = question("km-unmapped-1").skill  # an ACT practice question with no course-map tag
        Question.objects.create(skill=section_skill, slug="km-unmapped-2", prompt="?", choices=["a", "b"], answer=0,
                                explanation="e")
        pick = self.client.get("/api/knowledge/next-up/").json()["pick"]
        self.assertEqual((pick["kind"], pick["to"], pick["start"]), ("practice", "/app/practice", {"mode": "pick"}))
        self.assertTrue(pick["fallback"])
        self.assertIn("weakest skills", pick["reason"])
        p = self.client.get("/api/knowledge/plan/").json()
        self.assertEqual([i["kind"] for i in p["items"]], ["practice"])
        self.assertLessEqual(p["total_minutes"], plan.limit_for(20))

    def test_a_due_review_beats_the_fallback(self):
        from learning.models import ReviewItem

        ReviewItem.objects.create(user=self.u, question=question("a01-m-02"), times_missed=1,
                                  last_missed_at=timezone.now())
        pick = self.client.get("/api/knowledge/next-up/").json()["pick"]
        self.assertEqual((pick["kind"], pick["to"]), ("review", "/app/review"))
        self.assertNotIn("fallback", pick)

    def test_goal_met_empties_the_plan_but_the_card_still_has_a_pick(self):
        DailyActivity.objects.create(user=self.u, date=timezone.localdate(), seconds=25 * 60)
        p = self.client.get("/api/knowledge/plan/").json()
        self.assertEqual((p["goal_met"], p["items"]), (True, []))
        self.assertEqual(self.client.get("/api/knowledge/next-up/").json()["pick"]["kind"], "course")

    def test_no_diagnostic_still_sends_to_the_diagnostic(self):
        u = student("nodx@example.com", diagnostic=False)
        self.client.force_login(u)
        self.assertEqual(self.client.get("/api/knowledge/next-up/").json()["pick"]["to"], "/app/act-diagnostic")
        self.assertEqual([i["kind"] for i in self.client.get("/api/knowledge/plan/").json()["items"]], ["diagnostic"])


class RealContentTests(TestCase):
    """On the real launch catalog (load_content), every next-up and plan item opens a real page."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_every_item_is_a_real_page(self):
        for i, exam in enumerate(("act", "sat")):
            u = student(f"real{i}@example.com", exam=exam, daily=20)
            know(u, default=0.3)
            self.client.force_login(u)
            pick = self.client.get("/api/knowledge/next-up/").json()["pick"]
            self.assertTrue(real_page(pick), pick)
            items = self.client.get("/api/knowledge/plan/").json()["items"]
            self.assertTrue(items)
            self.assertTrue(all(real_page(it) for it in items), items)


class PermissionTests(TestCase):
    URLS = ("/api/knowledge/next-up/", "/api/knowledge/plan/")

    def test_students_only(self):
        self.client.force_login(user("parent@example.com", role="parent"))
        for url in self.URLS:
            self.assertEqual(self.client.get(url).status_code, 403, url)
        self.client.logout()
        for url in self.URLS:
            self.assertIn(self.client.get(url).status_code, (401, 403), url)

    def test_own_data_only(self):
        a, b = student("a@example.com", daily=20), student("b@example.com", daily=20)
        know(a, **{WEAK.replace("-", "_"): 0.3})
        know(b, **{OTHER.replace("-", "_"): 0.3})
        map_lesson(WEAK), map_lesson(OTHER)
        self.client.force_login(b)
        self.assertEqual(self.client.get("/api/knowledge/next-up/").json()["pick"]["skill"], OTHER)
        self.assertNotIn(WEAK, str(self.client.get("/api/knowledge/plan/").json()))
        dx = Attempt.objects.get(user=a, kind=Attempt.Kind.DIAGNOSTIC)
        self.assertEqual(self.client.get(f"/api/knowledge/dx-priorities/{dx.pk}/").status_code, 404)


class DxPriorityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)

    def setUp(self):
        from learning.tests import _sit_act_dx

        self.u = user("dx@example.com")
        self.client.force_login(self.u)
        self.client.post("/api/learning/profile/", {"exam": "act", "target_score": 28, "finish": True},
                         content_type="application/json")
        self.pk = _sit_act_dx(self.client, include_science=False, fill="example")
        self.focus = Attempt.objects.get(pk=self.pk).results["priorities"]["focus_first"]

    def test_each_priority_comes_back_in_order_with_a_real_link_or_none(self):
        r = self.client.get(f"/api/knowledge/dx-priorities/{self.pk}/")
        self.assertEqual(r.status_code, 200)
        rows = r.json()["priorities"]
        self.assertEqual([x["label"] for x in rows], [p["label"] for p in self.focus])
        self.assertTrue(rows)
        for x in rows:
            self.assertTrue(x["pick"] is None or real_page(x["pick"]), x)

    def test_a_priority_links_to_the_recommenders_pick_on_its_skills(self):
        SkillKnowledge.objects.filter(user=self.u).delete()
        know(self.u, **{WEAK.replace("-", "_"): 0.3})
        les = map_lesson(WEAK)
        with patch("knowledge.links.skill_codes", return_value={WEAK}):
            rows = self.client.get(f"/api/knowledge/dx-priorities/{self.pk}/").json()["priorities"]
        self.assertEqual(rows[0]["pick"]["to"], f"/app/lessons/{les.slug}")
        self.assertEqual(rows[0]["pick"]["skill"], WEAK)

    def test_falls_back_to_practice_on_the_questions_skill(self):
        dx_q = Question.objects.filter(diagnostic_module__diagnostic__code="ACT-DX1").select_related("skill").first()
        from learning.act_diagnostic_scoring import category_of
        from learning.act_dx import SECTION_KEY

        key = (SECTION_KEY[dx_q.diagnostic_module.section.slug], category_of(dx_q.subskill_code))
        att = Attempt.objects.get(pk=self.pk)
        att.results = {**att.results, "priorities": {"focus_first": [
            {"section": key[0], "category": key[1], "label": "Test category", "status": "focus", "est_section_gain": 1.0}]}}
        att.save(update_fields=["results"])
        Question.objects.create(skill=dx_q.skill, slug="km-dx-practice", prompt="?", choices=["a", "b"], answer=0,
                                explanation="e")
        with patch("knowledge.links.skill_codes", return_value=set()):
            row = self.client.get(f"/api/knowledge/dx-priorities/{self.pk}/").json()["priorities"][0]
        self.assertEqual(row["pick"]["kind"], "practice")
        self.assertTrue(row["pick"]["to"].startswith("/app/practice?skill="))
        self.assertTrue(Skill.objects.filter(slug=row["pick"]["start"]["skill"]).exists())

    def test_students_only_and_own_attempt(self):
        self.client.force_login(student("other@example.com"))
        self.assertEqual(self.client.get(f"/api/knowledge/dx-priorities/{self.pk}/").status_code, 404)
        self.client.force_login(user("p2@example.com", role="parent"))
        self.assertEqual(self.client.get(f"/api/knowledge/dx-priorities/{self.pk}/").status_code, 403)
