import json
import json
from datetime import timedelta
from io import StringIO
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.utils import timezone

from accounts.models import Profile
from learning.content import act_forms
from learning.content.act_forms import parse_form, validate_form
from learning.content.sat_diagnostic import import_diagnostic as _load_sat_dx
from learning.management.commands.load_content import load_content as _load_content


def load_content():
    """Catalog plus the SAT diagnostic (SAT-DX1), which the SAT student flows need."""
    _load_content()
    _load_sat_dx()
from learning.models import Answer, Attempt, DailyActivity, Domain, Exam, PracticeForm, Question, ScoreTable, Skill, SkillMastery, StudyProfile


def _sit_sat_dx(client, fill="right", stop_after=None):
    """Walk SAT-DX1 through the API, module by module. fill: right | wrong | blank. Returns the attempt id."""
    pk = client.post("/api/learning/diagnostic/start/", {}, content_type="application/json").json()["id"]
    for _ in range(8):
        attempt = Attempt.objects.get(pk=pk)
        if attempt.status == "submitted" or (stop_after and attempt.served_modules == stop_after):
            break
        ids = client.get(f"/api/learning/attempts/{pk}/").json()["questions"]
        answers = {}
        for item in ids:
            q = Question.objects.get(pk=item["id"])
            if fill == "right":
                answers[str(q.id)] = q.spr_answers[0] if q.is_spr else q.answer
            elif fill == "wrong":
                answers[str(q.id)] = "99999" if q.is_spr else (q.answer + 1) % len(q.choices)
        client.post(f"/api/learning/attempts/{pk}/save/", {"answers": answers, "begin": True}, content_type="application/json")
        client.post(f"/api/learning/attempts/{pk}/submit/", {}, content_type="application/json")
    return pk


def _sit_act_dx(client, include_science=False, fill="right", guessed_on=None, time_ms=20_000):
    """Walk ACT-DX1 through the API. fill: right | first | blank | example."""
    guessed_on = guessed_on or set()
    start_res = client.post("/api/learning/act-diagnostic/start/", {}, content_type="application/json")
    start = start_res.json()
    pk = start.get("id")
    if not pk:
        raise AssertionError(f"start failed {start_res.status_code} {start}")
    if start.get("status") == "submitted" or start.get("result"):
        return pk
    example = None
    if fill == "example":
        from learning.content.act_diagnostic import DIAGNOSTIC_DIR

        example = {r["item"]: r for r in json.loads((DIAGNOSTIC_DIR / "example_responses.json").read_text())["responses"]}
    for _ in range(8):
        state = client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        if state.get("status") == "submitted" or state.get("phase") == "done":
            return pk
        if state.get("phase") == "science_optional":
            client.post(
                f"/api/learning/act-diagnostic/{pk}/submit-module/",
                {"include_science": include_science},
                content_type="application/json",
            )
            continue
        if "questions" not in state:
            raise AssertionError(f"unexpected state {state}")
        for q in state["questions"]:
            obj = Question.objects.get(pk=q["id"])
            if fill == "blank":
                choice = None
            elif fill == "first":
                choice = 0 if 0 != obj.answer else 1
            elif fill == "example":
                row = example.get(obj.origin) or {}
                choice = row.get("choice")
                guessed = bool(row.get("guessed"))
                client.put(
                    f"/api/learning/act-diagnostic/{pk}/answer/",
                    {"question": q["id"], "choice": choice, "guessed": guessed, "flagged": False, "time_ms": row.get("time_ms") or time_ms},
                    content_type="application/json",
                )
                continue
            else:
                choice = obj.answer
            client.put(
                f"/api/learning/act-diagnostic/{pk}/answer/",
                {"question": q["id"], "choice": choice, "guessed": obj.origin in guessed_on, "flagged": False, "time_ms": time_ms},
                content_type="application/json",
            )
        client.post(f"/api/learning/act-diagnostic/{pk}/submit-module/", {}, content_type="application/json")
    return pk

User = get_user_model()


def make_user(email, role="student"):
    u = User.objects.create_user(username=email, email=email, password="Secret-pass-77", first_name="Jo")
    Profile.objects.create(user=u, role=role, email_verified=True)
    return u


def sat_student(u):
    """New profiles default to the ACT (launch is ACT-first); tests of the SAT flow set the SAT explicitly."""
    StudyProfile.objects.update_or_create(user=u, defaults={"exam": StudyProfile.Goal.SAT})
    return u


class DiagnosticFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = sat_student(make_user("jo@example.com"))
        self.client.force_login(self.user)

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def start(self):
        return self.post("/api/learning/diagnostic/start/").json()["id"]

    def test_onboarding_profile(self):
        r = self.client.get("/api/learning/profile/").json()
        self.assertTrue(r["test_dates"]["sat"])
        self.assertEqual((r["diagnostic"]["sat"]["questions"], r["diagnostic"]["sat"]["minutes"]), (28, 36))
        bad = self.post("/api/learning/profile/", exam="sat", daily_minutes=20, study_days="0000000")
        self.assertEqual(set(bad.json()), {"daily_minutes", "study_days"})
        self.assertIn("target_score", self.post("/api/learning/profile/", exam="sat", target_score=2000).json())
        ok = self.post("/api/learning/profile/", exam="sat", target_score=1450, daily_minutes=30, study_days="1110110",
                       test_date=r["test_dates"]["sat"][0], finish=True)
        self.assertTrue(ok.json()["profile"]["onboarded"])

    def test_old_catalog_diagnostic_is_gone(self):
        self.assertFalse(Question.all_objects.filter(slug__startswith="sat-dx-").exists())
        self.assertEqual(Question.objects.filter(diagnostic_module__diagnostic__code="SAT-DX1").count(), 42)

    def test_runner_shows_one_module_hides_answers_and_resumes(self):
        a = self.start()
        self.assertEqual(self.start(), a)  # resumes the open one
        data = self.client.get(f"/api/learning/attempts/{a}/").json()
        self.assertEqual(len(data["questions"]), 7)
        self.assertEqual((data["module"]["code"], data["module"]["index"], data["module"]["of"]), ("RW1", 1, 4))
        self.assertFalse(data["module"]["started"])
        self.assertEqual(data["time_left"], 8 * 60)
        self.assertNotIn("answer", data["questions"][0])
        self.assertNotIn("explanation", data["questions"][0])
        self.post(f"/api/learning/attempts/{a}/save/", begin=True)
        self.assertTrue(self.client.get(f"/api/learning/attempts/{a}/").json()["module"]["started"])

    def test_typed_answers_are_kept_and_letters_stay_abcd(self):
        _sit_sat_dx(self.client, fill="right", stop_after=["RW1", "RW2H"])
        a = Attempt.objects.get(user=self.user)
        data = self.client.get(f"/api/learning/attempts/{a.id}/").json()
        self.assertEqual(data["module"]["code"], "M1")
        spr = next(q for q in data["questions"] if q["spr"])
        mc = next(q for q in data["questions"] if not q["spr"])
        self.post(f"/api/learning/attempts/{a.id}/save/", answers={str(spr["id"]): "540.80", str(mc["id"]): "abc"})
        a.refresh_from_db()
        self.assertEqual(a.answers.get(str(spr["id"])), "540.80")
        self.assertNotIn(str(mc["id"]), a.answers)  # text is never a multiple-choice answer
        self.assertEqual(Question.objects.get(pk=mc["id"]).choice_letters(), list("ABCD"))

    def test_perfect_score_flow_routes_hard(self):
        a = self.start()
        attempt = Attempt.objects.get(pk=a)
        ids = attempt.question_ids
        answers = {str(q.id): q.answer for q in Question.objects.filter(id__in=ids)}
        r = self.post(f"/api/learning/attempts/{a}/save/", answers=answers, marked=[ids[0], 999999],
                      elapsed=10_000, begin=True)
        self.assertEqual(r.status_code, 200)
        attempt.refresh_from_db()
        self.assertEqual(attempt.marked, [ids[0]])  # unknown ids dropped
        self.assertEqual(DailyActivity.objects.get(user=self.user).seconds, 300)  # capped per save
        # The server owns the clock (tests_sat_dx_clock): two minutes in, a client can't send it back up.
        Attempt.objects.filter(pk=a).update(module_started_at=timezone.now() - timedelta(seconds=120))
        self.post(f"/api/learning/attempts/{a}/save/", time_left=attempt.time_limit)
        attempt.refresh_from_db()
        self.assertLessEqual(attempt.time_left, attempt.time_limit - 120)
        self.assertFalse(self.post(f"/api/learning/attempts/{a}/submit/").json()["done"])
        # Module 1 is locked: answers for it are ignored now.
        self.post(f"/api/learning/attempts/{a}/save/", answers={str(ids[0]): (attempt.answers[str(ids[0])] + 1) % 4})
        attempt.refresh_from_db()
        self.assertEqual(attempt.answers[str(ids[0])], Question.objects.get(pk=ids[0]).answer)
        self.assertEqual(attempt.current_module, "RW2H")

        _sit_sat_dx(self.client, fill="right")
        attempt.refresh_from_db()
        self.assertEqual(attempt.served_modules, ["RW1", "RW2H", "M1", "M2H"])
        res = self.client.get(f"/api/learning/attempts/{a}/results/").json()
        self.assertEqual((res["correct"], res["total"], res["high"]), (28, 28, 1600))
        self.assertEqual([s["route"] for s in res["sections"]], ["hard", "hard"])
        self.assertGreaterEqual(res["seconds_used"], 120)
        self.assertEqual(res["missed"], [])
        self.assertGreater(res["skills_moved"], 0)
        # Easy-only skills don't become Familiar from the diagnostic.
        self.assertFalse(SkillMastery.objects.filter(user=self.user, skill__slug="sat-linear-equations", level__gt=0).exists())
        self.assertTrue(SkillMastery.objects.filter(user=self.user, skill__slug="sat-systems", level=1).exists())
        s = self.client.get("/api/learning/summary/").json()
        self.assertEqual((s["xp"], s["diagnostic"]["status"]), (56, "submitted"))
        # Submitted tests can't be changed.
        self.assertEqual(self.post(f"/api/learning/attempts/{a}/save/", answers={}).status_code, 409)

    def test_all_wrong_routes_easy(self):
        a = _sit_sat_dx(self.client, fill="wrong")
        attempt = Attempt.objects.get(pk=a)
        self.assertEqual(attempt.served_modules, ["RW1", "RW2E", "M1", "M2E"])
        res = self.client.get(f"/api/learning/attempts/{a}/results/").json()
        self.assertEqual((res["correct"], res["low"]), (0, 400))
        self.assertEqual([s["route"] for s in res["sections"]], ["easy", "easy"])
        self.assertEqual(len(res["missed"]), 28)
        self.assertIn("explanation", res["missed"][0])
        self.assertTrue(res["missed"][0]["trap"])  # wrong choices name the slip
        typed = [m for m in res["missed"] if m.get("spr")]
        self.assertTrue(typed and typed[0]["yours_text"] == "99999" and typed[0]["answer_text"])
        plan = self.client.get("/api/learning/summary/").json()["plan"]
        self.assertEqual([p["kind"] for p in plan], ["lesson", "practice", "review"])

    def test_routing_threshold(self):
        """Four right in module 1 earns the harder module 2; three does not."""
        for right, route in ((4, "RW2H"), (3, "RW2E")):
            Attempt.objects.filter(user=self.user).delete()
            a = self.start()
            attempt = Attempt.objects.get(pk=a)
            qs = list(Question.objects.filter(id__in=attempt.question_ids).order_by("num"))
            answers = {str(q.id): q.answer if k < right else (q.answer + 1) % 4 for k, q in enumerate(qs)}
            self.post(f"/api/learning/attempts/{a}/save/", answers=answers, begin=True)
            self.post(f"/api/learning/attempts/{a}/submit/")
            self.assertEqual(Attempt.objects.get(pk=a).current_module, route)

    def test_act_student_gets_act_diagnostic(self):
        from django.core.management import call_command

        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)
        self.post("/api/learning/profile/", exam="act", target_score=30)
        r = self.post("/api/learning/act-diagnostic/start/").json()
        a = Attempt.objects.get(pk=r["id"])
        self.assertEqual(a.exam, "act")
        self.assertEqual(a.current_module, "E")
        self.assertEqual(len(a.question_ids), 10)

    def test_streak(self):
        today = timezone.localdate()
        for i in (1, 2, 3, 5):
            DailyActivity.objects.create(user=self.user, date=today - timedelta(days=i), seconds=1800)
        s = self.client.get("/api/learning/summary/").json()
        self.assertEqual((s["streak"], s["best_streak"]), (3, 3))  # today not done yet; day 4 missed

    def test_privacy_and_roles(self):
        a = self.start()
        other = make_user("other@example.com")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"/api/learning/attempts/{a}/").status_code, 404)
        parent = make_user("parent@example.com", role="parent")
        self.client.force_login(parent)
        self.assertEqual(self.client.get("/api/learning/summary/").status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get("/api/learning/summary/").status_code, 403)


class CourseAndLessonTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = sat_student(make_user("ana@example.com"))
        self.client.force_login(self.user)
        from learning.services import get_profile

        p = get_profile(self.user)
        p.onboarded = True
        p.save()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def test_course_index_and_path(self):
        idx = self.client.get("/api/learning/courses/").json()
        self.assertEqual(idx["courses"][0]["exam"], "sat")
        self.assertEqual(len(idx["courses"]), 6)
        course = self.client.get("/api/learning/courses/sat-math/").json()
        self.assertEqual(course["units"][0]["weight"], 35)
        self.assertEqual(course["counts"]["skills"], 20)
        statuses = {c["slug"]: c["status"] for u in course["units"] for c in u["chapters"]}
        # Linear equations is up next; chapters that need it are locked until it's Familiar.
        self.assertEqual(statuses["ch-sat-linear-equations"], "current")
        self.assertEqual(statuses["ch-sat-linear-functions"], "locked")
        self.assertEqual(course["next"]["lesson"], "sat-linear-equations-ask")

    def test_lesson_flow_moves_mastery_and_unlocks(self):
        lesson = self.client.get("/api/learning/lessons/sat-linear-equations-ask/").json()
        check_step = next(i for i, s in enumerate(lesson["steps"]) if s["kind"] == "check")
        self.assertNotIn("answer", lesson["steps"][check_step]["question"])
        # Can't finish before passing the check.
        self.assertEqual(self.post("/api/learning/lessons/sat-linear-equations-ask/complete/").status_code, 409)
        self.post("/api/learning/lessons/sat-linear-equations-ask/progress/", step=1, elapsed=9999, notes="mine", bookmarked=True)
        wrong = self.post("/api/learning/lessons/sat-linear-equations-ask/check/", step=check_step, choice=1).json()
        self.assertFalse(wrong["correct"])
        self.assertIn("8 is x", wrong["feedback"])
        # After the first attempt the full reveal comes back, like practice.
        self.assertTrue(wrong["first"])
        self.assertEqual((wrong["answer"], wrong["response"], wrong["passed"]), (0, {"choice": 1}, []))
        self.assertTrue(wrong["explanation"] and wrong["answer_label"].startswith("A)"))
        self.assertIn("trap", wrong)
        right = self.post("/api/learning/lessons/sat-linear-equations-ask/check/", step=check_step, choice=0).json()
        self.assertTrue(right["correct"])
        self.assertFalse(right["first"])
        self.assertEqual(right["passed"], [check_step])
        self.assertIsNone(right["trap"])
        # Only the first attempt is logged.
        self.assertEqual(Answer.objects.filter(user=self.user, source="lesson").count(), 1)
        done = self.post("/api/learning/lessons/sat-linear-equations-ask/complete/").json()
        self.assertEqual(done["xp"], 20)
        self.assertEqual(done["skills"][0]["to"], "Familiar")
        self.assertEqual(done["minutes"], 5)  # elapsed capped at 300 s per save
        again = self.post("/api/learning/lessons/sat-linear-equations-ask/complete/").json()
        self.assertEqual(again["xp"], 0)
        course = self.client.get("/api/learning/courses/sat-math/").json()
        statuses = {c["slug"]: c["status"] for u in course["units"] for c in u["chapters"]}
        self.assertEqual(statuses["ch-sat-linear-functions"], "not_started")
        self.assertEqual(course["lessons_done"], 1)
        reloaded = self.client.get("/api/learning/lessons/sat-linear-equations-ask/").json()
        self.assertEqual(reloaded["progress"]["notes"], "mine")
        self.assertTrue(reloaded["progress"]["bookmarked"])

    def test_check_rejects_non_check_step(self):
        self.assertEqual(self.post("/api/learning/lessons/sat-systems-elimination/check/", step=0, choice=0).status_code, 400)

    def test_proficient_and_mastered_rules(self):
        from learning.mastery import update_mastery
        from learning.models import Skill

        skill = Skill.objects.get(slug="sat-systems")
        q_med = Question.objects.get(slug="sat-lesson-systems-check")
        q_hard = Question.objects.create(skill=skill, slug="t-hard", difficulty="hard", prompt="p", choices=["a", "b"], answer=0, explanation="e")
        SkillMastery.objects.create(user=self.user, skill=skill, level=1)
        for ok in [False] * 3 + [True] * 7:
            Answer.objects.create(user=self.user, question=q_med, choice=0, correct=ok, source="practice")
        self.assertEqual(update_mastery(self.user, [skill.id]), {})  # 7 of 10
        Answer.objects.create(user=self.user, question=q_med, choice=0, correct=True, source="practice")
        self.assertEqual(update_mastery(self.user, [skill.id]), {skill.id: (1, 2)})  # latest 10 now has 8 right
        Answer.objects.create(user=self.user, question=q_hard, choice=0, correct=True, source="practice",
                              created_at=timezone.now() - timedelta(days=8))
        self.assertEqual(update_mastery(self.user, [skill.id]), {})
        Answer.objects.create(user=self.user, question=q_hard, choice=0, correct=True, source="practice")
        self.assertEqual(update_mastery(self.user, [skill.id]), {skill.id: (2, 3)})
        # Levels never drop.
        for _ in range(10):
            Answer.objects.create(user=self.user, question=q_med, choice=1, correct=False, source="practice")
        update_mastery(self.user, [skill.id])
        self.assertEqual(SkillMastery.objects.get(user=self.user, skill=skill).level, 3)

    def test_skill_map_and_skill_page(self):
        m = self.client.get("/api/learning/skills/?course=sat-math").json()
        self.assertEqual(len(m["nodes"]), 20)
        nodes = {n["slug"]: n for n in m["nodes"]}
        self.assertGreater(nodes["sat-systems"]["row"], nodes["sat-linear-two-var"]["row"])
        self.assertTrue(all(0 <= n["lane"] < 4 for n in m["nodes"]))
        self.assertIn({"from": "sat-linear-equations", "to": "sat-linear-two-var"}, m["edges"])
        s = self.client.get("/api/learning/skills/sat-systems/").json()
        self.assertEqual(s["next_level"], "Familiar")
        self.assertEqual(s["lessons"][0]["slug"], "sat-systems-elimination")
        self.assertEqual(s["prerequisites"][0]["slug"], "sat-linear-two-var")

    def test_unit_and_chapter(self):
        u = self.client.get("/api/learning/units/sat-algebra/").json()
        self.assertEqual(len(u["chapters"]), 5)
        self.assertIn("code", u)  # the course-map unit id; the unit page links Boss Level's unit review by it
        self.assertEqual(u["code"], Domain.objects.get(slug="sat-algebra").code)
        c = self.client.get("/api/learning/chapters/ch-sat-linear-functions/").json()
        self.assertTrue(c["locked"])
        self.assertTrue(c["prerequisites"][0]["blocking"])
        self.assertEqual(c["next"]["slug"], "ch-sat-systems")

    def test_diagnostic_writes_answer_log_and_plan_links_lesson(self):
        _sit_sat_dx(self.client, fill="blank")
        self.assertEqual(Answer.objects.filter(user=self.user, source="diagnostic").count(), 28)
        plan = self.client.get("/api/learning/summary/").json()["plan"]
        self.assertEqual(plan[0]["kind"], "lesson")
        self.assertTrue(plan[0]["to"].startswith("/app/lessons/"))

    def test_parents_blocked(self):
        parent = make_user("mom@example.com", role="parent")
        self.client.force_login(parent)
        self.assertEqual(self.client.get("/api/learning/courses/").status_code, 403)


@override_settings(FEATURE_TUTOR=True)
class PracticeReviewTutorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = sat_student(make_user("lee@example.com"))
        self.client.force_login(self.user)
        from learning.services import get_profile

        p = get_profile(self.user)
        p.onboarded = True
        p.save()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def test_spr_grading(self):
        from learning.practice import is_correct

        q = Question.objects.get(slug="sat-pq-lin-2")
        self.assertTrue(is_correct(q, text="9"))
        self.assertTrue(is_correct(q, text=" 9.0 "))
        self.assertTrue(is_correct(q, text="18/2"))
        self.assertFalse(is_correct(q, text="8"))
        self.assertFalse(is_correct(q, text="abc"))

    def test_session_flow_review_and_clearing(self):
        from learning.models import ReviewItem

        home = self.client.get("/api/learning/practice/").json()
        self.assertGreater(home["total"], 30)
        sid = self.post("/api/learning/practice/sessions/", mode="skill", skill="sat-systems", length=5).json()["id"]
        run = self.client.get(f"/api/learning/practice/sessions/{sid}/").json()
        self.assertEqual(len(run["questions"]), 5)
        self.assertNotIn("reveal", run["questions"][0])
        q = Question.objects.get(id=run["questions"][0]["id"])
        wrong = (q.answer + 1) % len(q.choices) if not q.is_spr else None
        r = self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=wrong, text="0", elapsed=20).json()
        self.assertFalse(r["correct"])
        self.assertIn("answer_label", r["reveal"])
        # Retry doesn't log a second answer.
        r2 = self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=q.answer, text=(q.spr_answers or [""])[0]).json()
        self.assertTrue(r2["correct"])
        self.assertFalse(r2["first"])
        self.assertEqual(Answer.objects.filter(user=self.user, source="practice").count(), 1)
        item = ReviewItem.objects.get(user=self.user, question=q)
        self.assertEqual(item.times_missed, 1)
        review = self.client.get("/api/learning/review/").json()
        self.assertEqual(review["to_review"], 1)
        self.assertEqual(review["items"][0]["correct"], r["reveal"]["answer_label"])
        # Two right answers on different days clear it.
        from learning.practice import update_review

        update_review(self.user, q, True)
        update_review(self.user, q, True)  # same day: doesn't count twice
        item.refresh_from_db()
        self.assertEqual(item.right_count, 1)
        ReviewItem.objects.filter(pk=item.pk).update(last_right_on=timezone.localdate() - timedelta(days=2))
        update_review(self.user, q, True)
        item.refresh_from_db()
        self.assertIsNotNone(item.cleared_at)
        done = self.post(f"/api/learning/practice/sessions/{sid}/finish/", elapsed=10).json()
        self.assertEqual(done["answered"], 1)
        self.assertEqual(done["missed"], 1)

    def test_timed_defers_answers(self):
        sid = self.post("/api/learning/practice/sessions/", mode="timed").json()["id"]
        run = self.client.get(f"/api/learning/practice/sessions/{sid}/").json()
        self.assertTrue(run["deferred"])
        self.assertGreater(run["time_limit"], 0)
        q = Question.objects.get(id=run["questions"][0]["id"])
        r = self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=0, text="1").json()
        self.assertEqual(r, {"saved": True})
        done = self.post(f"/api/learning/practice/sessions/{sid}/finish/").json()
        self.assertIsNotNone(done["results"][0]["reveal"])

    def test_daily_is_one_per_day_with_bonus(self):
        a = self.post("/api/learning/practice/sessions/", mode="daily").json()["id"]
        self.assertEqual(self.post("/api/learning/practice/sessions/", mode="daily").json()["id"], a)
        run = self.client.get(f"/api/learning/practice/sessions/{a}/").json()
        q = Question.objects.get(id=run["questions"][0]["id"])
        self.post(f"/api/learning/practice/sessions/{a}/answer/", question=q.id, choice=q.answer, text=(q.spr_answers or [""])[0])
        self.assertEqual(self.post(f"/api/learning/practice/sessions/{a}/finish/").json()["bonus_xp"], 15)
        self.assertEqual(self.post(f"/api/learning/practice/sessions/{a}/finish/").json()["bonus_xp"], 0)

    def test_search_and_save(self):
        res = self.client.get("/api/learning/practice/questions/?q=muffins").json()["results"]
        self.assertEqual(len(res), 1)
        self.assertNotIn("answer", res[0])
        self.post(f"/api/learning/practice/questions/{res[0]['id']}/save/", saved=True)
        review = self.client.get("/api/learning/review/").json()
        self.assertTrue(review["items"][0]["saved"])
        self.assertEqual(review["to_review"], 0)

    def test_tutor_without_provider(self):
        lobby = self.client.get("/api/learning/tutor/").json()
        self.assertFalse(lobby["enabled"])
        self.assertEqual(self.post("/api/learning/tutor/conversations/", kind="mistake").status_code, 400)  # nothing missed yet
        cid = self.post("/api/learning/tutor/conversations/", kind="concept").json()["id"]
        r = self.post(f"/api/learning/tutor/conversations/{cid}/messages/", text="help")
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.json()["code"], "tutor_unavailable")
        sim = self.post(f"/api/learning/tutor/conversations/{cid}/similar/").json()
        problem = sim["messages"][-1]["problem"]
        self.assertIsNotNone(problem)
        q = Question.objects.get(id=problem["id"])
        chk = self.post(f"/api/learning/tutor/conversations/{cid}/check/", question=q.id, choice=q.answer, text=(q.spr_answers or [""])[0]).json()
        self.assertTrue(chk["correct"])
        self.assertEqual(chk["xp"], 2)

    def test_tutor_explains_a_mistake(self):
        q = Question.objects.get(slug="sat-pq-sys-3")
        sid = self.post("/api/learning/practice/sessions/", mode="question", question=q.id).json()["id"]
        self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=1)
        cid = self.post("/api/learning/tutor/conversations/", kind="mistake").json()["id"]
        c = self.client.get(f"/api/learning/tutor/conversations/{cid}/").json()
        self.assertIn("B) 28", c["messages"][0]["text"])
        self.assertEqual(c["context"]["correct"], "A) 22")
        ans = self.post(f"/api/learning/tutor/conversations/{cid}/answer/").json()
        self.assertIn("s = 22", ans["messages"][-1]["text"])


class ProgressGoalsCardsGamesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        self.user = sat_student(make_user("kim@example.com"))
        self.client.force_login(self.user)
        from learning.services import get_profile

        p = get_profile(self.user)
        p.onboarded = True
        p.target_score = 1400
        p.save()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def diagnostic(self, exam=None, perfect=False):
        if exam == "act":
            from django.core.management import call_command

            from learning.models import DiagnosticForm

            if not DiagnosticForm.objects.filter(code="ACT-DX1").exists():
                call_command("load_act_forms", form="A01", verbosity=0)
                call_command("load_act_diagnostic", verbosity=0)
            return _sit_act_dx(self.client, include_science=False, fill="right" if perfect else "first")
        return _sit_sat_dx(self.client, fill="right" if perfect else "blank")

    def test_assessments_and_act_diagnostic(self):
        r = self.client.get("/api/learning/assessments/").json()
        self.assertEqual(r["next"]["start"], "sat")
        self.assertFalse(any(row["status"] == "soon" for row in r["rows"]))
        a = self.diagnostic("act")
        self.assertEqual(Attempt.objects.get(pk=a).exam, "act")
        r = self.client.get("/api/learning/assessments/").json()
        self.assertEqual(r["latest"]["exam"], "ACT")
        self.assertTrue(any(row["status"] == "done" and row["exam"] == "ACT" for row in r["rows"]))

    def test_progress(self):
        self.assertIsNone(self.client.get("/api/learning/progress/?exam=sat").json()["score"])
        self.diagnostic()
        self.diagnostic(perfect=True)
        p = self.client.get("/api/learning/progress/?exam=sat").json()
        self.assertGreater(p["score"]["now"], p["score"]["start"])
        self.assertEqual(p["score"]["goal"], 1400)
        self.assertEqual(len(p["weeks"]), 7)
        self.assertEqual(len(p["tests"]), 2)
        self.assertIsNotNone(p["tests"][0]["delta"])

    def test_goals_and_personal_goals(self):
        g = self.client.get("/api/learning/goals/").json()
        self.assertEqual(len(g["days"]), 14)
        self.assertEqual(len(g["weekly"]), 4)
        created = self.post("/api/learning/goals/personal/", text="Finish Algebra").json()
        self.post(f"/api/learning/goals/personal/{created['id']}/", done=True)
        self.assertTrue(self.client.get("/api/learning/goals/").json()["personal"][0]["done"])
        self.post(f"/api/learning/goals/personal/{created['id']}/", delete=True)
        self.assertEqual(self.client.get("/api/learning/goals/").json()["personal"], [])

    def test_achievements_are_earned_once(self):
        r = self.client.get("/api/learning/achievements/").json()
        self.assertEqual(r["earned"], 0)
        self.diagnostic()
        r = self.client.get("/api/learning/achievements/").json()
        baseline = next(i for g in r["groups"] for i in g["items"] if i["key"] == "baseline")
        self.assertIsNotNone(baseline["earned"])
        from learning.models import Achievement

        self.client.get("/api/learning/achievements/")
        self.assertEqual(Achievement.objects.filter(user=self.user, key="baseline").count(), 1)

    def test_flashcards_spacing(self):
        f = self.client.get("/api/learning/flashcards/").json()
        self.assertEqual(len(f["queue"]), 10)  # new cards per day
        card = f["queue"][0]["id"]
        self.assertEqual(self.post("/api/learning/flashcards/rate/", card=card, rating="good").json()["interval"], 1)
        self.assertEqual(self.post("/api/learning/flashcards/rate/", card="nope:1", rating="good").status_code, 400)
        f = self.client.get("/api/learning/flashcards/").json()
        self.assertNotIn(card, [c["id"] for c in f["queue"]])
        self.assertEqual(len(f["queue"]), 9)  # one new card used today
        # Missed questions become cards.
        self.diagnostic()
        f = self.client.get("/api/learning/flashcards/?deck=mistakes").json()
        self.assertGreater(f["mistake_cards"], 0)

    def test_games(self):
        g = self.client.get("/api/learning/games/").json()
        self.assertEqual(len(g["games"]), 13)
        r = self.post("/api/learning/games/comma-splice-sprint/rounds/", score=99999, correct=5, answered=6, best_streak=9).json()
        self.assertEqual(r["best"], 2000)  # capped at 400 per correct answer
        r = self.post("/api/learning/games/comma-splice-sprint/rounds/", score=2400, correct=8, answered=8).json()
        self.assertTrue(r["is_best"])
        self.assertEqual(self.post("/api/learning/games/nope/rounds/", score=1).status_code, 404)

    def test_round_for_every_game(self):
        from learning.content.games import GAMES

        for slug, *_ in GAMES:
            r = self.post(f"/api/learning/games/{slug}/rounds/", score=500, correct=3, answered=4, best_streak=3, seconds=90)
            self.assertEqual(r.status_code, 200, slug)
            self.assertEqual(r.json()["best"], 500, slug)

    def test_launch_games_lead_the_catalog_and_the_daily_pick_is_unchanged(self):
        import hashlib
        from datetime import date as _date

        from learning.content.games import DAILY_ROTATION, GAMES
        from learning.progress import daily_game

        slugs = [g[0] for g in GAMES]
        self.assertEqual(slugs[:3], ["a-or-b", "beat-ace", "kart-race"])
        self.assertEqual([s for s in slugs if s not in ("a-or-b", "beat-ace", "kart-race")],
                         [s for s in DAILY_ROTATION if s not in ("a-or-b", "beat-ace", "kart-race")], "the rest keep their order")
        self.assertEqual(sorted(DAILY_ROTATION), sorted(slugs), "every game is in the daily rotation once")
        self.assertEqual([g["slug"] for g in self.client.get("/api/learning/games/").json()["games"]][:3], slugs[:3])
        # The daily pick is the same as before the reorder (the old catalog order, by date hash).
        old = ["comma-splice-sprint", "transition-match", "context-clues", "percent-blitz", "cancel-out", "tower-defense",
               "kart-race", "boat-race", "boss-level", "a-or-b", "beat-ace", "speed-sprint", "trap-hunter"]
        for day in (_date(2026, 12, 18), _date(2027, 1, 15), _date(2027, 3, 9)):
            n = int(hashlib.sha256(day.isoformat().encode()).hexdigest(), 16)
            with patch("django.utils.timezone.localdate", return_value=day):
                self.assertEqual(daily_game(), old[n % len(old)], day)

    def test_games_lead_with_the_weaker_subject_and_the_daily_pick_comes_from_it(self):
        from learning.content.games import DAILY_ROTATION, GAMES, SUBJECTS
        from learning.models import Answer, Question
        from learning.progress import WEAK_SUBJECT_MIN_ANSWERS, daily_game, weak_subject

        self.assertEqual(set(SUBJECTS), {g[0] for g in GAMES}, "every game has a subject (or None)")
        d = self.client.get("/api/learning/games/").json()
        self.assertIsNone(d["focus"], "no answers yet: nothing to compare")
        self.assertEqual(d["daily"], daily_game(), "and the daily pick is everyone's")
        from datetime import timedelta

        from django.utils import timezone

        yesterday = timezone.now() - timedelta(days=1)
        math_q = Question.objects.filter(skill__domain__section__slug__contains="math").first()
        eng_q = Question.objects.filter(skill__domain__section__exam="sat").exclude(skill__domain__section__slug__contains="math").first()
        for i in range(WEAK_SUBJECT_MIN_ANSWERS):
            Answer.objects.create(user=self.user, question=math_q, choice=0, correct=True, source="practice", created_at=yesterday)
        self.assertIsNone(weak_subject(self.user), "one subject alone is no comparison")
        for i in range(WEAK_SUBJECT_MIN_ANSWERS):
            Answer.objects.create(user=self.user, question=eng_q, choice=0, correct=i < 2, source="practice", created_at=yesterday)
        self.assertEqual(weak_subject(self.user), "english")
        d = self.client.get("/api/learning/games/").json()
        self.assertEqual(d["focus"], "english")
        self.assertEqual({g["slug"]: g["subject"] for g in d["games"]}, SUBJECTS)
        english = [s for s in DAILY_ROTATION if SUBJECTS[s] == "english"]
        self.assertIn(d["daily"], english)
        # Today's answers can't flip the pick mid-day: a run of misses in math changes nothing until tomorrow.
        for i in range(40):
            Answer.objects.create(user=self.user, question=math_q, choice=1, correct=False, source="practice")
        self.assertEqual(weak_subject(self.user), "english")
        self.assertEqual(self.client.get("/api/learning/games/").json()["daily"], d["daily"])
        # The round endpoint and the reminder agree with the page about which game is today's.
        self.post(f"/api/learning/games/{d['daily']}/rounds/", score=100, correct=1, answered=1, best_streak=1, daily=True)
        from learning.models import GameRound

        self.assertTrue(GameRound.objects.get(user=self.user, game=d["daily"]).daily)

    def test_answers_on_course_map_units_count_toward_the_weaker_subject(self):
        # Course-map units have no Section (Domain.section is NULL), only a section code. Lesson checks on them
        # write Answer rows, so the Games page, a round save and the reminder must all cope with them.
        from datetime import timedelta

        from django.utils import timezone

        from learning.content.games import DAILY_ROTATION, SUBJECTS
        from learning.models import Answer, Domain, GameRound, Question, Skill
        from learning.notify import _reminders
        from learning.progress import WEAK_SUBJECT_MIN_ANSWERS, weak_subject

        yesterday = timezone.now() - timedelta(days=1)
        qs = {}
        for code, sec in (("BOTH-MATH-U91", "MATH"), ("BOTH-ENG-U91", "ENG"), ("ACT-SCI-U91", "SCI")):
            unit = Domain.objects.create(slug=f"t-{code.lower()}", name=code, code=code, test=code.split("-")[0], section_code=sec)
            self.assertIsNone(unit.section_id)
            skill = Skill.objects.create(domain=unit, slug=f"t-{code.lower()}-s01", name=code)
            qs[sec] = Question.objects.create(skill=skill, slug=f"t-{code.lower()}-q", difficulty="medium", prompt="p", choices=["a", "b"], answer=0, explanation="e")
        for i in range(WEAK_SUBJECT_MIN_ANSWERS):
            Answer.objects.create(user=self.user, question=qs["MATH"], choice=0, correct=i < 2, source="lesson", created_at=yesterday)
            Answer.objects.create(user=self.user, question=qs["ENG"], choice=0, correct=True, source="lesson", created_at=yesterday)
            Answer.objects.create(user=self.user, question=qs["SCI"], choice=0, correct=False, source="lesson", created_at=yesterday)
        self.assertEqual(weak_subject(self.user), "math", "course-map answers count, by their unit's section code")
        r = self.client.get("/api/learning/games/")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(d["focus"], "math")
        self.assertIn(d["daily"], [s for s in DAILY_ROTATION if SUBJECTS[s] == "math"])
        r = self.post(f"/api/learning/games/{d['daily']}/rounds/", score=100, correct=1, answered=1, best_streak=1, daily=True)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(GameRound.objects.get(user=self.user, game=d["daily"]).daily)
        _reminders(self.user)
        from accounts.models import Notification

        self.assertEqual(Notification.objects.get(user=self.user, key__startswith="daily:").href, f"/app/games/{d['daily']}?daily=1")

    def test_the_daily_challenge_reminder_describes_the_game_itself(self):
        from learning.content.games import GAMES
        from accounts.models import Notification
        from learning.notify import _reminders

        with patch("learning.progress.daily_game", return_value="boss-level"):
            _reminders(self.user)
        n = Notification.objects.get(user=self.user, key__startswith="daily:")
        self.assertEqual(n.title, "Today's challenge: Boss Level")
        self.assertIn(next(g[3] for g in GAMES if g[0] == "boss-level"), n.body)
        self.assertNotIn("60-second", n.body, "Boss Level has no 60-second clock")

    def test_game_cards_show_each_games_own_skill_area(self):
        import csv
        from pathlib import Path

        from learning.content.games import GAMES, SKILL_AREAS

        self.assertEqual(set(SKILL_AREAS), {g[0] for g in GAMES}, "every game has a skill area")
        cards = {g["slug"]: g["skill_name"] for g in self.client.get("/api/learning/games/").json()["games"]}
        self.assertEqual(cards, SKILL_AREAS)
        self.assertNotIn("Linear", cards["a-or-b"], "A or B is a punctuation game")
        # The areas follow the sections of the skills interactives.csv maps each game to.
        rows = {r["interactive_id"]: r["skill_ids"].split(";") for r in csv.DictReader(
            (Path(__file__).resolve().parents[2] / "content/course-map/interactives.csv").read_text(encoding="utf-8").splitlines())}
        for slug, area in SKILL_AREAS.items():
            sections = {s.split("-")[1] for s in rows[slug]}
            if slug == "boss-level":  # unit reviews span every section with content units
                self.assertEqual(sections, {"ENG", "MATH", "READ"}, slug)
                continue
            self.assertEqual(sections, {"MATH"} if any(w in area for w in ("equation", "Percent")) else {"ENG"} if "Words" not in area
                             else {"READ"}, slug)

    def test_no_game_endpoint_sends_practice_answers(self):
        # Game answers live in the browser, so games never pull keyed questions from the practice bank.
        self.assertEqual(self.client.get("/api/learning/games/a-or-b/bank/").status_code, 404)

    def test_obby_gate(self):
        from learning.models import DailyActivity, ObbyRun
        from learning.services import get_profile

        p = get_profile(self.user)
        p.daily_minutes = 30
        p.save()
        url = "/api/learning/obby/"
        s = self.client.get(url).json()
        self.assertEqual((s["state"], s["goal_minutes"], s["coins_total"]), ("locked", 30, 0))
        self.assertEqual(self.post(url + "start/").status_code, 403)
        self.assertEqual(self.post(url + "finish/", coins=10).status_code, 409)
        DailyActivity.objects.create(user=self.user, date=timezone.localdate(), seconds=30 * 60)
        self.assertEqual(self.client.get(url).json()["state"], "open")
        self.assertEqual(self.post(url + "finish/", coins=10).status_code, 409)  # nothing started
        self.assertEqual(self.post(url + "start/").json()["state"], "open")
        self.assertEqual(self.post(url + "start/").status_code, 200)  # a reload picks up the same run
        r = self.post(url + "finish/", coins=99999).json()
        self.assertEqual((r["state"], r["coins_today"], r["coins_total"]), ("played", 150, 150))  # capped per run
        self.assertEqual(self.post(url + "start/").status_code, 403)
        self.assertEqual(self.post(url + "finish/", coins=5).status_code, 409)
        self.assertEqual(self.post(url + "finish/", coins="lots").status_code, 400)
        self.assertEqual(ObbyRun.objects.filter(user=self.user).count(), 1)
        ObbyRun.objects.filter(user=self.user).update(date=timezone.localdate() - timedelta(days=1))
        self.assertEqual(self.client.get(url).json()["state"], "open")  # a new day, goal still met today
        self.post(url + "start/")
        self.assertEqual(self.post(url + "finish/", coins=-4).json()["coins_total"], 150)


class ActFormLoadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_dry_run_all_forms(self):
        out = StringIO()
        call_command("load_act_forms", dry_run=True, stdout=out)
        self.assertIn("dry-run ok", out.getvalue())

    def test_load_a01_counts(self):
        call_command("load_act_forms", form="A01", verbosity=0)
        form = PracticeForm.objects.get(code="A01")
        self.assertEqual(form.form_sections.count(), 3)
        self.assertEqual(sum(fs.passages.count() for fs in form.form_sections.all()), 10)
        self.assertEqual(Question.objects.filter(form_section__form=form).count(), 131)

    def test_reload_keeps_pks_and_skips_unchanged_hash(self):
        call_command("load_act_forms", form="A01", verbosity=0)
        pks = list(Question.objects.filter(source_id__startswith="a01-").order_by("pk").values_list("pk", flat=True))
        out = StringIO()
        call_command("load_act_forms", form="A01", stdout=out)
        self.assertEqual(
            pks,
            list(Question.objects.filter(source_id__startswith="a01-").order_by("pk").values_list("pk", flat=True)),
        )
        self.assertIn("A01 skipped (unchanged hash)", out.getvalue())

    def test_validation_rejects_bad_items(self):
        skills = {s.slug: s for s in Skill.objects.select_related("domain")}
        parsed = parse_form("A01")
        items = parsed["sections"]["math"]["items"]
        original = items[0]["answer"]
        items[0]["answer"] = 99
        errs = validate_form(parsed, skills)
        self.assertTrue(any("answer 99 out of range" in e for e in errs))
        items[0]["answer"] = original

        items[0]["distractors"] = {str(items[0]["answer"]): "partial_step"}
        errs = validate_form(parsed, skills)
        self.assertTrue(any("equals the correct answer" in e for e in errs))
        items[0]["distractors"] = {}

        parsed["scoring"]["sections"]["english"]["raw_to_scale"] = [1, 2, 3]
        errs = validate_form(parsed, skills)
        self.assertTrue(any("raw_to_scale length" in e for e in errs))
        parsed = parse_form("A01")

        parsed["sections"]["english"]["items"][0]["skill"] = "not.a.skill"
        errs = validate_form(parsed, skills)
        self.assertTrue(any("unmapped skill code" in e for e in errs))

    def test_score_table_new_version_on_curve_change(self):
        call_command("load_act_forms", form="A01", verbosity=0)
        src = Path(act_forms.FORMS_DIR) / "A01"
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "A01"
            copytree(src, dest)
            scoring_path = dest / "scoring.json"
            scoring = json.loads(scoring_path.read_text())
            scoring["sections"]["english"]["raw_to_scale"][-1] = 35
            scoring_path.write_text(json.dumps(scoring))
            with patch.object(act_forms, "FORMS_DIR", Path(tmp)):
                call_command("load_act_forms", form="A01", verbosity=0)
        tables = ScoreTable.objects.filter(form_section__form__code="A01", form_section__section__slug="act-english").order_by("version")
        self.assertEqual(list(tables.values_list("version", "is_active")), [(1, False), (2, True)])

    def test_choice_letters(self):
        call_command("load_act_forms", form="A01", verbosity=0)
        odd = Question.objects.get(source_id="a01-e-01")
        even = Question.objects.get(source_id="a01-e-02")
        sat = Question.objects.filter(form_section__isnull=True, skill__domain__section__exam=Exam.SAT).first()
        self.assertEqual(odd.choice_letters(), list("ABCD"))
        self.assertEqual(even.choice_letters(), list("FGHJ"))
        self.assertIsNotNone(sat)
        self.assertEqual(sat.choice_letters(), list("ABCD"))

    def test_console_edited_not_overwritten(self):
        call_command("load_act_forms", form="A01", verbosity=0)
        q = Question.objects.get(source_id="a01-e-01")
        q.explanation = "edited in console"
        q.console_edited = True
        q.save()
        PracticeForm.objects.filter(code="A01").update(content_hash="stale")
        out = StringIO()
        call_command("load_act_forms", form="A01", stdout=out)
        q.refresh_from_db()
        self.assertEqual(q.explanation, "edited in console")
        self.assertIn("console_edited", out.getvalue())


class ActDiagnosticLoadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def test_dry_run_clean(self):
        out = StringIO()
        call_command("load_act_diagnostic", dry_run=True, stdout=out)
        self.assertIn("dry-run ok", out.getvalue())

    def test_reload_keeps_pks(self):
        call_command("load_act_diagnostic", verbosity=0)
        pks = list(Question.objects.filter(source_id__startswith="act-dx1-").order_by("pk").values_list("pk", flat=True))
        out = StringIO()
        call_command("load_act_diagnostic", stdout=out)
        self.assertEqual(
            pks,
            list(Question.objects.filter(source_id__startswith="act-dx1-").order_by("pk").values_list("pk", flat=True)),
        )
        self.assertIn("skipped (unchanged hash)", out.getvalue())

    def test_scoring_matches_example(self):
        from learning.act_diagnostic_scoring import Diagnostic
        from learning.content.act_diagnostic import DIAGNOSTIC_DIR

        call_command("load_act_diagnostic", verbosity=0)
        responses = json.loads((DIAGNOSTIC_DIR / "example_responses.json").read_text())["responses"]
        expected = json.loads((DIAGNOSTIC_DIR / "example_result.json").read_text())
        got = Diagnostic.from_db().score(responses)
        self.assertEqual(json.loads(json.dumps(got)), expected)
        from learning.act_diagnostic_scoring import round_half_up
        from learning.services import act_composite_score

        shown = [got["sections"][s]["estimate"] for s in ("english", "math", "reading")]
        self.assertEqual(got["composite"]["estimate"], round_half_up(sum(shown) / 3))
        self.assertEqual(got["composite"]["estimate"], act_composite_score(*shown))
        self.assertEqual(got["scorer_version"], "dx1-scorer-1.2")

    def test_routing_and_guessed_credit(self):
        from learning.act_diagnostic_scoring import Diagnostic

        call_command("load_act_diagnostic", verbosity=0)
        dx = Diagnostic.from_db()
        m1 = dx.modules["M1"]["items"]
        full = [{"item": it["id"], "choice": it["answer"], "guessed": False} for it in m1]
        self.assertEqual(dx.next_module(["E", "M1"], full), "M2H")
        three = [{"item": it["id"], "choice": it["answer"] if i < 3 else None, "guessed": False} for i, it in enumerate(m1)]
        self.assertEqual(dx.next_module(["E", "M1"], three), "M2E")
        guessed = [{"item": it["id"], "choice": it["answer"], "guessed": True} for it in m1]
        self.assertEqual(dx.next_module(["E", "M1"], guessed), "M2E")
        self.assertEqual(dx._y(m1[0], {"item": m1[0]["id"], "choice": m1[0]["answer"], "guessed": True}), 0.5)

    def test_science_is_optional(self):
        from learning.act_diagnostic_scoring import Diagnostic
        from learning.content.act_diagnostic import DIAGNOSTIC_DIR

        call_command("load_act_diagnostic", verbosity=0)
        dx = Diagnostic.from_db()
        responses = json.loads((DIAGNOSTIC_DIR / "example_responses.json").read_text())["responses"]
        self.assertNotIn("S", dx.served_modules(responses))
        self.assertNotIn("science", dx.score(responses)["sections"])
        self.assertEqual(dx.next_module(["E", "M1", "M2H", "R"], responses, include_science=True), "S")
        self.assertIsNone(dx.next_module(["E", "M1", "M2H", "R"], responses, include_science=False))


def _forbidden_in_state(payload):
    """Keys that must not appear on questions or passages before a module is scored."""
    found = []

    def walk(node, trail):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("explanation", "distractors", "correct", "answer", "trap", "trap_code") and "questions" in trail:
                    found.append(".".join(trail + [k]))
                walk(v, trail + [k])
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, trail + [str(i)])

    walk(payload, [])
    return found


class ActDxSittingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)

    def setUp(self):
        self.user = make_user("actdx@example.com")
        self.client.force_login(self.user)
        self.post("/api/learning/profile/", exam="act", target_score=28, finish=True)

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def put(self, url, **data):
        return self.client.put(url, data, content_type="application/json")

    def test_catalog_act_diagnostic_retired(self):
        self.assertFalse(Question.objects.filter(slug__startswith="act-dx-", diagnostic=True).exists())

    def test_dx1_never_in_practice_lessons_review_or_flashcards(self):
        from learning.models import FlashCard, ReviewItem, Section
        from learning.practice import bank, search, start_session
        from learning.services import get_profile

        dx_ids = set(Question.objects.filter(diagnostic_module__isnull=False).values_list("id", "slug"))
        self.assertTrue(dx_ids)
        pool = set(bank(list(Section.objects.filter(exam="act"))).values_list("id", flat=True))
        self.assertFalse(pool & {i for i, _ in dx_ids})
        q = Question.objects.filter(diagnostic_module__isnull=False).first()
        sess, err = start_session(self.user, get_profile(self.user), {"mode": "question", "question": q.id})
        self.assertIsNone(sess)
        self.assertIn("practice", err.lower())
        hits = search(self.user, get_profile(self.user), q.stem[:20] if q.stem else q.prompt[:20])
        self.assertFalse(any(h["id"] == q.id for h in hits))
        self.assertFalse(ReviewItem.objects.filter(question__diagnostic_module__isnull=False).exists())
        self.assertFalse(FlashCard.objects.filter(front=q.prompt).exists())

    def test_start_resume_and_completed_returns_result(self):
        a = self.post("/api/learning/act-diagnostic/start/").json()
        self.assertEqual(a["status"], "in_progress")
        b = self.post("/api/learning/act-diagnostic/start/").json()
        self.assertEqual(a["id"], b["id"])
        pk = _sit_act_dx(self.client, include_science=False, fill="right")
        again = self.post("/api/learning/act-diagnostic/start/").json()
        self.assertEqual(again["id"], pk)
        self.assertEqual(again["result"]["composite"]["estimate"], again["result"]["mid"])

    def test_state_hides_keys_until_results(self):
        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        self.assertEqual(state["module"]["code"], "E")
        self.assertTrue(state["questions"][0]["letters"])
        self.assertTrue(state["passages"])
        self.assertEqual(_forbidden_in_state(state), [])
        q = state["questions"][0]
        self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=q["id"], choice=0, guessed=False, flagged=True, time_ms=1000)
        saved = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        self.assertEqual(saved["questions"][0]["choice"], 0)
        self.assertTrue(saved["questions"][0]["flagged"])
        self.assertEqual(_forbidden_in_state(saved), [])

    def test_answer_outside_module_rejected(self):
        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        other = Question.objects.filter(diagnostic_module__code="M1").first()
        r = self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=other.id, choice=0)
        self.assertEqual(r.status_code, 400)

    def test_routing_guessed_credit(self):
        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        # skip English with all correct so we reach M1
        while True:
            state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
            if state["module"]["code"] == "M1":
                break
            for q in state["questions"]:
                ans = Question.objects.get(pk=q["id"]).answer
                self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=q["id"], choice=ans, guessed=False, time_ms=15000)
            self.post(f"/api/learning/act-diagnostic/{pk}/submit-module/")
        m1 = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()["questions"]
        # 3 sure + 2 guessed correct = 4 → hard
        for i, q in enumerate(m1):
            ans = Question.objects.get(pk=q["id"]).answer
            guessed = i in (3, 4)
            choice = ans if i < 5 else None
            self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=q["id"], choice=choice, guessed=guessed, time_ms=15000)
        nxt = self.post(f"/api/learning/act-diagnostic/{pk}/submit-module/").json()
        self.assertEqual(nxt["module"]["code"], "M2H")

    def test_routing_boundary_easy(self):
        other = make_user("actdx-easy@example.com")
        self.client.force_login(other)
        self.post("/api/learning/profile/", exam="act", target_score=28, finish=True)
        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        while True:
            state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
            if state["module"]["code"] == "M1":
                break
            for q in state["questions"]:
                ans = Question.objects.get(pk=q["id"]).answer
                self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=q["id"], choice=ans, guessed=False, time_ms=15000)
            self.post(f"/api/learning/act-diagnostic/{pk}/submit-module/")
        m1 = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()["questions"]
        for i, q in enumerate(m1):
            ans = Question.objects.get(pk=q["id"]).answer
            choice = ans if i < 4 else None
            self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=q["id"], choice=choice, guessed=i == 3, time_ms=15000)
        nxt = self.post(f"/api/learning/act-diagnostic/{pk}/submit-module/").json()
        self.assertEqual(nxt["module"]["code"], "M2E")

    def test_deadline_autosubmits_without_sleep(self):
        from learning.act_dx import expire_open_module

        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        attempt = Attempt.objects.get(pk=pk)
        expire_open_module(attempt)
        late = self.put(
            f"/api/learning/act-diagnostic/{pk}/answer/",
            question=attempt.question_ids[0], choice=0, guessed=False, time_ms=10,
        )
        self.assertEqual(late.status_code, 400)
        state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        self.assertEqual(state["module"]["code"], "M1")

    def test_module_clock_waits_for_begin(self):
        from datetime import timedelta

        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        attempt = Attempt.objects.get(pk=pk)
        self.assertIsNone(attempt.module_started_at)
        # Sitting on the intro screen for an hour does not use up or expire the module.
        Attempt.objects.filter(pk=pk).update(started_at=attempt.started_at - timedelta(hours=1))
        state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        self.assertFalse(state["started"])
        self.assertFalse(state["expired"])
        self.assertEqual(state["module"]["code"], "E")
        self.assertEqual(state["remaining_seconds"], state["module"]["time_minutes"] * 60)

        begun = self.post(f"/api/learning/act-diagnostic/{pk}/begin/").json()
        self.assertTrue(begun["started"])
        first = Attempt.objects.get(pk=pk).module_started_at
        self.assertIsNotNone(first)
        self.post(f"/api/learning/act-diagnostic/{pk}/begin/")  # idempotent
        self.assertEqual(Attempt.objects.get(pk=pk).module_started_at, first)

        # The next module opens with its clock stopped again.
        self.post(f"/api/learning/act-diagnostic/{pk}/submit-module/")
        nxt = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        self.assertEqual(nxt["module"]["code"], "M1")
        self.assertFalse(nxt["started"])

    def test_answer_starts_clock_if_not_begun(self):
        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
        q = state["questions"][0]
        r = self.put(f"/api/learning/act-diagnostic/{pk}/answer/", question=q["id"], choice=0, guessed=False, time_ms=1000)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()["started"])

    def test_science_optional_and_results_review(self):
        pk = _sit_act_dx(self.client, include_science=False, fill="example")
        res = self.client.get(f"/api/learning/act-diagnostic/{pk}/results/").json()
        shown = [res["result"]["sections"][s]["estimate"] for s in ("english", "math", "reading")]
        from learning.services import act_composite_score

        self.assertEqual(res["result"]["composite"]["estimate"], act_composite_score(*shown))
        self.assertEqual(res["result"]["composite"]["range"], [19, 25])
        self.assertEqual(res["result"]["scorer_version"], "dx1-scorer-1.2")
        self.assertTrue(res["review"])
        self.assertIn("explanation", res["review"][0])
        self.assertEqual(res["result"]["priorities"]["focus_first"][0]["label"], "Key ideas and details")
        e7 = next(item for item in res["review"] if item["section"] == "English" and item["num"] == 7)
        self.assertEqual(e7["category"], "Sentence structure")
        m1q2 = next(item for item in res["review"] if item["section"] == "Math" and item["num"] == 2)
        self.assertEqual(m1q2["category"], "Algebra")
        for item in res["review"]:
            self.assertNotIn(item["section"], {"E", "M1", "M2E", "M2H", "R", "S"})
            self.assertNotIn("module", item)

    def test_skip_science_submit_returns_done_and_results(self):
        pk = self.post("/api/learning/act-diagnostic/start/").json()["id"]
        for _ in range(8):
            state = self.client.get(f"/api/learning/act-diagnostic/{pk}/").json()
            if state.get("phase") == "science_optional":
                r = self.client.post(
                    f"/api/learning/act-diagnostic/{pk}/submit-module/",
                    {"include_science": False},
                    content_type="application/json",
                )
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json(), {"id": pk, "status": "submitted", "phase": "done"})
                break
            self.assertNotEqual(state.get("phase"), "done")
            for q in state["questions"]:
                ans = Question.objects.get(pk=q["id"]).answer
                self.put(
                    f"/api/learning/act-diagnostic/{pk}/answer/",
                    question=q["id"], choice=ans, guessed=False, time_ms=15000,
                )
            self.post(f"/api/learning/act-diagnostic/{pk}/submit-module/")
        else:
            self.fail("never reached the science opt-in")
        res = self.client.get(f"/api/learning/act-diagnostic/{pk}/results/").json()
        lo, hi = res["result"]["composite"]["range"]
        self.assertLessEqual(lo, hi)
        attempt = Attempt.objects.get(pk=pk)
        self.assertEqual(attempt.status, Attempt.Status.SUBMITTED)
        self.assertIsNotNone(attempt.results)

        # The Learn page reads the finished ACT diagnostic. ACT sections have "estimate", not "score",
        # and no domain counts; that used to 500 every ACT course page.
        for slug in ("act-english", "act-math", "act-reading", "act-science"):
            r = self.client.get(f"/api/learning/courses/{slug}/")
            self.assertEqual(r.status_code, 200, slug)
        dx = self.client.get("/api/learning/courses/act-math/").json()["diagnostic"]
        self.assertEqual(dx["id"], pk)
        self.assertEqual(dx["score"], res["result"]["sections"]["math"]["estimate"])
        self.assertIsNone(self.client.get("/api/learning/courses/act-science/").json()["diagnostic"]["score"])
        unit = self.client.get("/api/learning/courses/act-math/").json()["units"][0]["slug"]
        self.assertEqual(self.client.get(f"/api/learning/units/{unit}/").status_code, 200)

    def test_concurrent_start_integrity_error_resumes_open(self):
        first = self.post("/api/learning/act-diagnostic/start/").json()
        open_row = Attempt.objects.get(pk=first["id"])
        n = {"open": 0}

        def open_act(user):
            n["open"] += 1
            return None if n["open"] == 1 else open_row

        with patch("learning.act_dx._open_act", side_effect=open_act), patch(
            "learning.act_dx._completed_act", return_value=None
        ), patch.object(Attempt.objects, "create", side_effect=IntegrityError("one_open_act_diagnostic_per_user")):
            from learning.act_dx import start

            attempt, existed = start(self.user)
        self.assertEqual(attempt.id, first["id"])
        self.assertFalse(existed)
        self.assertEqual(
            Attempt.objects.filter(user=self.user, kind="diagnostic", exam="act", status="in_progress").count(),
            1,
        )

    def test_skill_mastery_like_sat(self):
        pk = _sit_act_dx(self.client, include_science=False, fill="right")
        self.assertTrue(SkillMastery.objects.filter(user=self.user, attempted__gt=0).exists())
        Attempt.objects.get(pk=pk)
        moved = Attempt.objects.get(pk=pk).results["skills_moved"]
        self.assertGreaterEqual(moved, 0)


class PracticeFormPoolTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("drill@example.com")
        self.client.force_login(self.user)
        self.client.post("/api/learning/profile/", {"exam": "act", "target_score": 28, "finish": True}, content_type="application/json")

    def test_single_question_practice_follows_form_usage(self):
        from learning.models import PracticeForm

        q = Question.objects.filter(form_section__form__code="A01").first()
        start = lambda: self.client.post("/api/learning/practice/sessions/", {"mode": "question", "question": q.id}, content_type="application/json")  # noqa: E731
        self.assertEqual(start().status_code, 400)
        PracticeForm.objects.filter(code="A01").update(usage=PracticeForm.Usage.PRACTICE)
        r = start()
        self.assertIn(r.status_code, (200, 201), r.content)
        run = self.client.get(f"/api/learning/practice/sessions/{r.json()['id']}/").json()
        self.assertTrue(run["questions"][0]["prompt"])


class GraderTests(TestCase):
    """Every question kind: right, wrong and malformed responses, content validation and labels."""

    def q(self, kind, data=None, key=None, choices=None, answer=0, spr=None):
        from types import SimpleNamespace

        return SimpleNamespace(kind=kind, data=data or {}, key=key or {}, choices=choices or [], answer=answer, spr_answers=spr, pk=1)

    def check(self, q, right, wrong, malformed):
        from learning import graders

        self.assertEqual(graders.validate(q), [])
        self.assertTrue(graders.is_correct(q, right), right)
        for r in wrong:
            self.assertFalse(graders.is_correct(q, r), r)
        for r in malformed:
            self.assertFalse(graders.is_correct(q, r), r)
            self.assertEqual(graders.response_label(q, r), graders.NO_ANSWER)
        self.assertNotEqual(graders.response_label(q, right), graders.NO_ANSWER)
        self.assertTrue(graders.answer_label(q))

    MALFORMED = [None, "x", 3, [], {}, {"choice": "1"}, {"choice": True}, {"step": -1}, {"order": "abc"}, {"points": [[1]]}]

    def test_mcq(self):
        q = self.q("mcq", choices=["1", "2", "3", "4"], answer=2)
        self.check(q, {"choice": 2}, [{"choice": 0}], self.MALFORMED + [{"choice": 9}])

    def test_spr(self):
        from learning import graders

        q = self.q("spr", spr=["7/3", "2.333"])
        self.check(q, {"text": "14/6"}, [{"text": "2.33"}, {"text": "7"}], [None, {"text": ""}, {"text": 5}, {}])
        self.assertTrue(graders.is_correct(q, {"text": "2.333"}))
        self.assertEqual(graders.validate(self.q("spr", spr=[" "])), ["needs at least one accepted answer."])

    def test_spr_box_entries(self):
        """Bluebook's rule: a decimal that doesn't fit the 5-character box (6 with a minus sign) may be
        truncated or rounded at the last digit that fits; equal numbers in any form also count."""
        from learning import graders

        third = self.q("spr", spr=["2/3"])
        for ok in (".6666", ".6667", "0.666", "0.667", "4/6", " .6667 "):
            self.assertTrue(graders.is_correct(third, {"text": ok}), ok)
        for no in (".67", ".666", "0.66", "0.6667", ".6668", "0.668", "1"):
            self.assertFalse(graders.is_correct(third, {"text": no}), no)
        neg = self.q("spr", spr=["-2/3"])
        for ok in ("-.6666", "-.6667", "-0.666", "-0.667", "\u2212.6667"):
            self.assertTrue(graders.is_correct(neg, {"text": ok}), ok)
        self.assertFalse(graders.is_correct(neg, {"text": ".6667"}))
        big = self.q("spr", spr=["35/3"])
        for ok in ("11.66", "11.67", "70/6"):
            self.assertTrue(graders.is_correct(big, {"text": ok}), ok)
        self.assertFalse(graders.is_correct(big, {"text": "11.6"}))
        exact = self.q("spr", spr=["17.5", "35/2"])
        for ok in ("17.5", "17.50", "35/2", "70/4"):
            self.assertTrue(graders.is_correct(exact, {"text": ok}), ok)
        self.assertFalse(graders.is_correct(exact, {"text": "17.4"}))
        self.assertEqual(graders.box_decimals(__import__("fractions").Fraction(1, 2)), set())

    def test_sat_dx1_spr_uses_the_box_rule(self):
        """SAT-DX1 grades through the same Spr grader."""
        from types import SimpleNamespace

        from learning import sat_dx

        q = SimpleNamespace(kind="spr", is_spr=True, spr_answers=["2/3"], choices=[], answer=None, data={}, key={}, pk=1)
        self.assertTrue(sat_dx._correct(q, ".6667"))
        self.assertTrue(sat_dx._correct(q, "0.666"))
        self.assertFalse(sat_dx._correct(q, ".67"))
        self.assertFalse(sat_dx._correct(q, ""))

    def test_spot_mistake(self):
        q = self.q("spot_mistake", {"setup": {"lines": ["2x + 3 = 11"]}, "steps": [{"t": "Subtract 3", "m": "2x = 8"}, {"t": "Divide", "m": "x = 16"}]},
                   {"wrong_step": 1, "fix": "Divide by 2: x = 4"})
        self.check(q, {"step": 1}, [{"step": 0}], self.MALFORMED + [{"step": 2}])
        self.assertTrue(self.bad(q, key={"wrong_step": 5, "fix": ""}))

    def test_highlight(self):
        q = self.q("highlight", {"prompt": "Which sentence?", "sentences": ["A.", "B.", "C."]}, {"sentences": [1, 2]})
        self.check(q, {"sentence": 2}, [{"sentence": 0}], self.MALFORMED + [{"sentence": 3}])
        self.assertTrue(self.bad(q, key={"sentences": [7]}))

    def test_tap_fix(self):
        q = self.q("tap_fix", {"segments": ["The dogs ", "runs", " fast."], "fixable": [1], "options": {"1": ["runs", "run", "running"]}},
                   {"segment": 1, "option": 1})
        self.check(q, {"segment": 1, "option": 1}, [{"segment": 1, "option": 0}], self.MALFORMED + [{"segment": 0, "option": 1}, {"segment": 1}])
        self.assertTrue(self.bad(q, key={"segment": 0, "option": 0}))

    def test_order(self):
        from learning import graders

        q = self.q("order", {"items": ["first", "second", "third"]}, {"order": [2, 0, 1]})
        ids = graders.opaque_ids(q, 3, "order")
        a, b, c = ids
        self.check(q, {"order": [c, a, b]}, [{"order": [a, b, c]}, {"order": [2, 0, 1]}],  # raw indexes never grade right
                   self.MALFORMED + [{"order": [a, a, b]}, {"order": [a, b]}, {"order": [a, b, 5]}])
        shown = graders.public_data(q, seed="a")["items"]
        self.assertEqual(sorted(x["id"] for x in shown), sorted(ids))
        self.assertTrue(all(x["id"] >= 10_000 for x in shown))
        self.assertEqual(shown, graders.public_data(q, seed="a")["items"])  # stable per seed
        self.assertEqual(graders.public_solution(q), {"order": [c, a, b]})
        self.assertEqual(graders.response_label(q, {"order": [2, 0, 1]}), "third → first → second")  # stored before the ids
        self.assertNotIn("order", graders.public_data(q))
        self.assertTrue(self.bad(q, key={"order": [0, 1]}))

    def test_graph_point_line_and_pick(self):
        grid = {"xmin": -10, "xmax": 10, "ymin": -10, "ymax": 10, "step": 1}
        pt = self.q("graph", {"mode": "point", "grid": grid, "prompt": "Plot the vertex."}, {"points": [[2, -3]], "tolerance": 0.25})
        self.check(pt, {"points": [[2.2, -3.1]]}, [{"points": [[3, -3]]}, {"points": [[2, -3], [0, 0]]}], self.MALFORMED + [{"points": [[1, "a"]]}])
        line = self.q("graph", {"mode": "line", "grid": grid, "prompt": "Graph y = 2x + 1."}, {"points": [[0, 1], [1, 3]], "tolerance": 0.1})
        self.check(line, {"points": [[-1, -1], [2, 5]]}, [{"points": [[0, 1], [1, 4]]}, {"points": [[0, 1], [0, 1]]}], self.MALFORMED)
        pick = self.q("graph", {"mode": "pick_graph", "grid": grid, "prompt": "Which graph?", "graphs": [{"fn": "x"}, {"fn": "-x"}]}, {"choice": 1})
        self.check(pick, {"choice": 1}, [{"choice": 0}], [None, {}, {"choice": 4}, {"choice": "1"}])
        self.assertTrue(self.bad(line, key={"points": [[0, 1], [0, 1]]}))
        self.assertTrue(self.bad(pt, data={"mode": "curve", "grid": grid}))

    def test_match(self):
        from learning import graders

        q = self.q("match", {"left": ["slope", "y-intercept", "x-intercept"], "right": ["b", "m", "-b/m"]},
                   {"pairs": [[0, 1], [1, 0], [2, 2]]})
        b, m, r = graders.opaque_ids(q, 3, "match")
        self.check(q, {"pairs": [[1, b], [0, m], [2, r]]},
                   [{"pairs": [[0, b], [1, m], [2, r]]}, {"pairs": [[0, m]]}, {"pairs": [[0, 1], [1, 0], [2, 2]]}],
                   self.MALFORMED + [{"pairs": [[0, m], [0, m]]}, {"pairs": [[0, 9]]}])
        self.assertEqual(graders.public_solution(q), {"pairs": [[0, m], [1, b], [2, r]]})
        self.assertTrue(self.bad(q, key={"pairs": [[0, 1]]}))
        # Two-item match and order questions are refused: one re-roll would skew so few layouts.
        self.assertEqual(graders.validate(self.q("match", {"left": ["a", "b"], "right": ["c", "d"]}, {"pairs": [[0, 0], [1, 1]]})),
                         ["data.left needs at least three items."])
        self.assertEqual(graders.validate(self.q("order", {"items": ["a", "b"]}, {"order": [1, 0]})),
                         ["data.items needs at least three items."])

    def test_match_labels_name_graphs_by_their_line(self):
        from learning import graders

        # The right column is shuffled per student, so labels never use a position letter.
        lines = self.q("match", {"left": ["y = 2x", "y = 3"], "right": ["y = 3", "y = 2x"]}, {"pairs": [[0, 1], [1, 0]]})
        self.assertEqual(graders.answer_label(lines), "y = 2x → the graph of y = 2x; y = 3 → the graph of y = 3")
        words = self.q("match", {"left": ["cat", "dog"], "right": ["bark", "meow"]}, {"pairs": [[0, 1], [1, 0]]})
        self.assertEqual(graders.answer_label(words), "cat → meow; dog → bark")

    def test_unknown_kind(self):
        from learning import graders

        self.assertEqual(graders.validate(self.q("essay")), ["unknown kind 'essay'."])

    def bad(self, q, data=None, key=None):
        from learning import graders

        return graders.validate(self.q(q.kind, data or q.data, key or q.key, q.choices, q.answer, q.spr_answers))


