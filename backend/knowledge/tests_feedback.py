"""Content feedback: weekly item and lesson stats, review flags, the command and the ops view."""
import csv
import tempfile
from datetime import timedelta
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning.models import Answer, LessonProgress
from ops.models import JobRun
from ops.tests import PW, make_admin

from . import content, feedback
from .models import ContentReport
from .tests import question, user
from .tests_recommend import DEP, map_lesson

_SOURCE = content.SOURCE
MISKEYED = "a01-m-01"
NORMAL = [f"a01-m-{n:02d}" for n in range(2, 12)]
DEP_QUESTIONS = ("a01-m-04", "a01-m-36", "a02-m-12", "a04-m-07")


def setUpModule():
    content.SOURCE = "fixtures"
    content.clear_cache()


def tearDownModule():
    content.SOURCE = _SOURCE
    content.clear_cache()


def give(u, q, choice, seconds=60, source="practice"):
    return Answer.objects.create(user=u, question=q, choice=choice, correct=choice == q.answer, source=source,
                                 time_ms=int(seconds * 1000))


def seed_class():
    """30 students: 10 strong, 10 middling, 10 weak, on 10 sound questions and one mis-keyed one.

    The mis-keyed question's stored key is choice 0, but its real answer is choice 1: strong students pick
    1 (and are marked wrong), weak students are spread out."""
    qs = {slug: question(slug) for slug in [MISKEYED, *NORMAL]}
    for q in qs.values():
        q.answer = 0
        q.save(update_fields=["answer"])
    students = [user(f"s{i}@example.com") for i in range(30)]
    with patch("knowledge.signals.apply_answer"):
        for i, u in enumerate(students):
            band = i // 10  # 0 strong, 1 middling, 2 weak
            for j, slug in enumerate(NORMAL):
                right = band == 0 or (band == 1 and j < 7) or (band == 2 and j < 3)
                give(u, qs[slug], 0 if right else 1 + (i + j) % 3)  # wrong picks spread over 1-3
            mk = 1 if band == 0 else (1 if i % 2 else 0) if band == 1 else [0, 0, 0, 0, 1, 1, 1, 2, 3, 2][i - 20]
            give(u, qs[MISKEYED], mk)
    return qs, students


