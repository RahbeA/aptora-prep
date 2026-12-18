import filecmp
import uuid
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase

from accounts.models import Profile
from learning.models import Answer, Domain, Question, Section, Skill
from learning.mastery import record_answer

from . import bkt, content, services
from .content import FIXTURE_FILES, FIXTURES
from .models import EventRound, SkillEvent, SkillKnowledge, SkillParams

# Real course-map IDs (content/course-map/course-map.csv, prerequisites.csv)
FACTORING = "BOTH-MATH-U04-S03"  # Factoring: common factors, difference of squares and trinomials
QUADRATICS = "BOTH-MATH-U05-S01"  # Solving quadratics by factoring; hard prerequisite: FACTORING
COMMAS = "BOTH-ENG-U02-S05"
ACT_STRATEGY = "ACT-ENG-U90-S04"  # whole-test unit


def user(email="s@example.com", role=None):
    u = get_user_model().objects.create_user(username=email, email=email, password="pw-for-tests-only")
    if role:
        Profile.objects.update_or_create(user=u, defaults={"role": role})
    return u


def question(slug, difficulty="medium", choices=("a", "b", "c", "d"), kind="mcq"):
    """A learning.Question whose slug is a real question-skill-map.csv row."""
    section, _ = Section.objects.get_or_create(slug="km-math", defaults={"exam": "act", "name": "Math"})
    domain, _ = Domain.objects.get_or_create(slug="km-alg", defaults={"section": section, "name": "Algebra"})
    skill, _ = Skill.objects.get_or_create(slug="km-old-skill", defaults={"domain": domain, "name": "Old skill"})
    return Question.objects.create(skill=skill, slug=slug, difficulty=difficulty, kind=kind, prompt="?",
                                   choices=list(choices), answer=0, explanation="e")


# ---------- BKT arithmetic, by hand ----------


class BktMathTests(SimpleTestCase):
    """Defaults: p_init 0.3, p_learn 0.15, p_slip 0.1. Four choices -> guess 0.25."""

    def test_correct_answer_typical_item(self):
        # slip 0.1, guess 1/4 = 0.25, difficulty 3 (no adjustment)
        # posterior = 0.3*0.9 / (0.3*0.9 + 0.7*0.25) = 0.27 / 0.445 = 0.606742
        # learn     = 0.606742 + (1 - 0.606742)*0.15 = 0.606742 + 0.058989 = 0.665730
        self.assertAlmostEqual(bkt.update(0.3, True, choices=4), 0.665730, places=5)

    def test_wrong_answer_typical_item(self):
        # posterior = 0.3*0.1 / (0.3*0.1 + 0.7*0.75) = 0.03 / 0.555 = 0.054054
        # learn     = 0.054054 + 0.945946*0.15 = 0.054054 + 0.141892 = 0.195946
        self.assertAlmostEqual(bkt.update(0.3, False, choices=4), 0.195946, places=5)

    def test_hard_item_more_slip_less_guess(self):
        # difficulty 5: slip = 0.1*(1 + 0.25*2) = 0.15; guess = 0.25*(1 - 0.15*2) = 0.175
        self.assertEqual(tuple(round(x, 6) for x in bkt.item_slip_guess(bkt.Params(), 5, 4)), (0.15, 0.175))
        # posterior = 0.3*0.85 / (0.255 + 0.7*0.175) = 0.255 / 0.3775 = 0.675497
        # learn     = 0.675497 + 0.324503*0.15 = 0.724172  (more credit than the typical item's 0.665730)
        self.assertAlmostEqual(bkt.update(0.3, True, difficulty=5, choices=4), 0.724172, places=5)

    def test_easy_item_less_slip_more_guess(self):
        # difficulty 1: slip = 0.1*(1 - 0.5) = 0.05; guess = 0.25*(1 + 0.3) = 0.325
        self.assertEqual(tuple(round(x, 6) for x in bkt.item_slip_guess(bkt.Params(), 1, 4)), (0.05, 0.325))
        # posterior = 0.3*0.95 / (0.285 + 0.7*0.325) = 0.285 / 0.5125 = 0.556098
        # learn     = 0.556098 + 0.443902*0.15 = 0.622683
        self.assertAlmostEqual(bkt.update(0.3, True, difficulty=1, choices=4), 0.622683, places=5)

    def test_typed_answer_guess_is_005(self):
        # guess 0.05: posterior = 0.27 / (0.27 + 0.7*0.05) = 0.27 / 0.305 = 0.885246
        # learn = 0.885246 + 0.114754*0.15 = 0.902459
        self.assertEqual(bkt.base_guess(0), 0.05)
        self.assertAlmostEqual(bkt.update(0.3, True, choices=0), 0.902459, places=5)

    def test_secondary_skill_moves_half_way(self):
        # full update 0.665730; half weight: 0.3 + 0.5*(0.665730 - 0.3) = 0.482865
        self.assertAlmostEqual(bkt.update(0.3, True, choices=4, weight=0.5), 0.482865, places=5)

    def test_three_wrong_in_a_row_lower_p_known(self):
        # 1st: 0.3 -> 0.195946 (as above)
        # 2nd: posterior = 0.0195946 / (0.0195946 + 0.8040540*0.75) = 0.0195946 / 0.6226351 = 0.031470
        #      learn     = 0.031470 + 0.968530*0.15 = 0.176750
        # 3rd: posterior = 0.0176750 / (0.0176750 + 0.8232500*0.75) = 0.0176750 / 0.6351125 = 0.027830
        #      learn     = 0.027830 + 0.972170*0.15 = 0.173655
        p, seen = 0.3, []
        for _ in range(3):
            p = bkt.update(p, False, choices=4)
            seen.append(p)
        for got, want in zip(seen, [0.195946, 0.176750, 0.173655]):
            self.assertAlmostEqual(got, want, places=5)
        self.assertTrue(0.3 > seen[0] > seen[1] > seen[2])

    def test_knowledge_goes_down_from_high(self):
        # p 0.9, wrong: posterior = 0.09 / (0.09 + 0.1*0.75) = 0.545455; learn = 0.545455 + 0.454545*0.15 = 0.613636
        self.assertAlmostEqual(bkt.update(0.9, False, choices=4), 0.613636, places=5)


