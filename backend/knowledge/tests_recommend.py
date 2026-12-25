"""Recommender (next up), the next-up API, and the game_played / daily_goal_hit analytics events."""
import time
from datetime import timedelta
from unittest import skipUnless
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from analytics.models import Event
from learning.management.commands.load_content import load_content
from learning.models import (Attempt, Chapter, DailyActivity, Domain, GameRound, Lesson, LessonProgress, PracticeForm,
                             PracticeFormSection, Question, ReviewItem, Section, Skill, StudyProfile, Video)

from . import content, predictor, recommender, services
from .models import DailyGoalHit, SkillKnowledge
from .tests import question, user
from .tests_predict import ACT_MATH_PACE, MATH_SLUGS, answer, sitting

_SOURCE = content.SOURCE

DEP = "BOTH-MATH-U05-S01"  # Solving quadratics by factoring
PRE = "BOTH-MATH-U04-S03"  # its hard prerequisite (prerequisites.csv)


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def student(email="s@example.com", exam="act", daily=30, test_in=None, diagnostic=True):
    u = user(email)
    StudyProfile.objects.create(user=u, exam=exam, daily_minutes=daily,
                                test_date=timezone.localdate() + timedelta(days=test_in) if test_in is not None else None)
    if diagnostic:
        Attempt.objects.create(user=u, exam=exam if exam in ("act", "sat") else "sat", kind=Attempt.Kind.DIAGNOSTIC,
                               status=Attempt.Status.SUBMITTED, time_limit=60, time_left=0, results={})
    return u


def know(u, default=0.96, **codes):
    """Every course-map skill at `default` (Mastered: not a candidate), then the given ones (keys use _ for -)."""
    rows = [SkillKnowledge(user=u, skill=c, p_known=default, n_obs=5) for c in content.skills()]
    SkillKnowledge.objects.bulk_create(rows)
    for key, p in codes.items():
        SkillKnowledge.objects.filter(user=u, skill=key.replace("_", "-")).update(p_known=p)


def lesson(slug, title="L", minutes=10):
    section, _ = Section.objects.get_or_create(slug="act-math", defaults={"exam": "act", "name": "Math"})
    domain, _ = Domain.objects.get_or_create(slug="km-rec-dom", defaults={"section": section, "name": "D"})
    chapter, _ = Chapter.objects.get_or_create(slug="km-rec-ch", defaults={"domain": domain, "name": "C"})
    return Lesson.objects.create(chapter=chapter, slug=slug, title=title, minutes=minutes, steps=[])


def map_lesson(code, minutes=10):
    """A lesson for a course-map skill: at its course-map slug, or (65 course-map slugs are longer than
    Lesson.slug's 50 characters) a short slug tagged with the skill's legacy app skill from the crosswalk."""
    from learning.models import Skill

    info = content.skill(code)
    if len(info.lesson_slug) <= 50:
        return lesson(info.lesson_slug, info.title, minutes)
    les = lesson(f"km-{code.lower()}", info.title, minutes)
    legacy = content.legacy_skills(code)[0]
    skill, _ = Skill.objects.get_or_create(slug=legacy, defaults={"domain": les.chapter.domain, "name": legacy})
    les.skills.add(skill)
    return les


def legacy_content(slug, exam):
    """A legacy lesson and one practice question for legacy skill `slug`, in an `exam` ("act"/"sat") section."""
    section, _ = Section.objects.get_or_create(slug=f"km-{exam}-sec", defaults={"exam": exam, "name": "Math"})
    domain, _ = Domain.objects.get_or_create(slug=f"km-{exam}-dom", defaults={"section": section, "name": "D"})
    chapter, _ = Chapter.objects.get_or_create(slug=f"km-{exam}-ch", defaults={"domain": domain, "name": "C"})
    skill, _ = Skill.objects.get_or_create(slug=slug, defaults={"domain": domain, "name": slug})
    les = Lesson.objects.create(chapter=chapter, slug=f"km-{slug}", title=f"{exam.upper()} lesson", steps=[])
    les.skills.add(skill)
    Question.objects.create(skill=skill, slug=f"km-q-{slug}", difficulty="medium", kind="mcq", prompt="?",
                            choices=["a", "b", "c", "d"], answer=0, explanation="e")
    return les


