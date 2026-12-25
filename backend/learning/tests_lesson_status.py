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

    def test_reversing_the_migration_shortens_long_slugs(self):
        import importlib

        from django.apps import apps

        mig = importlib.import_module("learning.migrations.0019_lesson_and_deck_status")
        long = "act-math-u02-s06-" + "x" * 100
        Lesson.all_objects.create(chapter=self.lesson.chapter, slug=long, title="Long", status=Lesson.Status.DRAFT)
        mig.shorten_long_slugs(apps, None)
        self.assertFalse(Lesson.all_objects.filter(slug=long).exists())
        short = Lesson.all_objects.get(title="Long").slug
        self.assertEqual(len(short), 50)
        self.assertTrue(short.startswith(long[:41] + "-"))
        self.assertTrue(Lesson.all_objects.filter(slug=self.lesson.slug).exists())  # short slugs untouched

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



class DraftQuestionAndPublishTests(TestCase):
    """A draft lesson's questions stay out of every student pool until the owner publishes the lesson, which
    publishes its deck and questions in the same step (learning/publishing.py, ops content/lesson/<key>/status/)."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        from django.core.cache import cache

        from learning.models import Question, Skill

        cache.clear()
        self.user = make_user("pool@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)
        base = Question.objects.filter(kind="mcq", diagnostic=False, form_section__isnull=True).select_related("skill__domain").first()
        dom = base.skill.domain
        self.skill = Skill.objects.create(domain=dom, slug="draft-map-skill", name="Draft map skill", code="ACT-TST-U01-S01", order=99)
        self.qs = []
        for n in range(2):
            q = Question.objects.get(pk=base.pk)
            q.pk, q.slug, q.skill, q.status = None, f"draft-q-{n}", self.skill, Question.Status.DRAFT
            q.distractors = {"0": "zz_draft_trap"}
            q.save()
            self.qs.append(q)
        self.deck = FlashDeck.all_objects.create(slug="draft-map-deck", name="Draft deck", status="draft")
        chapter = Lesson.objects.first().chapter
        self.lesson = Lesson.all_objects.create(
            chapter=chapter, slug="draft-map-lesson", title="Draft map lesson", status=Lesson.Status.DRAFT,
            steps=[{"kind": "idea", "label": "Idea", "title": "Hi", "body": "Hi"},
                   {"kind": "cards", "label": "Flashcards", "deck": "draft-map-deck"}])
        self.lesson.skills.set([self.skill])

    def publish(self, status="published", reason="Ready for students"):
        from ops.tests import make_admin

        admin = getattr(self, "_admin", None) or make_admin()
        self._admin = admin
        from ops import totp

        if not admin.totp_enabled:
            admin.totp_secret, admin.totp_enabled = totp.new_secret(), True
            admin.save()
        if getattr(self, "_signed_in", None) != admin.pk:
            self.client.logout()
            self._signed_in = admin.pk
            self.client.post("/api/ops/auth/login/", {"email": admin.user.email, "password": "Secret-pass-77",
                                                      "code": totp.now_code(admin.totp_secret)}, content_type="application/json")
        return self.client.post(f"/api/ops/content/lesson/{self.lesson.slug}/status/", {"status": status, "reason": reason},
                                content_type="application/json")

    def test_question_mode_refuses_a_draft_question(self):
        r = self.client.post("/api/learning/practice/sessions/", {"mode": "question", "question": self.qs[0].id}, content_type="application/json")
        self.assertEqual(r.status_code, 400, r.content)
        self.assertNotIn(self.qs[0].prompt[:30], r.content.decode())

    def test_skill_practice_and_search_skip_draft_questions(self):
        from learning.models import Question
        from learning.practice import in_practice_pool

        self.assertFalse(Question.objects.filter(in_practice_pool(), skill=self.skill).exists())
        r = self.client.post("/api/learning/practice/sessions/", {"mode": "skill", "skill": self.skill.slug}, content_type="application/json")
        self.assertNotIn("draft-q-", r.content.decode())

    def test_trap_examples_skip_draft_questions(self):
        from learning.courses import trap_examples

        self.assertEqual(trap_examples({"kind": "trap", "code": "zz_draft_trap"}, lesson=self.lesson), [])
        self.assertEqual(self.publish().status_code, 200)
        self.assertEqual({q.slug for q in trap_examples({"kind": "trap", "code": "zz_draft_trap"}, lesson=self.lesson)}, {"draft-q-0", "draft-q-1"})

    def test_tutor_try_one_skips_draft_questions(self):
        from learning.models import TutorConversation
        from learning.tutor import similar_problem

        convo = TutorConversation.objects.create(user=self.user, title="t", question=self.qs[0])
        self.assertIsNone(similar_problem(convo))
        self.publish()
        self.assertEqual(similar_problem(convo).problem_id, self.qs[1].id)

    def test_publish_takes_deck_and_questions_and_is_audited(self):
        from learning.models import Question
        from ops.models import AuditEvent

        r = self.publish()
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["status"], "published")
        self.assertEqual(Lesson.objects.get(pk=self.lesson.pk).status, "published")
        self.assertEqual(FlashDeck.objects.get(slug="draft-map-deck").status, "published")
        self.assertEqual(set(Question.objects.filter(skill=self.skill).values_list("status", flat=True)), {"published"})
        ev = AuditEvent.objects.filter(action="content.lesson_published").latest("id")
        self.assertEqual(ev.target_id, "draft-map-lesson")
        self.assertEqual(ev.after["questions"], ["draft-q-0", "draft-q-1"])
        self.assertEqual(ev.after["decks"], ["draft-map-deck"])
        # The student now sees the lesson, and the question can be practised.
        self.client.force_login(self.user)
        self._signed_in = None
        self.assertEqual(self.client.get("/api/learning/lessons/draft-map-lesson/").status_code, 200)
        r = self.client.post("/api/learning/practice/sessions/", {"mode": "question", "question": self.qs[0].id}, content_type="application/json")
        self.assertEqual(r.status_code, 201, r.content)

    def test_unpublish_hides_them_again_but_never_bank_questions(self):
        from learning.models import Question

        bank_q = Question.objects.filter(skill__code__isnull=True, status="published").first()
        self.lesson.steps = self.lesson.steps + [{"kind": "check", "label": "Check", "question": bank_q.slug}]
        Lesson.all_objects.filter(pk=self.lesson.pk).update(steps=self.lesson.steps)
        self.publish()
        r = self.publish("draft", "Needs another pass")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(Lesson.all_objects.get(pk=self.lesson.pk).status, "draft")
        self.assertEqual(FlashDeck.all_objects.get(slug="draft-map-deck").status, "draft")
        self.assertEqual(set(Question.all_objects.filter(skill=self.skill).values_list("status", flat=True)), {"draft"})
        self.assertEqual(Question.all_objects.get(pk=bank_q.pk).status, "published")

    def test_only_owners_with_a_reason(self):
        from ops.tests import make_admin

        self._admin = make_admin("editor@aptora.test", role="admin")
        self.assertEqual(self.publish().status_code, 403)
        self._admin = make_admin()
        self.assertEqual(self.publish(reason="").status_code, 400)
        self.assertEqual(self.publish(status="live").status_code, 400)
        self.assertEqual(Lesson.all_objects.get(pk=self.lesson.pk).status, "draft")
        self.client.logout()
        self.client.force_login(self.user)  # a student can't reach the ops endpoint at all
        r = self.client.post(f"/api/ops/content/lesson/{self.lesson.slug}/status/", {"status": "published", "reason": "xxxx"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 403)

    def test_tutor_mistake_chat_never_opens_a_draft_by_id(self):
        from learning.tutor import start

        convo = start(self.user, "mistake", question_id=self.qs[0].id)
        self.assertTrue(convo is None or convo.question_id != self.qs[0].id)
        r = self.client.post("/api/learning/tutor/conversations/", {"kind": "mistake", "question": self.qs[0].id},
                             content_type="application/json")
        self.assertNotIn(self.qs[0].prompt, r.content.decode())

    def test_saving_and_review_only_cover_questions_the_student_may_see(self):
        from django.core.management import call_command

        from learning.models import Answer, PracticeForm, Question, ReviewItem

        call_command("load_act_forms", form="A01", verbosity=0)  # a full-length (assessment) form
        hidden = [self.qs[0], Question.all_objects.filter(diagnostic=True).first(),
                  Question.all_objects.filter(form_section__form__usage=PracticeForm.Usage.ASSESSMENT).first()]
        self.assertTrue(all(hidden), "every kind of hidden question exists in the test content")
        for q in hidden:
            r = self.client.post(f"/api/learning/practice/questions/{q.id}/save/", {"saved": True}, content_type="application/json")
            self.assertEqual(r.status_code, 404, q.slug)
            ReviewItem.objects.create(user=self.user, question=q, saved=True)  # e.g. saved before it became hidden
            self.assertNotIn(q.id, [i["question"] for i in self.client.get("/api/learning/review/").json()["items"]])
        # A question the student has answered stays theirs to save and review.
        Answer.objects.create(user=self.user, question=self.qs[1], choice=0, correct=False, source="practice")
        r = self.client.post(f"/api/learning/practice/questions/{self.qs[1].id}/save/", {"saved": True}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertIn(self.qs[1].id, [i["question"] for i in self.client.get("/api/learning/review/").json()["items"]])

    def test_a_published_lesson_cant_point_at_a_draft_question(self):
        from ops.content import validate

        published = Lesson.objects.exclude(steps=[]).first()
        data = {"title": "T", "minutes": 5, "chapter": published.chapter.slug, "skills": [],
                "steps": [{"kind": "check", "label": "Check", "question": self.qs[0].slug}]}
        wanted = f"Question {self.qs[0].slug} is a draft; publish its lesson first."
        self.assertIn(wanted, validate("lesson", data, published.slug))
        # A draft lesson may use drafts on its own skills, not another lesson's.
        self.assertIn(wanted, validate("lesson", data, self.lesson.slug))
        self.assertNotIn(wanted, validate("lesson", {**data, "skills": [self.skill.slug]}, self.lesson.slug))

    def test_publishing_never_publishes_another_lessons_draft(self):
        from learning.publishing import set_lesson_status, unpublishable

        other = Lesson.objects.exclude(pk=self.lesson.pk).exclude(steps=[]).first()
        Lesson.all_objects.filter(pk=other.pk).update(
            status=Lesson.Status.DRAFT, steps=other.steps + [{"kind": "check", "label": "Check", "question": self.qs[0].slug}])
        other.refresh_from_db()
        self.assertEqual(unpublishable(other), [f"Question {self.qs[0].slug} is a draft; publish its lesson first."])
        with self.assertRaises(ValueError):
            set_lesson_status(other, "published")
        self.qs[0].refresh_from_db()
        self.assertEqual(self.qs[0].status, "draft")

    def test_an_archived_question_blocks_with_its_own_message(self):
        from learning.models import Question
        from learning.publishing import set_lesson_status, unpublishable

        other = Lesson.objects.exclude(pk=self.lesson.pk).exclude(steps=[]).first()
        Lesson.all_objects.filter(pk=other.pk).update(
            status=Lesson.Status.DRAFT, steps=other.steps + [{"kind": "check", "label": "Check", "question": self.qs[0].slug}])
        other.refresh_from_db()
        Question.all_objects.filter(pk=self.qs[0].pk).update(archived=True)
        # Not "publish its lesson first" (nothing would bring it back), but still a blocker of its own.
        self.assertEqual(unpublishable(other), [f"Question {self.qs[0].slug} is archived; remove it from the lesson or restore it."])
        with self.assertRaises(ValueError):
            set_lesson_status(other, "published")

    def test_a_saved_question_doesnt_open_in_the_tutor_once_its_lesson_is_unpublished(self):
        from learning.models import ReviewItem
        from learning.publishing import set_lesson_status
        from learning.tutor import start

        set_lesson_status(self.lesson, "published")
        self.qs[0].refresh_from_db()
        self.assertEqual(self.qs[0].status, "published")
        ReviewItem.objects.create(user=self.user, question=self.qs[0], saved=True)  # saved while it was live
        set_lesson_status(Lesson.all_objects.get(pk=self.lesson.pk), "draft")
        self.qs[0].refresh_from_db()
        self.assertEqual(self.qs[0].status, "draft")
        convo = start(self.user, "mistake", question_id=self.qs[0].id)
        self.assertTrue(convo is None or convo.question_id != self.qs[0].id)

    def test_ops_edits_never_change_status_and_new_lessons_start_as_drafts(self):
        from ops.content import apply

        data = {"title": "Edited", "minutes": 5, "chapter": self.lesson.chapter.slug, "skills": [], "steps": self.lesson.steps}
        apply("lesson", self.lesson.slug, data)
        self.assertEqual(Lesson.all_objects.get(pk=self.lesson.pk).status, "draft")
        apply("lesson", "new-x", {**data, "slug": "brand-new-console-lesson"}, new=True)
        self.assertEqual(Lesson.all_objects.get(slug="brand-new-console-lesson").status, "draft")


def _walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)