# ---------- Content provider ----------


class ContentProviderTests(SimpleTestCase):
    def test_fixtures_match_the_course_map(self):
        course_map = Path(settings.BASE_DIR).parent / "content" / "course-map"
        if not course_map.is_dir():
            self.skipTest("content/ not present (Docker image)")
        for name in FIXTURE_FILES:
            self.assertTrue(filecmp.cmp(course_map / name, FIXTURES / name, shallow=False),
                            f"{name} drifted: run manage.py sync_knowledge_fixtures")

    def test_skills_and_edges(self):
        self.assertEqual(len(content.skills()), 271)
        self.assertEqual(content.skill(QUADRATICS).test, "BOTH")
        self.assertIn(FACTORING, content.hard_prerequisites(QUADRATICS))
        self.assertTrue(all(p.strength in ("hard", "soft") for s in content.skills() for p in content.prerequisites(s)))

    def test_whole_test_skills(self):
        s = content.skill(ACT_STRATEGY)
        self.assertEqual(s.section, "ENG")
        self.assertTrue(s.whole_test)
        self.assertFalse(content.skill(COMMAS).whole_test)

    def test_both_skills_are_on_both_tests(self):
        q = content.skill(QUADRATICS)
        self.assertEqual((q.section_on("ACT"), q.section_on("SAT")), ("MATH", "MATH"))
        self.assertEqual((content.skill(COMMAS).section_on("ACT"), content.skill(COMMAS).section_on("SAT")), ("ENG", "RW"))
        self.assertIsNone(content.skill(ACT_STRATEGY).section_on("SAT"))


class QuestionTagTests(TestCase):
    def test_tags_from_the_contract(self):
        tags = content.question_tags(question("a01-m-02", difficulty="hard"))
        self.assertEqual(tags.primary, "BOTH-MATH-U07-S05")
        self.assertEqual(tags.secondary, ("ACT-MATH-U06-S03",))
        self.assertEqual((tags.difficulty, tags.choices, tags.test_format), (4, 4, "BOTH"))

    def test_unmapped_question(self):
        self.assertIsNone(content.question_tags(question("not-in-the-map")))

    def test_typed_answer_has_no_choices(self):
        self.assertEqual(content.question_tags(question("a01-m-04", kind="spr", choices=())).choices, 0)