HAS_DRAFT_GATE = any(f.name == "status" for f in Lesson._meta.get_fields())


def one_sentence(text):
    return text.endswith(".") and text.count(". ") == 0 and text[0].isupper()


class DiagnosticTests(TestCase):
    def test_brand_new_student_gets_the_diagnostic(self):
        """Acceptance: a brand-new student (no profile, nothing taken) gets the diagnostic, for the ACT (launch is ACT-first)."""
        u = user("new@example.com")
        r = recommender.next_up(u)
        self.assertEqual(r["pick"]["kind"], "diagnostic")
        self.assertEqual(r["pick"]["title"], "Take the ACT diagnostic")
        self.assertEqual(r["pick"]["to"], "/app/act-diagnostic")
        self.assertEqual(r["pick"]["reason"], "You haven't taken the ACT diagnostic yet, and it shows where to start.")

    def test_act_student_without_one_gets_the_act_diagnostic_and_resumes_it(self):
        u = student(diagnostic=False)
        map_lesson(PRE)  # other work exists, but the diagnostic still comes first
        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["to"]), ("diagnostic", "/app/act-diagnostic"))
        Attempt.objects.create(user=u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, time_limit=60, time_left=60)
        pick = recommender.next_up(u)["pick"]
        self.assertEqual(pick["title"], "Finish your ACT diagnostic")
        self.assertTrue(one_sentence(pick["reason"]))

    def test_a_submitted_diagnostic_on_the_other_test_does_not_count(self):
        u = student(exam="act", diagnostic=False)
        Attempt.objects.create(user=u, exam="sat", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                               time_limit=60, time_left=0)
        self.assertEqual(recommender.next_up(u)["pick"]["title"], "Take the ACT diagnostic")


class PrerequisiteTests(TestCase):
    def setUp(self):
        self.u = student()
        self.dep_lesson, self.pre_lesson = map_lesson(DEP), map_lesson(PRE)

    def test_weak_hard_prerequisite_comes_first(self):
        """Acceptance: the dependent is weak and its hard prerequisite is weak too: the pick is the
        prerequisite's lesson, never the dependent's."""
        know(self.u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.1})
        r = recommender.next_up(self.u)
        pick = r["pick"]
        self.assertEqual((pick["kind"], pick["skill"], pick["for_skill"]), ("lesson", PRE, DEP))
        self.assertEqual(pick["to"], f"/app/lessons/{self.pre_lesson.slug}")
        _, _, picks = recommender.ranked(self.u)
        self.assertNotIn(DEP, [p.skill for p in picks])
        self.assertEqual(pick["reason"], f"{content.skill(PRE).title} comes first: you need it for "
                                         f"{content.skill(DEP).title}.")

    def test_met_prerequisite_lets_the_dependent_through(self):
        know(self.u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.6})
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual((pick["skill"], pick.get("for_skill")), (DEP, None))  # weakness: 0.7 beats 0.4
        self.assertEqual(pick["reason"], f"You haven't nailed {content.skill(DEP).title} yet, and this is your next step.")

    def test_walks_more_than_one_step(self):
        deeper = content.hard_prerequisites(PRE)[0]
        map_lesson(deeper)
        know(self.u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.1, deeper.replace("-", "_"): 0.1})
        self.assertEqual(recommender.next_up(self.u)["pick"]["skill"], deeper)

    def test_prerequisite_without_anything_to_assign_blocks_the_dependent(self):
        self.pre_lesson.delete()
        know(self.u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.1})
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick


class PredictedPointsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def test_ranks_by_predicted_points_and_keeps_prerequisites_first(self):
        u = student()
        map_lesson(DEP), map_lesson(PRE)
        know(u, **{DEP.replace("-", "_"): 0.3, PRE.replace("-", "_"): 0.1})
        ctx, basis, picks = recommender.ranked(u)
        self.assertEqual(basis, "predicted_points")
        self.assertEqual([(p.skill, p.for_skill) for p in picks if p.skill in (DEP, PRE)], [(PRE, DEP)])
        pick = recommender.next_up(u)["pick"]
        self.assertEqual(pick["skill"], PRE)
        own = predictor.gains(services.p_known_map(u))["skills"].get(PRE, 0.0)
        self.assertEqual(pick.get("points"), round(own, 1) if own >= 0.05 else None)  # its own points, not its dependent's
        self.assertRegex(pick["reason"], r"could add (about \d+ points?|about half a point|a little) to your predicted ACT score\.$")
        self.assertNotRegex(pick["reason"], r"\d\.\d")  # whole points only: no decimals in student copy
        self.assertTrue(all(one_sentence(p.reason) for p in picks))

    def test_query_count_is_bounded(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        u = student()
        know(u, default=0.3)  # every skill a candidate
        with CaptureQueriesContext(connection) as ctx:
            recommender.next_up(u)
        self.assertLess(len(ctx.captured_queries), 40, len(ctx.captured_queries))

    def test_points_order_between_skills(self):
        u = student()
        codes = [c for c, i in content.skills().items()
                 if i.section_on("ACT") == "MATH" and not i.whole_test and len(i.lesson_slug) <= 50][:4]
        for code in codes:
            map_lesson(code)
        know(u, **{c.replace("-", "_"): 0.3 for c in codes})
        _, _, picks = recommender.ranked(u)
        values = [p.value for p in picks if p.fits]
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertTrue(any(p.skill in codes for p in picks))


class FilterTests(TestCase):
    def setUp(self):
        self.u = student()
        know(self.u, **{DEP.replace("-", "_"): 0.3})

    def test_missing_lesson_is_skipped(self):
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    def test_archived_lesson_does_not_exist_for_students(self):
        les = map_lesson(DEP)
        Lesson.all_objects.filter(pk=les.pk).update(archived=True)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    def test_completed_lesson_moves_on_and_started_one_is_finished(self):
        les = map_lesson(DEP)
        LessonProgress.objects.create(user=self.u, lesson=les)
        self.assertEqual(recommender.next_up(self.u)["pick"]["title"], f"Finish: {les.title}")
        LessonProgress.objects.filter(user=self.u).update(completed_at=timezone.now())
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    def test_unpublished_video_is_skipped_and_published_is_picked(self):
        les = map_lesson(DEP)
        LessonProgress.objects.create(user=self.u, lesson=les, completed_at=timezone.now())
        skill = les.skills.model.objects.create(slug="km-cm-dep", name="Dep", domain=les.chapter.domain, code=DEP)
        v = Video.objects.create(video_id="BOTH-MATH-U05-S01-EXP-01", title="Factoring to solve", type="EXP",
                                 test="BOTH", section_code="MATH", lesson_slugs=[les.slug], target_minutes=4.5,
                                 status=Video.Status.UPLOADED, mux_playback_id="abc123")
        v.skills.add(skill)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick
        Video.objects.filter(pk=v.pk).update(status=Video.Status.PUBLISHED, mux_playback_id="")
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick  # published but nothing to play
        Video.objects.filter(pk=v.pk).update(mux_playback_id="abc123")
        LessonProgress.objects.filter(user=self.u).update(completed_at=None)
        les2 = lesson("km-other-lesson")
        Video.objects.filter(pk=v.pk).update(lesson_slugs=[les2.slug])
        LessonProgress.objects.filter(user=self.u).update(completed_at=timezone.now())
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual((pick["kind"], pick["title"], pick["minutes"]), ("video", "Watch: Factoring to solve", 5))
        self.assertEqual(pick["to"], f"/app/lessons/{les2.slug}")

    def test_needs_wiring_games_are_never_assigned(self):
        # Every game mapped to BOTH-MATH-U01-S01 in interactives.csv is needs_wiring.
        self.assertTrue([i for i in content.provider().interactives if "BOTH-MATH-U01-S01" in i["skills"]])
        self.assertEqual(content.ready_interactives("BOTH-MATH-U01-S01", kind="game"), [])
        SkillKnowledge.objects.filter(user=self.u, skill="BOTH-MATH-U01-S01").update(p_known=0.2)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    def test_a_ready_game_is_assigned(self):
        rows = [{"id": "beat-ace", "kind": "game", "name": "Beat Ace", "skills": frozenset({DEP}),
                 "placements": frozenset({"practice"}), "test": "BOTH", "status": "ready"}]
        content.clear_cache()
        with patch.object(content.FixtureProvider, "interactives", rows):
            pick = recommender.next_up(self.u)["pick"]
        content.clear_cache()
        self.assertEqual((pick["kind"], pick["to"], pick["title"]), ("game", "/app/games/beat-ace", "Play Beat Ace"))

    def test_other_tests_skills_are_not_candidates(self):
        sat_only = next(c for c, i in content.skills().items() if i.test == "SAT" and not i.whole_test)
        lesson(content.skill(sat_only).lesson_slug)
        SkillKnowledge.objects.filter(user=self.u, skill=sat_only).update(p_known=0.1)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    def test_no_new_lessons_in_the_test_week(self):
        StudyProfile.objects.filter(user=self.u).update(test_date=timezone.localdate() + timedelta(days=5))
        les = map_lesson(DEP)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick
        LessonProgress.objects.create(user=self.u, lesson=les)  # one already started can still be finished
        self.assertEqual(recommender.next_up(self.u)["pick"]["kind"], "lesson")


class CrossExamTests(TestCase):
    """Lessons, practice and games built for the other exam are never picked (the app wouldn't load them)."""

    def check(self, exam, own, other):
        u = student(f"{exam}@example.com", exam=exam)
        know(u, **{DEP.replace("-", "_"): 0.3})
        legacy_content(other, "sat" if exam == "act" else "act")
        self.assertTrue(recommender.next_up(u)["pick"].get("fallback"))
        game = [{"id": "km-game", "kind": "game", "name": "Other game", "skills": frozenset({DEP}),
                 "placements": frozenset({"practice"}), "test": "SAT" if exam == "act" else "ACT", "status": "ready"}]
        content.clear_cache()
        with patch.object(content.FixtureProvider, "interactives", game):
            self.assertTrue(recommender.next_up(u)["pick"].get("fallback"))
        content.clear_cache()
        les = legacy_content(own, exam)
        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["title"]), ("lesson", f"Lesson: {exam.upper()} lesson"))
        LessonProgress.objects.create(user=u, lesson=les, completed_at=timezone.now())
        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["start"]["mode"], pick["start"]["skill"]), ("practice", "skill", own))

    def test_act_student_gets_act_content_only(self):
        self.check("act", "act-quadratics", "sat-quadratics")

    def test_sat_student_gets_sat_content_only(self):
        # sat-quadratics sorts after act-quadratics, so a slug-ordered pick without the exam filter took ACT's
        self.check("sat", "sat-quadratics", "act-quadratics")


