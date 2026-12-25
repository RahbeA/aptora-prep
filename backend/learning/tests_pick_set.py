"""The "picked for you" practice set: varied, honest about its length, and scored correctly (UX sweep, walker w3)."""
import random
from collections import Counter

from django.test import TestCase
from django.utils import timezone

from learning.models import Answer, DailyActivity, Domain, PracticeSession, Question, Section, Skill, StudyProfile
from learning.practice import PICK_PER_SKILL, XP_PER_CORRECT, pick_set
from learning.services import get_profile
from learning.tests import make_user


def build_bank(skills=6, per_skill=6, answer=lambda s, k: 1):
    """A small ACT bank: `skills` skills with `per_skill` multiple-choice questions each."""
    sec = Section.objects.create(exam="act", slug="act-english", name="English", order=1)
    dom = Domain.objects.create(section=sec, slug="pk-dom", name="Conventions", order=1)
    out = []
    for s in range(skills):
        sk = Skill.objects.create(domain=dom, slug=f"pk-skill-{s}", name=f"Skill {s}", order=s)
        for k in range(per_skill):
            out.append(Question.objects.create(
                skill=sk, slug=f"pk-q-{s}-{k}", prompt=f"Question {s}.{k}?", choices=["NO CHANGE", "b", "c", "d"],
                answer=answer(s, k), explanation="Because (C) leaves a run-on.", order=k))
    return sec, out