class BlockRegistryTests(TestCase):
    def test_validate_steps(self):
        from learning.blocks import BLOCKS, Context, gated, validate_steps

        ctx = Context(lambda slug: slug == "real")
        steps = [{"kind": "idea", "title": "T", "body": [""]}, {"kind": "worked", "title": "", "steps": []},
                 {"kind": "try", "title": "T", "choices": [{"label": "a", "correct": True}]}, {"kind": "check", "question": "nope"},
                 {"kind": "dance"}]
        self.assertEqual(validate_steps(steps, ctx), [
            "Step 1 (idea) has no text.", "Step 2 (worked example) has no title.", "Step 2 (worked example) has no steps.",
            "Step 3 (try it) needs at least two filled-in choices.", "Step 4 (check) points to a question that doesn't exist.",
            "Step 5 has no type."])
        self.assertTrue(gated([{"kind": "check", "question": "real"}]))
        self.assertFalse(gated([{"kind": "idea"}]))
        self.assertEqual(set(BLOCKS), {"idea", "worked", "try", "check", "video", "trap", "cheatsheet", "cards", "mastery", "sim", "desmos"})

    def test_lesson_block_validators(self):
        from learning.blocks import Context, validate_steps

        ctx = Context(lambda slug: slug == "real", trap_exists=lambda c: c == "sign_error",
                      deck_exists=lambda d: d == "formulas", skill_exists=lambda s: s == "sk")
        good = [
            {"kind": "video", "title": "V", "provider": "youtube", "video_id": "", "minutes": 4,
             "chapters": [{"t": 0, "label": "a"}, {"t": 30, "label": "b"}], "practice": ["real"]},
            {"kind": "trap", "title": "T", "code": "sign_error", "body": "b", "wrong": [{"m": "1"}, {"m": "2"}], "bad": 1,
             "right": [{"m": "3"}], "fix": ["x", {"t": "y", "d": "z"}], "examples": ["real"]},
            {"kind": "cheatsheet", "title": "C", "sections": [{"title": "s", "items": ["a", {"t": "b", "d": "c", "ex": "d"}]}]},
            {"kind": "cards", "deck": "formulas"},
            {"kind": "mastery", "title": "M", "skills": ["sk"], "count": 5, "pass_pct": 60},
        ]
        self.assertEqual(validate_steps(good, ctx), [])
        bad = [
            {"kind": "video", "title": "V", "provider": "vimeo", "video_id": "x y", "minutes": 0,
             "chapters": [{"t": 30, "label": "a"}, {"t": 0, "label": "b"}], "captions_url": "http://x", "autoplay": True},
            {"kind": "trap", "title": "T", "code": "nope", "body": "", "wrong": [{"m": "1"}], "bad": 4, "fix": [], "examples": ["gone"]},
            {"kind": "cheatsheet", "title": "C", "sections": [{"title": "s", "items": []}]},
            {"kind": "cards", "deck": "nope"},
            {"kind": "mastery", "title": "M", "skills": ["zz"], "count": 2, "pass_pct": 40},
        ]
        errs = "\n".join(validate_steps(bad, ctx))
        for want in ("fields it doesn't use: autoplay", "needs provider", "video_id", "minutes from 1 to 60", "time order", "https",
                     "known trap code", "has no body", "bad must index", "fix checklist", "doesn't exist: gone",
                     "section 1 has no items", "flashcard deck that doesn't exist", "skill that doesn't exist: zz",
                     "count from 3 to 30", "pass_pct from 50 to 100"):
            self.assertIn(want, errs)


class StructuredCheckTests(TestCase):
    """A non-multiple-choice check flows through the one grading path: Answer, review queue and mastery."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_spot_mistake_check_in_a_lesson(self):
        from learning.models import Lesson, ReviewItem

        user = make_user("struct@example.com")
        self.client.force_login(user)
        q = Question.objects.create(
            skill=Skill.objects.get(slug="sat-linear-equations"), slug="t-spot", kind="spot_mistake", prompt="Find the slip.",
            choices=[], answer=0, explanation="Divide, don't multiply.",
            data={"setup": {"lines": ["2x = 8"]}, "steps": [{"t": "Start", "m": "2x = 8"}, {"t": "Divide", "m": "x = 16"}]},
            key={"wrong_step": 1, "fix": "x = 4"})
        lesson = Lesson.objects.filter(steps__isnull=False).first()
        lesson.steps = [*lesson.steps, {"kind": "check", "label": "Check", "question": q.slug}]
        lesson.save()
        step = len(lesson.steps) - 1
        url = f"/api/learning/lessons/{lesson.slug}/check/"
        r = self.client.post(url, {"step": step, "response": {"step": 0}, "confidence": 3}, content_type="application/json").json()
        self.assertFalse(r["correct"])
        a = Answer.objects.get(user=user, question=q)
        self.assertEqual((a.response, a.confidence, a.choice), ({"step": 0}, 3, None))
        self.assertEqual(ReviewItem.objects.get(user=user, question=q).last_response, {"step": 0})
        r = self.client.post(url, {"step": step, "response": {"step": 1}}, content_type="application/json").json()
        self.assertTrue(r["correct"])
        self.assertEqual(Answer.objects.filter(user=user, question=q).count(), 1)  # retries don't count
        self.assertEqual(self.client.post(url, {"step": step}, content_type="application/json").status_code, 400)
        self.assertEqual(q.kind, "spot_mistake")  # save() leaves structured kinds alone

    def test_mcq_and_spr_kind_inferred(self):
        self.assertFalse(Question.objects.filter(kind="mcq").exclude(spr_answers__isnull=True).exclude(spr_answers=[]).exists())
        self.assertTrue(Question.objects.filter(kind="spr").exists())


class LessonCheckCapTests(TestCase):
    """Lesson-check answers can lift a skill to Familiar at most, never Proficient or Mastered."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def _answer_hard(self, user, skill, source, n=10):
        from datetime import timedelta

        from django.utils import timezone

        from learning import mastery

        qs = [Question.objects.create(skill=skill, slug=f"cap-{source}-{i}", difficulty="hard", prompt="?",
                                      choices=["a", "b"], answer=0, explanation=".") for i in range(n)]
        for i, q in enumerate(qs):
            mastery.record_answer(user, q, 0, source)
        # spread the correct hard answers over two weeks, so the Mastered gap is met too
        Answer.objects.filter(user=user, question__in=qs[:5]).update(created_at=timezone.now() - timedelta(days=14))
        return mastery.update_mastery(user, [skill.id])

    def test_lesson_answers_stop_at_familiar(self):
        from learning.models import SkillMastery

        skill = Skill.objects.get(slug="sat-linear-equations")
        user = make_user("cap@example.com")
        SkillMastery.objects.create(user=user, skill=skill, level=1)  # Familiar, e.g. from finishing the lesson
        self._answer_hard(user, skill, Answer.Source.LESSON)
        self.assertEqual(SkillMastery.objects.get(user=user, skill=skill).level, 1)

        other = make_user("cap2@example.com")
        SkillMastery.objects.create(user=other, skill=skill, level=1)
        self._answer_hard(other, skill, Answer.Source.PRACTICE)
        self.assertEqual(SkillMastery.objects.get(user=other, skill=skill).level, 3)  # same answers from practice count


class CourseFileTests(TestCase):
    """Lesson JSON files: validation without the database, then loading by slug."""

    LESSON = {
        "slug": "t-file-lesson", "title": "Balance both sides", "minutes": 6, "chapter": "sat-linear-equations",
        "skills": ["sat-linear-equations"],
        "steps": [
            {"kind": "idea", "label": "The idea", "title": "Do the same to both sides.", "body": ["An equation is a balance."]},
            {"kind": "check", "label": "Check", "question": "t-file-spot"},
        ],
        "questions": [
            {"slug": "t-file-spot", "kind": "spot_mistake", "skill": "sat-linear-equations", "difficulty": "medium",
             "prompt": "Which step is wrong?", "explanation": "Subtract 3 from both sides.",
             "data": {"setup": {"lines": ["2x + 3 = 11"]}, "steps": [{"t": "Subtract 3", "m": "2x = 14"}, {"t": "Divide", "m": "x = 7"}]},
             "key": {"wrong_step": 0, "fix": "2x = 8"}},
            {"slug": "t-file-mcq", "skill": "sat-linear-equations", "difficulty": "easy", "prompt": "2x = 8. x = ?",
             "choices": ["2", "4", "6", "8"], "answer": 1, "explanation": "Divide by 2.", "distractors": {"0": "sign_error"}},
        ],
    }

    def write(self, root, lesson, where=("sat", "sat-math", "sat-algebra")):
        d = Path(root, *where)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{lesson['slug']}.json").write_text(json.dumps(lesson))

    def test_valid_file_validates_and_loads(self):
        from learning.content import course_files
        from learning.models import Lesson

        with TemporaryDirectory() as root:
            self.write(root, self.LESSON)
            lessons, problems = course_files.load_all(Path(root), trap_codes=course_files.trap_codes())
            self.assertEqual(problems, {})
            self.assertEqual(len(lessons), 1)
            with patch.object(course_files, "COURSE_DIR", Path(root)):
                load_content()
                load_content()  # safe to repeat
        q = Question.objects.get(slug="t-file-spot")
        self.assertEqual((q.kind, q.key["wrong_step"]), ("spot_mistake", 0))
        self.assertEqual(Question.objects.get(slug="t-file-mcq").kind, "mcq")
        self.assertEqual(Lesson.objects.get(slug="t-file-lesson").steps[1]["question"], "t-file-spot")

    def test_problems_are_reported_not_written(self):
        from learning.content import course_files

        bad = json.loads(json.dumps(self.LESSON))
        bad["steps"].append({"kind": "dance"})
        bad["steps"].append({"kind": "check", "question": "missing"})
        bad["questions"][0]["key"] = {"wrong_step": 9}
        bad["questions"][1]["distractors"] = {"0": "made_up"}
        bad["questions"][1]["skill"] = "nope"
        bad["colour"] = "blue"
        with TemporaryDirectory() as root:
            self.write(root, bad, where=("act", "act-math", "act-algebra"))
            Path(root, "sat", "sat-math", "sat-algebra").mkdir(parents=True)
            Path(root, "sat", "sat-math", "sat-algebra", "broken.json").write_text("{not json")
            _, problems = course_files.load_all(Path(root), trap_codes=course_files.trap_codes())
            text = "\n".join(p for ps in problems.values() for p in ps)
            out, err = StringIO(), StringIO()
            with patch.object(course_files, "COURSE_DIR", Path(root)):
                with self.assertRaises(Exception):
                    call_command("validate_course", stdout=out, stderr=err)
        for expected in ("can't read", "unknown field 'colour'", "belongs in course/sat/sat-math/sat-algebra/",
                         "Step 3 has no type.", "Step 4 (check) points to a question that doesn't exist.",
                         "key.wrong_step must be", "key.fix is empty.", "unknown trap code 'made_up'", "skill 'nope' isn't in the catalog."):
            self.assertIn(expected, text)
        self.assertIn("broken.json", err.getvalue())
        self.assertFalse(Question.objects.filter(slug__startswith="t-file-").exists())


