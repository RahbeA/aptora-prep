"""A lesson in a course-map unit with no legacy section loads (Lane 3's SectionlessLessonTests from #76,
tests_t3_edges.py, without its expectedFailure). lesson_payload's course, math and later all go through
courses.course_info / the unit, never domain.section."""
from django.test import TestCase

from learning.tests import load_content, make_user


class SectionlessLessonTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_a_lesson_in_a_course_map_unit_without_a_section_loads(self):
        from learning.models import Chapter, Domain, Lesson, StudyProfile

        user = make_user("sectionless@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        d = Domain.objects.create(slug="cm-math-unit", name="Map unit", code="ZZ-MATH-U99", section_code="MATH")
        ch = Chapter.objects.create(domain=d, slug="cm-math-ch", name="Ch")
        Lesson.objects.create(chapter=ch, slug="cm-math-lesson", title="L", steps=[{"kind": "text", "body": "Hi"}])
        r = self.client.get("/api/learning/lessons/cm-math-lesson/")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["math"])
        self.assertEqual(r.json()["course"]["slug"], "")