class PickSetTests(TestCase):
    def setUp(self):
        self.user = make_user("pick@example.com")
        StudyProfile.objects.create(user=self.user, exam="act", onboarded=True)
        self.client.force_login(self.user)

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def start(self):
        sid = self.post("/api/learning/practice/sessions/", mode="pick").json()["id"]
        return sid, self.client.get(f"/api/learning/practice/sessions/{sid}/").json()

    def test_no_skill_fills_more_than_three_slots(self):
        sec, _ = build_bank()
        for seed in range(5):
            qs = pick_set(self.user, "act", [sec], rng=random.Random(seed))
            self.assertEqual(len(qs), 10)
            self.assertEqual(len({q.id for q in qs}), 10)
            self.assertLessEqual(max(Counter(q.skill_id for q in qs).values()), PICK_PER_SKILL)

    def test_the_skill_cap_gives_way_when_the_bank_is_small(self):
        sec, _ = build_bank(skills=2, per_skill=6)
        self.assertEqual(len(pick_set(self.user, "act", [sec], rng=random.Random(1))), 10)

    def test_two_starts_differ_and_a_reload_keeps_the_order(self):
        build_bank()
        orders = set()
        for _ in range(6):
            sid, run = self.start()
            ids = [q["id"] for q in run["questions"]]
            self.assertEqual(ids, [q["id"] for q in self.client.get(f"/api/learning/practice/sessions/{sid}/").json()["questions"]])
            self.assertEqual(ids, PracticeSession.objects.get(id=sid).question_ids)
            orders.add(tuple(ids))
        self.assertGreater(len(orders), 1)

    def test_weak_skills_still_lead_the_set(self):
        sec, qs = build_bank()
        weak = Skill.objects.get(slug="pk-skill-4")
        for q in [q for q in qs if q.skill_id == weak.id][:2]:
            a = Answer.objects.create(user=self.user, question=q, choice=0, correct=False, source="practice")
            Answer.objects.filter(pk=a.pk).update(created_at=timezone.now() - timezone.timedelta(days=2))
        picked = pick_set(self.user, "act", [sec], rng=random.Random(3))
        self.assertEqual(Counter(q.skill_id for q in picked)[weak.id], PICK_PER_SKILL)
        # The two it missed come back before the skill's unseen questions run out.
        self.assertTrue({q.id for q in picked} & {q.id for q in qs if q.skill_id == weak.id})

    def test_questions_answered_right_today_are_left_out(self):
        sec, qs = build_bank()
        done = qs[:12]
        for q in done:
            Answer.objects.create(user=self.user, question=q, choice=q.answer, correct=True, source="practice")
        for seed in range(4):
            picked = pick_set(self.user, "act", [sec], rng=random.Random(seed))
            self.assertFalse({q.id for q in picked} & {q.id for q in done})

    def test_right_answers_are_spread_across_positions_when_the_bank_allows(self):
        sec, _ = build_bank(answer=lambda s, k: 1 if k < 3 else (0, 2, 3)[(s + k) % 3])  # B-heavy, like the live bank
        for seed in range(5):
            picked = pick_set(self.user, "act", [sec], rng=random.Random(seed))
            self.assertEqual(len(picked), 10)
            self.assertLessEqual(max(Counter(q.answer for q in picked).values()), 4)

    def test_an_all_b_bank_still_fills_the_set(self):
        sec, _ = build_bank()  # every answer is B: the spread gives way instead of shortening the set
        self.assertEqual(len(pick_set(self.user, "act", [sec], rng=random.Random(2))), 10)

    def test_choices_are_never_reordered_and_scoring_is_right(self):
        build_bank(answer=lambda s, k: (s + k) % 4)
        sid, run = self.start()
        right = 0
        for i, row in enumerate(run["questions"]):
            q = Question.objects.get(id=row["id"])
            self.assertEqual(row["choices"], q.choices)  # explanations name choices by letter: order must hold
            pick = q.answer if i % 2 == 0 else (q.answer + 1) % 4
            r = self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=pick, elapsed=30).json()
            self.assertEqual(r["correct"], pick == q.answer)
            self.assertEqual(r["reveal"]["answer"], q.answer)
            right += pick == q.answer
        done = self.post(f"/api/learning/practice/sessions/{sid}/finish/").json()
        self.assertEqual((done["correct"], done["missed"], done["total"]), (right, 10 - right, 10))
        self.assertEqual(Answer.objects.filter(user=self.user, correct=True).count(), right)

    def test_the_card_promises_what_start_delivers(self):
        build_bank(skills=2, per_skill=4)  # only 8 questions exist
        home = self.client.get("/api/learning/practice/").json()
        self.assertEqual(home["pick"]["length"], 8)
        self.assertEqual(home["pick"]["minutes"], 10)
        _, run = self.start()
        self.assertEqual(len(run["questions"]), 8)

    def test_the_promise_shrinks_as_questions_are_used_up_today(self):
        _, qs = build_bank(skills=2, per_skill=4)
        for q in qs[:3]:
            Answer.objects.create(user=self.user, question=q, choice=q.answer, correct=True, source="practice")
        home = self.client.get("/api/learning/practice/").json()
        _, run = self.start()
        self.assertEqual(home["pick"]["length"], 5)
        self.assertEqual(len(run["questions"]), 5)

    def test_finish_reports_real_xp_goal_minutes_and_skill_lines(self):
        build_bank()
        sid, run = self.start()
        xp_before = get_profile(self.user).xp
        for i, row in enumerate(run["questions"][:6]):
            q = Question.objects.get(id=row["id"])
            self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=q.answer if i < 4 else 0, elapsed=60)
        done = self.post(f"/api/learning/practice/sessions/{sid}/finish/").json()
        self.assertEqual(done["xp"], 4 * XP_PER_CORRECT)
        self.assertEqual(get_profile(self.user).xp - xp_before, done["xp"])  # exactly what was paid out
        today = DailyActivity.objects.get(user=self.user, date=timezone.localdate()).seconds
        self.assertEqual(done["goal"], {"added_minutes": 6, "today_minutes": today // 60, "goal_minutes": get_profile(self.user).daily_minutes})
        self.assertEqual(sum(s["total"] for s in done["skills"]), 6)
        self.assertEqual(sum(s["right"] for s in done["skills"]), 4)
        self.assertTrue(all(s["name"].startswith("Skill ") for s in done["skills"]))

    def test_goal_minutes_are_floored_so_added_never_exceeds_today(self):
        build_bank()
        sid, run = self.start()
        q = Question.objects.get(id=run["questions"][0]["id"])
        self.post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=q.answer, elapsed=100)
        goal = self.post(f"/api/learning/practice/sessions/{sid}/finish/").json()["goal"]
        self.assertEqual((goal["added_minutes"], goal["today_minutes"]), (1, 1))  # 100 s: never "+2 min, 1 of 30"
