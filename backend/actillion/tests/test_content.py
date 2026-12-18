"""Phase 4: math templates, the calendar, Claude drafts (mocked), nightly and admin."""

import datetime as dt
import io
import json
import random
from types import SimpleNamespace
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings

from actillion import content, drafts, engine, generate, loader
from actillion.daily import SECTION_ORDER
from actillion.models import (
    Answer, AnswerCount, DailySnapshot, Play, Player, Prompt, Puzzle, PuzzlePrompt, RejectedText,
)

DAY = dt.date(2026, 12, 12)


def spec_of(data):
    return loader.spec_from_data(data)


class TemplateAnswerSets(SimpleTestCase):
    """Every template, every parameter set: the listed answers are right, big enough and well-priced."""

    def test_every_parameter_set_is_playable(self):
        for tid, t in generate.TEMPLATES.items():
            params = t.params()
            self.assertGreater(len(params), 3, tid)
            for p in params:
                with self.subTest(template=tid, params=p):
                    data = generate.build(tid, p)
                    loader.check_prompt_data(data)  # every listed answer passes the rule, no duplicate keys
                    answers = data["answers"]
                    self.assertGreaterEqual(len(answers), generate.MIN_ANSWERS)
                    priors = [a["prior"] for a in answers]
                    self.assertLessEqual(max(priors), generate.MAX_TOP_PRIOR)
                    self.assertLessEqual(sum(priors), 1.0)
                    self.assertTrue(all(x > 0 for x in priors))
                    self.assertNotIn("—", data["text"])

    def test_finite_sets_match_brute_force(self):
        """Ask the engine about every integer in range, independently of the template code."""
        for tid, t in generate.TEMPLATES.items():
            if not t.finite:
                continue
            params = t.params()
            for p in params[:: max(1, len(params) // 12)]:
                with self.subTest(template=tid, params=p):
                    data = generate.build(tid, p)
                    spec = spec_of(data)
                    accepted = {
                        engine.check(spec, str(n)).key
                        for n in range(-30, 720)
                        if engine.check(spec, str(n)).result == "ok"
                    }
                    listed = {engine.key_of_listed(spec, a["canonical"]) for a in data["answers"]}
                    self.assertEqual(accepted, listed)

    def test_wrong_answers_get_a_reason(self):
        cases = [
            ("frac_equal", {"d": "0.75"}, "2/3", "2/3 = 0.667, not 0.75"),
            ("prime_between", {"a": 50, "b": 100}, "51", "51 = 3 × 17, so it isn’t prime"),
            ("int_square_gt", {"n": 50}, "7", "7² = 49, not more than 50"),
            ("point_on_line", {"m": 2, "c": 1}, "(2,6)", "2(2) + 1 = 5, not 6"),
            ("factor_of", {"n": 60}, "7", "60 isn’t a multiple of 7"),
            ("abs_ineq", {"a": -5, "b": 3}, "9", "|9 + 5| = 14, not less than 3"),
            ("slope_parallel", {"m": 3, "c": 2}, "y = 3x + 2", "that’s the same line. change the y-intercept"),
            ("slope_parallel", {"m": 3, "c": 2}, "y = 2x", "that line has slope 2, not 3"),
            ("perfect_square_between", {"a": 10, "b": 200}, "50", "50 isn’t a perfect square"),
        ]
        for tid, p, raw, msg in cases:
            with self.subTest(template=tid, raw=raw):
                res = engine.check(spec_of(generate.build(tid, p)), raw)
                self.assertEqual(res.result, "reject")
                self.assertEqual(res.message, msg)

    def test_infinite_sets_accept_rare_answers(self):
        cases = [
            ("frac_equal", {"d": "0.75"}, "300/400"),
            ("int_square_gt", {"n": 50}, "-51"),
            ("point_on_line", {"m": 2, "c": 1}, "(7, 15)"),
            ("between_fracs", {"p": 1, "q": 4, "r": 1, "s": 2}, "0.4999"),
            ("abs_ineq", {"a": 3, "b": 4}, "6.99"),
            ("solve_ineq", {"m": 2, "c": 1, "a": 0, "b": 9}, "3.9"),
            ("angle_sin_pos", {"fn": "sin", "sign": "positive"}, "-200"),
            ("angle_sin_pos", {"fn": "cos", "sign": "negative"}, "-100"),
            ("angle_sin_pos", {"fn": "tan", "sign": "negative"}, "-10"),
            ("slope_parallel", {"m": 3, "c": 2}, "y = 3x - 41"),
        ]
        for tid, p, raw in cases:
            with self.subTest(template=tid, raw=raw):
                self.assertEqual(engine.check(spec_of(generate.build(tid, p)), raw).result, "ok")

    def test_frac_equal_priors_follow_the_heuristic(self):
        data = generate.build("frac_equal", {"d": "0.75"})
        by = {a["canonical"]: a["prior"] for a in data["answers"]}
        self.assertEqual(data["answers"][0]["canonical"], "3/4")
        self.assertGreater(by["75/100"], by["6/8"])  # the x100 form is the "Overthought" answer
        self.assertAlmostEqual(by["6/8"], by["9/12"])

    def test_pick_math_templates_spreads_difficulty_and_honors_week_cap(self):
        rng = random.Random(1)
        picks = generate.pick_math_templates(4, rng, week_counts={"frac_equal": 2})
        self.assertEqual(len(set(picks)), 4)
        self.assertNotIn("frac_equal", picks)
        levels = sorted(generate.TEMPLATES[t].difficulty for t in picks)
        self.assertEqual(levels, [1, 2, 2, 3])


class DraftChecks(SimpleTestCase):
    def raw(self, **over):
        answers = [{"display": f"Word{i}", "aliases": [], "prior": 3} for i in range(12)]
        answers[0] = {"display": "However", "aliases": ["howevr"], "prior": 38}
        d = {
            "text": "Name a transition that shows contrast",
            "section": "English",
            "difficulty": 2,
            "difficulty_note": "Easy to answer, hard to be rare.",
            "answers": answers,
            "wrong": [{"text": "therefore", "message": "Therefore shows a result — not a contrast."}],
        }
        d.update(over)
        return d

    def test_good_draft_passes_and_priors_become_fractions(self):
        c = drafts.check_draft(self.raw(), "English", [])
        self.assertEqual(c.errors, [])
        self.assertEqual(c.data["answers"][0]["prior"], 0.38)
        self.assertEqual(c.data["answers"][0]["canonical"], "however")
        self.assertNotIn("—", c.data["wrong"][0]["message"])

    def test_rejects(self):
        few = self.raw(answers=self.raw()["answers"][:5])
        dupe = self.raw()
        dupe["answers"][1]["aliases"] = ["however"]
        hot = self.raw()
        hot["answers"][0]["prior"] = 80
        both = self.raw(wrong=[{"text": "However", "message": "no"}])
        cases = [
            (few, "only 5 answers"),
            (dupe, "appears twice"),
            (hot, "top prior is 80"),
            (both, "both right and wrong"),
            (self.raw(section="Science"), "section is"),
        ]
        for raw, err in cases:
            with self.subTest(err=err):
                errors = drafts.check_draft(raw, "English", []).errors
                self.assertTrue(any(err in e for e in errors), errors)

    def test_too_close_to_a_recent_prompt(self):
        errors = drafts.check_draft(self.raw(), "English", ["Name a transition that shows a contrast"]).errors
        self.assertTrue(any("too close" in e for e in errors))
        self.assertLess(drafts.jaccard("Name a noble gas", "Name a transition that shows contrast"), 0.6)


def fake_response(payload, stop_reason="end_turn"):
    return SimpleNamespace(stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=json.dumps(payload))])


