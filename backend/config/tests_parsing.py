"""A3: numbers typed by people are read as ASCII digits only.

`str.isdigit()` is True for characters like '²' that `int()` can't read, and `int()` refuses strings over
4300 digits, so `if s.isdigit(): int(s)` could turn odd input into a 500. Each site now uses
`config.parsing.ascii_int`.
"""
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from rest_framework.exceptions import ValidationError

from config.parsing import ascii_int
from learning.models import Domain
from learning.tests import make_user, sat_student
from ops.models import AuditEvent
from ops.tests import Base, load_content

User = get_user_model()
ODD = ["²", "٣", "1²", "１２", "9" * 5000]  # superscript, Arabic-Indic, mixed, full-width, too many digits for int()


class AsciiIntTests(SimpleTestCase):
    def test_reads_ascii_digits(self):
        for raw, want in (("0", 0), ("7", 7), ("0042", 42), (" 12 ", 12), (12, 12), ("9" * 18, 10**18 - 1)):
            self.assertEqual(ascii_int(raw), want, raw)

    def test_everything_else_is_none(self):
        for raw in ODD + ["", " ", "-1", "+1", "1.0", "1e3", "1 2", "0x10", "abc", None, True, False, 1.5, -3, [1], {"a": 1}]:
            self.assertIsNone(ascii_int(raw), repr(raw)[:30])

    def test_max_digits(self):
        self.assertIsNone(ascii_int("9" * 19))
        self.assertEqual(ascii_int("123", max_digits=3), 123)
        self.assertIsNone(ascii_int("1234", max_digits=3))


class PracticeFinishTests(TestCase):
    """learning/views.py SessionFinishView: `elapsed`."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        from learning.services import get_profile

        self.user = make_user("a3@example.com")
        self.client.force_login(self.user)
        p = get_profile(self.user)
        p.onboarded = True
        p.save()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def session(self):
        return self.post("/api/learning/practice/sessions/", mode="skill", skill="sat-systems", length=5).json()["id"]

    def test_odd_elapsed_is_read_as_zero_not_a_500(self):
        for raw in ODD:
            r = self.post(f"/api/learning/practice/sessions/{self.session()}/finish/", elapsed=raw)
            self.assertEqual(r.status_code, 200, raw[:10])

    def test_plain_elapsed_still_counts(self):
        for raw in (10, "10"):
            r = self.post(f"/api/learning/practice/sessions/{self.session()}/finish/", elapsed=raw)
            self.assertEqual(r.status_code, 200)


class OpsSearchTests(Base):
    """ops/views.py GlobalSearchView, ops/admin_views.py audit search, ops/control_views.py UserSearchView."""

    def setUp(self):
        super().setUp()
        self.sign_in()
        self.student = make_user("findme@example.com")
        AuditEvent.objects.create(action="test.thing", target_id=str(self.student.pk), target_label="x")

    def test_odd_digits_are_no_match_not_a_500(self):
        for raw in ODD + ["²²"]:
            for url in ("/api/ops/search/", "/api/ops/audit/", "/api/ops/control/users/"):
                r = self.client.get(url, {"q": raw})
                self.assertEqual(r.status_code, 200, (url, raw[:10]))

    def test_an_id_still_finds_the_user_and_the_audit_entry(self):
        pk = str(self.student.pk)
        users = self.client.get("/api/ops/control/users/", {"q": pk}).json()["users"]
        self.assertIn(self.student.pk, [u["id"] for u in users])
        event = AuditEvent.objects.get(action="test.thing")
        body = self.client.get("/api/ops/audit/", {"q": str(event.pk)}).json()
        self.assertIn(event.pk, [e["id"] for e in body["items"]])
        if len(pk) >= 2:
            found = self.client.get("/api/ops/search/", {"q": pk}).json()["results"]
            self.assertTrue(any(x.get("type") == "user" for x in found))


class DomainWeightTests(TestCase):
    """ops/content.py validate() and apply() for a unit's weight."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_odd_weight_is_a_validation_error_not_a_500(self):
        from ops import content

        d = Domain.objects.filter(code__isnull=True).first()
        for raw in ODD + ["101", "-1", "1.5"]:
            errs = content.validate("domain", {"name": "Unit", "weight": raw}, key=d.slug)
            self.assertIn("Weight must be 0–100.", errs, raw[:10])
        for raw in ("0", "100", 55, None, ""):
            self.assertNotIn("Weight must be 0–100.", content.validate("domain", {"name": "Unit", "weight": raw}, key=d.slug), raw)

    def test_apply_reads_only_ascii_weights(self):
        from ops import content

        d = Domain.objects.filter(code__isnull=True).first()
        content.apply("domain", d.slug, {"name": d.name, "weight": "²"})
        d.refresh_from_db()
        self.assertIsNone(d.weight)
        content.apply("domain", d.slug, {"name": d.name, "weight": "40"})
        d.refresh_from_db()
        self.assertEqual(d.weight, 40)


