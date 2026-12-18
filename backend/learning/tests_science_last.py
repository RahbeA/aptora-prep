"""ACT Science is "coming soon": never the up-next lesson (walkthrough finding 3), here or in the recommender."""
from django.test import TestCase
from django.utils import timezone

from learning.courses import up_next
from learning.models import Answer, Attempt, Domain, FlashDeck, Lesson, LessonProgress, Question, Section, Skill, StudyProfile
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


class ScienceOutOfStudentPagesTests(TestCase):
    """Review of #135: plan, practice fallback, Progress cards, flashcards, parent reports."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = make_user("sci-pages@example.com")
        StudyProfile.objects.create(user=self.user, exam="act")
        self.sci = Section.objects.get(slug="act-science")

    def miss(self, section_slug, n=5, correct=False):
        q = (bank([Section.objects.get(slug=section_slug)]).filter(difficulty__in=["medium", "hard"])
             .select_related("skill__domain").first())
        self.assertIsNotNone(q, section_slug)
        for _ in range(n):
            Answer.objects.create(user=self.user, question=q, correct=correct, source="practice",
                                  choice=q.answer if correct else (q.answer + 1) % len(q.choices))
        return q

    def master_everything_live(self):
        from learning.models import SkillMastery

        for sk in Skill.objects.exclude(domain__section__slug="act-science"):
            SkillMastery.objects.update_or_create(user=self.user, skill=sk, defaults={"level": 3})
        for les in Lesson.objects.exclude(chapter__domain__section__slug="act-science"):
            LessonProgress.objects.create(user=self.user, lesson=les, completed_at=timezone.now())

    def test_the_plan_never_practices_a_science_weak_skill(self):
        from learning.services import plan_for

        sk = bank([self.sci]).select_related("skill").first().skill
        self.master_everything_live()
        dx = Attempt.objects.create(user=self.user, exam="act", kind=Attempt.Kind.DIAGNOSTIC, time_limit=60, time_left=0,
                                    status=Attempt.Status.SUBMITTED, submitted_at=timezone.now(),
                                    results={"mid": 20, "low": 18, "high": 22, "total": 10, "correct": 10,
                                             "needs_work": [{"slug": sk.slug}]})
        items = plan_for(self.user, self.user.study, dx)
        self.assertNotIn(f"Practice: {sk.name}", [i["title"] for i in items])
        self.assertNotIn("act-science", str(items))

    def test_a_student_with_every_live_skill_mastered_still_gets_questions(self):
        self.master_everything_live()
        self.assertEqual(weakest_skills(self.user, "act", 3), [])
        for mode in ("quick", "pick", "daily", "custom", "timed"):
            s, err = start_session(self.user, self.user.study, {"mode": mode})
            self.assertIsNone(err, mode)
            secs = set(Question.objects.filter(id__in=s.question_ids).values_list("skill__domain__section__slug", flat=True))
            self.assertTrue(secs, mode)
            self.assertNotIn("act-science", secs, mode)

    def test_progress_cards_skip_science(self):
        from learning.progress import progress_payload

        sci_q = self.miss("act-science", 6)
        self.miss("act-english", 6, correct=True)
        p = progress_payload(self.user, self.user.study, "act")
        focus = [c for c in p["cards"] if c["kind"] == "focus"]
        self.assertFalse([c for c in focus if c.get("course") == "act-science"])
        new = [c for c in p["cards"] if c["kind"] == "new"]
        sci_units = set(Domain.objects.filter(section=self.sci).values_list("name", flat=True))
        for c in new:
            self.assertFalse([u for u in sci_units if u in c["desc"]], c)
        self.assertTrue(next(s for s in p["sections"] if s["course"] == "act-science")["coming_soon"])
        self.assertTrue(sci_q)

    def test_flashcards_leave_the_science_deck_out_by_default(self):
        from learning.progress import flashcards_payload

        self.assertTrue(FlashDeck.objects.filter(slug="science").exists())
        p = flashcards_payload(self.user)
        self.assertNotIn("science", [d["slug"] for d in p["decks"]])
        self.assertFalse([c for c in p["queue"] if c["deck"] == "science"])
        own = flashcards_payload(self.user, "science")
        self.assertTrue(own["queue"])
        self.assertTrue(all(c["deck"] == "science" for c in own["queue"]))

    def test_the_timed_set_minutes_skip_science_pace(self):
        from learning.practice import home_payload

        Section.objects.filter(slug="act-science").update(seconds_per_question=600)  # a pace no live course has
        live = list(Section.objects.filter(exam="act").exclude(slug="act-science"))
        want = round(sum(s.seconds_per_question for s in live) / len(live) * 10 / 60)
        self.assertEqual(home_payload(self.user, self.user.study)["timed"]["minutes"], want)

    def test_parent_reports_leave_science_out(self):
        from family.data import weak_and_strong

        self.miss("act-science", 6)
        self.miss("act-english", 6)
        weak, strong = weak_and_strong(self.user, "act")
        self.assertTrue(weak)
        self.assertNotIn("Science", str(weak + strong))
