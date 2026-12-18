"""DatabaseProvider against Lane 2's K0 tables. Skipped where K0 isn't merged yet."""
import unittest
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase

from learning.management.commands.load_content import load_content
from learning.models import Question, Skill

from . import content, predictor
from .models import SkillKnowledge
from .tests import user

HAS_K0 = any(f.name == "code" for f in Skill._meta.get_fields())
_SOURCE = content.SOURCE


def setUpModule():
    content.SOURCE = "db"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


class EmptyDatabaseTests(TestCase):
    def test_falls_back_to_fixtures_without_a_course_map(self):
        content.clear_cache()
        self.assertIsInstance(content.provider(), content.FixtureProvider)
        self.assertEqual(len(content.skills()), 271)

    def test_a_worker_picks_up_new_content_after_the_cache_window(self):
        """The importers run in another process, so a web worker can't be told to clear its cache."""
        content.clear_cache()
        first = content.provider()
        self.assertIs(content.provider(), first)
        with patch("knowledge.content.time.monotonic", return_value=content._cached["at"] + content.CACHE_SECONDS + 1):
            self.assertIsNot(content.provider(), first)


@unittest.skipUnless(HAS_K0, "K0 (Skill.code, SkillPrerequisite, Question.map_skill) not merged")
class DatabaseProviderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("import_course_map", verbosity=0, stdout=StringIO())
        call_command("apply_skill_crosswalk", verbosity=0, stdout=StringIO())

    def setUp(self):
        content.clear_cache()
        self.db, self.fx = content.DatabaseProvider(), content.FixtureProvider()

    def tearDown(self):
        content.clear_cache()

    def test_db_is_the_source_once_the_course_map_is_loaded(self):
        self.assertIsInstance(content.provider(), content.DatabaseProvider)
        content.SOURCE = "fixtures"
        content.clear_cache()
        try:
            self.assertIsInstance(content.provider(), content.FixtureProvider)
        finally:
            content.SOURCE = "db"

    def test_skills_match_the_course_map(self):
        self.assertEqual(self.db.skills, self.fx.skills)
        self.assertEqual(len(self.db.skills), 271)
        self.assertTrue(self.db.skills["ACT-ENG-U90-S04"].whole_test)
        self.assertFalse(self.db.skills["BOTH-ENG-U02-S05"].whole_test)

    def test_prerequisites_match_and_skip_legacy_edges(self):
        from learning.models import SkillPrerequisite

        legacy = list(Skill.objects.filter(code__isnull=True)[:2])
        if len(legacy) == 2:
            SkillPrerequisite.objects.get_or_create(skill=legacy[0], prerequisite=legacy[1])
        edges = lambda p: {(e.skill, e.prerequisite, e.strength) for v in p.prerequisites.values() for e in v}  # noqa: E731
        self.assertEqual(edges(self.db), edges(self.fx))
        self.assertEqual(len(edges(self.db)), 214)

    def test_question_tags_match_and_read_k0_fields(self):
        qs = list(Question.all_objects.filter(form_section__form__code="A01").select_related("form_section__form"))
        self.assertEqual(len(qs), 131)
        for q in qs:
            self.assertEqual(self.db.question_tags(q), self.fx.question_tags(q), q.slug)
        q = qs[0]
        Question.all_objects.filter(pk=q.pk).update(desmos_able=True, est_seconds=55)
        q.refresh_from_db()
        tags = self.db.question_tags(q)
        self.assertEqual((tags.desmos_able, tags.est_seconds, tags.test_format), (True, 55, "ACT"))

    def test_question_tags_are_not_n_plus_1(self):
        """Questions newer than the provider's cache read secondaries from the caller's prefetch: a fixed
        number of queries for any number of questions."""
        fresh = content.DatabaseProvider()
        fresh._known_questions = set()  # as if every question arrived after the cache was built
        fresh.skills, fresh._codes_by_id  # noqa: B018  (load the skill maps up front)
        qs = Question.all_objects.filter(form_section__form__code="A01").select_related("form_section__form")
        with self.assertNumQueries(2):  # the questions, then one prefetch of their secondary skills
            tags = [fresh.question_tags(q) for q in qs.prefetch_related("secondary_skills")]
        self.assertEqual(tags, [self.fx.question_tags(q) for q in qs])
        self.assertTrue(any(t.secondary for t in tags))

    def test_untagged_question_has_no_tags(self):
        q = Question.all_objects.filter(form_section__form__code="A01").first()
        Question.all_objects.filter(pk=q.pk).update(map_skill=None)
        q.refresh_from_db()
        self.assertIsNone(self.db.question_tags(q))

    def test_predictor_and_answers_run_on_the_database(self):
        known = {c: 0.5 for c in content.skills()}
        on_db = predictor.predict(None, known=known)
        content.SOURCE = "fixtures"
        content.clear_cache()
        try:
            on_fixtures = predictor.predict(None, known=known)
        finally:
            content.SOURCE = "db"
            content.clear_cache()
        self.assertEqual(on_db, on_fixtures)

        u = user()
        q = Question.objects.filter(form_section__form__code="A01").select_related("map_skill").first()
        from learning.mastery import record_answer

        record_answer(u, q, q.answer, "practice")
        self.assertEqual(SkillKnowledge.objects.get(user=u, skill=q.map_skill.code).n_obs, 1)