class FakeClaude:
    def __init__(self, prompts, coverage):
        self.calls = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._draft))
        self.messages = SimpleNamespace(create=self._coverage)
        self.prompts, self.coverage = prompts, coverage

    def _draft(self, **kw):
        self.calls.append(("draft", kw))
        return fake_response({"prompts": self.prompts})

    def _coverage(self, **kw):
        self.calls.append(("coverage", kw))
        return fake_response({"answers": self.coverage})


def science_draft(text="Name a noble gas"):
    names = ["Neon", "Helium", "Argon", "Krypton", "Xenon", "Radon", "Oganesson", "Gas6", "Gas7", "Gas8", "Gas9"]
    return {
        "text": text,
        "section": "Science",
        "difficulty": 2,
        "difficulty_note": "Most people stop at neon.",
        "answers": [{"display": n, "aliases": [], "prior": 40 if i == 0 else 5} for i, n in enumerate(names)],
        "wrong": [{"text": "oxygen", "message": "Oxygen reacts easily. Noble gases don't."}],
    }


@override_settings(ACTILLION_EPOCH="2026-07-24", ANTHROPIC_API_KEY="test-key")
class DraftSaving(TestCase):
    def test_drafts_are_saved_for_review_with_coverage_notes(self):
        bad = science_draft("Name a thing")
        bad["answers"] = bad["answers"][:3]
        fake = FakeClaude([science_draft(), bad], coverage=["Neon", "Radon", "Nitrogen"])
        saved, rejected = drafts.draft_section("Science", 2, client=fake, log=lambda *_: None)
        self.assertEqual((saved, rejected), (1, 1))
        p = Prompt.objects.get(text="Name a noble gas")
        self.assertEqual(p.status, Prompt.Status.DRAFT)
        self.assertEqual(p.source, Prompt.Source.CLAUDE)
        self.assertIn("Nitrogen", p.notes)
        self.assertNotIn("Radon", p.notes.split("Coverage check")[1])
        self.assertEqual(p.answers.count(), 11)
        kind, kw = fake.calls[0]
        self.assertEqual(kw["model"], drafts.DRAFT_MODEL)
        self.assertEqual(kw["output_config"]["format"]["type"], "json_schema")
        self.assertEqual(fake.calls[1][1]["model"], drafts.COVERAGE_MODEL)

    def test_refusal_is_an_error(self):
        fake = FakeClaude([], [])
        fake.beta.messages.create = lambda **kw: fake_response({}, stop_reason="refusal")
        with self.assertRaises(drafts.DraftError):
            drafts.request_drafts(fake, "Science", 1, [])

    def test_generate_command_never_drafts_science(self):
        fake = FakeClaude([science_draft()], coverage=[])
        out = io.StringIO()
        with mock.patch("actillion.drafts.make_client", return_value=fake):
            call_command("actillion_generate", "--days", "2", "--start", "2026-12-12", stdout=out)
        # Science is coming soon: no slot, so the pool is never short and Claude is never asked for Science.
        self.assertFalse(Prompt.objects.filter(section="Science").exists())
        self.assertEqual(Puzzle.objects.count(), 2)
        self.assertNotIn("Drafting 1 Science", out.getvalue())