class ItemFlagTests(TestCase):
    def test_miskeyed_question_is_flagged(self):
        """Acceptance (LAUNCH_PLAN section 4): seeded data with a mis-keyed question gets that question flagged."""
        seed_class()
        report = feedback.run()
        rows = {r["question_slug"]: r for r in report.items}
        mk = rows[MISKEYED]
        self.assertIn("wrong_choice_beats_key", mk["flags"])
        self.assertIn("strong_miss_more", mk["flags"])
        self.assertNotIn("everyone_misses", mk["flags"])  # 9 of 30 right: weak, but not below 20%
        self.assertEqual((mk["answers"], mk["correct"], mk["key"], mk["top_wrong_choice"]), (30, 9, 0, 1))
        self.assertEqual((mk["strong_share"], mk["weak_share"]), (0.0, 0.4))
        self.assertEqual(mk["choice_counts"], "0:9;1:18;2:2;3:1")
        self.assertEqual(mk["median_seconds"], 60.0)
        self.assertEqual(report.items[0]["question_slug"], MISKEYED)  # flagged rows first
        self.assertEqual([r["question_slug"] for r in report.items if r["flags"]], [MISKEYED])
        self.assertEqual(report.flagged_items, 1)

    def test_everyone_misses(self):
        q = question(MISKEYED)
        with patch("knowledge.signals.apply_answer"):
            for i in range(25):
                give(user(f"m{i}@example.com"), q, 0 if i < 3 else 1 + i % 3)
        row = feedback.run().items[0]
        self.assertEqual(row["share_correct"], 0.12)
        self.assertIn("everyone_misses", row["flags"])

    def test_too_few_answers_flag_nothing(self):
        q = question(MISKEYED)
        with patch("knowledge.signals.apply_answer"):
            for i in range(feedback.MIN_ANSWERS - 1):
                give(user(f"f{i}@example.com"), q, 1)
        self.assertEqual(feedback.run().items[0]["flags"], "")

    def test_only_first_answers_in_the_window_count(self):
        q = question(MISKEYED)
        u = user("r@example.com")
        with patch("knowledge.signals.apply_answer"):
            give(u, q, 1)
            give(u, q, q.answer)  # a retry
            old = give(user("old@example.com"), q, q.answer)
        Answer.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=8))
        row = feedback.run().items[0]
        self.assertEqual((row["answers"], row["correct"]), (1, 0))

    def test_trap_picks_and_blanks(self):
        q = question(MISKEYED)
        q.distractors = {"1": "SIGN_FLIP"}
        q.save(update_fields=["distractors"])
        with patch("knowledge.signals.apply_answer"):
            for i in range(3):
                give(user(f"t{i}@example.com"), q, 1)
            Answer.objects.create(user=user("b@example.com"), question=q, choice=None, correct=False, source="practice")
        row = feedback.run().items[0]
        self.assertEqual((row["trap_picks"], row["blanks"], row["answers"]), ("SIGN_FLIP:3", 1, 3))

    def test_every_empty_response_counts_as_blank(self):
        from django.db.models import JSONField, Value

        q = question(MISKEYED)
        with patch("knowledge.signals.apply_answer"):
            give(user("g@example.com"), q, q.answer)
            for i, resp in enumerate(["", 0, False, {}, [], None, "json-null", {"pairs": [[0, 1]]}]):
                a = Answer.objects.create(user=user(f"e{i}@example.com"), question=q, choice=None, correct=False,
                                          source="practice", response=None if resp == "json-null" else resp)
                if resp == "json-null":
                    Answer.objects.filter(pk=a.pk).update(response=Value(None, JSONField()))
        row = feedback.run().items[0]
        # Seven empty shapes are blanks; the real structured response and the choice are answers.
        self.assertEqual((row["blanks"], row["answers"]), (7, 2))


class LessonFlagTests(TestCase):
    def test_completers_who_still_score_low_flag_the_lesson(self):
        les = map_lesson(DEP)
        qs = [question(s) for s in DEP_QUESTIONS]
        with patch("knowledge.signals.apply_answer"):
            for i in range(6):
                u = user(f"l{i}@example.com")
                LessonProgress.objects.create(user=u, lesson=les, completed_at=timezone.now() - timedelta(days=1))
                for j, q in enumerate(qs):
                    give(u, q, q.answer if j == 0 else (q.answer + 1) % 4)
        row = feedback.run().lessons[0]
        self.assertEqual((row["lesson_slug"], row["completers"], row["answers_after"]), (les.slug, 6, 24))
        self.assertEqual(row["share_correct_after"], 0.25)
        self.assertEqual(row["flags"], "lesson_needs_work")
        self.assertIn(DEP, row["skill_ids"])

    def test_answers_before_completing_do_not_count(self):
        les = map_lesson(DEP)
        q = question(DEP_QUESTIONS[0])
        u = user("early@example.com")
        with patch("knowledge.signals.apply_answer"):
            give(u, q, (q.answer + 1) % 4)
        LessonProgress.objects.create(user=u, lesson=les, completed_at=timezone.now() + timedelta(minutes=1))
        self.assertEqual(feedback.run().lessons, [])


