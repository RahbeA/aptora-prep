"""A published lesson must never name an archived question (#144). Every path refuses it; these check the loaders'
guards and that students never get a 500 if one slips through anyway."""
import io

from django.contrib import admin as django_admin
from django.test import TestCase

from learning import courses
from learning.blocks import question_refs
from learning.management.commands import load_content as load_content_cmd
from learning.models import Lesson, LessonProgress, Question, StudyProfile
from learning.tests import load_content, make_user


class ContentLoaderAndStudentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.lesson = Lesson.objects.get(slug="act-comma-splices")
        self.check = next(i for i, s in enumerate(self.lesson.steps) if s["kind"] == "check")
        self.q = Question.all_objects.get(slug=self.lesson.steps[self.check]["question"])
        courses._LOGGED.clear()  # the unavailable-check error is logged once per lesson per process

    def test_load_content_leaves_a_published_lesson_alone_when_its_file_names_an_archived_question(self):
        Question.all_objects.filter(pk=self.q.pk).update(archived=True, console_edited=True)
        Lesson.all_objects.filter(pk=self.lesson.pk).update(title="Kept as is")
        load_content()
        self.assertEqual(Lesson.all_objects.get(pk=self.lesson.pk).title, "Kept as is")
        self.assertTrue([x for x in load_content_cmd.SKIPPED_LESSONS if x.startswith("act-comma-splices")])
        err = io.StringIO()
        cmd = load_content_cmd.Command(stdout=io.StringIO(), stderr=err)
        cmd.handle(skip_drafts=True)
        self.assertIn("lesson(s) were skipped because the file names an archived question", err.getvalue())
        self.assertEqual(load_content_cmd.SKIPPED_LESSONS, [])

    def test_load_content_doesnt_create_a_new_lesson_whose_file_names_an_archived_question(self):
        Question.all_objects.filter(pk=self.q.pk).update(archived=True, console_edited=True)
        Lesson.all_objects.filter(pk=self.lesson.pk).delete()
        load_content()
        self.assertFalse(Lesson.all_objects.filter(slug="act-comma-splices").exists())
        self.assertTrue([x for x in load_content_cmd.SKIPPED_LESSONS if x.startswith("act-comma-splices (new, not created")])

    def test_each_load_reports_only_its_own_skipped_lessons(self):
        load_content_cmd.SKIPPED_LESSONS.append("left-over-from-another-run")
        load_content()
        self.assertNotIn("left-over-from-another-run", load_content_cmd.SKIPPED_LESSONS)

    def test_a_student_never_gets_a_500_from_an_archived_check(self):
        user = make_user("unavail@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        Question.all_objects.filter(pk=self.q.pk).update(archived=True)  # a slip past every guard
        url = f"/api/learning/lessons/{self.lesson.slug}/"
        with self.assertLogs("learning.courses", "ERROR"):
            r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        step = r.json()["steps"][self.check]
        self.assertEqual((step["kind"], step.get("unavailable")), ("idea", True))  # the player's plain text block
        with self.assertNoLogs("learning.courses", "ERROR"):  # logged once, not on every request
            r = self.client.post(url + "check/", {"step": self.check, "choice": 0}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        courses._LOGGED.clear()
        # The unavailable check doesn't gate completion; every other gate still does.
        from learning.blocks import gating_steps

        others = [i for i in gating_steps(self.lesson.steps) if i != self.check]
        LessonProgress.objects.update_or_create(user=user, lesson=self.lesson, defaults={"passed_steps": others})
        with self.assertLogs("learning.courses", "ERROR"):
            r = self.client.post(url + "complete/", content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)

    def test_a_missing_question_is_handled_the_same_way(self):
        user = make_user("missingq@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        steps = [dict(s, question="no-such-question") if i == self.check else s for i, s in enumerate(self.lesson.steps)]
        Lesson.all_objects.filter(pk=self.lesson.pk).update(steps=steps)
        with self.assertLogs("learning.courses", "ERROR"):
            self.assertEqual(self.client.get(f"/api/learning/lessons/{self.lesson.slug}/").status_code, 200)

    def test_a_check_step_with_no_question_is_unavailable_not_a_500(self):
        user = make_user("noq@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        steps = [{k: v for k, v in s.items() if k != "question"} if i == self.check else s
                 for i, s in enumerate(self.lesson.steps)]
        Lesson.all_objects.filter(pk=self.lesson.pk).update(steps=steps)
        url = f"/api/learning/lessons/{self.lesson.slug}/"
        with self.assertLogs("learning.courses", "ERROR"):
            r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["steps"][self.check].get("unavailable"))
        r = self.client.post(url + "check/", {"step": self.check, "choice": 0}, content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_the_sat_retirement_never_deletes_a_question_a_lesson_uses(self):
        from learning.content.sat_diagnostic import retire_catalog_diagnostic

        Question.all_objects.filter(pk=self.q.pk).update(diagnostic=True, diagnostic_module=None)
        sat = Question.all_objects.filter(skill__domain__section__exam="sat").first()
        Question.all_objects.filter(pk=self.q.pk).update(skill=sat.skill)
        out = io.StringIO()
        retire_catalog_diagnostic(out)
        self.assertTrue(Question.all_objects.filter(pk=self.q.pk).exists())
        self.assertIn(f"{self.q.slug} not deleted", out.getvalue())

    def test_the_admin_cant_rename_or_delete_a_used_question(self):
        ma = django_admin.site._registry[Question]
        self.assertIn("slug", ma.get_readonly_fields(None, self.q))
        self.assertFalse(ma.has_delete_permission(None, self.q))
        self.assertIn(self.q.slug, question_refs(self.lesson.steps))
