"""#35 (KM-db) provider fallback edge cases: partial loads, a failing database, and the cache window."""
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.db import DatabaseError
from django.test import TestCase

from learning.management.commands.load_content import load_content
from learning.models import Question, Skill

from . import content

_SOURCE = content.SOURCE


def setUpModule():
    content.SOURCE = "db"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


class PartialLoadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("import_course_map", verbosity=0, stdout=StringIO())

    def setUp(self):
        content.clear_cache()

    def tearDown(self):
        content.clear_cache()

    def test_course_map_without_the_crosswalk_falls_back(self):
        with self.assertLogs("knowledge.content", level="WARNING"):
            self.assertFalse(content.DatabaseProvider.available())
        with self.assertLogs("knowledge.content", level="WARNING"):
            self.assertIsInstance(content.provider(), content.FixtureProvider)
        self.assertEqual(len(content.skills()), len(content.FixtureProvider().skills))

    def test_a_crosswalk_that_tagged_only_some_questions_falls_back(self):
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())
        mapped = list(Question.all_objects.filter(slug__in=list(content.FixtureProvider().question_skills))
                      .values_list("pk", flat=True))
        self.assertGreater(len(mapped), 2)
        Question.all_objects.filter(pk__in=mapped[len(mapped) // 2:]).update(map_skill=None)
        with self.assertLogs("knowledge.content", level="WARNING") as logs:
            self.assertFalse(content.DatabaseProvider.available())
        self.assertIn(str(len(mapped) - len(mapped) // 2), logs.output[0])

    def test_unmapped_questions_left_untagged_do_not_block_the_database(self):
        """Only questions that question-skill-map.csv names count; another untagged question doesn't."""
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())
        named = set(content.FixtureProvider().question_skills)
        extra = Question.all_objects.filter(slug__in=named).first()
        extra.pk, extra.id, extra.slug, extra.map_skill = None, None, "lane3-not-in-the-crosswalk", None
        extra.save()
        self.assertNotIn(extra.slug, named)
        self.assertTrue(content.DatabaseProvider.available())

    def test_mapped_questions_missing_from_the_database_do_not_block_it(self):
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())
        named = list(content.FixtureProvider().question_skills)
        Question.all_objects.filter(slug__in=named[:3]).delete()
        self.assertTrue(content.DatabaseProvider.available())

    def test_a_database_error_while_checking_falls_back(self):
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())
        with patch.object(Skill.objects, "filter", side_effect=DatabaseError("down")):
            self.assertFalse(content.DatabaseProvider.available())
            self.assertIsInstance(content.provider(), content.FixtureProvider)

    def test_no_course_map_skills_means_fixtures_without_a_warning(self):
        Question.all_objects.update(map_skill=None)
        Question.secondary_skills.through.objects.all().delete()
        Skill.objects.filter(map_skill__isnull=False).update(map_skill=None)
        from learning.models import SkillPrerequisite, UnitPlacement, Video

        Video.objects.all().delete()
        UnitPlacement.objects.all().delete()
        SkillPrerequisite.objects.filter(skill__code__isnull=False).delete()
        Skill.objects.filter(code__isnull=False).delete()
        with self.assertNoLogs("knowledge.content", level="WARNING"):
            self.assertFalse(content.DatabaseProvider.available())

    def test_a_fallen_back_worker_switches_to_the_database_after_the_cache_window(self):
        with self.assertLogs("knowledge.content", level="WARNING"):
            first = content.provider()
        self.assertIsInstance(first, content.FixtureProvider)
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())  # "another process" finishes
        self.assertIs(content.provider(), first)  # still inside the window
        later = content._cached["at"] + content.CACHE_SECONDS + 1
        with patch("knowledge.content.time.monotonic", return_value=later):
            self.assertIsInstance(content.provider(), content.DatabaseProvider)

    def test_fixtures_source_never_reads_the_database(self):
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())
        content.SOURCE = "fixtures"
        try:
            with patch.object(content.DatabaseProvider, "available", side_effect=AssertionError("read the db")):
                self.assertIsInstance(content.provider(), content.FixtureProvider)
        finally:
            content.SOURCE = "db"