class DraftTests(TestCase):
    @skipUnless(HAS_DRAFT_GATE, "needs #49's draft gate (Lesson.status); runs once #49 is on course-ui")
    def test_a_draft_lesson_is_never_picked(self):
        u = student()
        know(u, **{DEP.replace("-", "_"): 0.3})
        les = map_lesson(DEP)
        self.assertEqual(recommender.next_up(u)["pick"]["kind"], "lesson")
        Lesson.all_objects.filter(pk=les.pk).update(status="draft")
        self.assertTrue(recommender.next_up(u)["pick"].get("fallback"))


class DailyGoalFitTests(TestCase):
    def test_a_pick_that_fits_the_remaining_minutes_wins(self):
        u = student(daily=20)
        other = "BOTH-MATH-U01-S01"
        know(u, **{DEP.replace("-", "_"): 0.1, other.replace("-", "_"): 0.5})
        map_lesson(DEP, minutes=40)
        map_lesson(other, minutes=10)
        pick = recommender.next_up(u)["pick"]
        self.assertEqual(pick["skill"], other)  # weaker DEP ranks higher but takes 40 of 20 minutes
        StudyProfile.objects.filter(user=u).update(daily_minutes=60)
        self.assertEqual(recommender.next_up(u)["pick"]["skill"], DEP)

    def test_daily_goal_progress_is_reported(self):
        u = student(daily=20)
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=25 * 60)
        self.assertEqual(recommender.next_up(u)["daily_goal"], {"minutes": 20, "done": 25, "met": True})