# ---------- Answers update knowledge ----------


class AnswerUpdateTests(TestCase):
    def setUp(self):
        self.u = user()

    def p(self, code):
        return SkillKnowledge.objects.get(user=self.u, skill=code).p_known

    def test_answer_updates_primary_fully_and_secondary_half(self):
        q = question("a01-m-02")  # primary BOTH-MATH-U07-S05, secondary ACT-MATH-U06-S03, medium (3), 4 choices
        record_answer(self.u, q, 0, Answer.Source.PRACTICE)
        self.assertAlmostEqual(self.p("BOTH-MATH-U07-S05"), 0.665730, places=5)
        self.assertAlmostEqual(self.p("ACT-MATH-U06-S03"), 0.482865, places=5)
        self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill="BOTH-MATH-U07-S05").n_obs, 1)

    def test_three_wrong_answers_lower_p_known(self):
        q = question("a01-m-04")
        values = []
        for _ in range(3):
            record_answer(self.u, q, 1, Answer.Source.PRACTICE)
            values.append(self.p(QUADRATICS))
        self.assertTrue(0.3 > values[0] > values[1] > values[2], values)
        self.assertAlmostEqual(values[2], 0.173655, places=5)

    def test_per_skill_params_are_used(self):
        SkillParams.objects.create(skill=QUADRATICS, p_init=0.5, p_learn=0.0, p_slip=0.1, p_guess=0.2)
        record_answer(self.u, question("a01-m-04"), 0, Answer.Source.PRACTICE)
        # posterior = 0.5*0.9 / (0.45 + 0.5*0.2) = 0.45 / 0.55 = 0.818182; no learning
        self.assertAlmostEqual(self.p(QUADRATICS), 0.818182, places=5)

    def test_unmapped_question_changes_nothing(self):
        record_answer(self.u, question("not-in-the-map"), 0, Answer.Source.PRACTICE)
        self.assertFalse(SkillKnowledge.objects.exists())

    def test_answer_on_both_skill_moves_act_and_sat_together(self):
        before = {t: services.test_view(self.u, t) for t in ("ACT", "SAT")}
        record_answer(self.u, question("a01-m-04"), 0, Answer.Source.PRACTICE)
        after = {t: services.test_view(self.u, t) for t in ("ACT", "SAT")}

        def p(view):
            return next(s["p_known"] for s in view["skills"] if s["skill"] == QUADRATICS)

        self.assertEqual(p(before["ACT"]), 0.3)
        self.assertAlmostEqual(p(after["ACT"]), 0.66573, places=4)
        self.assertEqual(p(after["ACT"]), p(after["SAT"]))
        self.assertGreater(after["ACT"]["sections"]["MATH"]["p_known"], before["ACT"]["sections"]["MATH"]["p_known"])
        self.assertGreater(after["SAT"]["sections"]["MATH"]["p_known"], before["SAT"]["sections"]["MATH"]["p_known"])


# ---------- Levels, mastery gate, whole-test skills ----------


class LevelTests(TestCase):
    def setUp(self):
        self.u = user()

    def set(self, code, p):
        SkillKnowledge.objects.update_or_create(user=self.u, skill=code, defaults={"p_known": p, "n_obs": 5})

    def test_level_bands(self):
        self.assertEqual([services.level_for(p) for p in (0.1, 0.39, 0.4, 0.69, 0.7, 0.94, 0.95, 1.0)],
                         [0, 0, 1, 1, 2, 2, 3, 3])

    def test_cannot_show_mastered_while_hard_prerequisite_below_04(self):
        self.set(QUADRATICS, 0.97)
        self.set(FACTORING, 0.35)
        self.assertEqual(services.skill_states(self.u, [QUADRATICS])[QUADRATICS]["level"], 2)
        self.set(FACTORING, 0.4)
        self.assertEqual(services.skill_states(self.u, [QUADRATICS])[QUADRATICS]["level"], 3)

    def test_whole_test_skills_do_not_count_toward_english(self):
        base = services.test_view(self.u, "ACT")["sections"]["ENG"]
        self.set(ACT_STRATEGY, 0.99)
        view = services.test_view(self.u, "ACT")
        self.assertEqual(view["sections"]["ENG"], base)
        self.assertTrue(next(s for s in view["skills"] if s["skill"] == ACT_STRATEGY)["whole_test"])
        self.set("SAT-RW-U99-S01", 0.99)
        sat = services.test_view(self.u, "SAT")["sections"]["RW"]
        self.assertEqual(sat["skills"], sum(1 for s in content.skills_for_test("SAT")
                                            if s.section_on("SAT") == "RW" and not s.whole_test))


