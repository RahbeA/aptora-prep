from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase

from accounts.models import Profile
from learning.content.sat_diagnostic import import_diagnostic as _load_sat_dx
from learning.management.commands.load_content import load_content as _load_content


def load_content():
    """Catalog plus the SAT diagnostic (SAT-DX1), which the SAT student flows need."""
    _load_content()
    _load_sat_dx()
from learning.models import GameItem, LessonProgress, Lesson, Question, StudyProfile, TutorConversation

from . import totp
from .models import AdminAccount, AuditEvent, JobRun

User = get_user_model()
PW = "Secret-pass-77"


def make_admin(email="owner@aptora.test", role="owner", require_2fa=True):
    u = User.objects.create_user(username=email, email=email, password=PW, first_name="Ada")
    return AdminAccount.objects.create(user=u, role=role, require_2fa=require_2fa)


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        cache.clear()
        self.owner = make_admin()

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def sign_in(self, admin=None, with_2fa=True):
        admin = admin or self.owner
        if with_2fa and not admin.totp_enabled:
            admin.totp_secret, admin.totp_enabled = totp.new_secret(), True
            admin.save()
        data = {"email": admin.user.email, "password": PW}
        if admin.totp_enabled:
            data["code"] = totp.now_code(admin.totp_secret)
        r = self.post("/api/ops/auth/login/", **data)
        self.assertEqual(r.status_code, 200, r.content)
        return r


class AuthTests(Base):
    def test_two_factor_required_before_anything_else(self):
        r = self.post("/api/ops/auth/login/", email="owner@aptora.test", password=PW)
        self.assertTrue(r.json()["admin"]["needs_2fa_setup"])
        self.assertEqual(self.client.get("/api/ops/analytics/").status_code, 403)
        start = self.post("/api/ops/settings/2fa/start/").json()
        self.assertIn("otpauth://", start["uri"])
        bad = self.post("/api/ops/settings/2fa/confirm/", code="000000")
        self.assertEqual(bad.status_code, 400)
        ok = self.post("/api/ops/settings/2fa/confirm/", code=totp.now_code(start["secret"])).json()
        self.assertEqual(len(ok["recovery_codes"]), 8)
        self.assertEqual(self.client.get("/api/ops/analytics/").status_code, 200)
        # Next sign-in asks for the code; a recovery code works once.
        self.post("/api/ops/auth/logout/")
        self.assertTrue(self.post("/api/ops/auth/login/", email="owner@aptora.test", password=PW).json()["needs_code"])
        code = ok["recovery_codes"][0]
        self.assertEqual(self.post("/api/ops/auth/login/", email="owner@aptora.test", password=PW, code=code).status_code, 200)
        self.post("/api/ops/auth/logout/")
        self.assertEqual(self.post("/api/ops/auth/login/", email="owner@aptora.test", password=PW, code=code).status_code, 400)

    def test_failed_sign_in_is_audited_and_students_are_refused(self):
        self.post("/api/ops/auth/login/", email="owner@aptora.test", password="wrong")
        self.assertTrue(AuditEvent.objects.filter(action="admin.sign_in_failed", risk=True).exists())
        s = User.objects.create_user(username="kid@x.test", email="kid@x.test", password=PW)
        Profile.objects.create(user=s, role="student", email_verified=True)
        self.assertEqual(self.post("/api/ops/auth/login/", email="kid@x.test", password=PW).status_code, 400)
        self.client.force_login(s)
        self.assertEqual(self.client.get("/api/ops/analytics/").status_code, 403)

    def test_audit_log_is_append_only(self):
        ev = AuditEvent.objects.first() or AuditEvent.objects.create(actor_type="system", action="x")
        ev.action = "changed"
        with self.assertRaises(RuntimeError):
            ev.save()
        with self.assertRaises(RuntimeError):
            ev.delete()

    def test_invite_and_last_owner_rules(self):
        self.sign_in()
        r = self.post("/api/ops/admins/invite/", email="cofounder@aptora.test", role="admin")
        self.assertEqual(r.status_code, 201)
        link = [m for m in mail.outbox if "invited" in m.subject.lower()][0].body.split("token=")[1].split()[0]
        self.client.logout()
        self.assertEqual(self.client.get(f"/api/ops/auth/invite/?token={link}").json()["email"], "cofounder@aptora.test")
        r = self.post("/api/ops/auth/invite/", token=link, name="Ben Co", password="Another-pass-88")
        self.assertEqual(r.json()["admin"]["role"], "admin")
        self.client.logout()
        self.sign_in()
        me = AdminAccount.objects.get(user__email="owner@aptora.test")
        self.assertIn("at least one owner", self.post(f"/api/ops/admins/{me.id}/role/", role="admin").json()["detail"])
        other = AdminAccount.objects.get(user__email="cofounder@aptora.test")
        self.client.logout()
        other.totp_secret, other.totp_enabled = totp.new_secret(), True
        other.save()
        other.user.set_password(PW)
        other.user.save()
        self.sign_in(other)
        self.assertEqual(self.post("/api/ops/admins/invite/", email="x@aptora.test").status_code, 403)  # admins can't invite


