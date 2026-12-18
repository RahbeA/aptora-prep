"""ACT Science is "coming soon": never the up-next lesson (walkthrough finding 3), here or in the recommender."""
from django.test import TestCase
from django.utils import timezone

from learning.courses import up_next
from learning.models import Lesson, LessonProgress, Section, StudyProfile
from learning.tests import load_content, make_user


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

    def finish(self, slug):
        LessonProgress.objects.create(user=self.user, lesson=Lesson.objects.get(slug=slug), completed_at=timezone.now())

    def test_after_the_first_lesson_up_next_isnt_science(self):
        lesson, _ = up_next(self.user, self.act)
        self.assertNotEqual(lesson.chapter.domain.section.slug, "act-science")
        self.finish(lesson.slug)
        lesson, _ = up_next(self.user, self.act)
        self.assertTrue(lesson is None or lesson.chapter.domain.section.slug != "act-science")
        self.assertNotEqual(self.client.get("/api/learning/courses/").json()["default"], "act-science")

    def test_a_started_science_lesson_isnt_resumed_as_up_next(self):
        LessonProgress.objects.create(user=self.user, lesson=Lesson.objects.get(slug="act-read-trends-describe"), step=1)
        lesson, resume = up_next(self.user, self.act)
        self.assertTrue(lesson is None or lesson.chapter.domain.section.slug != "act-science")

    def test_the_science_course_page_still_offers_its_own_lesson(self):
        r = self.client.get("/api/learning/courses/act-science/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["next"]["lesson"], "act-read-trends-describe")