@override_settings(ACTILLION_EPOCH="2026-07-24", ANTHROPIC_API_KEY="")
class Calendar(TestCase):
    def test_without_a_key_it_warns_and_fills_with_math(self):
        out = io.StringIO()
        call_command("actillion_generate", "--days", "21", "--start", "2026-12-12", stdout=out)
        text = out.getvalue()
        self.assertIn("ANTHROPIC_API_KEY is not set", text)
        self.assertEqual(Puzzle.objects.count(), 21)
        for puzzle in Puzzle.objects.all():
            slots = list(puzzle.slots.select_related("prompt"))
            self.assertEqual(len(slots), 7)
            tids = [s.prompt.template_id for s in slots]
            self.assertEqual(len(set(tids)), 7, f"#{puzzle.number} repeats a template")
        # Running it again schedules nothing new.
        call_command("actillion_generate", "--days", "21", "--start", "2026-12-12", stdout=io.StringIO())
        self.assertEqual(Puzzle.objects.count(), 21)

    def test_params_are_not_reused_within_120_days(self):
        call_command("actillion_generate", "--days", "30", "--start", "2026-12-12", stdout=io.StringIO())
        seen = set()
        for p in Prompt.objects.filter(source="template"):
            key = (p.template_id, json.dumps(p.params, sort_keys=True))
            self.assertNotIn(key, seen)
            seen.add(key)

    def test_template_at_most_twice_a_week_where_possible(self):
        call_command("actillion_generate", "--days", "14", "--start", "2026-12-12", stdout=io.StringIO())
        # With an empty English/Science pool every slot is math (7 a day from 12 templates),
        # so check the 4 core math slots only.
        start = DAY
        for i in range(8):
            lo, hi = start + dt.timedelta(days=i), start + dt.timedelta(days=i + 6)
            counts = {}
            for s in PuzzlePrompt.objects.filter(puzzle__date__gte=lo, puzzle__date__lte=hi, order__in=[1, 3, 5, 7]):
                counts[s.prompt.template_id] = counts.get(s.prompt.template_id, 0) + 1
            self.assertLessEqual(max(counts.values()), 4)

    def test_approved_english_fills_its_slots_and_science_gets_none(self):
        data = json.loads(loader.FIXTURE.read_text())
        for p in data["prompts"]:
            if p["section"] != "Math":
                loader.create_prompt(p)
        loader.create_prompt({**drafts.check_draft(science_draft(), "Science", []).data})
        content.fill_calendar(DAY, 1, log=lambda *_: None)
        slots = list(Puzzle.objects.get(date=DAY).slots.select_related("prompt"))
        self.assertEqual([s.prompt.section for s in slots], SECTION_ORDER)
        self.assertNotIn("Science", [s.prompt.section for s in slots])  # coming soon, even with an approved prompt

    def test_emergency_day_is_seven_math_prompts(self):
        prompts = generate.emergency_math_prompts(DAY)
        self.assertEqual(len(prompts), 7)
        self.assertEqual(len({p.template_id for p in prompts}), 7)
        self.assertTrue(all(p.status == Prompt.Status.APPROVED for p in prompts))