class CommandAndViewTests(TestCase):
    def test_command_writes_csvs_and_a_report_and_a_job_run(self):
        seed_class()
        with tempfile.TemporaryDirectory() as tmp:
            out = StringIO()
            call_command("knowledge_item_stats", out=tmp, stdout=out, triggered_by="test")
            self.assertIn("11 questions, 1 flagged", out.getvalue())
            with (Path(tmp) / "item-stats.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(list(rows[0]), feedback.ITEM_COLUMNS)
            self.assertEqual(rows[0]["question_slug"], MISKEYED)
            self.assertTrue((Path(tmp) / "lesson-stats.csv").is_file())
        self.assertEqual(ContentReport.objects.count(), 1)
        run = JobRun.objects.get(job="knowledge_item_stats")
        self.assertTrue(run.ok and run.finished_at)
        self.assertEqual(run.triggered_by, "test")

    def test_no_csv_without_out(self):
        seed_class()
        with patch.object(feedback, "write_csv") as write:
            out = StringIO()
            call_command("knowledge_item_stats", stdout=out)
        write.assert_not_called()  # nothing written to disk at runtime; the DB has the report
        self.assertNotIn("CSVs in", out.getvalue())
        self.assertEqual(ContentReport.objects.count(), 1)

    def test_keeps_the_newest_twelve_reports(self):
        now = timezone.now()
        for k in range(feedback.KEEP_REPORTS + 2):
            feedback.run(now=now + timedelta(minutes=k))
        self.assertEqual(ContentReport.objects.count(), feedback.KEEP_REPORTS)
        oldest = ContentReport.objects.order_by("created_at").first()
        self.assertEqual(oldest.window_end, now + timedelta(minutes=2))  # the first two runs were pruned

    def test_csv_cells_cannot_run_as_formulas(self):
        rows = [{"question_slug": v, "answers": n} for v, n in
                (("=HYPERLINK(1)", 1), ("+1", 2), ("-2", 3), ("@SUM(A1)", 4), ("plain", -5))]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.csv"
            feedback.write_csv(rows, ["question_slug", "answers"], path)
            with path.open() as f:
                got = [(r["question_slug"], r["answers"]) for r in csv.DictReader(f)]
        self.assertEqual(got, [("'=HYPERLINK(1)", "1"), ("'+1", "2"), ("'-2", "3"), ("'@SUM(A1)", "4"), ("plain", "-5")])

    def test_answers_are_read_as_values_with_one_question_per_id(self):
        seed_class()
        start, end = timezone.now() - timedelta(days=7), timezone.now() + timedelta(minutes=1)
        with self.assertNumQueries(2):  # the answers, then their questions in one batch
            rows = feedback._first_answers(start, end)
        self.assertGreater(len(rows), 100)
        by_q = {}
        for r in rows:
            self.assertIs(by_q.setdefault(r.question_id, r.question), r.question)  # shared, not one per answer
        self.assertFalse(any(isinstance(r, Answer) for r in rows))

    def test_ops_view_for_admins_only(self):
        seed_class()
        call_command("knowledge_item_stats", stdout=StringIO())
        self.client.force_login(user("stu@example.com"))
        self.assertEqual(self.client.get("/api/knowledge/ops/item-stats/").status_code, 403)
        self.client.logout()
        admin = make_admin(require_2fa=False)
        r = self.client.post("/api/ops/auth/login/", {"email": admin.user.email, "password": PW},
                             content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)
        body = self.client.get("/api/knowledge/ops/item-stats/?flagged=1").json()
        self.assertEqual((body["report"]["questions"], body["report"]["flagged_items"]), (11, 1))
        self.assertEqual([r["question_slug"] for r in body["items"]], [MISKEYED])
        res = self.client.get("/api/knowledge/ops/item-stats/?download=items")
        self.assertEqual(res["Content-Type"], "text/csv")
        self.assertTrue(res.content.decode().startswith(",".join(feedback.ITEM_COLUMNS)))

    def test_no_report_yet(self):
        admin = make_admin(require_2fa=False)
        self.client.post("/api/ops/auth/login/", {"email": admin.user.email, "password": PW},
                         content_type="application/json")
        self.assertEqual(self.client.get("/api/knowledge/ops/item-stats/").json(), {"report": None})
