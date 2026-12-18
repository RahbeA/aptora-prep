"""Backfill: rebuild knowledge from Answers and SkillEvents, from scratch, in time order."""
import uuid
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.management import CommandError, call_command
from django.test import TestCase
from django.utils import timezone

from learning.models import Answer, Attempt
from ops.models import JobRun

from . import bkt, content, services
from .models import AppliedAnswer, SkillEvent, SkillKnowledge, SkillParams
from .tests import COMMAS, FACTORING, QUADRATICS, question, user

_SOURCE = content.SOURCE


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def rows(u=None):
    qs = SkillKnowledge.objects.all() if u is None else SkillKnowledge.objects.filter(user=u)
    return sorted(qs.values_list("user_id", "skill", "n_obs", "p_known"))


def ledger():
    return sorted(AppliedAnswer.objects.values_list("answer_id", flat=True))


class BackfillTests(TestCase):
    def setUp(self):
        self.u, self.v = user(), user("v@example.com")
        self.quad, self.fact = question("a01-m-04"), question("a02-m-42")
        mapped = {"a-or-b": frozenset({COMMAS})}
        self.games = patch.object(content.FixtureProvider, "game_skills", mapped)
        self.games.start()
        content.clear_cache()

    def tearDown(self):
        self.games.stop()
        content.clear_cache()

    def history(self):
        """A mixed history, applied live: practice, a lesson check, a submitted diagnostic, game rounds, plus an
        autosaved sitting that must never count."""
        for right in (False, True, True):
            Answer.objects.create(user=self.u, question=self.quad, choice=0 if right else 1, correct=right, source="practice")
        Answer.objects.create(user=self.v, question=self.fact, choice=0, correct=True, source="lesson")
        att = Attempt.objects.create(user=self.u, exam="act", kind=Attempt.Kind.DIAGNOSTIC, question_ids=[self.fact.id],
                                     time_limit=60, time_left=60)
        Answer.objects.create(user=self.u, question=self.fact, attempt=att, choice=0, correct=True, source="diagnostic")
        Attempt.objects.filter(pk=att.pk).update(status=Attempt.Status.SUBMITTED)
        services.apply_attempt(att)
        open_att = Attempt.objects.create(user=self.v, exam="act", kind=Attempt.Kind.DIAGNOSTIC,
                                          question_ids=[self.quad.id], time_limit=60, time_left=60)
        Answer.objects.create(user=self.v, question=self.quad, attempt=open_att, choice=0, correct=False, source="diagnostic")
        services.record_round(self.u, "a-or-b", uuid.uuid4(), [{"skill": COMMAS, "correct": True}] * 5)  # 3 applied
        with patch.object(services, "TYPED_GAMES", frozenset({"a-or-b"})):  # a typed result, replayed as typed
            services.record_round(self.u, "a-or-b", uuid.uuid4(), [{"skill": COMMAS, "correct": False, "choices": 0}])

    def test_rebuild_matches_what_live_updates_produced(self):
        self.history()
        live, live_ledger = rows(), ledger()
        call_command("knowledge_backfill", yes=True, stdout=StringIO())
        rebuilt = rows()
        self.assertEqual([r[:3] for r in rebuilt], [r[:3] for r in live])
        for a, b in zip(rebuilt, live):
            self.assertAlmostEqual(a[3], b[3], places=9)
        self.assertEqual(ledger(), live_ledger)  # the open sitting's autosave is still not counted

    def test_running_it_twice_gives_the_same_result(self):
        """Acceptance (LAUNCH_PLAN): running it twice gives the same result."""
        self.history()
        call_command("knowledge_backfill", yes=True, stdout=StringIO())
        first, first_ledger = rows(), ledger()
        call_command("knowledge_backfill", yes=True, stdout=StringIO())
        self.assertEqual(rows(), first)  # exact, not approximately
        self.assertEqual(ledger(), first_ledger)

    def test_it_replays_in_time_order_from_scratch(self):
        t = timezone.now()
        late = Answer.objects.create(user=self.u, question=self.quad, choice=0, correct=True, source="practice")
        early = Answer.objects.create(user=self.u, question=self.quad, choice=1, correct=False, source="practice")
        Answer.objects.filter(pk=late.pk).update(created_at=t)
        Answer.objects.filter(pk=early.pk).update(created_at=t - timedelta(hours=1))
        SkillKnowledge.objects.filter(user=self.u).update(p_known=0.99, n_obs=50)  # stale or corrupted state
        services.rebuild_user(self.u)
        row = SkillKnowledge.objects.get(user=self.u, skill=QUADRATICS)
        self.assertEqual(row.n_obs, 2)
        self.assertAlmostEqual(row.p_known, bkt.update(bkt.update(0.3, False, choices=4), True, choices=4), places=9)

    def test_new_parameters_apply_to_old_answers(self):
        Answer.objects.create(user=self.u, question=self.quad, choice=0, correct=True, source="practice")
        before = SkillKnowledge.objects.get(user=self.u, skill=QUADRATICS).p_known
        SkillParams.objects.update_or_create(skill=QUADRATICS, defaults={"p_init": 0.5, "p_learn": 0.1, "p_slip": 0.1,
                                                                         "p_guess": 0.2})
        services.rebuild_user(self.u)
        after = SkillKnowledge.objects.get(user=self.u, skill=QUADRATICS).p_known
        self.assertNotAlmostEqual(after, before, places=3)
        self.assertAlmostEqual(after, bkt.update(0.5, True, bkt.Params(0.5, 0.1, 0.1, 0.2), choices=4), places=9)

    def test_a_student_with_no_evidence_left_is_cleared(self):
        services.observe(self.u, FACTORING, True)  # a row with nothing behind it
        call_command("knowledge_backfill", yes=True, stdout=StringIO())
        self.assertEqual(rows(self.u), [])

    def test_only_the_named_students(self):
        self.history()
        SkillKnowledge.objects.filter(user=self.v).update(p_known=0.99)
        call_command("knowledge_backfill", yes=True, users=[self.u.pk], stdout=StringIO())
        self.assertTrue(all(r[3] == 0.99 for r in rows(self.v)))
        with self.assertRaises(CommandError):
            call_command("knowledge_backfill", yes=True, users=[999999], stdout=StringIO())

    def test_dry_run_writes_nothing_and_yes_is_required(self):
        self.history()
        live, live_ledger = rows(), ledger()
        SkillKnowledge.objects.filter(user=self.u).update(p_known=0.5)
        stale = rows()
        out = StringIO()
        call_command("knowledge_backfill", dry_run=True, stdout=out)
        self.assertIn("Would replay 5 answers and 4 game events for 2 students", out.getvalue())
        self.assertEqual(rows(), stale)
        self.assertEqual(ledger(), live_ledger)
        self.assertFalse(JobRun.objects.filter(job="knowledge_backfill").exists())
        with self.assertRaises(CommandError):
            call_command("knowledge_backfill", stdout=StringIO())
        self.assertNotEqual(live, stale)

    def test_command_records_a_job_run(self):
        self.history()
        out = StringIO()
        call_command("knowledge_backfill", yes=True, triggered_by="test", stdout=out)
        self.assertIn("Replayed 5 answers and 4 game events for 2 students", out.getvalue())
        run = JobRun.objects.get(job="knowledge_backfill")
        self.assertTrue(run.ok and run.finished_at)
        self.assertEqual((run.sent, run.triggered_by), (2, "test"))

    def test_older_events_without_choices_replay_as_live_play_decides(self):
        """A null `choices` replays as game_choices(game, None), the value live play uses when a client sends none."""
        cases = {"a-or-b": 2, "beat-ace": 4, "percent-blitz": services.UPTO_DEFAULT_CHOICES}
        mapped = {g: frozenset({COMMAS}) for g in cases}
        with patch.object(content.FixtureProvider, "game_skills", mapped):
            content.clear_cache()
            for game, expected in cases.items():
                SkillEvent.objects.all().delete()
                SkillKnowledge.objects.all().delete()
                services.record_round(self.u, game, uuid.uuid4(), [{"skill": COMMAS, "correct": True}])
                live = SkillKnowledge.objects.get(user=self.u, skill=COMMAS).p_known
                SkillEvent.objects.update(choices=None)
                services.rebuild_user(self.u)
                got = SkillKnowledge.objects.get(user=self.u, skill=COMMAS).p_known
                self.assertAlmostEqual(got, live, places=9, msg=game)  # backfill matches live play
                self.assertAlmostEqual(got, min(bkt.update(0.3, True, choices=expected, weight=services.GAME_WEIGHT),
                                                services.GAME_CEILING), places=9, msg=game)
        content.clear_cache()

    def test_only_student_accounts_are_rebuilt(self):
        parent = user("parent@example.com", role="parent")
        services.observe(parent, FACTORING, True)
        services.observe(self.u, FACTORING, True)
        out = StringIO()
        call_command("knowledge_backfill", yes=True, stdout=out)
        self.assertIn("for 1 students", out.getvalue())
        self.assertEqual(len(rows(parent)), 1)  # left alone
        self.assertEqual(rows(self.u), [])  # rebuilt from nothing
        with self.assertRaises(CommandError):
            call_command("knowledge_backfill", yes=True, users=[parent.pk], stdout=StringIO())

    def test_help_says_the_lock_pauses_that_students_writes(self):
        from knowledge.management.commands.knowledge_backfill import Command

        self.assertIn("pauses that student's knowledge writes", Command.help)
