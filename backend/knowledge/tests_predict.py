"""Behavior signals and the score predictor."""
import dataclasses
from collections import Counter
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase

from learning.management.commands.load_content import load_content
from learning.models import Answer, Attempt, DiagnosticForm, DiagnosticModule, Passage, PracticeForm, Question

from . import bkt, content, predictor, services
from .behavior import Item, _flags_for_section, behavior_flags
from .models import SkillKnowledge
from .tests import question, user

_SOURCE = content.SOURCE


def setUpModule():
    """These tests build questions from question-skill-map.csv slugs, so they read the fixtures even when the
    test database has a K0 course map loaded by another app's tests."""
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


ACT_MATH_PACE = content.DEFAULT_SECONDS[("ACT", "MATH")]  # 67 s: 45 questions in 50 minutes
MATH_SLUGS = [f"a01-m-{n:02d}" for n in range(1, 16)]  # real question-skill-map rows, all ACT Math


def sitting(u, kind=Attempt.Kind.FULL_LENGTH):
    return Attempt.objects.create(user=u, exam="act", kind=kind, time_limit=3000, time_left=0,
                                  status=Attempt.Status.SUBMITTED)


def answer(u, q, att=None, correct=True, seconds=None, choice=None, response=None, source="full_length"):
    if choice is None:
        choice = q.answer if correct else (q.answer + 1) % len(q.choices)
    return Answer.objects.create(user=u, question=q, attempt=att, choice=choice, correct=correct, source=source,
                                 time_ms=None if seconds is None else int(seconds * 1000), response=response)