class SslRedirectFlagTests(SimpleTestCase):
    def test_yes_values_turn_the_redirect_on_in_any_case(self):
        from config.security import production_settings

        for v in ("1", "true", "TRUE", "True", "yes", "YES", " yes "):
            self.assertTrue(production_settings({"SECURE_SSL_REDIRECT": v})["SECURE_SSL_REDIRECT"], v)
        self.assertTrue(production_settings({})["SECURE_SSL_REDIRECT"])  # on unless set

    def test_only_known_no_values_turn_it_off(self):
        from config.security import production_settings

        for v in ("0", "false", "No", "off", " OFF "):
            with self.assertNoLogs("config.security", "WARNING"):
                self.assertFalse(production_settings({"SECURE_SSL_REDIRECT": v})["SECURE_SSL_REDIRECT"], v)

    def test_unknown_values_fail_closed_and_warn(self):
        from config.security import production_settings

        for v in ("2", "ture", "nope", "disabled"):
            with self.assertLogs("config.security", "WARNING") as logs:
                self.assertTrue(production_settings({"SECURE_SSL_REDIRECT": v})["SECURE_SSL_REDIRECT"], v)
            self.assertIn("SECURE_SSL_REDIRECT", logs.output[0])

    def test_empty_or_unset_keeps_the_default(self):
        from config.security import env_flag

        for env in ({}, {"X": ""}, {"X": "  "}):
            with self.assertNoLogs("config.security", "WARNING"):
                self.assertTrue(env_flag(env, "X"))
                self.assertFalse(env_flag(env, "X", default="0"))