class ReviewAndTimedTests(TestCase):
    def test_due_review(self):
        u = student()
        know(u)
        for slug in MATH_SLUGS[:2]:
            ReviewItem.objects.create(user=u, question=question(slug), times_missed=1, last_missed_at=timezone.now())
        pick = recommender.next_up(u)["pick"]
        self.assertEqual((pick["kind"], pick["start"]), ("review", {"mode": "review"}))
        self.assertEqual(pick["reason"], "2 questions you missed are due for review today.")
        ReviewItem.objects.filter(user=u).update(last_right_on=timezone.localdate())  # already right today
        self.assertTrue(recommender.next_up(u)["pick"].get("fallback"))

    def test_review_counts_this_tests_items_only(self):
        u = student()
        know(u)
        sat_q = legacy_content("km-sat-review", "sat") and Question.objects.get(slug="km-q-km-sat-review")
        ReviewItem.objects.create(user=u, question=sat_q, times_missed=1, last_missed_at=timezone.now())
        self.assertTrue(recommender.next_up(u)["pick"].get("fallback"))  # only an SAT item is due: nothing for the ACT student
        ReviewItem.objects.create(user=u, question=question(MATH_SLUGS[0]), times_missed=1, last_missed_at=timezone.now())
        self.assertEqual(recommender.next_up(u)["pick"]["reason"], "1 question you missed is due for review today.")

    def test_slow_pacing_gets_a_timed_set(self):
        u = student()
        know(u)
        att = sitting(u)
        with patch("knowledge.signals.apply_answer"):
            for slug in MATH_SLUGS[:12]:
                answer(u, question(slug), att, seconds=1.5 * ACT_MATH_PACE)
        Section.objects.get_or_create(slug="act-math", defaults={"exam": "act", "name": "Math", "seconds_per_question": 67})
        pick = recommender.next_up(u)["pick"]
        self.assertEqual(pick["kind"], "timed_set")
        self.assertEqual(pick["start"], {"mode": "timed", "subject": "act-math"})
        self.assertEqual(pick["reason"], "Your recent ACT Math answers took longer than the test clock allows.")
        self.assertEqual(pick["minutes"], 11)  # 10 questions x 67 s