@override_settings(ACTILLION_EPOCH="2026-07-24")
class Nightly(TestCase):
    def setUp(self):
        self.puzzle = loader.load_puzzle()  # #142 on 2026-12-12
        self.slot = self.puzzle.slots.get(order=1)  # 0.75 as a fraction

    def play(self, score):
        player = Player.objects.create(invite_code=f"c{Player.objects.count()}")
        return Play.objects.create(puzzle=self.puzzle, player=player, score=score,
                                   finished_at=dt.datetime(2026, 12, 12, 15, tzinfo=dt.timezone.utc))

    def test_freezes_snapshot_and_learns_priors(self):
        for s in (100, 300, 500):
            self.play(s)
        self.slot.stat.answered = 200
        self.slot.stat.save()
        AnswerCount.objects.create(puzzle_prompt=self.slot, key="3/4", count=180)
        AnswerCount.objects.create(puzzle_prompt=self.slot, key="6/8", count=20)
        out = io.StringIO()
        call_command("actillion_nightly", "--today", "2026-12-13", stdout=out)
        snap = DailySnapshot.objects.get(puzzle=self.puzzle)
        self.assertEqual((snap.players, snap.avg), (3, 300.0))
        self.assertEqual(sum(snap.histogram), 3)
        self.assertEqual(snap.shares["1"]["shares"]["3/4"], 0.9)
        lowest = Answer.objects.get(prompt=self.slot.prompt, canonical="3/4")
        self.assertAlmostEqual(lowest.prior, 0.5 * 0.46 + 0.5 * 0.9, places=3)
        self.assertIn("WARNING", out.getvalue())  # nothing scheduled ahead
        # Idempotent.
        call_command("actillion_nightly", "--today", "2026-12-13", stdout=io.StringIO())
        self.assertEqual(DailySnapshot.objects.count(), 1)
        lowest.refresh_from_db()
        self.assertAlmostEqual(lowest.prior, 0.5 * 0.46 + 0.5 * 0.9, places=3)

    def test_small_days_do_not_move_priors(self):
        self.slot.stat.answered = 5
        self.slot.stat.save()
        AnswerCount.objects.create(puzzle_prompt=self.slot, key="6/8", count=5)
        content.nightly(dt.date(2026, 12, 13), log=lambda *_: None)
        self.assertEqual(Answer.objects.get(prompt=self.slot.prompt, canonical="6/8").prior, 0.11)

    def test_rollover_freezes_yesterday_lazily(self):
        from actillion import daily

        with mock.patch("actillion.daily.now",
                        return_value=dt.datetime(2026, 12, 13, 0, 0, 1, tzinfo=daily.ET)):
            daily.today_puzzle()  # no puzzle for the 13th: builds a fallback day
        self.assertTrue(DailySnapshot.objects.filter(puzzle=self.puzzle).exists())

    def test_no_warning_when_two_weeks_are_scheduled(self):
        content.fill_calendar(dt.date(2026, 12, 13), 14, log=lambda *_: None)
        out = io.StringIO()
        call_command("actillion_nightly", "--today", "2026-12-13", stdout=out)
        self.assertNotIn("WARNING", out.getvalue())