class BehaviorTests(TestCase):
    def setUp(self):
        self.u = user()
        self.att = sitting(self.u)
        self.qs = [question(s) for s in MATH_SLUGS[:12]]

    def flags(self, section="MATH"):
        return behavior_flags(self.u, "ACT")["sections"].get(section, {}).get("flags", {})

    def test_one_and_a_half_times_est_seconds_is_pacing_too_slow(self):
        # Untagged items use the official ACT Math pace, 67 s. 1.5 x 67 = 100.5 s on each of 12 questions.
        for i, q in enumerate(self.qs):
            answer(self.u, q, self.att, correct=i % 2 == 0, seconds=1.5 * ACT_MATH_PACE)
        flags = self.flags()
        self.assertIn("pacing_too_slow", flags)
        self.assertEqual(flags["pacing_too_slow"]["time_ratio"], 1.5)
        self.assertIn("pacing_too_slow", behavior_flags(self.u, "ACT")["flags"])

    def test_tagged_est_seconds_wins_over_the_default(self):
        real = content.question_tags
        with patch.object(content, "question_tags", lambda q: dataclasses.replace(real(q), est_seconds=200)):
            for q in self.qs:
                answer(self.u, q, self.att, seconds=1.5 * ACT_MATH_PACE)  # 100.5 / 200 = 0.5x
            self.assertNotIn("pacing_too_slow", self.flags())

    def test_on_pace_or_too_few_items_is_not_flagged(self):
        for q in self.qs:
            answer(self.u, q, self.att, seconds=ACT_MATH_PACE)
        self.assertEqual(self.flags(), {})
        u2 = user("few@example.com")
        att2 = sitting(u2)
        for q in self.qs[:9]:  # MIN_TIMED is 10
            answer(u2, q, att2, seconds=3 * ACT_MATH_PACE)
        self.assertNotIn("pacing_too_slow", behavior_flags(u2, "ACT")["sections"]["MATH"]["flags"])

    def test_one_idle_item_with_a_long_expected_time_does_not_flag_pacing(self):
        # Exactly MIN_TIMED items: 9 at 30 s (expected 30 s) and one with expected 300 s left open for an hour.
        # Capping alone gives (270 + 900) / (270 + 300) = 2.05x; dropping the slowest item gives 1.0x.
        real = content.question_tags
        slow_pk = self.qs[9].pk
        with patch.object(content, "question_tags",
                          lambda q: dataclasses.replace(real(q), est_seconds=300 if q.pk == slow_pk else 30)):
            for q in self.qs[:9]:
                answer(self.u, q, self.att, seconds=30)
            answer(self.u, self.qs[9], self.att, seconds=3600)
            flags = self.flags()
        self.assertNotIn("pacing_too_slow", flags)

    def test_fast_and_inaccurate_is_pacing_too_fast(self):
        for i, q in enumerate(self.qs):
            answer(self.u, q, self.att, correct=i < 4, seconds=0.4 * ACT_MATH_PACE)
        self.assertIn("pacing_too_fast", self.flags())

    def test_fast_and_accurate_is_fine(self):
        for q in self.qs:
            answer(self.u, q, self.att, correct=True, seconds=0.4 * ACT_MATH_PACE)
        self.assertNotIn("pacing_too_fast", self.flags())

    def test_untimed_practice_is_ignored(self):
        for q in self.qs:
            answer(self.u, q, None, seconds=None, source="practice", correct=False)
        self.assertEqual(behavior_flags(self.u, "ACT")["sections"], {})

    def test_timed_practice_counts(self):
        for q in self.qs:
            answer(self.u, q, None, seconds=2 * ACT_MATH_PACE, source="practice")
        self.assertIn("pacing_too_slow", self.flags())

    def test_blanks_left(self):
        for q in self.qs[:2]:
            Answer.objects.create(user=self.u, question=q, attempt=self.att, choice=None, correct=False, source="full_length")
        self.assertEqual(self.flags()["blanks_left"], {"blanks": 2, "items": 2})

    def test_two_blanks_in_a_long_section_are_under_the_rate(self):
        # 2 blanks of 45 items is 4.4%, under BLANK_RATE (5%): not a habit yet.
        qs = [question(f"a01-m-{n:02d}") for n in range(13, 46)]
        for q in self.qs + qs[:-2]:
            answer(self.u, q, self.att, seconds=30)
        for q in qs[-2:]:
            Answer.objects.create(user=self.u, question=q, attempt=self.att, choice=None, correct=False, source="full_length")
        self.assertNotIn("blanks_left", self.flags())
        Answer.objects.create(user=self.u, question=qs[0], attempt=self.att, choice=None, correct=False, source="full_length")
        self.assertEqual(self.flags()["blanks_left"], {"blanks": 3, "items": 46})  # 6.5%

    def test_one_idle_question_does_not_flag_pacing(self):
        # 9 x 60 s plus one question left open for an hour. Uncapped that is a 6.18x ratio; each item is capped
        # at 3 x 67 s, so the ratio is (540 + 201) / 670 = 1.11, under SLOW_RATIO.
        for q in self.qs[:9]:
            answer(self.u, q, self.att, seconds=60)
        answer(self.u, self.qs[9], self.att, seconds=3600)
        self.assertNotIn("pacing_too_slow", self.flags())
        self.assertNotIn("pacing_too_slow", behavior_flags(self.u, "ACT")["flags"])

    def test_unanswered_diagnostic_questions_are_blanks(self):
        from learning.models import Section

        form = DiagnosticForm.objects.create(code="ACT-DX1", exam="act", is_active=True)
        module = DiagnosticModule.objects.create(diagnostic=form, code="M1", section=Section.objects.get(slug="km-math"),
                                                 time_minutes=10)
        for n, q in enumerate(Question.objects.filter(slug__in=MATH_SLUGS[:3]), start=1):
            q.diagnostic_module, q.num = module, n
            q.save(update_fields=["diagnostic_module", "num"])
        att = sitting(self.u, kind=Attempt.Kind.DIAGNOSTIC)
        att.served_modules = ["M1"]
        att.save()
        answer(self.u, self.qs[0], att, seconds=30, source="diagnostic")  # only the first was picked
        self.assertEqual(self.flags()["blanks_left"], {"blanks": 2, "items": 3})

    def test_repeated_trap_code_is_trap_prone(self):
        Question.objects.filter(pk__in=[q.pk for q in self.qs[:3]]).update(distractors={"1": "SIGN_FLIP", "2": "OTHER"})
        for q in Question.objects.filter(pk__in=[q.pk for q in self.qs[:3]]):
            answer(self.u, q, self.att, correct=False, choice=1, seconds=30)
        self.assertEqual(self.flags()["trap_prone"], {"traps": {"SIGN_FLIP": 3}})

    def test_careless_errors_on_known_skills(self):
        for q in self.qs:
            tags = content.question_tags(q)
            SkillKnowledge.objects.update_or_create(user=self.u, skill=tags.primary, defaults={"p_known": 0.9, "n_obs": 10})
        with patch("knowledge.signals.apply_answer"):  # keep p_known fixed for this test
            for i, q in enumerate(self.qs):
                answer(self.u, q, self.att, correct=i >= 4, seconds=30)
        self.assertEqual(self.flags()["careless_errors"], {"misses": 4, "items": 12})

    def test_easy_misses_on_weak_skills_are_weakness_not_carelessness(self):
        Question.objects.filter(pk__in=[q.pk for q in self.qs]).update(difficulty="easy")
        for q in self.qs:
            tags = content.question_tags(q)
            SkillKnowledge.objects.update_or_create(user=self.u, skill=tags.primary, defaults={"p_known": 0.3, "n_obs": 10})
        with patch("knowledge.signals.apply_answer"):
            for i, q in enumerate(Question.objects.filter(pk__in=[q.pk for q in self.qs])):
                answer(self.u, q, self.att, correct=i >= 4, seconds=30)
        self.assertNotIn("careless_errors", self.flags())

    def test_desmos_flags_use_only_tagged_items(self):
        real = content.question_tags
        for q in self.qs[:6]:
            answer(self.u, q, self.att, seconds=30, response={"desmos_used": False})
        self.assertNotIn("desmos_underused", self.flags())  # desmos_able is null until Lane 5 tags it
        with patch.object(content, "question_tags", lambda q: dataclasses.replace(real(q), desmos_able=True)):
            self.assertIn("desmos_underused", self.flags())
        with patch.object(content, "question_tags", lambda q: dataclasses.replace(real(q), desmos_able=False)):
            for q in self.qs[6:]:
                answer(self.u, q, self.att, seconds=30, response={"desmos_used": True})
            self.assertIn("desmos_overused", self.flags())

    def test_passage_time_overrun(self):
        from learning.models import PracticeFormSection, Section

        fs = PracticeFormSection.objects.create(form=PracticeForm.objects.create(code="KM1", exam="act"),
                                                section=Section.objects.get(slug="km-math"), time_minutes=40, max_raw=12)
        p1, p2 = (Passage.objects.create(form_section=fs, ref=r) for r in ("R1", "R2"))
        Question.objects.filter(pk__in=[q.pk for q in self.qs[:3]]).update(form_passage=p1)
        Question.objects.filter(pk__in=[q.pk for q in self.qs[3:6]]).update(form_passage=p2)
        for q in Question.objects.filter(pk__in=[q.pk for q in self.qs]):
            answer(self.u, q, self.att, seconds=1.6 * ACT_MATH_PACE if q.form_passage_id else 0.5 * ACT_MATH_PACE)
        self.assertEqual(self.flags()["passage_time_overrun"], {"passages": 2, "of": 2})

    def test_one_idle_question_does_not_make_a_passage_overrun(self):
        from learning.models import PracticeFormSection, Section

        fs = PracticeFormSection.objects.create(form=PracticeForm.objects.create(code="KM1", exam="act"),
                                                section=Section.objects.get(slug="km-math"), time_minutes=40, max_raw=12)
        for i, ref in enumerate(("R1", "R2")):
            p = Passage.objects.create(form_section=fs, ref=ref)
            Question.objects.filter(pk__in=[q.pk for q in self.qs[i * 3:i * 3 + 3]]).update(form_passage=p)
        # Per passage: 2 x 30 s + 1 x 3600 s. Capped: (60 + 201) / 201 = 1.3x, under PASSAGE_RATIO.
        for q in Question.objects.filter(pk__in=[q.pk for q in self.qs[:6]]).order_by("pk"):
            answer(self.u, q, self.att, seconds=3600 if q.pk in (self.qs[0].pk, self.qs[3].pk) else 30)
        for q in self.qs[6:]:
            answer(self.u, q, self.att, seconds=30)
        self.assertNotIn("passage_time_overrun", self.flags())

    def test_api(self):
        self.client.force_login(self.u)
        for q in self.qs:
            answer(self.u, q, self.att, seconds=1.5 * ACT_MATH_PACE)
        res = self.client.get("/api/knowledge/behaviors/?test=ACT")
        self.assertEqual(res.status_code, 200)
        self.assertIn("pacing_too_slow", res.json()["sections"]["MATH"]["flags"])
        self.assertEqual(self.client.get("/api/knowledge/behaviors/?test=xyz").status_code, 400)
        self.client.force_login(user("p@example.com", role="parent"))
        self.assertEqual(self.client.get("/api/knowledge/behaviors/?test=ACT").status_code, 403)