class FullLengthTests(TestCase):
    def setUp(self):
        self.u = student(test_in=30)
        know(self.u)
        form = PracticeForm.objects.create(code="KMFL", exam="act")
        for slug, minutes in (("act-english", 35), ("act-math", 50), ("act-reading", 40), ("act-science", 40)):
            sec, _ = Section.objects.get_or_create(slug=slug, defaults={"exam": "act", "name": slug})
            PracticeFormSection.objects.create(form=form, section=sec, time_minutes=minutes, max_raw=40)

    def test_not_offered_until_the_runner_exists(self):
        with patch.object(recommender, "runner_live", return_value=False):
            self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    @patch.object(recommender, "runner_live", return_value=True)
    def test_due_when_the_test_is_near(self, _live):
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual((pick["kind"], pick["to"], pick["minutes"]), ("full_length", "/app/act-tests", 125))
        self.assertEqual(pick["reason"], "Your ACT is in 30 days and you haven't taken a full practice test yet.")
        done = Attempt.objects.create(user=self.u, exam="act", kind=Attempt.Kind.FULL_LENGTH, time_limit=1, time_left=0,
                                      status=Attempt.Status.SUBMITTED)
        Attempt.objects.filter(pk=done.pk).update(submitted_at=timezone.now() - timedelta(days=5))
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # took one 5 days ago: nothing real left
        Attempt.objects.filter(pk=done.pk).update(submitted_at=timezone.now() - timedelta(days=16))
        self.assertEqual(recommender.next_up(self.u)["pick"]["reason"],
                         "Your ACT is in 30 days and your last full practice test was 16 days ago.")

    @patch.object(recommender, "runner_live", return_value=True)
    def test_none_in_the_last_seven_days(self, _live):
        for days, kind in ((8, "full_length"), (7, None), (2, None)):
            StudyProfile.objects.filter(user=self.u).update(test_date=timezone.localdate() + timedelta(days=days))
            pick = recommender.next_up(self.u)["pick"]
            self.assertEqual(None if pick.get("fallback") else pick["kind"], kind, days)

    @patch.object(recommender, "runner_live", return_value=True)
    def test_not_due_far_from_the_test_or_without_a_date(self, _live):
        StudyProfile.objects.filter(user=self.u).update(test_date=timezone.localdate() + timedelta(days=90))
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick
        StudyProfile.objects.filter(user=self.u).update(test_date=None)
        self.assertTrue(recommender.next_up(self.u)["pick"].get("fallback"))  # nothing real: the fallback pick

    @patch.object(recommender, "runner_live", return_value=True)
    def test_in_progress_is_finished_first(self, _live):
        StudyProfile.objects.filter(user=self.u).update(test_date=None)
        a = Attempt.objects.create(user=self.u, exam="act", kind=Attempt.Kind.FULL_LENGTH, time_limit=1, time_left=1)
        pick = recommender.next_up(self.u)["pick"]
        self.assertEqual((pick["title"], pick["to"]), ("Finish your ACT practice test", f"/app/act-test/{a.id}"))

    @patch.object(recommender, "runner_live", return_value=True)
    def test_a_free_student_who_used_their_full_test_gets_a_section_test(self, _live):
        from unittest import mock

        from accounts.models import Profile

        done = Attempt.objects.create(user=self.u, exam="act", kind=Attempt.Kind.FULL_LENGTH, time_limit=1, time_left=0,
                                      status=Attempt.Status.SUBMITTED)
        Attempt.objects.filter(pk=done.pk).update(submitted_at=timezone.now() - timedelta(days=16))
        on = {"STRIPE_SECRET_KEY": "sk_test_r", "STRIPE_WEBHOOK_SECRET": "whsec_r"}
        with mock.patch.dict("os.environ", on):
            pick = recommender.next_up(self.u)["pick"]
            self.assertEqual((pick["kind"], pick["to"], pick["minutes"]), ("section_test", "/app/act-tests", 35))
            self.assertEqual(pick["title"], "Take a timed ACT section test")
            Profile.objects.filter(user=self.u).update(founding_100=True)  # Pro: the full test again
            fresh = type(self.u).objects.get(pk=self.u.pk)
            self.assertEqual(recommender.next_up(fresh)["pick"]["title"], "Take a full ACT practice test")
        Profile.objects.filter(user=self.u).update(founding_100=False)
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "", "STRIPE_WEBHOOK_SECRET": ""}):
            fresh = type(self.u).objects.get(pk=self.u.pk)
            self.assertEqual(recommender.next_up(fresh)["pick"]["title"], "Take a full ACT practice test")  # billing off

    @patch.object(recommender, "runner_live", return_value=True)
    def test_the_section_test_suggestion_never_takes_over_the_plan(self, _live):
        """Unlike the full test it stands in for, it's not a gate: lessons and practice still fill the day, and
        once a section test is submitted it isn't suggested again for FULL_LENGTH_EVERY_DAYS."""
        from unittest import mock

        from . import plan

        done = Attempt.objects.create(user=self.u, exam="act", kind=Attempt.Kind.FULL_LENGTH, time_limit=1, time_left=0,
                                      status=Attempt.Status.SUBMITTED)
        Attempt.objects.filter(pk=done.pk).update(submitted_at=timezone.now() - timedelta(days=20))
        StudyProfile.objects.filter(user=self.u).update(daily_minutes=60)
        lesson = recommender.Pick("lesson", "A lesson", "why", 10, "/app/lessons/x", skill="ENG.X", value=1.0,
                                  extra={"own_points": 0.5, "p": 0.3})
        on = {"STRIPE_SECRET_KEY": "sk_test_r", "STRIPE_WEBHOOK_SECRET": "whsec_r"}
        with mock.patch.dict("os.environ", on), patch.object(recommender, "_skill_picks", side_effect=lambda *a: [lesson]):
            items = plan.build(self.u)["items"]
            self.assertEqual([i["kind"] for i in items][:2], ["section_test", "lesson"])
            sec = Attempt.objects.create(user=self.u, exam="act", kind=Attempt.Kind.SECTION, time_limit=1, time_left=0,
                                         status=Attempt.Status.SUBMITTED)
            Attempt.objects.filter(pk=sec.pk).update(submitted_at=timezone.now() - timedelta(days=3))
            self.assertEqual([i["kind"] for i in plan.build(self.u)["items"]][:1], ["lesson"])
            self.assertNotIn("section_test", [i["kind"] for i in plan.build(self.u)["items"]])

    def test_sat_students_never_get_the_act_runner(self):
        u = student("sat@example.com", exam="sat", test_in=30)
        with patch.object(recommender, "runner_live", return_value=True):
            self.assertNotEqual((recommender.next_up(u)["pick"] or {}).get("kind"), "full_length")


