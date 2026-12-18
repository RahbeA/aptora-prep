"""ACT Science is "coming soon": never the up-next lesson (walkthrough finding 3), here or in the recommender."""
from django.test import TestCase
from django.utils import timezone

from learning.courses import up_next
from learning.models import Answer, Lesson, LessonProgress, Question, Section, StudyProfile
from learning.practice import bank, start_session, weakest_skills
from learning.tests import load_content, make_user
from learning.tutor import lobby


class ScienceNeverUpNextTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = make_user("sci-last@example.com")
        StudyProfile.objects.create(user=self.user, exam="act")
        self.client.force_login(self.user)
        self.act = list(Section.objects.filter(exam="act"))
        self.assertTrue(Lesson.objects.filter(slug="act-read-trends-describe").exists())  # a live Science lesson

    def assert_live(self, lesson):
        """A real lesson, outside Science (a blank up-next would hide the bug)."""
        self.assertIsNotNone(lesson)
        self.assertNotEqual(lesson.chapter.domain.section.slug, "act-science")

    def finish(self, slug):
        LessonProgress.objects.create(user=self.user, lesson=Lesson.objects.get(slug=slug), completed_at=timezone.now())

    def test_after_the_first_lesson_up_next_isnt_science(self):
        # The test catalog has one live non-Science ACT lesson: add a second, so "next" has a real answer.
        first = Lesson.objects.get(slug="act-comma-splices")
        Lesson.objects.create(chapter=first.chapter, slug="act-comma-splices-2", title="More splices",
                              order=first.order + 1, steps=[{"kind": "text", "body": "Hi"}])
        lesson, _ = up_next(self.user, self.act)
        self.assertNotEqual(lesson.chapter.domain.section.slug, "act-science")
        self.finish(lesson.slug)
        lesson, _ = up_next(self.user, self.act)
        self.assert_live(lesson)
        self.assertNotEqual(self.client.get("/api/learning/courses/").json()["default"], "act-science")

    def test_a_started_science_lesson_isnt_resumed_as_up_next(self):
        LessonProgress.objects.create(user=self.user, lesson=Lesson.objects.get(slug="act-read-trends-describe"), step=1)
        lesson, _resume = up_next(self.user, self.act)
        self.assert_live(lesson)

    def test_the_science_course_page_still_offers_its_own_lesson(self):
        r = self.client.get("/api/learning/courses/act-science/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["next"]["lesson"], "act-read-trends-describe")

    def test_sat_and_both_students_get_a_real_up_next(self):
        sat = list(Section.objects.filter(exam="sat"))
        self.assertIsNotNone(up_next(self.user, sat)[0])
        both = list(Section.objects.all())
        self.assert_live(up_next(self.user, both)[0])

    def science_question(self):
        q = bank(list(Section.objects.filter(slug="act-science"))).select_related("skill").first()
        self.assertIsNotNone(q, "the test catalog needs a Science practice question")
        return q

    def test_a_missed_science_skill_isnt_a_weak_skill_outside_science(self):
        q = self.science_question()
        for _ in range(3):
            Answer.objects.create(user=self.user, question=q, choice=(q.answer + 1) % len(q.choices), correct=False,
                                  source="practice")
        weak = weakest_skills(self.user, "act", 6)
        self.assertTrue(weak)
        self.assertNotIn("act-science", {s.domain.section.slug for s in weak})
        self.assertIn(q.skill, weakest_skills(self.user, "act", 6, [Section.objects.get(slug="act-science")]))
        facts = " ".join(lobby(self.user).get("facts", []))
        self.assertNotIn(q.skill.name.lower(), facts)

    def test_mixed_sessions_leave_science_out(self):
        q = self.science_question()
        Answer.objects.create(user=self.user, question=q, choice=(q.answer + 1) % len(q.choices), correct=False,
                              source="practice")
        profile = self.user.study
        for mode in ("quick", "pick", "daily", "custom", "timed"):
            s, err = start_session(self.user, profile, {"mode": mode})
            self.assertIsNone(err, mode)
            secs = set(Question.objects.filter(id__in=s.question_ids).values_list("skill__domain__section__slug", flat=True))
            self.assertNotIn("act-science", secs, mode)
        s, err = start_session(self.user, profile, {"mode": "timed", "subject": "act-science"})
        self.assertIsNone(err)  # Science's own timed set still works