class PacingTrimTests(TestCase):
    @staticmethod
    def items(seconds):
        return [Item("MATH", True, False, s, 60, 3, None, None, None, None, None) for s in seconds]

    def test_one_instant_guess_or_one_idle_item_does_not_decide_pacing(self):
        steady = [80] * 10  # 1.33x expected: slow
        self.assertIn("pacing_too_slow", _flags_for_section(self.items(steady), {}))
        self.assertIn("pacing_too_slow", _flags_for_section(self.items([1] + steady[1:]), {}))  # fastest trimmed
        quick = [30] * 10  # 0.5x expected; accuracy is high, so not "too fast" either way
        self.assertNotIn("pacing_too_slow", _flags_for_section(self.items(quick[:-1] + [10_000]), {}))  # slowest trimmed
        detail = _flags_for_section(self.items([1] + steady[1:] + [10_000]), {})["pacing_too_slow"]
        self.assertEqual(detail["time_ratio"], round(80 / 60, 2))  # both ends dropped


class PredictorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        cls.form, cls.form_sections = predictor.reference_form()

    def everywhere(self, p):
        return predictor.predict(None, known={c: p for c in content.skills()})

    def test_mastered_everywhere_predicts_near_36(self):
        r = self.everywhere(1.0)
        self.assertGreaterEqual(r["composite"]["score"], 34)
        for s in r["sections"]:
            self.assertGreaterEqual(s["score"], 34, s)
            self.assertEqual(s["top_skills"], [])  # nothing left to gain

    def test_knowing_nothing_predicts_near_chance(self):
        r = self.everywhere(0.0)
        for s, fs in zip(r["sections"], self.form_sections):
            table = fs.score_tables.get(is_active=True).raw_to_scale
            chance_raw = sum(1 / len(q.choices) for q in Question.objects.filter(form_section=fs))
            chance = predictor.to_scale(table, chance_raw)
            self.assertLessEqual(abs(s["score"] - chance), 2, (s, chance))
        self.assertLessEqual(r["composite"]["score"], 12)

    def test_composite_is_the_rounded_average_and_ranges_hold(self):
        r = self.everywhere(0.5)
        scores = [s["score"] for s in r["sections"]]
        self.assertEqual([s["section"] for s in r["sections"]], ["ENG", "MATH", "READ"])
        self.assertEqual(r["composite"]["score"], predictor.half_up(sum(scores) / 3))
        for s in r["sections"] + [r["composite"]]:
            self.assertLessEqual(s["low"], s["score"])
            self.assertGreaterEqual(s["high"], s["score"])
        self.assertEqual((r["label"], r["form"]), ("Skill-based estimate", "A01"))
        self.assertIn("isn't an official ACT score", r["note"])

    def test_composite_range_comes_from_summed_variances(self):
        """Independent recompute: composite SD = sqrt(sum of section scale variances) / 3, which is narrower than
        averaging the section bounds (that assumes the sections move together)."""
        import math

        known = {c: 0.5 for c in content.skills()}
        r = predictor.predict(None, known=known)
        params = predictor.params_for(list(content.skills()))
        scales, sds = [], []
        for fs in self.form_sections:
            table = fs.score_tables.get(is_active=True).raw_to_scale
            probs = [predictor.p_correct(t, known, params) for t in predictor._items(fs)]
            exp, sd = sum(probs), math.sqrt(sum(p * (1 - p) for p in probs))
            scales.append(predictor.to_scale(table, exp))
            sds.append((predictor.to_scale(table, exp + sd) - predictor.to_scale(table, exp - sd)) / 2)
        mean, csd = sum(scales) / 3, math.sqrt(sum(x * x for x in sds)) / 3
        self.assertEqual(r["composite"]["low"], predictor.half_up(mean - csd))
        self.assertEqual(r["composite"]["high"], predictor.half_up(mean + csd))
        averaged = predictor.half_up(sum(s["high"] - s["low"] for s in r["sections"]) / 3)
        self.assertLessEqual(r["composite"]["high"] - r["composite"]["low"], averaged)
        self.assertNotIn("_scale", r["sections"][0])

    def test_most_points_skills_are_the_frequent_weak_ones(self):
        math = next(fs for fs in self.form_sections if fs.section.slug == "act-math")
        counts = Counter(content.question_tags(q).primary for q in Question.objects.filter(form_section=math))
        (frequent, n_frequent), *_ = counts.most_common()
        rare = next(c for c, n in counts.items() if n == 1)
        frequent_strong = counts.most_common()[1][0]
        known = {c: 0.95 for c in content.skills()}
        known[frequent] = known[rare] = 0.1
        r = predictor.predict(None, known=known)
        top = next(s for s in r["sections"] if s["section"] == "MATH")["top_skills"]
        codes = [t["skill"] for t in top]
        self.assertEqual(codes[0], frequent)
        self.assertEqual(top[0]["questions"], n_frequent)
        self.assertNotIn(frequent_strong, codes)
        self.assertGreater(top[0]["points"], next((t["points"] for t in top if t["skill"] == rare), 0))
        self.assertTrue(all(not content.skill(c).whole_test for c in codes))

    def test_whole_test_skills_never_listed(self):
        known = {c: 0.95 for c in content.skills()}
        real = content.question_tags
        # Pretend a whole-test skill is a secondary on every question: it must still never be listed.
        with patch.object(content, "question_tags",
                          lambda q: dataclasses.replace(real(q), secondary=("ACT-ENG-U90-S04",))):
            r = predictor.predict(None, known={**known, "ACT-ENG-U90-S04": 0.0})
        for s in r["sections"]:
            self.assertNotIn("ACT-ENG-U90-S04", [t["skill"] for t in s["top_skills"]])

    def test_api_uses_the_students_knowledge(self):
        u = user()
        self.client.force_login(u)
        before = self.client.get("/api/knowledge/predicted-score/").json()
        for code in content.skills():
            SkillKnowledge.objects.create(user=u, skill=code, p_known=0.99, n_obs=10)
        after = self.client.get("/api/knowledge/predicted-score/?form=A01").json()
        self.assertGreater(after["composite"]["score"], before["composite"]["score"])
        self.assertEqual((before["evidence"], before["ready"]), (0, False))  # Progress hides a blank-state score
        self.assertEqual((after["evidence"], after["ready"]), (10 * len(content.skills()), True))
        self.assertEqual(self.client.get("/api/knowledge/predicted-score/?form=A99").status_code, 404)
        self.assertEqual(self.client.get("/api/knowledge/predicted-score/?test=SAT").status_code, 404)
        self.client.force_login(user("p@example.com", role="parent"))
        self.assertEqual(self.client.get("/api/knowledge/predicted-score/").status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get("/api/knowledge/predicted-score/").status_code, 403)


