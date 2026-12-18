"""F6 (#38) under concurrency: the one-diagnostic-answer-per-question constraint and the graders' locks.

Postgres, real threads (TransactionTestCase). Each client is its own connection, as two browser tabs would be."""
import threading

from django.core.management import call_command
from django.db import connection
from django.test import Client, TransactionTestCase

from learning.models import Answer, Attempt, Question
from learning.tests import _sit_sat_dx, load_content, make_user, sat_student


def at_once(n, fn):
    """Run fn(i) in n threads released together; returns their results (or exception type names)."""
    start, out = threading.Barrier(n), [None] * n

    def run(i):
        try:
            start.wait()
            out[i] = fn(i)
        except Exception as e:  # noqa: BLE001
            out[i] = type(e).__name__
        finally:
            connection.close()

    threads = [threading.Thread(target=run, args=(i,)) for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return out


class ConcurrentDiagnosticTests(TransactionTestCase):
    def setUp(self):
        load_content()
        self.user = sat_student(make_user("f6@example.com"))

    def client_for(self):
        c = Client()
        c.force_login(self.user)
        return c

    def test_concurrent_act_dx_saves_of_one_question_leave_one_row(self):
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)
        c = self.client_for()
        c.post("/api/learning/profile/", {"exam": "act", "target_score": 28, "finish": True}, content_type="application/json")
        pk = c.post("/api/learning/act-diagnostic/start/", {}, content_type="application/json").json()["id"]
        state = c.get(f"/api/learning/act-diagnostic/{pk}/").json()
        q = state["questions"][0]["id"]
        n = len(Question.objects.get(pk=q).choices)

        def save(i):
            return self.client_for().put(f"/api/learning/act-diagnostic/{pk}/answer/",
                                         {"question": q, "choice": i % n, "guessed": False, "flagged": False, "time_ms": 1000},
                                         content_type="application/json").status_code

        codes = at_once(6, save)
        self.assertEqual(codes, [200] * 6)
        rows = Answer.objects.filter(user=self.user, attempt_id=pk, question_id=q, source="diagnostic")
        self.assertEqual(rows.count(), 1)
        self.assertIn(rows.get().choice, range(n))

    def test_concurrent_sat_dx_submits_grade_once(self):
        c = self.client_for()
        pk = _sit_sat_dx(c, fill="right", stop_after=["RW1", "RW2H", "M1"])  # everything but the last module
        attempt = Attempt.objects.get(pk=pk)
        self.assertNotEqual(attempt.status, Attempt.Status.SUBMITTED)
        state = c.get(f"/api/learning/attempts/{pk}/").json()
        answers = {str(q["id"]): Question.objects.get(pk=q["id"]).answer if not q.get("spr") else "1" for q in state["questions"]}
        c.post(f"/api/learning/attempts/{pk}/save/", {"answers": answers, "begin": True}, content_type="application/json")

        codes = at_once(4, lambda i: self.client_for().post(f"/api/learning/attempts/{pk}/submit/", {},
                                                             content_type="application/json").status_code)
        self.assertNotIn(500, codes)
        self.assertNotIn("IntegrityError", codes)
        self.assertIn(200, codes)
        attempt.refresh_from_db()
        self.assertEqual(attempt.status, Attempt.Status.SUBMITTED)
        rows = Answer.objects.filter(user=self.user, attempt_id=pk, source="diagnostic")
        per_q = rows.values_list("question_id", flat=True)
        self.assertEqual(len(per_q), len(set(per_q)))  # one row per question, however many submits raced
        self.assertEqual(len(set(per_q)), len(attempt.question_ids))