class CourseUiGapTests(TestCase):
    """The course-kit example lesson: every kind's public shape, server grading, per-step passes, practice."""

    KEYS = {"answer", "key", "solution", "explanation", "spr_answers", "distractors", "wrong_step", "correct"}

    @classmethod
    def setUpTestData(cls):
        from learning.content.course_files import extra_trap_codes
        from learning.management.commands.load_course_examples import load_examples
        from learning.models import TrapCode

        load_content()
        for code, text in extra_trap_codes().items():
            TrapCode.objects.update_or_create(code=code, defaults={"description": text})
        load_examples()

    def setUp(self):
        self.user = make_user("kit@example.com")
        self.client.force_login(self.user)
        self.url = "/api/learning/lessons/course-kit-example/"

    def check(self, step, response, **extra):
        return self.client.post(self.url + "check/", {"step": step, "response": response, **extra}, content_type="application/json")

    def steps(self):
        return self.client.get(self.url).json()["steps"]

    def _no_keys(self, value, path=""):
        if isinstance(value, dict):
            for k, v in value.items():
                self.assertNotIn(k, self.KEYS, f"{path}.{k} reached the browser before answering")
                self._no_keys(v, f"{path}.{k}")
        elif isinstance(value, list):
            for i, v in enumerate(value):
                self._no_keys(v, f"{path}[{i}]")

    def test_public_payload_has_no_keys_for_any_kind(self):
        steps = self.steps()
        kinds = {s["question"]["kind"] for s in steps if s["kind"] == "check"}
        self.assertEqual(kinds, {"mcq", "spr", "spot_mistake", "highlight", "tap_fix", "order", "graph", "match"})
        for s in steps:
            if s["kind"] == "check":
                self._no_keys(s["question"], s["question"]["kind"])

    def test_shuffle_is_stable_per_student(self):
        order = lambda: [s["question"]["data"].get("items") for s in self.steps() if s["kind"] == "check" and s["question"]["kind"] == "order"]
        self.assertEqual(order(), order())

    def test_right_wrong_and_malformed_answers(self):
        steps = self.steps()
        by = {s["question"]["kind"]: i for i, s in reversed(list(enumerate(steps))) if s["kind"] == "check"}
        spot = by["spot_mistake"]
        wrong = self.check(spot, {"step": 0}, confidence=2).json()
        self.assertFalse(wrong["correct"])
        self.assertTrue(wrong["first"])
        self.assertEqual(wrong["response"], {"step": 0})
        self.assertIn("wrong_step", wrong["solution"])  # the key arrives with the reveal, not before
        self.assertEqual(wrong["passed"], [])
        right = self.check(spot, {"step": wrong["solution"]["wrong_step"]}).json()
        self.assertTrue(right["correct"])
        self.assertFalse(right["first"])
        self.assertEqual(right["passed"], [spot])
        for bad in ([1, 2], "3", None, {"order": "x"}):
            r = self.check(by["order"], bad)
            self.assertIn(r.status_code, (200, 400))
            if r.status_code == 200:
                self.assertFalse(r.json()["correct"])
        self.assertEqual(self.check(0, {"choice": 0}).status_code, 400)  # step 0 is an idea, not a check

    def _wrong_response(self, q):
        """A well-formed but wrong response, built from the key (test helper only)."""
        k, d = q.key or {}, q.data or {}
        if q.kind == "mcq":
            return {"choice": (q.answer + 1) % len(q.choices)}
        if q.kind == "spr":
            return {"text": "9999"}
        if q.kind == "spot_mistake":
            return {"step": 0 if k["wrong_step"] else 1}
        if q.kind == "highlight":
            return {"sentence": next(i for i in range(10) if i not in k["sentences"])}
        if q.kind == "tap_fix":
            right = _right_response(q)
            return {"segment": right["segment"], "option": (right["option"] + 1) % len(d["options"][str(right["segment"])])}
        if q.kind == "order":
            return {"order": list(reversed(k["order"]))}
        if q.kind == "graph":
            if d.get("mode") == "pick_graph":
                return {"choice": (k["choice"] + 1) % len(d["graphs"])}
            return {"points": [[x + 1, y + 1] for x, y in k["points"]]}
        if q.kind == "match":
            pairs = k["pairs"]
            return {"pairs": [[a, pairs[(i + 1) % len(pairs)][1]] for i, (a, _) in enumerate(pairs)]}
        raise AssertionError(q.kind)

    MALFORMED = (None, "3", 7, [], [1, 2], {}, {"choice": "x"}, {"text": None}, {"step": "x"}, {"sentence": [1]},
                 {"segment": "a", "option": None}, {"order": "x"}, {"order": [1, 1, 1]}, {"points": "x"}, {"points": [[1]]},
                 {"choice": 99}, {"pairs": [[0]]}, {"pairs": "x"}, {"text": "x" * 5000})

    def test_every_kind_right_wrong_and_malformed(self):
        steps = self.steps()
        checks = [i for i, s in enumerate(steps) if s["kind"] == "check"]
        seen = set()
        for i in checks:
            q = Question.objects.get(id=steps[i]["question"]["id"])
            seen.add(q.kind if q.kind != "graph" else f"graph:{q.data.get('mode')}")
            for bad in self.MALFORMED:
                r = self.check(i, bad)
                self.assertIn(r.status_code, (200, 400), f"{q.slug} {bad!r}: {r.status_code}")
                if r.status_code == 200:
                    self.assertFalse(r.json()["correct"], f"{q.slug} took {bad!r}")
                    self.assertNotIn(i, r.json()["passed"])
            wrong = self.check(i, self._wrong_response(q)).json()
            self.assertFalse(wrong["correct"], q.slug)
            self.assertNotIn(i, wrong["passed"])
            right = self.check(i, _right_response(q)).json()
            self.assertTrue(right["correct"], q.slug)
            self.assertIn(i, right["passed"])
        self.assertEqual(seen, {"mcq", "spr", "spot_mistake", "highlight", "tap_fix", "order", "match",
                                "graph:point", "graph:line", "graph:pick_graph"})

    def test_lesson_payload_has_no_trap_names(self):
        from learning.models import TrapCode

        codes = set(TrapCode.objects.values_list("code", flat=True))
        blob = json.dumps([s["question"] for s in self.steps() if s["kind"] == "check"])
        for code in codes:
            self.assertNotIn(f'"{code}"', blob, f"trap {code} is in the lesson payload before answering")
        self.assertNotIn('"trap', blob)

    def test_practice_with_every_kind(self):
        from learning.models import TrapCode

        codes = set(TrapCode.objects.values_list("code", flat=True))
        steps = self.steps()
        for i in [i for i, s in enumerate(steps) if s["kind"] == "check"]:
            q = Question.objects.get(id=steps[i]["question"]["id"])
            r = self.client.post("/api/learning/practice/sessions/", {"mode": "question", "question": q.id}, content_type="application/json")
            self.assertIn(r.status_code, (200, 201), f"{q.slug}: {r.content!r}")
            sid = r.json()["id"]
            run = self.client.get(f"/api/learning/practice/sessions/{sid}/").json()
            pq = run["questions"][0]
            self.assertEqual(pq["kind"], q.kind)
            self.assertIsNone(pq.get("answered"))
            self._no_keys({k: v for k, v in pq.items() if k != "answered"}, q.slug)
            for code in codes:
                self.assertNotIn(f'"{code}"', json.dumps(pq), f"{q.slug}: trap {code} before answering")
            url = f"/api/learning/practice/sessions/{sid}/answer/"
            for bad in self.MALFORMED:
                r = self.client.post(url, {"question": q.id, "response": bad}, content_type="application/json")
                self.assertIn(r.status_code, (200, 400, 409), f"{q.slug} {bad!r}: {r.status_code}")
                if r.status_code == 200:
                    break  # a malformed answer that was taken counts as the (wrong) answer
            else:
                a = self.client.post(url, {"question": q.id, "response": _right_response(q)}, content_type="application/json")
                self.assertEqual(a.status_code, 200, q.slug)
                self.assertTrue(a.json()["correct"], q.slug)
                again = self.client.post(url, {"question": q.id, "response": self._wrong_response(q)}, content_type="application/json")
                self.assertIn(again.status_code, (200, 409))
                kept = self.client.get(f"/api/learning/practice/sessions/{sid}/").json()["questions"][0]["answered"]
                self.assertTrue(kept["correct"], f"{q.slug}: a second submit replaced the first answer")
                continue
            self.assertFalse(r.json()["correct"], f"{q.slug} took {bad!r}")

    def test_structured_trap_comes_from_the_key(self):
        steps = self.steps()
        fix = next(i for i, s in enumerate(steps) if s["kind"] == "check" and s["question"]["kind"] == "tap_fix")
        r = self.check(fix, {"segment": 2, "option": 0}).json()
        q = Question.objects.get(slug="ex-tapfix-museum")
        if not r["correct"] and q.key.get("trap"):
            self.assertEqual(r["trap"]["code"], q.key["trap"])
            self.assertTrue(r["trap"]["text"])

    def test_every_check_must_pass_to_finish(self):
        from learning import blocks

        steps = self.steps()
        self.assertEqual(self.client.post(self.url + "complete/", content_type="application/json").status_code, 409)
        gating = blocks.gating_steps(steps)
        self.assertEqual(len(gating), 10)
        for i in gating[:-1]:
            q = Question.objects.get(id=steps[i]["question"]["id"])
            self.assertTrue(self.check(i, _right_response(q)).json()["correct"], q.slug)
        self.assertEqual(self.client.post(self.url + "complete/", content_type="application/json").status_code, 409)
        last = Question.objects.get(id=steps[gating[-1]]["question"]["id"])
        self.assertTrue(self.check(gating[-1], _right_response(last)).json()["correct"])
        self.assertEqual(self.client.post(self.url + "complete/", content_type="application/json").status_code, 200)
        self.assertEqual(self.client.get(self.url).json()["progress"]["passed"], gating)

    def test_practice_takes_structured_kinds(self):
        sid = self.client.post("/api/learning/practice/sessions/", {"mode": "skill", "skill": "sat-linear-two-var"},
                               content_type="application/json").json()["id"]
        s = self.client.get(f"/api/learning/practice/sessions/{sid}/").json()
        graph = next(q for q in s["questions"] if q["kind"] == "graph")
        self._no_keys({k: v for k, v in graph.items() if k != "answered"})
        r = self.client.post(f"/api/learning/practice/sessions/{sid}/answer/", {"question": graph["id"], "response": {"points": [[0, 0]]}, "confidence": 1},
                             content_type="application/json")
        self.assertEqual(r.status_code, 200)
        again = next(q for q in self.client.get(f"/api/learning/practice/sessions/{sid}/").json()["questions"] if q["id"] == graph["id"])
        self.assertEqual(again["answered"]["response"], {"points": [[0, 0]]})
        a = Answer.objects.get(user=self.user, question_id=graph["id"])
        self.assertEqual(a.confidence, 1)

    def test_round_seconds(self):
        from learning.models import DailyActivity

        url = "/api/learning/games/comma-splice-sprint/rounds/"
        post = lambda **d: self.client.post(url, {"score": 100, "correct": 1, "answered": 1, **d}, content_type="application/json")
        from datetime import timedelta

        from django.utils import timezone

        from learning.models import GameRound

        seconds = lambda: DailyActivity.objects.get(user=self.user).seconds  # noqa: E731
        hour_ago = lambda: GameRound.objects.update(created_at=timezone.now() - timedelta(hours=1))  # noqa: E731
        post(seconds=90)
        self.assertEqual(seconds(), 90)
        hour_ago()
        post(seconds=99999)  # clamped to the per-round limit
        self.assertEqual(seconds(), 90 + 240)
        hour_ago()
        self.assertEqual(post(seconds="soon").status_code, 200)  # junk falls back to the default
        self.assertEqual(seconds(), 90 + 240 + 60)
        for _ in range(5):  # back to back: no more time than has passed since the last round
            post(seconds=240)
        self.assertLess(seconds(), 90 + 240 + 60 + 10)


def _right_response(q):
    """A correct response for an example question, read from its key (test helper only)."""
    k, d = q.key or {}, q.data or {}
    if q.kind == "mcq":
        return {"choice": q.answer}
    if q.kind == "spr":
        return {"text": str((q.spr_answers or [""])[0])}
    if q.kind == "spot_mistake":
        return {"step": k["wrong_step"]}
    if q.kind == "highlight":
        return {"sentence": k["sentences"][0]}
    if q.kind == "tap_fix":
        seg = d["fixable"][0]
        return {"segment": seg, "option": k["fixes"][str(seg)] if "fixes" in k else k["option"]}
    if q.kind == "order":
        from learning.graders import opaque_ids

        ids = opaque_ids(q, len(d["items"]), "order")
        return {"order": [ids[i] for i in k["order"]]}
    if q.kind == "graph":
        if d.get("mode") == "pick_graph":
            return {"choice": k["choice"]}
        return {"points": k["points"]}
    if q.kind == "match":
        from learning.graders import opaque_ids

        ids = opaque_ids(q, len(d["right"]), "match")
        return {"pairs": [[l, ids[r]] for l, r in k["pairs"]]}
    raise AssertionError(q.kind)


class CourseKitValidationTests(TestCase):
    def test_key_trap_rules(self):
        from learning.content import course_files

        places = course_files.skill_places()
        base = {"slug": "t", "skill": "sat-linear-equations", "difficulty": "easy", "prompt": "?", "explanation": "."}
        mcq = {**base, "kind": "mcq", "choices": ["a", "b"], "answer": 0, "key": {"trap": "partial_division"}}
        self.assertTrue(any("key.trap" in e for e in course_files.validate_question(mcq, places, course_files.trap_codes())))
        spot = {**base, "kind": "spot_mistake", "data": {"steps": [{"t": "a", "m": "1"}, {"t": "b", "m": "2"}]},
                "key": {"wrong_step": 1, "trap": "not_a_code"}}
        self.assertTrue(any("unknown trap code" in e for e in course_files.validate_question(spot, places, course_files.trap_codes())))
        spot["key"]["trap"] = "partial_division"
        self.assertFalse([e for e in course_files.validate_question(spot, places, course_files.trap_codes()) if "trap" in e])

    def test_example_course_validates(self):
        out = StringIO()
        root = Path(__file__).resolve().parents[2] / "docs" / "examples" / "course"
        call_command("validate_course", "--root", str(root), stdout=out)
        self.assertIn("OK", out.getvalue())