class ControlTests(Base):
    def setUp(self):
        super().setUp()
        self.sign_in()

    def test_reason_required_and_signups_switch(self):
        self.assertEqual(self.post("/api/ops/control/", signups_open=False).status_code, 400)
        self.assertEqual(self.post("/api/ops/control/", signups_open=False, reason="Load test").status_code, 200)
        c = self.client_class()
        r = c.post("/api/auth/signup/", {"email": "a@b.test", "password": "Secret-pass-77", "first_name": "A", "role": "student"}, content_type="application/json")
        self.assertEqual(r.status_code, 403)
        self.assertTrue(AuditEvent.objects.filter(action="control.switch").exists())

    def test_tutor_provider_check_is_gated_on_feature_tutor(self):
        from django.test import override_settings

        self.assertEqual(self.post("/api/ops/control/tutor-test/").status_code, 404)
        with override_settings(FEATURE_TUTOR=True):
            r = self.post("/api/ops/control/tutor-test/")
            self.assertEqual(r.status_code, 200)
            self.assertIn("ok", r.json())

    def test_banner_and_flags_in_public_status(self):
        self.post("/api/ops/control/", banner_text="Practice tests are back", banner_audience="student", reason="Announce")
        self.post("/api/ops/control/flags/", key="new-practice", enabled=True, rollout=100, reason="Try it")
        s = self.client_class().get("/api/status/").json()
        self.assertEqual(s["banner"]["text"], "Practice tests are back")
        self.assertIn("new-practice", s["flags"])

    def test_suspend_needs_typed_email_and_delete_is_owner_only(self):
        u = User.objects.create_user(username="kid@x.test", email="kid@x.test", password=PW)
        Profile.objects.create(user=u, role="student")
        self.assertEqual(self.post(f"/api/ops/control/users/{u.id}/suspend/", reason="Abuse report").status_code, 400)
        self.assertEqual(self.post(f"/api/ops/control/users/{u.id}/suspend/", reason="Abuse report", confirm="kid@x.test").status_code, 200)
        u.refresh_from_db()
        self.assertFalse(u.is_active)
        self.assertEqual(self.post(f"/api/ops/control/users/{u.id}/delete/", reason="Requested", confirm="kid@x.test").status_code, 200)
        self.assertFalse(User.objects.filter(pk=u.id).exists())

    def test_digest_dry_run(self):
        r = self.post("/api/ops/control/jobs/", dry_run=True, reason="Check")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(JobRun.objects.filter(dry_run=True).exists())

    def test_digest_run_with_a_failed_send_shows_the_failed_run(self):
        from unittest import mock
        with mock.patch("family.management.commands.send_digests.Command.run",
                        lambda self, opts, dry, lines, failed, off: failed.append("weekly report → x@x.test") or 0):
            r = self.post("/api/ops/control/jobs/", dry_run=False, reason="Retry")
        self.assertEqual(r.status_code, 200)
        run = JobRun.objects.get(dry_run=False)
        self.assertFalse(run.ok)
        self.assertTrue(AuditEvent.objects.filter(action="control.job_run").exists())


