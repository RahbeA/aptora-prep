"""F6: indexes on hot tables, one diagnostic Answer per question, IsStudent refuses profile-less users."""
import threading
from unittest import skipUnless
from unittest.mock import patch

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, close_old_connections, connection, transaction
from django.db.models.query import QuerySet
from django.test import Client, TestCase, TransactionTestCase
from django.utils import timezone

from accounts.models import Profile
from family.models import ParentLink
from learning.models import Answer, Attempt, Exam, Question

User = get_user_model()
POSTGRES = connection.vendor == "postgresql"


def make_user(email, role="student"):
    u = User.objects.create_user(username=email, email=email, password="pw-123456789")
    if role:
        Profile.objects.create(user=u, role=role, email_verified=True)
    return u


class IsStudentTests(TestCase):
    def get(self, user, url):
        c = Client()
        c.force_login(user)
        return c.get(url, secure=True).status_code

    def test_profile_less_user_is_refused(self):
        admin = make_user("ops-admin@example.com", role=None)
        self.assertEqual(self.get(admin, "/api/learning/summary/"), 403)
        self.assertEqual(self.get(admin, "/api/family/parents/"), 403)
        self.assertEqual(self.get(admin, "/api/knowledge/state/"), 403)

    def test_parent_is_refused_and_student_allowed(self):
        self.assertEqual(self.get(make_user("p@example.com", "parent"), "/api/learning/summary/"), 403)
        self.assertEqual(self.get(make_user("s@example.com"), "/api/learning/summary/"), 200)
        self.assertEqual(self.get(make_user("s2@example.com"), "/api/family/parents/"), 200)


def _question():
    from learning.management.commands.load_content import load_content

    load_content()
    return Question.objects.order_by("pk").first()


def _attempt(user):
    return Attempt.objects.create(user=user, exam=Exam.SAT, time_limit=60, time_left=60)


class DiagnosticAnswerUniqueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.q = _question()

    def test_second_diagnostic_row_for_same_question_is_rejected(self):
        u = make_user("dx@example.com")
        a = _attempt(u)
        Answer.objects.create(user=u, attempt=a, question=self.q, correct=False, source="diagnostic")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Answer.objects.create(user=u, attempt=a, question=self.q, correct=True, source="diagnostic")

    def test_practice_answers_and_other_attempts_are_unaffected(self):
        u = make_user("dx2@example.com")
        a, b = _attempt(u), _attempt(u)
        for _ in range(2):
            Answer.objects.create(user=u, question=self.q, correct=True, source="practice")
        Answer.objects.create(user=u, attempt=a, question=self.q, correct=True, source="diagnostic")
        Answer.objects.create(user=u, attempt=b, question=self.q, correct=True, source="diagnostic")
        self.assertEqual(Answer.objects.filter(user=u).count(), 4)

    def test_dedupe_keeps_the_latest_row(self):
        mod = __import__("learning.migrations.0018_f6_indexes_unique_dx_answers", fromlist=["x"])
        constraint = next(c for c in Answer._meta.constraints if c.name == "one_dx_answer_per_question")
        with connection.schema_editor() as se:  # rolled back with the test
            se.remove_constraint(Answer, constraint)
        u, other = make_user("dup@example.com"), make_user("other@example.com")
        a = _attempt(u)
        now = timezone.now()
        old = Answer.objects.create(user=u, attempt=a, question=self.q, choice=0, correct=False, source="diagnostic",
                                    created_at=now - timezone.timedelta(minutes=5))
        newest = Answer.objects.create(user=u, attempt=a, question=self.q, choice=2, correct=True, source="diagnostic",
                                       created_at=now)
        tie = Answer.objects.create(user=u, attempt=a, question=self.q, choice=1, correct=False, source="diagnostic",
                                    created_at=now - timezone.timedelta(minutes=1))
        keep_other = Answer.objects.create(user=other, attempt=_attempt(other), question=self.q, correct=True,
                                           source="diagnostic")
        practice = [Answer.objects.create(user=u, question=self.q, correct=True, source="practice") for _ in range(2)]
        from knowledge.models import AppliedAnswer

        ledger = AppliedAnswer.objects.create(answer=old)  # a removed duplicate was already applied to knowledge
        mod.dedupe_diagnostic_answers(apps, None)
        ledger.refresh_from_db()
        self.assertEqual(ledger.answer_id, newest.id)  # moved to the kept row, not cascaded away
        left = set(Answer.objects.values_list("id", flat=True))
        self.assertEqual(left, {newest.id, keep_other.id, *(p.id for p in practice)})
        self.assertNotIn(old.id, left)
        self.assertNotIn(tie.id, left)


@skipUnless(POSTGRES, "Postgres indexes")
class IndexTests(TestCase):
    EXPECTED = {
        "learning_answer": {"answer_user_created_idx", "answer_user_question_idx", "one_dx_answer_per_question"},
        "learning_gameround": {"gameround_user_game_idx", "gameround_user_created_idx"},
        "learning_practicesession": {"practice_user_mode_start_idx"},
        "learning_attempt": {"attempt_user_kind_status_idx"},
        "family_parentlink": {"parentlink_email_upper_idx"},
        "auth_user": {"auth_user_email_upper_idx", "auth_user_username_upper_idx"},
    }

    def test_indexes_exist(self):
        with connection.cursor() as cur:
            for table, names in self.EXPECTED.items():
                have = set(connection.introspection.get_constraints(cur, table))
                self.assertEqual(names - have, set(), table)
            # The single-column user_id index on answers is gone: both composite indexes start with user_id.
            singles = [n for n, c in connection.introspection.get_constraints(cur, "learning_answer").items()
                       if c["index"] and c["columns"] == ["user_id"]]
            self.assertEqual(singles, [])

    def plan(self, qs):
        with connection.cursor() as cur:
            cur.execute("SET LOCAL enable_seqscan = off")
            sql, params = qs.query.sql_with_params()
            cur.execute("EXPLAIN " + sql, params)
            return "\n".join(r[0] for r in cur.fetchall())

    def test_iexact_lookups_use_the_upper_indexes(self):
        """Django turns __iexact into UPPER(col::text) = UPPER(%s) on Postgres; these indexes match it."""
        self.assertIn("auth_user_email_upper_idx", self.plan(User.objects.filter(email__iexact="A@b.com")))
        self.assertIn("auth_user_username_upper_idx", self.plan(User.objects.filter(username__iexact="A@b.com")))
        self.assertIn("parentlink_email_upper_idx", self.plan(ParentLink.objects.filter(email__iexact="A@b.com")))