class NextUpApiTests(TestCase):
    def test_student_gets_the_pick_and_others_are_refused(self):
        u = user("api@example.com")
        self.assertIn(self.client.get("/api/knowledge/next-up/").status_code, (401, 403))
        self.client.force_login(u)
        res = self.client.get("/api/knowledge/next-up/")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(set(body), {"test", "basis", "daily_goal", "pick"})
        self.assertEqual(body["pick"]["kind"], "diagnostic")
        self.client.force_login(user("parent@example.com", role="parent"))
        self.assertEqual(self.client.get("/api/knowledge/next-up/").status_code, 403)


class AnalyticsTests(TestCase):
    def test_game_played_on_every_finished_round(self):
        u = user("g@example.com")
        GameRound.objects.create(user=u, game="obby", score=120, correct=6, answered=8, daily=True)
        e = Event.objects.get(name="game_played")
        self.assertEqual(e.user, u)
        self.assertEqual(e.props, {"game": "obby", "score": 120, "correct": 6, "answered": 8, "daily": True})

    def test_daily_goal_hit_once_per_day(self):
        u = student("goal@example.com", daily=20)
        self.client.force_login(u)
        DailyActivity.objects.create(user=u, date=timezone.localdate(), seconds=19 * 60)
        self.client.get("/api/knowledge/next-up/")
        self.assertFalse(Event.objects.filter(name="daily_goal_hit").exists())
        DailyActivity.objects.filter(user=u).update(seconds=21 * 60)
        self.client.get("/api/knowledge/next-up/")
        self.client.get("/api/knowledge/state/?test=ACT")
        e = Event.objects.get(name="daily_goal_hit")
        self.assertEqual(e.props, {"goal_minutes": 20, "minutes": 21, "date": timezone.localdate().isoformat(),
                                   "detected": "live"})
        self.assertEqual(DailyGoalHit.objects.filter(user=u).count(), 1)

    def test_yesterday_is_caught_later(self):
        u = student("late@example.com", daily=20)
        DailyActivity.objects.create(user=u, date=timezone.localdate() - timedelta(days=1), seconds=30 * 60)
        self.client.force_login(u)
        self.client.get("/api/knowledge/next-up/")
        self.assertEqual(Event.objects.get(name="daily_goal_hit").props["detected"], "later")


class ProviderSnapshotTests(TestCase):
    def tearDown(self):
        content.end_request()
        content.clear_cache()

    def test_tables_are_read_before_the_provider_is_shared(self):
        content.clear_cache()
        prov = content.provider()
        for name in ("skills", "prerequisites", "legacy_skills", "interactives"):
            self.assertIn(name, prov.__dict__)  # cached_property values already computed

    def test_one_request_reads_one_snapshot(self):
        content.start_request()
        first = content.provider()
        content._cached["at"] = time.monotonic() - content.CACHE_SECONDS - 1  # the cache expires mid-request
        self.assertIs(content.provider(), first)
        content.end_request()
        self.assertIsNot(content.provider(), first)  # the next request gets the rebuilt one