class DataTests(Base):
    def setUp(self):
        super().setUp()
        self.kid = User.objects.create_user(username="kid@x.test", email="kid@x.test", password=PW)
        Profile.objects.create(user=self.kid, role="student")
        StudyProfile.objects.create(user=self.kid, onboarded=True)
        self.chat = TutorConversation.objects.create(user=self.kid, title="I'm stuck on slope")
        LessonProgress.objects.create(user=self.kid, lesson=Lesson.objects.first(), notes="my secret note")
        self.sign_in()

    def test_private_fields_masked_until_revealed(self):
        rows = self.client.get("/api/ops/db/tutor_conversations/").json()["rows"]
        self.assertNotIn("slope", str(rows))
        users = self.client.get("/api/ops/db/users/").json()["rows"]
        self.assertIn("k***@x.test", str(users))
        self.assertEqual(self.client.get('/api/ops/db/lesson_progress/?filters=[{"field":"notes","op":"contains","value":"secret"}]').status_code, 400)
        self.assertEqual(self.post("/api/ops/db/reveal/", table="tutor_conversations", row_id=self.chat.id).status_code, 400)  # reason needed
        self.post("/api/ops/db/reveal/", table="tutor_conversations", row_id=self.chat.id, reason="Safety report #12")
        self.assertIn("slope", str(self.client.get(f"/api/ops/db/tutor_conversations/{self.chat.id}/").json()))
        self.assertTrue(AuditEvent.objects.filter(action="privacy.reveal").exists())
        d = self.client.get(f"/api/ops/db/users/{self.kid.id}/").json()
        self.assertEqual(d["private"]["items"], [])
        self.assertEqual(d["private"]["tutor_chats"], 1)

    def test_analytics_and_search(self):
        a = self.client.get("/api/ops/analytics/?days=30").json()
        self.assertEqual(a["kpis"]["signups_students"], 1)
        self.assertEqual(len(a["series"]), 30)
        self.assertTrue(self.client.get("/api/ops/search/?q=kid").json()["results"])