# ---------- Prerequisite awareness ----------


class PrerequisiteFirstTests(TestCase):
    def setUp(self):
        self.u = user()

    def answer(self, slug, right, n):
        q = question(slug)
        for _ in range(n):
            record_answer(self.u, q, 0 if right else 1, Answer.Source.PRACTICE)
        return q

    def test_weak_on_factoring_and_quadratics_goes_to_factoring_first(self):
        # Real edge: prerequisites.csv "BOTH-MATH-U05-S01,BOTH-MATH-U04-S03,hard"
        self.answer("a01-m-04", right=False, n=3)  # quadratics
        self.answer("a02-m-42", right=False, n=3)  # factoring
        self.assertLess(SkillKnowledge.objects.get(user=self.u, skill=QUADRATICS).p_known, 0.4)
        self.assertLess(SkillKnowledge.objects.get(user=self.u, skill=FACTORING).p_known, 0.4)
        self.assertEqual(services.prerequisite_first(self.u, QUADRATICS), FACTORING)

    def test_strong_prerequisite_means_study_the_skill(self):
        self.answer("a01-m-04", right=False, n=3)
        self.answer("a02-m-42", right=True, n=3)
        self.assertEqual(services.prerequisite_first(self.u, QUADRATICS), QUADRATICS)

    def test_skill_that_is_not_weak_is_returned(self):
        self.answer("a01-m-04", right=True, n=3)
        self.assertEqual(services.prerequisite_first(self.u, QUADRATICS), QUADRATICS)

    def test_soft_prerequisites_are_ignored(self):
        # BOTH-MATH-U05-S02 (quadratic formula) has only soft edges to U04-S05 and U05-S01
        self.assertEqual(content.hard_prerequisites("BOTH-MATH-U05-S02"), [])
        known = {"BOTH-MATH-U05-S02": 0.1, "BOTH-MATH-U04-S05": 0.1, QUADRATICS: 0.1}
        self.assertEqual(services.prerequisite_first(self.u, "BOTH-MATH-U05-S02", known), "BOTH-MATH-U05-S02")


# ---------- Game events API ----------


