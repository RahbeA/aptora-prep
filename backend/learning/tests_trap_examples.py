"""A trap spotlight's fallback questions stay on topic: the lesson's own skills, else its unit, else none."""
from django.test import TestCase

from learning.courses import step_questions, trap_examples
from learning.models import Chapter, Domain, Lesson, Question, Skill
from learning.tests import load_content

CODE = "zz_topic_trap"
STEP = {"kind": "trap", "label": "Trap spotlight", "title": "T", "code": CODE, "body": "B", "fix": ["x"]}


class TrapExamplesOnTopicTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        base = Question.objects.filter(kind="mcq", diagnostic=False, form_section__isnull=True).select_related("skill__domain").first()
        self.base = base
        unit = base.skill.domain
        other = Domain.objects.exclude(pk=unit.pk).first()
        self.own = Skill.objects.create(domain=unit, slug="trap-own-skill", name="Own skill", order=97)
        self.sibling = Skill.objects.create(domain=unit, slug="trap-sibling-skill", name="Sibling skill", order=98)
        self.far = Skill.objects.create(domain=other, slug="trap-far-skill", name="Far skill", order=99)
        chapter = Chapter.objects.filter(domain=unit).first()
        self.lesson = Lesson.objects.create(chapter=chapter, slug="trap-topic-lesson", title="Trap topic lesson", steps=[STEP])
        self.lesson.skills.set([self.own])

    def add(self, slug, skill):
        q = Question.objects.get(pk=self.base.pk)
        q.pk, q.slug, q.skill, q.distractors = None, slug, skill, {"0": CODE}
        q.save()
        return q

    def slugs(self):
        return [q.slug for q in trap_examples(STEP, lesson=self.lesson)]

    def test_own_skill_questions_win(self):
        self.add("trap-far-1", self.far)  # lowest id, would have been picked first before
        self.add("trap-sib-1", self.sibling)
        self.add("trap-own-1", self.own)
        self.assertEqual(self.slugs(), ["trap-own-1"])
        self.assertEqual([q.slug for q in step_questions(self.lesson, 0)], ["trap-own-1"])

    def test_falls_back_to_the_same_unit(self):
        self.add("trap-far-1", self.far)
        self.add("trap-sib-1", self.sibling)
        self.add("trap-sib-2", self.sibling)
        self.add("trap-sib-3", self.sibling)
        self.assertEqual(self.slugs(), ["trap-sib-1", "trap-sib-2"])

    def test_another_unit_is_never_used(self):
        self.add("trap-far-1", self.far)
        self.add("trap-far-2", self.far)
        self.assertEqual(self.slugs(), [])
        self.assertEqual(step_questions(self.lesson, 0), [])

    def test_hand_picked_examples_are_kept_as_given(self):
        self.add("trap-far-1", self.far)
        self.add("trap-own-1", self.own)
        self.assertEqual([q.slug for q in trap_examples({**STEP, "examples": ["trap-far-1"]}, lesson=self.lesson)], ["trap-far-1"])

    def test_no_lesson_means_no_fallback(self):
        self.add("trap-own-1", self.own)
        self.assertEqual(trap_examples(STEP), [])
