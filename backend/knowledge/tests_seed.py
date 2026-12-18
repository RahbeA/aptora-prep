"""Starting knowledge seeded from the ACT diagnostic (knowledge/seed.py)."""
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning.management.commands.load_content import load_content
from learning.models import Attempt

from . import bkt, content, predictor, seed, services
from .models import SkillKnowledge
from .tests import user

_SOURCE = content.SOURCE


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def diagnostic(u, eng, math, read, **extra):
    return Attempt.objects.create(
        user=u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED, time_limit=60, time_left=0,
        submitted_at=timezone.now(), results={"mid": predictor.half_up((eng + math + read) / 3), "sections": {
            "english": {"estimate": eng}, "math": {"estimate": math}, "reading": {"estimate": read}}, **extra})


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
        self.assertEqual(seed.seeds_for(u), {})

    def test_seeds_apply_only_to_act_section_skills_and_are_stored(self):
        u = user("seedscope@example.com")
        dx = diagnostic(u, 25, 25, 25)
        known = services.p_known_map(u)
        seeds = seed.seeds_for(u)
        self.assertEqual(set(seeds), {"ENG", "MATH", "READ"})
        for code, info in content.skills().items():
            sec = info.section_on("ACT")
            expected = seeds[sec] if sec in seeds and not info.whole_test else bkt.P_INIT
            self.assertEqual(known[code], expected, code)
        dx.refresh_from_db()
        self.assertEqual(dx.results["knowledge_seed"]["version"], seed.SEED_VERSION)
        with patch.object(seed, "solve", side_effect=AssertionError("recomputed")):
            self.assertEqual(seed.seeds_for(u), seeds)  # read back, not solved again

    def test_a_first_answer_starts_from_the_seed(self):
        u = user("seedanswer@example.com")
        diagnostic(u, 28, 20, 20)
        code = next(c for c, i in content.skills().items() if i.section_on("ACT") == "ENG" and not i.whole_test)
        start = seed.seeds_for(u)["ENG"]
        services.observe(u, code, True)
        self.assertAlmostEqual(SkillKnowledge.objects.get(user=u, skill=code).p_known,
                               bkt.update(start, True, bkt.Params(), difficulty=3, choices=0), places=6)

    def test_seeds_stay_in_range(self):
        hi = seed.solve({"ENG": 36, "MATH": 36, "READ": 36})
        lo = seed.solve({"ENG": 1, "MATH": 1, "READ": 1})
        self.assertEqual(set(hi.values()), {seed.SEED_RANGE[1]})
        self.assertEqual(set(lo.values()), {seed.SEED_RANGE[0]})
        self.assertGreater(seed.SEED_RANGE[0], bkt.wrong_fixed_point(bkt.Params(), choices=4))

    def test_latest_diagnostic_wins_and_a_missing_section_keeps_p_init(self):
        u = user("seedlatest@example.com")
        diagnostic(u, 15, 15, 15)
        first = seed.seeds_for(u)
        later = Attempt.objects.create(user=u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                                       time_limit=60, time_left=0, submitted_at=timezone.now(),
                                       results={"sections": {"english": {"estimate": 30}, "math": {"band": "on track"}}})
        now = seed.seeds_for(u)
        self.assertEqual(set(now), {"ENG"})
        self.assertGreater(now["ENG"], first["ENG"])
        later.delete()
