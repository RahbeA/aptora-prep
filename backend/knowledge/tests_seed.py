"""Starting knowledge seeded from the ACT diagnostic (knowledge/seed.py)."""
from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from learning.management.commands.load_content import load_content
from learning.models import Answer, Attempt

from . import bkt, content, predictor, seed, services
from .models import SkillKnowledge
from .tests import question as make_question
from .tests import user

_SOURCE = content.SOURCE
MATH = [f"a01-m-{n:02d}" for n in range(1, 16)]  # real question-skill-map rows, all ACT Math


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def diagnostic(u, eng, math, read, answers=(), **extra):
    """A submitted ACT diagnostic; `answers` are (question, correct) applied the way act_dx.finish's hook does."""
    dx = Attempt.objects.create(
        user=u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED, time_limit=60, time_left=0,
        results={"mid": predictor.half_up((eng + math + read) / 3), "sections": {
            "english": {"estimate": eng}, "math": {"estimate": math}, "reading": {"estimate": read}}, **extra})
    for q, ok in answers:
        Answer.objects.create(user=u, question=q, attempt=dx, choice=0 if ok else 1, correct=ok, source="diagnostic")
    Attempt.objects.filter(pk=dx.pk).update(submitted_at=timezone.now())
    dx.refresh_from_db()
    services.apply_attempt(dx)
    seed.forget(u)
    return dx


def practice(u, q, ok=True):
    a = Answer.objects.create(user=u, question=q, choice=0 if ok else 1, correct=ok, source="practice")
    seed.forget(u)
    return a


def question(slug):
    """The loaded catalog's question at this question-skill-map slug, or a new one."""
    from learning.models import Question

    q = Question.all_objects.filter(slug=slug).first() or make_question(slug)
    assert content.question_tags(q) is not None, slug
    return q


def primary(q):
    return content.question_tags(q).primary


