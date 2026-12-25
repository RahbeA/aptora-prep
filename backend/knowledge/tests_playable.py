"""Every pick can be opened right now (no lock screens), the ACT diagnostic's top priority leads the plan, and
reasons read like plain language."""
import re
from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning.courses import lesson_payload
from learning.management.commands.load_content import load_content
from learning.models import Attempt, Chapter, Domain, Lesson, Section, Skill

from . import content, plan, recommender
from .models import SkillKnowledge
from .tests import user
from .tests_recommend import DEP, PRE, know, map_lesson, one_sentence, student

_SOURCE = content.SOURCE
WEAK = "BOTH-MATH-U08-S01"
OTHER = "BOTH-MATH-U01-S01"


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def gated_lesson(slug, title, requires=None):
    """A lesson in its own chapter with one app skill, which `requires` (another such lesson's skill)."""
    section, _ = Section.objects.get_or_create(slug="act-math", defaults={"exam": "act", "name": "Math"})
    domain, _ = Domain.objects.get_or_create(slug="km-rec-dom", defaults={"section": section, "name": "D"})
    chapter = Chapter.objects.create(domain=domain, slug=f"ch-{slug}"[:50], name=title)
    skill = Skill.objects.create(domain=domain, chapter=chapter, slug=f"sk-{slug}"[:50], name=title)
    les = Lesson.objects.create(chapter=chapter, slug=slug, title=title, minutes=8, steps=[])
    les.skills.add(skill)
    if requires is not None:
        skill.prerequisites.add(requires.skills.first())
    return les


def lesson_picks(picks):
    return [p for p in picks if p.to.startswith(recommender.LESSON_URL)]


class PlayableTests(TestCase):
    def setUp(self):
        self.u = student()
        know(self.u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.6})  # the pick is DEP's own lesson
        self.first = gated_lesson("km-first-step", "Section order and timing")
        self.locked = gated_lesson(content.skill(DEP).lesson_slug, content.skill(DEP).title, requires=self.first)

    def test_a_locked_lesson_is_never_the_pick(self):
        """The lesson page would lock DEP's lesson (its chapter needs "Section order and timing" at Familiar), so
        next-up and the plan send the student to that prerequisite's lesson instead."""
        self.assertTrue(lesson_payload(self.u, self.locked)["locked"])
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual((pick["kind"], pick["to"]), ("lesson", f"/app/lessons/{self.first.slug}"))
        self.assertEqual(pick["title"], "Lesson: Section order and timing")
        self.assertEqual(pick["reason"],
                         f"Section order and timing comes first because it unlocks {content.skill(DEP).title}.")
        items = plan.build(self.u)["items"]
        self.assertTrue(items)
        for item in items + [pick]:
            if item["to"].startswith("/app/lessons/"):
                les = Lesson.objects.get(slug=item["to"].rsplit("/", 1)[1])
                self.assertFalse(lesson_payload(self.u, les)["locked"], item)

    def test_walks_down_more_than_one_lock(self):
        Lesson.objects.filter(pk=self.first.pk).update(slug="km-middle")
        middle = Lesson.objects.get(pk=self.first.pk)
        root = gated_lesson("km-root", "Root lesson")
        middle.skills.first().prerequisites.add(root.skills.first())
        self.assertTrue(lesson_payload(self.u, middle)["locked"])
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual(pick["to"], "/app/lessons/km-root")
        # Two lessons still stand before the locked one, so "unlocks" would promise too much.
        self.assertEqual(pick["reason"], f"Root lesson is a step toward {content.skill(DEP).title}.")

    def test_a_second_unmet_prerequisite_is_a_step_not_an_unlock(self):
        also = gated_lesson("km-also", "Also needed")
        self.locked.skills.first().prerequisites.add(also.skills.first())
        pick = recommender.next_up(self.u)["pick"]
        self.assertIn(pick["to"], ("/app/lessons/km-first-step", "/app/lessons/km-also"))
        self.assertTrue(pick["reason"].endswith(f" is a step toward {content.skill(DEP).title}."), pick["reason"])

    def test_one_check_question_is_singular(self):
        self.assertEqual(recommender._plural(1, "check question"), "1 check question")

    def test_a_started_lesson_stays_the_pick(self):
        from learning.models import LessonProgress

        LessonProgress.objects.create(user=self.u, lesson=self.locked)  # the page opens a lesson already started
        self.assertFalse(lesson_payload(self.u, self.locked)["locked"])
        self.assertEqual(recommender.next_up(self.u)["pick"]["to"], f"/app/lessons/{self.locked.slug}")

    def test_a_prerequisite_cycle_falls_back_instead_of_looping(self):
        self.first.skills.first().prerequisites.add(self.locked.skills.first())
        self.assertTrue(lesson_payload(self.u, self.first)["locked"])
        _, _, picks = recommender.ranked(self.u)
        self.assertEqual(lesson_picks(picks), [])
        self.assertTrue(picks[0].extra.get("fallback"))

    def test_one_swap_per_prerequisite_lesson(self):
        other = content.skill(OTHER)
        SkillKnowledge.objects.filter(user=self.u, skill=OTHER).update(p_known=0.3)
        gated_lesson(other.lesson_slug[:50], other.title, requires=self.first)
        _, _, picks = recommender.ranked(self.u)
        self.assertEqual([p.to for p in lesson_picks(picks)], [f"/app/lessons/{self.first.slug}"])


class DxLeadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)

    def setUp(self):
        from learning.tests import _sit_act_dx

        self.u = user("lead@example.com")
        self.client.force_login(self.u)
        self.client.post("/api/learning/profile/", {"exam": "act", "target_score": 28, "finish": True},
                         content_type="application/json")
        self.pk = _sit_act_dx(self.client, include_science=False, fill="example")
        self.focus = Attempt.objects.get(pk=self.pk).results["priorities"]["focus_first"]
        SkillKnowledge.objects.filter(user=self.u).delete()
        know(self.u, **{WEAK.replace("-", "_"): 0.3, OTHER.replace("-", "_"): 0.3})
        map_lesson(WEAK)
        map_lesson(OTHER)
        with patch.object(recommender, "DX_LEAD_DAYS", 0):
            _, _, picks = recommender.ranked(self.u)
        self.last = [p for p in picks if p.skill in (WEAK, OTHER) and p.fits][-1]  # not the leader on its own
        self.assertIsNot(picks[0], self.last)

    def test_the_top_priority_leads_next_up_and_the_plan(self):
        """The results page's first priority and Today's plan agree: the same pick, first."""
        with patch("knowledge.links.skill_codes", return_value={self.last.skill}):
            promised = self.client.get(f"/api/knowledge/dx-priorities/{self.pk}/").json()["priorities"][0]
            first = self.client.get("/api/knowledge/plan/").json()["items"][0]
            up = self.client.get("/api/knowledge/next-up/").json()["pick"]
        self.assertEqual(promised["pick"]["to"], self.last.to)
        self.assertEqual(first["to"], promised["pick"]["to"])
        self.assertEqual(up["to"], promised["pick"]["to"])
        self.assertEqual(first["reason"], f"Your diagnostic put {self.focus[0]['label']} at the top of your list, so start here.")
        self.assertTrue(one_sentence(first["reason"]))

    def test_the_lead_ends_after_a_week(self):
        with patch("knowledge.links.skill_codes", return_value={self.last.skill}):
            _, _, soon = recommender.ranked(self.u, timezone.localdate() + timedelta(days=recommender.DX_LEAD_DAYS - 1))
            _, _, later = recommender.ranked(self.u, timezone.localdate() + timedelta(days=recommender.DX_LEAD_DAYS))
        self.assertEqual(soon[0].skill, self.last.skill)
        self.assertNotEqual(later[0].skill, self.last.skill)

    def test_no_pick_for_any_priority_leaves_the_order_alone(self):
        with patch("knowledge.links.skill_codes", return_value=set()):
            _, _, picks = recommender.ranked(self.u)
        self.assertNotIn("dx_priority", picks[0].extra)


class PlainReasonTests(TestCase):
    """Reasons are for a 15 year old: no ratios, decimals, percents, skill ids, internal words or em dashes."""

    BANNED = re.compile(r"\d\.\d|\d%|times the expected|prerequisite|mastery|knowledge|p_known|[A-Z]+-[A-Z]+-U\d+|—")

    def check(self, text):
        self.assertTrue(one_sentence(text), text)
        self.assertNotRegex(text, self.BANNED)

    def test_habit_sentences(self):
        ctx = recommender.context(student())
        details = {
            "pacing_too_slow": {"time_ratio": 1.5},
            "pacing_too_fast": {"time_ratio": 0.08, "accuracy": 0.3},
            "blanks_left": {"blanks": 3, "items": 20},
            "passage_time_overrun": {"passages": 2, "of": 3},
            "careless_errors": {"misses": 3, "items": 12},
            "trap_prone": {"traps": {"x": 3}},
            "desmos_underused": {"used_rate": 0.2, "items": 10},
            "desmos_overused": {"used_rate": 0.8, "items": 10},
        }
        for flag, detail in details.items():
            self.check(recommender._flag_share_and_reason(ctx, "ENG", flag, detail, 20)[1])
        self.assertEqual(recommender._flag_share_and_reason(ctx, "ENG", "pacing_too_fast", details["pacing_too_fast"], 20)[1],
                         "You rushed ACT English: quick answers, about 3 in 10 right.")

    def test_points_are_whole_numbers(self):
        self.assertEqual(recommender._points_text(1.8), "about 2 points")
        self.assertEqual(recommender._points_text(0.8), "about 1 point")
        self.assertEqual(recommender._points_text(0.74), "about half a point")
        self.assertEqual(recommender._points_text(0.5), "about half a point")
        self.assertEqual(recommender._points_text(0.3), "about half a point")
        self.assertEqual(recommender._points_text(0.2), "a little")

    def test_ranked_reasons(self):
        u = student()
        know(u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.1, OTHER.replace("-", "_"): 0.85})
        map_lesson(DEP), map_lesson(PRE)
        _, _, picks = recommender.ranked(u)
        self.assertTrue(picks)
        for p in picks:
            self.check(p.reason)