@override_settings(
    ACTILLION_EPOCH="2026-07-24",
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class AdminScreens(TestCase):
    def setUp(self):
        self.puzzle = loader.load_puzzle()
        admin = get_user_model().objects.create_superuser("admin", "admin@example.com", "pw-for-tests")
        self.client.force_login(admin)

    def test_calendar_and_review_pages_load(self):
        for url in [
            "/admin/actillion/puzzle/calendar/?from=2026-12-07",
            "/admin/actillion/prompt/",
            "/admin/actillion/prompt/?status__exact=draft",
            f"/admin/actillion/prompt/{Prompt.objects.first().pk}/change/",
            "/admin/actillion/rejectedtext/",
            "/admin/actillion/puzzle/",
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
        page = self.client.get("/admin/actillion/puzzle/calendar/?from=2026-12-07").content.decode()
        self.assertIn("#142", page)
        self.assertIn("Name a transition that shows contrast", page)

    def test_approve_checks_the_prompt(self):
        good = loader.create_prompt(drafts.check_draft(science_draft(), "Science", []).data, status="draft")
        broken = loader.create_prompt(drafts.check_draft(science_draft("Name a gas"), "Science", []).data,
                                      status="draft")
        broken.rule = None
        broken.kind = "number"  # a number prompt with no rule can't be played
        broken.save()
        self.client.post("/admin/actillion/prompt/", {"action": "approve", "_selected_action": [good.pk, broken.pk]})
        good.refresh_from_db()
        broken.refresh_from_db()
        self.assertEqual(good.status, "approved")
        self.assertEqual(broken.status, "draft")

    def test_add_rejected_text_as_accepted(self):
        slot = self.puzzle.slots.get(order=2)  # contrast transitions
        row = RejectedText.objects.create(puzzle_prompt=slot, norm_text="albeit", count=4)
        math_row = RejectedText.objects.create(puzzle_prompt=self.puzzle.slots.get(order=3), norm_text="51", count=9)
        self.client.post("/admin/actillion/rejectedtext/",
                         {"action": "add_as_accepted", "_selected_action": [row.pk, math_row.pk]})
        a = Answer.objects.get(prompt=slot.prompt, canonical="albeit")
        self.assertTrue(a.added_after_launch)
        self.assertEqual(a.display, "Albeit")
        self.assertEqual(engine.check(slot.prompt.spec(), "albeit").result, "ok")
        self.assertFalse(Answer.objects.filter(canonical="51").exists())
        self.assertTrue(RejectedText.objects.filter(pk=math_row.pk).exists())