@skipUnless(POSTGRES, "row locks and real concurrency need Postgres")
class ConcurrentActDxAnswerTests(TransactionTestCase):
    """Two PUT …/answer/ calls for the same question at the same moment leave exactly one Answer row."""

    def setUp(self):
        from learning.management.commands.load_content import load_content

        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)
        self.user = make_user("race@example.com")
        c = Client()
        c.force_login(self.user)
        c.post("/api/learning/profile/", {"exam": "act", "target_score": 28, "finish": True},
               content_type="application/json", secure=True)
        self.pk = c.post("/api/learning/act-diagnostic/start/", {}, content_type="application/json", secure=True).json()["id"]
        self.q = c.get(f"/api/learning/act-diagnostic/{self.pk}/", secure=True).json()["questions"][0]["id"]
        # Open the module first so both racing requests take the same path.
        c.put(f"/api/learning/act-diagnostic/{self.pk}/answer/",
              {"question": self.q, "choice": 0, "guessed": False, "flagged": False, "time_ms": 1},
              content_type="application/json", secure=True)
        Answer.objects.filter(attempt_id=self.pk).delete()

    def put(self, choice, codes):
        c = Client()
        c.force_login(self.user)
        try:
            r = c.put(f"/api/learning/act-diagnostic/{self.pk}/answer/",
                      {"question": self.q, "choice": choice, "guessed": False, "flagged": False, "time_ms": 5},
                      content_type="application/json", secure=True)
            codes.append(r.status_code)
        finally:
            close_old_connections()
            connection.close()

    def test_two_simultaneous_saves_leave_one_row(self):
        """End to end, whatever the view serializes on (T1 locks the attempt row): one row, either choice."""
        codes = []
        threads = [threading.Thread(target=self.put, args=(n, codes)) for n in (1, 2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(codes), [200, 200])
        rows = Answer.objects.filter(attempt_id=self.pk, question_id=self.q)
        self.assertEqual(rows.count(), 1)
        self.assertIn(rows.get().choice, (1, 2))

    def test_racing_creates_hit_the_constraint_not_a_duplicate(self):
        """The worst case below any view lock: two writers both look for the row, both miss, both insert.
        The unique constraint makes the second insert fail, and update_or_create falls back to updating."""
        from learning.models import Attempt, Question

        attempt, question = Attempt.objects.get(pk=self.pk), Question.objects.get(pk=self.q)
        barrier = threading.Barrier(2, timeout=10)
        real_get = QuerySet.get
        racing = set()

        def get(qs, *args, **kwargs):
            try:
                return real_get(qs, *args, **kwargs)
            except qs.model.DoesNotExist:
                if qs.model is Answer and threading.get_ident() in racing:
                    racing.discard(threading.get_ident())
                    barrier.wait()  # both have missed before either inserts
                raise

        errors = []

        def save(choice):
            racing.add(threading.get_ident())
            try:
                Answer.objects.update_or_create(
                    user=self.user, attempt=attempt, question=question,
                    defaults={"choice": choice, "guessed": False, "time_ms": 5, "correct": False,
                              "source": Answer.Source.DIAGNOSTIC})
            except Exception as e:  # pragma: no cover - reported below
                errors.append(e)
            finally:
                connection.close()

        with patch.object(QuerySet, "get", get):
            threads = [threading.Thread(target=save, args=(n,)) for n in (1, 2)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(errors, [])
        rows = Answer.objects.filter(attempt_id=self.pk, question_id=self.q)
        self.assertEqual(rows.count(), 1)
        self.assertIn(rows.get().choice, (1, 2))


@skipUnless(POSTGRES, "INVALID indexes are a Postgres state")
class RetrySafeIndexTests(TransactionTestCase):
    """A failed CREATE INDEX CONCURRENTLY leaves an INVALID index; rerunning must rebuild it, not accept it."""

    def test_invalid_unique_index_is_dropped_and_rebuilt(self):
        from config.migration_ops import create_index_concurrently, index_state

        name = "one_dx_answer_per_question"
        constraint = next(c for c in Answer._meta.constraints if c.name == name)
        with connection.cursor() as cur:
            cur.execute("SELECT rolsuper FROM pg_roles WHERE rolname = current_user")
            if not cur.fetchone()[0]:
                self.skipTest("marking an index invalid needs a superuser (true in CI and local Docker)")
            cur.execute("UPDATE pg_index SET indisvalid = false WHERE indexrelid = %s::regclass", [name])
        with connection.schema_editor(atomic=False) as se:
            self.assertIs(index_state(se, name), False)
            create_index_concurrently(se, name, str(constraint.create_sql(Answer, se)))
            self.assertIs(index_state(se, name), True)
            # Running it again with a valid index is a no-op.
            create_index_concurrently(se, name, str(constraint.create_sql(Answer, se)))
            self.assertIs(index_state(se, name), True)