class LessonBlockTests(TestCase):
    """Video, trap, cheat sheet, cards and mastery steps in the course-kit example lesson."""

    KEYS = CourseUiGapTests.KEYS
    _no_keys = CourseUiGapTests._no_keys

    @classmethod
    def setUpTestData(cls):
        CourseUiGapTests.setUpTestData.__func__(cls)

    def setUp(self):
        from learning.models import Lesson

        self.user = make_user("blocks@example.com")
        self.client.force_login(self.user)
        self.url = "/api/learning/lessons/course-kit-example/"
        self.lesson = Lesson.objects.get(slug="course-kit-example")
        self.kinds = [s["kind"] for s in self.lesson.steps]

    def step(self, kind):
        i = self.kinds.index(kind)
        return i, self.client.get(self.url).json()["steps"][i]

    def test_payloads_have_no_keys(self):
        data = self.client.get(self.url).json()
        self._no_keys(data["steps"])
        _, video = self.step("video")
        self.assertEqual([Question.objects.get(id=q["id"]).slug for q in video["questions"]], ["ex-video-a", "ex-video-b"])
        self.assertFalse(video["watched"])
        _, trap = self.step("trap")
        self.assertEqual(len(trap["questions"]), 2)
        self.assertTrue(trap["trap_text"])
        _, cards = self.step("cards")
        self.assertTrue(cards["deck_name"])
        _, m = self.step("mastery")
        self.assertEqual((m["need"], m["last"]), (3, None))
        self.assertEqual(len(m["skill_names"]), 2)

    def test_item_checks_grade_but_never_pass_the_step(self):
        i, video = self.step("video")
        q = Question.objects.get(id=video["questions"][0]["id"])
        r = self.client.post(self.url + "check/", {"step": i, "item": 0, "response": _right_response(q)}, content_type="application/json").json()
        self.assertTrue(r["correct"])
        self.assertEqual(r["passed"], [])
        wrong = {"choice": (q.answer + 1) % len(q.choices)}
        self.assertFalse(self.client.post(self.url + "check/", {"step": i, "item": 1, "response": wrong}, content_type="application/json").json()["correct"])
        self.assertEqual(self.client.post(self.url + "check/", {"step": i, "item": 9, "response": wrong}, content_type="application/json").status_code, 400)
        self.assertTrue(Answer.objects.filter(user=self.user, question=q, source=Answer.Source.LESSON).exists())

    def test_watched_only_marks_video_steps(self):
        i, _ = self.step("video")
        post = lambda w: self.client.post(self.url + "progress/", {"watched": w}, content_type="application/json")
        post(i)
        post(self.kinds.index("trap"))
        post(99)
        self.assertEqual(self.step("video")[1]["watched"], True)
        from learning.models import LessonProgress

        self.assertEqual(LessonProgress.objects.get(user=self.user, lesson=self.lesson).watched, [i])

    def test_trap_falls_back_to_bank_questions(self):
        from learning.courses import trap_examples

        step = {"kind": "trap", "code": "sign_error"}
        found = trap_examples(step, lesson=self.lesson)
        self.assertLessEqual(len(found), 2)
        for q in found:
            self.assertIn("sign_error", q.distractors.values())
            self.assertEqual(q.skill.domain_id, self.lesson.chapter.domain_id)  # never from another unit
        self.assertEqual(trap_examples(step, lesson=self.lesson), found)  # stable
        self.assertEqual(trap_examples({"kind": "trap", "code": "no_such_code"}, lesson=self.lesson), [])
        self.assertEqual(trap_examples(step), [])  # no lesson, nothing to stay on topic with

    def test_unit_cheatsheet(self):
        unit = self.lesson.chapter.domain
        r = self.client.get(f"/api/learning/units/{unit.slug}/cheatsheet/").json()
        self.assertEqual(r["unit"]["slug"], unit.slug)
        self.assertIn("course-kit-example", [s["lesson"] for s in r["sheets"]])
        self.assertEqual(self.client.get("/api/learning/units/nope/cheatsheet/").status_code, 404)

    def test_mastery_check_hides_answers_until_the_end(self):
        i, _ = self.step("mastery")
        r = self.client.post("/api/learning/practice/sessions/", {"mode": "mastery", "lesson": "course-kit-example", "step": i},
                             content_type="application/json")
        self.assertEqual(r.status_code, 201, r.content)
        sid = r.json()["id"]
        s = self.client.get(f"/api/learning/practice/sessions/{sid}/").json()
        self.assertEqual(len(s["questions"]), 5)
        self.assertEqual(s["mastery"]["need"], 3)
        skills = set(self.lesson.steps[i]["skills"])
        right = 0
        for n, pq in enumerate(s["questions"]):
            q = Question.objects.get(id=pq["id"])
            self.assertIn(q.skill.slug, skills)
            resp = _right_response(q) if n < 3 else {"choice": (q.answer + 1) % len(q.choices)} if q.kind == "mcq" else {"text": "zzz"} if q.kind == "spr" else _right_response(q)
            right += n < 3 or q.kind not in ("mcq", "spr")
            a = self.client.post(f"/api/learning/practice/sessions/{sid}/answer/", {"question": q.id, "response": resp}, content_type="application/json").json()
            self.assertNotIn("correct", a)
        done = self.client.post(f"/api/learning/practice/sessions/{sid}/finish/", content_type="application/json").json()["mastery"]
        self.assertEqual((done["right"], done["total"], done["need"]), (right, 5, 3))
        self.assertTrue(done["passed"])
        self.assertEqual({sk["slug"] for sk in done["skills"]} <= skills, True)
        self.assertEqual(self.step("mastery")[1]["last"], {"session": sid, "right": right, "total": 5, "passed": True})

    def test_mastery_check_leaves_out_questions_the_lesson_already_asked(self):
        """The lesson's own check questions (answers already shown) stay out of its mastery check when the skill
        has enough others, and only fill the gaps when it doesn't: the check is never short."""
        from django.db.models import Count

        from learning import practice
        from learning.models import Lesson, PracticeSession

        skill_id = practice.bank(None).values("skill_id").annotate(c=Count("id")).order_by("-c", "skill_id").values_list("skill_id", flat=True).first()
        skill = Skill.objects.get(id=skill_id)
        pool = practice.choose(self.user, sections=None, skills=[skill], n=1000, focus="any")
        self.assertGreaterEqual(len(pool), 4)

        def start(slug, asked, count):
            steps = [{"kind": "check", "label": "Knowledge check", "question": q.slug} for q in asked]
            steps.append({"kind": "mastery", "title": "M", "skills": [skill.slug], "count": count, "pass_pct": 60})
            lesson = Lesson.objects.create(chapter=self.lesson.chapter, slug=slug, title=slug, order=90, minutes=5, steps=steps)
            lesson.skills.add(skill)
            r = self.client.post("/api/learning/practice/sessions/", {"mode": "mastery", "lesson": slug, "step": len(steps) - 1},
                                 content_type="application/json")
            self.assertEqual(r.status_code, 201, r.content)
            return PracticeSession.objects.get(id=r.json()["id"]).question_ids

        # Enough others: the two questions a plain pick would lead with are the lesson's checks, and neither is used.
        asked = pool[:2]
        count = min(5, len(pool) - 2)
        ids = start("mastery-skips-asked", asked, count)
        self.assertEqual(len(ids), count)
        self.assertFalse(set(ids) & {q.id for q in asked})
        self.assertEqual(ids, [q.id for q in pool[2:2 + count]])
        # Too few others (two): both are used, and one already-asked question fills the check.
        asked = pool[:-2]
        ids = start("mastery-fills-from-asked", asked, 3)
        self.assertEqual(len(ids), 3)
        self.assertEqual(set(ids[:2]), {q.id for q in pool[-2:]})
        self.assertIn(ids[2], {q.id for q in asked})

    def test_mastery_needs_a_mastery_step(self):
        r = self.client.post("/api/learning/practice/sessions/", {"mode": "mastery", "lesson": "course-kit-example", "step": 0},
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)


class SimStepTests(TestCase):
    """The sim step: every engine's config shape, unknown fields refused, never gating."""

    def errs(self, engine, config, **extra):
        from learning.blocks import Context, validate_steps

        return validate_steps([{"kind": "sim", "title": "S", "engine": engine, "config": config, **extra}], Context(lambda s: True))

    def test_example_lesson_has_every_engine(self):
        import json

        from learning.blocks import gated
        from learning.sims import ENGINES

        path = Path(__file__).resolve().parents[2] / "docs/examples/course/sat/sat-math/sat-algebra/course-kit-sims.json"
        steps = json.loads(path.read_text())["steps"]
        self.assertEqual({s["engine"] for s in steps if s["kind"] == "sim"}, set(ENGINES))
        self.assertEqual(len(ENGINES), 11)
        self.assertFalse(gated(steps))
        for st in steps:
            if st["kind"] == "sim":
                self.assertEqual(self.errs(st["engine"], st["config"], prompt=st["prompt"]), [], st["engine"])

    def test_empty_config_is_fine(self):
        from learning.sims import ENGINES

        for e in ENGINES:
            self.assertEqual(self.errs(e, {}), [], e)

    def test_refuses_unknown_fields_and_bad_values(self):
        def joined(*a, **k):
            return "\n".join(self.errs(*a, **k))

        self.assertIn("needs engine", joined("rocket", {}))
        self.assertIn("fields it doesn't use: speed", joined("graph", {}, speed=2))
        self.assertIn("config has fields this engine doesn't use: colour", joined("graph", {"colour": "red"}))
        self.assertIn("config.modes must be some of", joined("graph", {"modes": ["circle"]}))
        self.assertIn("config.start has fields this engine doesn't use: z", joined("graph", {"start": {"z": 1}}))
        self.assertIn("config.start.m must be a number", joined("graph", {"start": {"m": "two"}}))
        self.assertIn("config.start.mode must be one of line", joined("graph", {"modes": ["line"], "start": {"mode": "parabola"}}))
        self.assertIn("doesn't report", joined("graph", {"goals": [{"text": "x", "when": {"slope": 2}}]}))
        self.assertIn("through must be [x, y]", joined("graph", {"goals": [{"text": "x", "when": {"through": 2}}]}))
        self.assertIn("needs a when", joined("graph", {"goals": [{"text": "x", "when": {}}]}))
        self.assertIn("goal 1 must be", joined("graph", {"goals": [{"text": "x", "when": {"m": 1}, "hint": "no"}]}))
        self.assertIn("up to 6", joined("graph", {"goals": [{"text": "x", "when": {"m": 1}}] * 7}))
        self.assertEqual(joined("data_explorer", {"goals": [{"text": "x", "when": {"gap": {"min": 5}}}]}), "")
        self.assertIn("gap must be a number", joined("data_explorer", {"goals": [{"text": "x", "when": {"gap": {"least": 5}}}]}))
        self.assertIn("op must be one of", joined("number_line", {"goals": [{"text": "x", "when": {"op": "=>"}}]}))
        self.assertIn("one positive whole-number answer", joined("balance", {"problems": [{"left": [2, 0], "right": [0, 3]}]}))
        self.assertIn("config.secret", joined("function_machine", {"secret": [0, 4]}))
        self.assertIn("config.segments 1 tag", joined("passage_annotator", {"segments": [{"t": "a", "tag": "idea"}, {"t": "b", "tag": "claim"}]}))
        self.assertIn("at least one tagged", joined("passage_annotator", {"segments": [{"t": "a"}, {"t": "b"}]}))
        self.assertIn("config.values", joined("data_explorer", {"values": [1, 2]}))
        self.assertIn("config.x needs one number per value", joined("data_explorer", {"values": [1, 2, 3], "x": [1, 2]}))
        self.assertIn("config.clauses", joined("sentence_builder", {"clauses": ["one"]}))
        self.assertIn("config.start.tiles", joined("sentence_builder", {"start": {"tiles": ["A", "Z"]}}))
        self.assertIn("config.start.points", joined("geometry", {"start": {"points": [[0, 0], [1, 1], [2, 2]]}}))
        self.assertIn("config.win", joined("shape", {"win": ""}))
        self.assertIn("prompt must be text", joined("shape", {}, prompt=3))

    def test_payload_and_never_gates(self):
        from learning.blocks import gated, gating_steps

        steps = [{"kind": "sim", "title": "S", "engine": "graph", "config": {}}]
        self.assertFalse(gated(steps))
        self.assertEqual(gating_steps(steps), [])


@override_settings(FEATURE_TUTOR=False)
class TutorGateTests(TestCase):
    """Ask Ace is off for launch: every tutor endpoint 404s, even for a signed-in student with a real chat."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        from learning.models import TutorConversation
        from learning.services import get_profile

        self.user = make_user("gate@example.com")
        p = get_profile(self.user)
        p.onboarded = True
        p.save()
        self.client.force_login(self.user)
        self.q = Question.objects.first()
        self.convo = TutorConversation.objects.create(user=self.user, title="Gate", question=self.q)

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def test_lobby(self):
        self.assertEqual(self.client.get("/api/learning/tutor/").status_code, 404)

    def test_start(self):
        r = self.post("/api/learning/tutor/conversations/", kind="mistake", question=self.q.id)
        self.assertEqual(r.status_code, 404)

    def test_conversation(self):
        self.assertEqual(self.client.get(f"/api/learning/tutor/conversations/{self.convo.id}/").status_code, 404)

    def test_messages(self):
        self.assertEqual(self.post(f"/api/learning/tutor/conversations/{self.convo.id}/messages/", text="help").status_code, 404)

    def test_answer_action(self):
        r = self.post(f"/api/learning/tutor/conversations/{self.convo.id}/answer/")
        self.assertEqual(r.status_code, 404)
        self.assertNotIn("explanation", r.content.decode().lower())

    def test_similar_action(self):
        self.assertEqual(self.post(f"/api/learning/tutor/conversations/{self.convo.id}/similar/").status_code, 404)

    def test_check(self):
        r = self.post(f"/api/learning/tutor/conversations/{self.convo.id}/check/", question=self.q.id, choice=0)
        self.assertEqual(r.status_code, 404)

    def test_signed_out_also_404(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/learning/tutor/").status_code, 404)

    def test_default_is_off(self):
        import os

        from django.conf import settings

        if "FEATURE_TUTOR" in os.environ:
            self.skipTest("FEATURE_TUTOR is set in this environment")
        # The class override hides the real value, so read the settings module itself.
        import config.settings as cfg

        self.assertFalse(cfg.FEATURE_TUTOR)
        self.assertFalse(settings.FEATURE_TUTOR)

    @override_settings(FEATURE_TUTOR=True)
    def test_on_when_flag_set(self):
        self.assertEqual(self.client.get("/api/learning/tutor/").status_code, 200)


class OnboardingDefaultTests(TestCase):
    def test_a_new_profile_starts_on_the_act(self):
        # Launch is ACT-first (Kentucky): onboarding step 1 pre-selects whatever the new profile says.
        u = make_user("act-first@example.com")
        self.client.force_login(u)
        self.assertEqual(self.client.get("/api/learning/profile/").json()["profile"]["exam"], "act")
        self.assertEqual(StudyProfile.objects.get(user=u).primary_exam, "act")