class EventsApiTests(TestCase):
    URL = "/api/knowledge/events/"

    def setUp(self):
        cache.clear()  # throttle history
        self.u = user()
        self.client.force_login(self.u)

    def post(self, body):
        return self.client.post(self.URL, body, content_type="application/json")

    def round(self, results, game="a-or-b", round_id=None):
        return {"game": game, "round_id": str(round_id or uuid.uuid4()), "results": results}

    def test_game_round_writes_events_for_its_mapped_skills(self):
        mapped = {"a-or-b": frozenset({COMMAS, "BOTH-ENG-U05-S02"})}
        with patch.object(content.FixtureProvider, "game_skills", mapped):
            content.clear_cache()
            res = self.post(self.round([
                {"skill": COMMAS, "correct": True, "seconds": 4},
                {"skill": COMMAS, "correct": False, "seconds": 6},
                {"skill": "BOTH-ENG-U05-S02", "correct": True, "seconds": 3},
            ]))
            self.assertEqual(res.status_code, 201, res.content)
            self.assertEqual(res.json()["events"], 3)
            rows = list(SkillEvent.objects.filter(user=self.u).values_list("skill", "correct", "seconds", "source"))
            self.assertEqual(rows, [(COMMAS, True, 4, "game"), (COMMAS, False, 6, "game"), ("BOTH-ENG-U05-S02", True, 3, "game")])
            self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).n_obs, 2)
            # A skill the game isn't mapped to is refused, and nothing from that round is written.
            res = self.post(self.round([{"skill": COMMAS, "correct": True}, {"skill": QUADRATICS, "correct": True}]))
            self.assertEqual(res.status_code, 400)
            self.assertEqual(SkillEvent.objects.count(), 3)
        content.clear_cache()

    def test_game_event_bkt_update(self):
        # A or B: 2 choices -> guess 0.5. posterior = 0.27 / (0.27 + 0.7*0.5) = 0.435484; learn -> 0.520161
        self.post(self.round([{"skill": COMMAS, "correct": True}]))
        self.assertAlmostEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).p_known, 0.520161, places=5)

    def test_replayed_round_counts_once(self):
        body = self.round([{"skill": COMMAS, "correct": True}])
        self.assertEqual(self.post(body).status_code, 201)
        res = self.post(body)
        self.assertEqual((res.status_code, res.json()["created"]), (200, False))
        self.assertEqual(SkillEvent.objects.count(), 1)
        self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).n_obs, 1)

    def test_validation(self):
        bad = [
            self.round([{"skill": "NOPE-1", "correct": True}]),
            self.round([{"skill": ACT_STRATEGY, "correct": True}]),
            self.round([{"skill": COMMAS, "correct": "yes"}]),
            self.round([{"skill": COMMAS, "correct": True, "seconds": -1}]),
            self.round([{"skill": COMMAS, "correct": True, "choices": 9}]),
            self.round([]),
            self.round([{"skill": COMMAS, "correct": True}], game="no-such-game"),
            {"game": "a-or-b", "round_id": "not-a-uuid", "results": [{"skill": COMMAS, "correct": True}]},
            [1, 2],
        ]
        for body in bad:
            self.assertEqual(self.post(body).status_code, 400, body)
        self.assertFalse(SkillEvent.objects.exists())
        self.assertFalse(EventRound.objects.exists())

    def test_capped_per_round(self):
        too_many = [{"skill": COMMAS, "correct": True}] * (services.MAX_RESULTS_PER_ROUND + 1)
        self.assertEqual(self.post(self.round(too_many)).status_code, 400)
        res = self.post(self.round([{"skill": COMMAS, "correct": True, "seconds": 99999}] * 15))
        self.assertEqual(res.status_code, 201)
        self.assertEqual(SkillEvent.objects.filter(applied=True).count(), services.MAX_UPDATES_PER_SKILL_PER_ROUND)
        self.assertEqual(SkillEvent.objects.filter(applied=False).count(), 5)
        self.assertEqual(SkillKnowledge.objects.get(user=self.u, skill=COMMAS).n_obs, services.MAX_UPDATES_PER_SKILL_PER_ROUND)
        self.assertEqual(SkillEvent.objects.first().seconds, services.MAX_EVENT_SECONDS)

    def test_throttled(self):
        with patch("knowledge.views.EventsThrottle.rate", "2/min"):
            codes = [self.post(self.round([{"skill": COMMAS, "correct": True}])).status_code for _ in range(3)]
        self.assertEqual(codes, [201, 201, 429])

    def test_permissions(self):
        self.client.logout()
        self.assertEqual(self.post(self.round([{"skill": COMMAS, "correct": True}])).status_code, 403)
        self.assertEqual(self.client.get("/api/knowledge/state/?test=ACT").status_code, 403)
        self.client.force_login(user("parent@example.com", role="parent"))
        self.assertEqual(self.post(self.round([{"skill": COMMAS, "correct": True}])).status_code, 403)
        self.assertEqual(self.client.get("/api/knowledge/state/?test=ACT").status_code, 403)

    def test_views_set_permissions_explicitly(self):
        from rest_framework.permissions import IsAuthenticated

        from . import views

        for v in (views.EventsView, views.StateView):
            self.assertIn(IsAuthenticated, v.permission_classes)

    def test_state_endpoint(self):
        self.post(self.round([{"skill": COMMAS, "correct": True}]))
        res = self.client.get("/api/knowledge/state/?test=SAT")
        self.assertEqual(res.status_code, 200)
        row = next(s for s in res.json()["skills"] if s["skill"] == COMMAS)
        self.assertEqual((row["section"], row["n_obs"], row["level"]), ("RW", 1, 1))
        self.assertEqual(self.client.get("/api/knowledge/state/?test=XYZ").status_code, 400)