class Round2SiteTests(TestCase):
    """#80 review: the rest of the isdigit sites, and one ASCII rule for typed integers."""

    def test_ascii_integer_field(self):
        from config.parsing import AsciiIntegerField

        f = AsciiIntegerField(min_value=0)
        self.assertEqual([f.run_validation(v) for v in (5, "5", " 7 ")], [5, 5, 7])
        for bad in ("٣", "²", "1²", "５", "3.5", "x"):
            with self.assertRaises(ValidationError, msg=bad):
                f.run_validation(bad)

    def test_totp_with_non_ascii_digits_is_just_wrong(self):
        from ops import totp

        secret = totp.new_secret()
        code = totp.now_code(secret)
        self.assertTrue(totp.verify(secret, code))
        arabic = code.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
        self.assertFalse(totp.verify(secret, arabic))  # was a TypeError from compare_digest
        self.assertFalse(totp.verify(secret, "²" * 6))

    def test_signup_birth_fields_and_email_code_are_ascii_only(self):
        from accounts.consent import BirthSerializer
        from accounts.serializers import CodeSerializer

        self.assertFalse(BirthSerializer(data={"birth_month": "٣", "birth_year": "2001"}).is_valid())
        self.assertFalse(BirthSerializer(data={"birth_month": "3", "birth_year": "٢٠٠١"}).is_valid())
        self.assertTrue(BirthSerializer(data={"birth_month": "3", "birth_year": "2001"}).is_valid())
        self.assertFalse(CodeSerializer(data={"code": "١٢٣٤٥٦"}).is_valid())
        self.assertTrue(CodeSerializer(data={"code": "123456"}).is_valid())

    def test_a_non_ascii_email_code_does_not_use_an_attempt(self):
        from accounts.models import Profile

        u = User.objects.create_user("c@example.com", "c@example.com", "Secret-pass-77")
        Profile.objects.create(user=u, role="student")
        self.client.force_login(u)
        self.client.post("/api/auth/verify/resend/", {}, content_type="application/json")
        latest = u.email_codes.first()
        self.assertIsNotNone(latest)
        r = self.client.post("/api/auth/verify/", {"code": "١٢٣٤٥٦"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        latest.refresh_from_db()
        self.assertEqual(latest.attempts, 0)

    def test_target_score_and_autosave_elapsed(self):
        from learning.views import ProfileSerializer, SaveSerializer

        # A SAT target (new profiles default to the ACT, 1-36).
        self.assertFalse(ProfileSerializer(data={"exam": "sat", "target_score": "١٤٠٠"}, partial=True).is_valid())
        self.assertTrue(ProfileSerializer(data={"exam": "sat", "target_score": "1400"}, partial=True).is_valid())
        self.assertFalse(SaveSerializer(data={"elapsed": "٣"}).is_valid())
        self.assertEqual(SaveSerializer(data={"elapsed": "3"}).is_valid() and 3, 3)


class AnswerKeyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_answer_keys_are_ascii_question_ids(self):
        from learning.models import Attempt

        u = sat_student(make_user("keys@example.com"))  # the SAT diagnostic
        self.client.force_login(u)
        a = self.client.post("/api/learning/diagnostic/start/", {}, content_type="application/json").json()["id"]
        self.client.post(f"/api/learning/attempts/{a}/save/", {"begin": True}, content_type="application/json")
        qid = self.client.get(f"/api/learning/attempts/{a}/").json()["questions"][0]["id"]
        arabic = str(qid).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
        r = self.client.post(f"/api/learning/attempts/{a}/save/", {"answers": {"²": 1, arabic: 2, f" {qid} ": 1}},
                             content_type="application/json")
        self.assertEqual(r.status_code, 200)  # was a 500 on "²"
        self.assertEqual(Attempt.objects.get(pk=a).answers, {str(qid): 1})  # stored under the plain ASCII id


class QuestionFeedbackKeyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_feedback_keys_are_ascii_choice_numbers(self):
        from learning.models import Question
        from ops import content

        q = Question.all_objects.filter(kind="mcq", skill__code__isnull=True).exclude(choices=[]).first()
        data = {"skill": q.skill.slug, "difficulty": q.difficulty, "prompt": q.prompt, "explanation": q.explanation,
                "choices": q.choices, "answer": 0, "type": "mcq",
                "choice_feedback": {"²": "odd", "٢": "arabic", "1": "plain", "0": "the answer itself"}}
        content.apply("question", q.slug, data)  # was a 500 on "²"
        q.refresh_from_db()
        self.assertEqual(q.choice_feedback, {"1": "plain"})


class Round3BoundsTests(TestCase):
    """#80 review round 3: typed numbers that used to 500 (bad digits, OverflowError, a smallint column)."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def test_audit_page_never_500s(self):
        from django.core.cache import cache

        from ops.tests import Base as OpsBase, make_admin

        cache.clear()
        ops = OpsBase()
        ops.client, ops.owner = self.client, make_admin()
        ops.sign_in()
        for page in ("²", "1e3", "3.5", "-2", "0", "9" * 30, "٣", ""):
            r = self.client.get("/api/ops/audit/", {"page": page})
            self.assertEqual(r.status_code, 200, page)

    def test_analytics_days_is_bounded(self):
        from ops.analytics import window

        for days in ("1" + "0" * 20, "-5", "x", "²"):
            start, end = window({"days": days})
            self.assertLessEqual(start, end)
        start, end = window({"days": "99999"})
        self.assertEqual((end - start).days, 3659)

    def test_game_round_numbers(self):
        from learning.content.games import GAMES
        from learning.progress import record_round

        user = make_user("g@example.com")
        slug = GAMES[0][0]
        for bad in (-5, "-5", "²", 10**20, "1e3", None):
            record_round(user, slug, {"answered": bad, "correct": bad, "score": bad, "best_streak": bad})

    def test_lesson_minutes_over_600_are_refused(self):
        from learning.models import Lesson
        from ops import content

        lesson = Lesson.all_objects.select_related("chapter").first()
        data = {"chapter": lesson.chapter.slug if hasattr(lesson.chapter, "slug") else lesson.chapter_id,
                "title": lesson.title, "steps": lesson.steps, "skills": [], "minutes": 99999}
        with self.assertRaisesMessage(ValueError, "600 or less"):
            content.apply("lesson", lesson.slug, data)

    def test_duplicate_feedback_keys_are_refused(self):
        from learning.models import Question
        from ops import content

        q = Question.all_objects.filter(kind="mcq", skill__code__isnull=True).exclude(choices=[]).first()
        data = {"skill": q.skill.slug, "difficulty": q.difficulty, "prompt": q.prompt, "explanation": q.explanation,
                "choices": q.choices, "answer": 0, "type": "mcq", "choice_feedback": {"1": "a", "01": "b"}}
        with self.assertRaisesMessage(ValueError, "only one feedback"):
            content.apply("question", q.slug, data)

    def test_learning_serializers_refuse_huge_and_non_ascii_numbers(self):
        from learning import views

        s = views.ActDxAnswerSerializer(data={"question": 1, "time_ms": 10**20})
        self.assertFalse(s.is_valid())
        self.assertIn("time_ms", s.errors)
        for bad in ({"question": "٣"}, {"question": 2**40}, {"question": 1, "choice": "²"}):
            self.assertFalse(views.ActDxAnswerSerializer(data=bad).is_valid(), bad)


class Round4HttpTests(TestCase):
    """#80 round 4: the content checks over HTTP, the flag rollout and the remaining typed numbers."""

    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        from django.core.cache import cache

        from ops.tests import Base as OpsBase, make_admin

        cache.clear()
        ops = OpsBase()
        ops.client, ops.owner = self.client, make_admin()
        ops.sign_in()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def publish(self, kind, key, **changes):
        live = self.client.get(f"/api/ops/content/{kind}/{key}/").json()["live"]
        self.post(f"/api/ops/content/{kind}/{key}/", data=dict(live, **changes))
        return self.post(f"/api/ops/content/{kind}/{key}/publish/", note="x")

    def test_lesson_minutes_over_600_is_a_400(self):
        from learning.models import Lesson

        lesson = Lesson.all_objects.filter(status=Lesson.Status.PUBLISHED).first()
        r = self.publish("lesson", lesson.slug, minutes=99999)
        self.assertEqual(r.status_code, 400)
        self.assertIn("600 or less", " ".join(r.json()["errors"]))

    def test_duplicate_feedback_keys_are_a_400(self):
        from learning.models import Question

        q = Question.all_objects.filter(kind="mcq", skill__code__isnull=True).exclude(choices=[]).first()
        r = self.publish("question", q.slug, choice_feedback={"1": "a", "01": "b"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("only one feedback", " ".join(r.json()["errors"]))

    def test_flag_rollout(self):
        import json

        from ops.models import FeatureFlag

        f = FeatureFlag.objects.create(key="lane3-test")
        for bad in ("1e400", "٣", "101", "-1", "x", "1" + "0" * 400):
            r = self.post("/api/ops/control/flags/", id=f.pk, rollout=bad, reason="test")
            self.assertEqual(r.status_code, 400, bad)
        # A JSON number too big for a float (1e400 parses as inf in Python's json).
        body = json.dumps({"id": f.pk, "rollout": 0, "reason": "test"}).replace('"rollout": 0', '"rollout": 1e400')
        r = self.client.post("/api/ops/control/flags/", body, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        r = self.post("/api/ops/control/flags/", id=f.pk, rollout="40", reason="test")
        self.assertEqual(r.status_code, 200)
        f.refresh_from_db()
        self.assertEqual(f.rollout, 40)

    def test_ssl_on_is_a_known_yes(self):
        from config.security import production_settings

        with self.assertNoLogs("config.security", "WARNING"):
            self.assertTrue(production_settings({"SECURE_SSL_REDIRECT": "on"})["SECURE_SSL_REDIRECT"])

    def test_a_value_error_inside_apply_is_a_400_and_changes_nothing(self):
        """The publish guard itself: if apply() raises ValueError after validate() passed, the reply is a 400 and
        neither the lesson nor the version history changes."""
        from unittest import mock

        from learning.models import Lesson
        from ops.models import ContentVersion

        lesson = Lesson.all_objects.filter(status=Lesson.Status.PUBLISHED).first()
        versions = ContentVersion.objects.count()
        with mock.patch("ops.content.validate", return_value=[]):
            r = self.publish("lesson", lesson.slug, minutes=99999)
        self.assertEqual(r.status_code, 400)
        self.assertIn("600 or less", " ".join(r.json()["errors"]))
        self.assertEqual(ContentVersion.objects.count(), versions)
        minutes = lesson.minutes
        lesson.refresh_from_db()
        self.assertEqual(lesson.minutes, minutes)


class DaysParamTests(SimpleTestCase):
    """A typed `days` of 0 or below clamps to 1; it doesn't fall back to 30 like an unreadable value."""

    def test_signed_ascii_int(self):
        self.assertEqual([ascii_int(v, signed=True) for v in ("-5", "0", " 7 ", "-", "--1", "-٣", "1" * 19)],
                         [-5, 0, 7, None, None, None, None])
        self.assertIsNone(ascii_int("-5"))  # unsigned stays the default

    def test_ops_analytics_window(self):
        from datetime import timedelta

        from django.utils import timezone

        from ops.analytics import window

        today = timezone.localdate()
        for raw, span in (("0", 1), ("-5", 1), ("7", 7), ("99999", 3660), ("²", 30), ("abc", 30), (None, 30)):
            start, end = window({"days": raw} if raw is not None else {})
            self.assertEqual((end, (end - start).days + 1), (today, span), raw)
        self.assertEqual(window({"days": "1"})[0], today - timedelta(days=0))