@override_settings(KNOWLEDGE_SEED_SINCE="2000-01-01T00:00:00Z")
class SeedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def test_estimate_matches_the_diagnostic_from_day_one(self):
        for i, (e, m, r) in enumerate([(14, 16, 13), (22, 25, 20), (30, 28, 31)]):
            u = user(f"seed{i}@example.com")
            diagnostic(u, e, m, r)
            p = predictor.predict(u)
            got = {s["section"]: s["score"] for s in p["sections"]}
            for code, want in (("ENG", e), ("MATH", m), ("READ", r)):
                self.assertLessEqual(abs(got[code] - want), 1, (code, got, (e, m, r)))
            self.assertLessEqual(abs(p["composite"]["score"] - predictor.half_up((e + m + r) / 3)), 1)

    def test_no_diagnostic_keeps_p_init(self):
        u = user("noseed@example.com")
        self.assertEqual(set(services.p_known_map(u).values()), {bkt.P_INIT})
        self.assertEqual(seed.seeds_for(u), ({}, set()))

    def test_seeds_apply_only_to_act_section_skills_and_are_stored(self):
        u = user("seedscope@example.com")
        dx = diagnostic(u, 25, 25, 25)
        known = services.p_known_map(u)
        seeds, _tested = seed.seeds_for(u)
        self.assertEqual(set(seeds), {"ENG", "MATH", "READ"})
        for code, info in content.skills().items():
            sec = info.section_on("ACT")
            expected = seeds[sec] if sec in seeds and not info.whole_test else bkt.P_INIT
            self.assertEqual(known[code], expected, code)
        dx.refresh_from_db()
        self.assertEqual(dx.results["knowledge_seed"]["version"], seed.SEED_VERSION)
        seed.forget(u)
        with patch.object(seed, "solve", side_effect=AssertionError("recomputed")):
            self.assertEqual(seed.seeds_for(u)[0], seeds)  # read back, not solved again

    def test_a_first_answer_starts_from_the_seed(self):
        u = user("seedanswer@example.com")
        diagnostic(u, 20, 28, 20)
        q = question(MATH[0])
        start = seed.seeds_for(u)[0]["MATH"]
        practice(u, q)
        tags = content.question_tags(q)
        self.assertAlmostEqual(SkillKnowledge.objects.get(user=u, skill=tags.primary).p_known,
                               bkt.update(start, True, bkt.Params(), difficulty=tags.difficulty, choices=tags.choices),
                               places=6)

    def test_one_diagnostic_never_makes_a_skill_mastered(self):
        """The skills the diagnostic tested start at p_init and learn from its answers, never seed + answers."""
        u = user("seedtwice@example.com")
        qs = [question(s) for s in MATH[:4]]
        diagnostic(u, 34, 34, 34, answers=[(q, True) for q in qs])
        tested = {primary(q) for q in qs}
        self.assertTrue(tested <= seed.seeds_for(u)[1])
        for code in tested:
            p = SkillKnowledge.objects.get(user=u, skill=code).p_known
            self.assertLess(services.level_for(p), 3, (code, p))
        ref = user("seedref@example.com")  # the same answers with no seeding at all
        with override_settings(KNOWLEDGE_SEED_SINCE=""):
            diagnostic(ref, 34, 34, 34, answers=[(q, True) for q in qs])
        for code in tested:
            self.assertAlmostEqual(SkillKnowledge.objects.get(user=u, skill=code).p_known,
                                   SkillKnowledge.objects.get(user=ref, skill=code).p_known, places=6)

    def test_a_weak_diagnostic_doesnt_push_its_own_skills_down_twice(self):
        u = user("seedweak@example.com")
        q = question(MATH[0])
        diagnostic(u, 12, 12, 12, answers=[(q, False)])
        ref = user("seedweakref@example.com")
        with override_settings(KNOWLEDGE_SEED_SINCE=""):
            diagnostic(ref, 12, 12, 12, answers=[(q, False)])
        self.assertAlmostEqual(SkillKnowledge.objects.get(user=u, skill=primary(q)).p_known,
                               SkillKnowledge.objects.get(user=ref, skill=primary(q)).p_known, places=6)

    def test_rebuild_matches_live_around_two_diagnostics(self):
        u = user("seedrebuild@example.com")
        q = [question(s) for s in MATH[:8]]
        practice(u, q[0], False)                       # before any diagnostic: p_init
        diagnostic(u, 15, 15, 15, answers=[(q[1], True)])
        practice(u, q[2], True)                        # between: seeded from the first diagnostic
        practice(u, q[0], False)                       # an existing row keeps its own value
        diagnostic(u, 30, 30, 30, answers=[(q[3], False), (q[2], True)])
        practice(u, q[4], True)                        # after: seeded from the second
        practice(u, q[0], True)
        live = dict(SkillKnowledge.objects.filter(user=u).values_list("skill", "p_known"))
        services.rebuild_user(u)
        rebuilt = dict(SkillKnowledge.objects.filter(user=u).values_list("skill", "p_known"))
        self.assertEqual(set(live), set(rebuilt))
        for code in live:
            self.assertAlmostEqual(live[code], rebuilt[code], places=6, msg=code)

    def test_seeds_stay_in_range(self):
        hi = seed.solve({"ENG": 36, "MATH": 36, "READ": 36})
        lo = seed.solve({"ENG": 1, "MATH": 1, "READ": 1})
        self.assertEqual(set(hi.values()), {seed.SEED_RANGE[1]})
        self.assertEqual(set(lo.values()), {seed.SEED_RANGE[0]})
        self.assertGreater(seed.SEED_RANGE[0], bkt.wrong_fixed_point(bkt.Params(), choices=4))

    def test_latest_diagnostic_wins_and_a_missing_section_keeps_p_init(self):
        u = user("seedlatest@example.com")
        diagnostic(u, 15, 15, 15)
        first = seed.seeds_for(u)[0]
        later = Attempt.objects.create(user=u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                                       time_limit=60, time_left=0, submitted_at=timezone.now(),
                                       results={"sections": {"english": {"estimate": 30}, "math": {"band": "on track"}}})
        seed.forget(u)
        now = seed.seeds_for(u)[0]
        self.assertEqual(set(now), {"ENG"})
        self.assertGreater(now["ENG"], first["ENG"])
        later.delete()

    def test_diagnostics_before_the_cutover_never_seed(self):
        u = user("seedold@example.com")
        dx = diagnostic(u, 30, 30, 30)
        Attempt.objects.filter(pk=dx.pk).update(submitted_at=timezone.now() - timedelta(days=30))
        with override_settings(KNOWLEDGE_SEED_SINCE=(timezone.now() - timedelta(days=1)).isoformat()):
            seed.forget(u)
            self.assertEqual(set(services.p_known_map(u).values()), {bkt.P_INIT})
        with override_settings(KNOWLEDGE_SEED_SINCE=""):
            seed.forget(u)
            self.assertEqual(seed.seeds_for(u), ({}, set()))

    def test_a_failed_solve_is_stored_and_not_retried_at_once(self):
        u = user("seedfail@example.com")
        with patch.object(seed, "solve", side_effect=RuntimeError("boom")):
            dx = diagnostic(u, 20, 20, 20)
            self.assertEqual(seed.seeds_for(u)[0], {})
        dx.refresh_from_db()
        self.assertTrue(dx.results["knowledge_seed"]["failed"])
        seed.forget(u)
        with patch.object(seed, "solve", side_effect=AssertionError("retried")):
            self.assertEqual(seed.seeds_for(u)[0], {})

    def test_a_failed_solve_is_retried_after_the_cool_down(self):
        u = user("seedretry@example.com")
        with patch.object(seed, "solve", side_effect=RuntimeError("boom")):
            dx = diagnostic(u, 20, 20, 20)
            seed.seeds_for(u)
        dx.refresh_from_db()
        self.assertTrue(dx.results["knowledge_seed"]["failed"])
        old = (timezone.now() - seed.RETRY_AFTER - timedelta(minutes=1)).isoformat()
        Attempt.objects.filter(pk=dx.pk).update(results={**dx.results, "knowledge_seed": {
            **dx.results["knowledge_seed"], "failed_at": old}})
        seed.forget(u)
        self.assertEqual(set(seed.seeds_for(u)[0]), {"ENG", "MATH", "READ"})
        dx.refresh_from_db()
        self.assertNotIn("failed", dx.results["knowledge_seed"])

    def test_a_bad_setting_turns_seeding_off_and_never_raises(self):
        u = user("seedbad@example.com")
        diagnostic(u, 30, 30, 30)
        for raw in ("2026-02-30T00:00:00Z", "2026-12-28", "2026-12-28T09:00:00", "soon", "2026-13-01T00:00:00+00:00"):
            with self.subTest(raw=raw), override_settings(KNOWLEDGE_SEED_SINCE=raw):
                seed.parse_since.cache_clear()
                seed.forget(u)
                with self.assertLogs("knowledge.seed", "WARNING"):
                    self.assertIsNone(seed.seed_since())
                self.assertEqual(set(services.p_known_map(u).values()), {bkt.P_INIT})
                predictor.predict(u)  # the plan, predictor and recommender all read through p_known_map
        self.assertIsNotNone(seed.parse_since("2026-12-28T09:00:00-05:00"))

    def test_a_remap_then_backfill_doesnt_bring_the_double_count_back(self):
        """The diagnostic's question moves to another skill; knowledge_backfill (rebuild_user) must see that skill as
        tested by the diagnostic, not seed it and then apply the diagnostic's answer on top."""
        u, ref = user("seedremap@example.com"), user("seedremapref@example.com")
        q, other = question(MATH[0]), question(MATH[5])
        self.assertNotEqual(primary(q), primary(other))
        diagnostic(u, 34, 34, 34, answers=[(q, True)])
        with override_settings(KNOWLEDGE_SEED_SINCE=""):
            diagnostic(ref, 34, 34, 34, answers=[(q, True)])
        real = content.question_tags

        def remapped(question_):
            return real(other) if question_.slug == q.slug else real(question_)

        with patch.object(content, "question_tags", side_effect=remapped):
            services.rebuild_user(u)
            with override_settings(KNOWLEDGE_SEED_SINCE=""):
                services.rebuild_user(ref)
        moved = primary(other)
        self.assertAlmostEqual(SkillKnowledge.objects.get(user=u, skill=moved).p_known,
                               SkillKnowledge.objects.get(user=ref, skill=moved).p_known, places=6)
        self.assertIn(moved, Attempt.objects.get(user=u).results["knowledge_seed"]["tested"])

    def test_a_rebuild_refreshes_a_retake_that_only_retested_existing_skills(self):
        """From the round-3 review: a second diagnostic that seeds no row during the rebuild must still be
        recomputed, because rows created after the rebuild start from it live."""
        u = user("seedretake@example.com")
        qa = question(MATH[0])
        diagnostic(u, 20, 20, 20, answers=[(qa, True)])
        dx2 = diagnostic(u, 30, 30, 30, answers=[(qa, False)])  # only re-tests a skill that already has a row
        services.p_known_map(u)
        dx2.refresh_from_db()
        fresh = dict(dx2.results["knowledge_seed"]["sections"])
        stale = {**dx2.results["knowledge_seed"], "sections": {"ENG": 0.85, "MATH": 0.85, "READ": 0.85}}
        Attempt.objects.filter(pk=dx2.pk).update(results={**dx2.results, "knowledge_seed": stale})  # old params
        services.rebuild_user(u)  # the backfill after a parameter change
        dx2.refresh_from_db()
        self.assertEqual(dx2.results["knowledge_seed"]["sections"], fresh)
        other = next(s for s in MATH if primary(question(s)) != primary(qa))
        practice(u, question(other))  # live, after the backfill: a new row from dx2's stored seed
        live = SkillKnowledge.objects.get(user=u, skill=primary(question(other))).p_known
        services.rebuild_user(u)
        self.assertAlmostEqual(live, SkillKnowledge.objects.get(user=u, skill=primary(question(other))).p_known, places=6)

    def test_forget_clears_the_request_cache_for_every_user_object(self):
        from django.contrib.auth import get_user_model

        u = user("seedreq@example.com")
        content.start_request()
        try:
            self.assertEqual(seed.seeds_for(u), ({}, set()))  # cached for the request, by user id
            Attempt.objects.create(user=u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                                   time_limit=60, time_left=0, submitted_at=timezone.now(), results={"sections": {
                                       s: {"estimate": 30} for s in ("english", "math", "reading")}})
            self.assertEqual(seed.seeds_for(u), ({}, set()))  # still the request's cached answer
            seed.forget(get_user_model().objects.get(pk=u.pk))  # as the submit hook does, with attempt.user
            self.assertEqual(set(seed.seeds_for(u)[0]), {"ENG", "MATH", "READ"})
        finally:
            content.end_request()

    def test_a_rebuild_without_a_reference_form_clears_the_stored_seed(self):
        u = user("seednoform@example.com")
        dx = diagnostic(u, 30, 30, 30)
        services.p_known_map(u)  # stores the seed
        with patch.object(predictor, "reference_form", side_effect=predictor.NoReferenceForm("gone")):
            services.rebuild_user(u)
            dx.refresh_from_db()
            self.assertNotIn("knowledge_seed", dx.results)
            seed.forget(u)
            self.assertEqual(set(services.p_known_map(u).values()), {bkt.P_INIT})  # live matches the rebuild

    def test_the_seed_is_looked_up_once_per_user_object(self):
        u = user("seedcache@example.com")
        diagnostic(u, 20, 20, 20)
        seed.seeds_for(u)
        with CaptureQueriesContext(connection) as ctx:
            services.p_known_map(u)
            seed.seeds_for(u)
        self.assertFalse([q for q in ctx.captured_queries if "learning_attempt" in q["sql"]])