class NearZeroSectionTests(TestCase):
    """Walkthrough finding 6: a practice English section scored 1 (0 of 50 right, 49 blank) and the prediction rose."""

    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        cls.form, cls.form_sections = predictor.reference_form()
        cls.english = cls.form_sections[0]

    def english_now(self, u):
        r = predictor.predict(u)
        return r["sections"][0]["expected_raw"], r["composite"]["score"]

    def test_a_wrong_answer_never_raises_p_known(self):
        for d in range(1, 6):
            for c in (0, 2, 4, 5):
                for w in (1.0, 0.5):
                    fp = bkt.wrong_fixed_point(difficulty=d, choices=c, weight=w)
                    for p in (0.05, fp / 2, fp - 1e-3, fp, 0.3, 0.9):
                        new = bkt.update(p, False, difficulty=d, choices=c, weight=w)
                        self.assertLessEqual(services.settle(p, new, False), p, (p, d, c, w))
        # Plain BKT does raise p after a miss below the fixed point: that's what settle stops.
        low = bkt.wrong_fixed_point(difficulty=1, choices=4)
        self.assertGreater(bkt.update(low, False, difficulty=5, choices=4), low)
        # Correct answers and game ceilings are unchanged.
        self.assertEqual(services.settle(0.3, 0.6, True), 0.6)
        self.assertEqual(services.settle(0.3, 0.6, True, ceiling=0.5), 0.5)

    def test_a_near_zero_section_cannot_raise_the_prediction(self):
        u = user()
        qs = list(Question.objects.filter(form_section=self.english).order_by("pk"))
        tagged = [q for q in qs if content.question_tags(q) is not None]
        # English skills sit below the wrong-answer fixed point of the hard items (as after a run of easy misses).
        low = bkt.wrong_fixed_point(difficulty=1, choices=4) - 0.01
        for code in {c for q in tagged for c in (content.question_tags(q).primary, *content.question_tags(q).secondary)}:
            if content.is_skill(code):
                SkillKnowledge.objects.create(user=u, skill=code, p_known=low, n_obs=3)
        before = self.english_now(u)
        att = Attempt.objects.create(user=u, exam="act", kind=Attempt.Kind.SECTION, time_limit=2700, time_left=0,
                                     status=Attempt.Status.IN_PROGRESS)
        hardest = max(tagged, key=lambda q: content.question_tags(q).difficulty)
        answer(u, hardest, att, correct=False)  # one wrong pick; the other 49 are blank (no Answer row)
        Attempt.objects.filter(pk=att.pk).update(status=Attempt.Status.SUBMITTED)
        self.assertEqual(services.apply_attempt(att), 1)
        after = self.english_now(u)
        self.assertLessEqual(after[0], before[0])
        self.assertLessEqual(after[1], before[1])
        # A whole section of wrong answers can't raise it either.
        att2 = Attempt.objects.create(user=u, exam="act", kind=Attempt.Kind.SECTION, time_limit=2700, time_left=0,
                                      status=Attempt.Status.IN_PROGRESS)
        for q in tagged:
            answer(u, q, att2, correct=False)
        Attempt.objects.filter(pk=att2.pk).update(status=Attempt.Status.SUBMITTED)
        services.apply_attempt(att2)
        self.assertLessEqual(self.english_now(u)[0], after[0])

    def test_rebuild_skips_rows_with_no_answer_like_live(self):
        u = user()
        q = Question.objects.filter(form_section=self.english).exclude(slug="").first()
        att = sitting(u)
        Answer.objects.create(user=u, question=q, attempt=att, choice=None, correct=False, source="full_length",
                              response={"desmos": {"version": 11}})
        services.apply_attempt(att)
        self.assertFalse(SkillKnowledge.objects.filter(user=u, n_obs__gt=0).exists())
        services.rebuild_user(u)
        self.assertFalse(SkillKnowledge.objects.filter(user=u, n_obs__gt=0).exists())

    def test_api_says_what_the_estimate_is_based_on(self):
        u = user()
        self.client.force_login(u)
        multi = next(q for q in Question.objects.filter(form_section__in=self.form_sections).order_by("pk")
                     if (t := content.question_tags(q)) is not None and t.secondary)
        att = sitting(u)
        answer(u, multi, att, correct=True)  # one answer, several skills
        Answer.objects.create(user=u, question=multi, attempt=att, choice=None, correct=False, source="full_length",
                              response={"desmos": {"version": 11}})  # graph-only save: not an answer
        services.apply_attempt(att)
        r = self.client.get("/api/knowledge/predicted-score/").json()
        skills = SkillKnowledge.objects.filter(user=u, n_obs__gt=0).count()
        self.assertGreater(skills, 1)
        self.assertEqual((r["label"], r["answers"], r["skills_seen"]), ("Skill-based estimate", 1, skills))
        self.assertEqual(r["evidence"], skills)  # knowledge updates count once per skill; `answers` doesn't
        self.assertIn("starting level", r["note"])


class NoFormTests(TestCase):
    def test_no_reference_form(self):
        self.assertFalse(PracticeForm.objects.exists())
        self.client.force_login(user())
        self.assertEqual(self.client.get("/api/knowledge/predicted-score/").status_code, 404)
