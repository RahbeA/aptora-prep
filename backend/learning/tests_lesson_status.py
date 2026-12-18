"""The lesson draft gate: draft lessons are invisible to students (and so to anything built on the default
manager, like the recommender) but listed in ops. Plus course-map length slugs."""
import json

from django.test import TestCase

from learning.models import FlashCard, FlashDeck, Lesson, LessonProgress, StudyProfile
from learning.tests import load_content, make_user


class LessonStatusTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = make_user("drafts@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)
        self.lesson = Lesson.objects.select_related("chapter__domain__section").filter(skills__isnull=False).first()
        self.skill = self.lesson.skills.first()

    def draft(self):
        Lesson.all_objects.filter(pk=self.lesson.pk).update(status=Lesson.Status.DRAFT)

    def test_existing_lessons_are_published(self):
        self.assertFalse(Lesson.all_objects.exclude(status=Lesson.Status.PUBLISHED).exists())
        self.assertEqual(Lesson._meta.get_field("status").default, Lesson.Status.PUBLISHED)

    def test_a_draft_disappears_for_students(self):
        url = f"/api/learning/lessons/{self.lesson.slug}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        section = self.lesson.chapter.domain.section.slug
        self.assertIn(self.lesson.slug, json.dumps(self.client.get(f"/api/learning/courses/{section}/").json()))
        self.draft()
        self.assertEqual(self.client.get(url).status_code, 404)
        for suffix, body in (("progress/", {}), ("check/", {"step": 0, "choice": 0}), ("complete/", {})):
            self.assertEqual(self.client.post(url + suffix, body, content_type="application/json").status_code, 404, suffix)
        self.assertNotIn(self.lesson.slug, json.dumps(self.client.get(f"/api/learning/courses/{section}/").json()))
        self.assertNotIn(self.lesson.pk, [x.pk for x in self.lesson.chapter.lessons.all()])
        self.assertNotIn(self.lesson.pk, [x.pk for x in self.skill.lessons.all()])
        self.assertNotIn(self.lesson.slug, json.dumps(self.client.get("/api/learning/search/", {"q": self.lesson.title}).json()))
        self.assertFalse(LessonProgress.objects.filter(user=self.user, lesson=self.lesson).exists())

    def test_a_draft_stays_in_ops(self):
        from ops.content import tree_payload

        self.draft()
        self.assertTrue(Lesson.all_objects.filter(pk=self.lesson.pk).exists())
        blob = json.dumps(tree_payload())
        self.assertIn(self.lesson.slug, blob)
        entry = next(e for e in _walk(tree_payload()) if isinstance(e, dict) and e.get("key") == self.lesson.slug)
        self.assertEqual(entry["status"], "draft")

    def test_course_map_length_slug(self):
        slug = "act-math-u02-s06-" + "x" * 100
        self.assertEqual(len(slug), 117)
        Lesson.all_objects.create(chapter=self.lesson.chapter, slug=slug, title="Long", status=Lesson.Status.DRAFT)
        self.assertEqual(Lesson.all_objects.get(slug=slug).status, "draft")
        self.assertFalse(Lesson.objects.filter(slug=slug).exists())

    def test_a_draft_deck_stays_out_of_flashcards_and_search(self):
        from ops.content import tree_payload

        deck = FlashDeck.all_objects.create(slug="act-eng-u90-s01", name="Draft deck", status="draft")
        FlashCard.objects.create(deck=deck, key="c1", front="Zebrafront", back="Zebraback")
        self.assertEqual(deck.status, "draft")
        self.assertTrue(FlashDeck.all_objects.filter(pk=deck.pk).exists())
        self.assertFalse(FlashDeck.objects.filter(pk=deck.pk).exists())
        cards = json.dumps(self.client.get("/api/learning/flashcards/").json())
        self.assertNotIn("Zebrafront", cards)
        self.assertNotIn("act-eng-u90-s01", cards)
        self.assertEqual(self.client.get("/api/learning/search/", {"q": "Zebrafront"}).json()["groups"], [])
        entry = next(e for e in _walk(tree_payload()) if isinstance(e, dict) and e.get("key") == "act-eng-u90-s01")
        self.assertEqual(entry["status"], "draft")
        FlashDeck.all_objects.filter(pk=deck.pk).update(status="published")  # (only Rahbe does this)
        self.assertIn("act-eng-u90-s01", [d["slug"] for d in self.client.get("/api/learning/flashcards/").json()["decks"]])
        self.assertTrue(self.client.get("/api/learning/search/", {"q": "Zebrafront"}).json()["groups"])


def _walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)