class ContentTests(Base):
    def setUp(self):
        super().setUp()
        self.sign_in()

    def test_draft_publish_version_and_load_content_keeps_edit(self):
        q = Question.objects.filter(diagnostic=False, spr_answers__isnull=True).first()
        item = self.client.get(f"/api/ops/content/question/{q.slug}/").json()
        data = dict(item["live"], prompt="Edited prompt?")
        self.post(f"/api/ops/content/question/{q.slug}/", data=data)
        q.refresh_from_db()
        self.assertNotEqual(q.prompt, "Edited prompt?")  # drafts don't touch live content
        r = self.post(f"/api/ops/content/question/{q.slug}/publish/", note="Clearer wording")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([v["number"] for v in r.json()["versions"]], [2, 1])
        load_content()
        q.refresh_from_db()
        self.assertEqual(q.prompt, "Edited prompt?")
        self.post(f"/api/ops/content/question/{q.slug}/restore/", number=1)
        self.post(f"/api/ops/content/question/{q.slug}/publish/")
        q.refresh_from_db()
        self.assertNotEqual(q.prompt, "Edited prompt?")

    def test_validation_blocks_publish(self):
        q = Question.objects.filter(diagnostic=False, spr_answers__isnull=True).first()
        data = dict(self.client.get(f"/api/ops/content/question/{q.slug}/").json()["live"], answer=9)
        self.post(f"/api/ops/content/question/{q.slug}/", data=data)
        r = self.post(f"/api/ops/content/question/{q.slug}/publish/")
        self.assertEqual(r.status_code, 400)
        self.assertIn("Mark the correct answer.", r.json()["errors"])

    def test_new_question_and_archive(self):
        skill = Question.objects.first().skill
        new = self.post("/api/ops/content/new/", kind="question", parent=skill.slug).json()
        data = dict(new["draft"], slug="console-made-q1", prompt="2 + 2 = ?", choices=["3", "4", "5", "6"], answer=1, explanation="Add.")
        self.post(f"/api/ops/content/question/{new['key']}/", data=data)
        r = self.post(f"/api/ops/content/question/{new['key']}/publish/")
        self.assertEqual(r.json()["key"], "console-made-q1")
        self.post("/api/ops/content/question/console-made-q1/archive/", reason="Duplicate")
        self.assertFalse(Question.objects.filter(slug="console-made-q1").exists())
        self.assertTrue(Question.all_objects.filter(slug="console-made-q1", archived=True).exists())

    def test_a_question_a_published_lesson_uses_cant_be_archived(self):
        from learning.models import Lesson

        les = Lesson.objects.exclude(steps=[]).first()
        q = Question.objects.exclude(slug__in=[]).first()
        Lesson.all_objects.filter(pk=les.pk).update(steps=les.steps + [{"kind": "check", "label": "Check", "question": q.slug}])
        r = self.post(f"/api/ops/content/question/{q.slug}/archive/", reason="Duplicate")
        self.assertEqual(r.status_code, 409)
        self.assertIn(f"used by published lesson {les.slug}", r.json()["detail"])
        self.assertFalse(Question.all_objects.get(pk=q.pk).archived)
        Lesson.all_objects.filter(pk=les.pk).update(status=Lesson.Status.DRAFT)  # unpublished: archiving is fine
        self.assertEqual(self.post(f"/api/ops/content/question/{q.slug}/archive/", reason="Duplicate").status_code, 200)

    def _used(self):
        from learning.models import Lesson

        les = Lesson.objects.exclude(steps=[]).first()
        q = Question.objects.filter(diagnostic=False).first()
        Lesson.all_objects.filter(pk=les.pk).update(steps=les.steps + [{"kind": "check", "label": "Check", "question": q.slug}])
        return les, q

    def test_bulk_archive_refuses_the_whole_batch_if_a_published_lesson_uses_one(self):
        les, q = self._used()
        spare = Question.objects.filter(diagnostic=False).exclude(pk=q.pk).first()
        r = self.post("/api/ops/content/bulk/", action="archive", keys=[q.slug, spare.slug], reason="Duplicate")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["blocking"], [q.slug])
        self.assertIn(f"Question {q.slug} is used by published lesson {les.slug}", r.json()["detail"])
        self.assertFalse(Question.all_objects.filter(pk__in=[q.pk, spare.pk], archived=True).exists())
        self.assertEqual(self.post("/api/ops/content/bulk/", action="archive", keys=[spare.slug], reason="Duplicate")
                         .status_code, 200)

    def test_a_published_lesson_edit_cant_add_an_archived_question(self):
        from learning.blocks import question_refs
        from learning.models import Lesson

        les = Lesson.objects.exclude(steps=[]).first()
        q = Question.objects.filter(diagnostic=False).first()
        Question.all_objects.filter(pk=q.pk).update(archived=True)
        item = self.client.get(f"/api/ops/content/lesson/{les.slug}/").json()
        data = dict(item["live"], steps=item["live"]["steps"] + [{"kind": "check", "label": "Check", "question": q.slug}])
        self.post(f"/api/ops/content/lesson/{les.slug}/", data=data)
        r = self.post(f"/api/ops/content/lesson/{les.slug}/publish/", note="x")
        self.assertEqual(r.status_code, 400)
        self.assertIn(f"Question {q.slug} is archived; remove it from the lesson or restore it.", r.json()["errors"])
        self.assertNotIn(q.slug, question_refs(Lesson.all_objects.get(pk=les.pk).steps))

    def test_archiving_locks_the_lesson_rows_set_lesson_status_locks(self):
        from django.db import connection, transaction
        from django.test.utils import CaptureQueriesContext

        from learning.publishing import lessons_using

        with transaction.atomic(), CaptureQueriesContext(connection) as ctx:
            lessons_using(["x"], lock=True)
        self.assertTrue([q for q in ctx.captured_queries if "learning_lesson" in q["sql"] and "FOR UPDATE" in q["sql"]])

    def test_a_published_lesson_cant_be_unarchived_onto_an_archived_question(self):
        """Round-2 probe: archive the lesson, archive a question it uses, unarchive the lesson."""
        from learning.models import Lesson
        from learning.publishing import archived_refs

        les, q = self._used()
        self.assertEqual(self.post(f"/api/ops/content/lesson/{les.slug}/archive/", reason="Temporarily hide").status_code, 200)
        self.assertEqual(self.post(f"/api/ops/content/question/{q.slug}/archive/", reason="Duplicate").status_code, 200)
        r = self.post(f"/api/ops/content/lesson/{les.slug}/unarchive/", reason="Bring back")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["blocking"], [q.slug])
        self.assertIn(f"Question {q.slug} is archived; remove it from the lesson or restore it.", r.json()["detail"])
        live = Lesson.objects.filter(pk=les.pk).first()
        self.assertFalse(live is not None and archived_refs(live))

    def test_the_admin_cant_edit_lesson_steps_or_archived(self):
        from django.contrib import admin as django_admin

        from learning.models import Lesson

        ma = django_admin.site._registry[Lesson]
        self.assertTrue({"status", "steps", "archived"} <= set(ma.get_readonly_fields(None)))

    def test_publishing_a_lesson_edit_locks_the_lesson_first(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        from learning.models import Lesson

        les = Lesson.objects.exclude(steps=[]).first()
        item = self.client.get(f"/api/ops/content/lesson/{les.slug}/").json()
        self.post(f"/api/ops/content/lesson/{les.slug}/", data=dict(item["live"], title="Retitled"))
        with CaptureQueriesContext(connection) as ctx:
            self.assertEqual(self.post(f"/api/ops/content/lesson/{les.slug}/publish/", note="x").status_code, 200)
        sqls = [q["sql"] for q in ctx.captured_queries]
        lock = next(i for i, s in enumerate(sqls) if "learning_lesson" in s and "FOR UPDATE" in s)
        first_question_read = next(i for i, s in enumerate(sqls) if "learning_question" in s)
        self.assertLess(lock, first_question_read)  # locked before validate reads the questions

    def test_a_load_prints_a_summary_of_questions_left_live(self):
        import io

        from learning import publishing

        _les, q = self._used()
        publishing.SKIPPED_ARCHIVES.append("left-over-from-another-run")
        publishing.reset_skipped_archives()  # what each load command does first
        publishing.archivable(Question.all_objects.filter(pk=q.pk))
        err = io.StringIO()
        publishing.skipped_archives_summary(err)
        self.assertIn(f"1 stale question(s) were NOT archived", err.getvalue())
        self.assertIn(q.slug, err.getvalue())
        self.assertEqual(publishing.SKIPPED_ARCHIVES, [])

    def test_the_admin_cant_archive_a_question(self):
        from django.contrib import admin as django_admin

        model_admin = django_admin.site._registry[Question]
        self.assertIn("archived", model_admin.get_readonly_fields(None))

    def test_content_loaders_skip_questions_a_published_lesson_uses(self):
        import io

        from learning.publishing import archivable

        _les, q = self._used()
        spare = Question.objects.filter(diagnostic=False).exclude(pk=q.pk).first()
        out = io.StringIO()
        archivable(Question.all_objects.filter(pk__in=[q.pk, spare.pk]), out).update(archived=True)
        self.assertFalse(Question.all_objects.get(pk=q.pk).archived)
        self.assertTrue(Question.all_objects.get(pk=spare.pk).archived)
        self.assertIn(f"{q.slug} not archived", out.getvalue())

    def test_game_bank_edit(self):
        item = self.client.get("/api/ops/content/game/context-clues/").json()
        items = item["live"]["items"][:-1]
        self.post("/api/ops/content/game/context-clues/", data={"items": items})
        self.post("/api/ops/content/game/context-clues/publish/")
        self.assertEqual(GameItem.objects.filter(game="context-clues").count(), len(items))
        self.assertEqual(self.post("/api/ops/content/game/percent-blitz/", data={"items": []}).status_code, 400)


class FormUsageTests(Base):
    """Content → Test forms: a form is either kept whole for full-length tests or split into practice."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        from django.core.management import call_command

        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        super().setUp()
        self.sign_in()

    def test_switching_a_form_moves_its_questions_in_and_out_of_practice(self):
        from learning.models import PracticeForm, Section
        from learning.practice import bank, public

        listed = self.client.get("/api/ops/content/forms/").json()
        a01 = next(f for f in listed["forms"] if f["code"] == "A01")
        self.assertEqual(a01["usage"], "assessment")  # new forms stay out of practice
        self.assertEqual(a01["questions"], 131)
        self.assertEqual(len(a01["sections"]), 3)

        act = Section.objects.filter(exam="act")
        in_bank = lambda: bank(act).filter(form_section__form__code="A01").count()  # noqa: E731
        self.assertEqual(in_bank(), 0)

        self.assertEqual(self.post("/api/ops/content/forms/", codes=["A01"], usage="practice").status_code, 400)  # reason required
        self.assertEqual(self.post("/api/ops/content/forms/", codes=["A01"], usage="hidden", reason="try it").status_code, 400)
        self.assertEqual(self.post("/api/ops/content/forms/", codes=["A99"], usage="practice", reason="try it").status_code, 400)

        r = self.post("/api/ops/content/forms/", codes=["A01"], usage="practice", reason="Use A01 for drills")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["changed"], 1)
        self.assertEqual(PracticeForm.objects.get(code="A01").usage, "practice")
        self.assertEqual(in_bank(), 131)
        ev = AuditEvent.objects.filter(action="content.form_usage").latest("id")
        self.assertEqual((ev.before, ev.after), ({"usage": "assessment"}, {"usage": "practice"}))

        # English items have no stem: practice shows the passage with this question's part highlighted.
        q = bank(act).filter(form_section__form__code="A01", form_section__section__slug="act-english", prompt="").first()
        shown = public(q)
        self.assertIn("[[", shown["passage"])
        self.assertNotIn("{{", shown["passage"])
        self.assertTrue(shown["prompt"])

        self.post("/api/ops/content/forms/", codes=["A01"], usage="assessment", reason="Back to full tests")
        self.assertEqual(in_bank(), 0)
