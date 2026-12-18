from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from accounts.models import Notification, Profile
from learning.content import test_dates
from learning.content.sat_diagnostic import import_diagnostic as _load_sat_dx
from learning.management.commands.load_content import load_content as _load_content


def load_content():
    """Catalog plus the SAT diagnostic (SAT-DX1), which the SAT student flows need."""
    _load_content()
    _load_sat_dx()
from learning.models import Answer, DailyActivity, PersonalGoal, Question, StudyProfile, TutorConversation

from .models import DigestLog, ParentLink

User = get_user_model()


def make_user(email, role="student", first="Jo"):
    u = User.objects.create_user(username=email, email=email, password="Secret-pass-77", first_name=first)
    Profile.objects.create(user=u, role=role, email_verified=True)
    return u


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()

    def setUp(self):
        cache.clear()
        self.parent = make_user("dana@example.com", "parent", "Dana")
        self.student = make_user("jordan@example.com", "student", "Jordan")
        StudyProfile.objects.create(user=self.student, onboarded=True, target_score=1450)

    def as_(self, user):
        self.client.force_login(user)

    def post(self, url, **data):
        return self.client.post(url, data, content_type="application/json")

    def invite(self, email="jordan@example.com", name="Jordan"):
        self.as_(self.parent)
        return self.post("/api/family/invites/", name=name, email=email)

    def connect(self, share=None):
        link_id = self.invite().json()["link"]["id"]
        self.as_(self.student)
        r = self.post(f"/api/family/parents/{link_id}/accept/", share=share or {})
        self.assertEqual(r.status_code, 200, r.content)
        return link_id


class InviteTests(Base):
    def test_invite_accept_flow(self):
        r = self.invite()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Dana", mail.outbox[0].subject)
        self.assertTrue(Notification.objects.filter(user=self.student, key__startswith="invite:").exists())
        link_id = r.json()["link"]["id"]
        # Nothing visible before the student accepts.
        self.assertEqual(self.client.get(f"/api/family/students/{link_id}/overview/").status_code, 404)
        self.as_(self.student)
        mine = self.client.get("/api/family/parents/").json()
        self.assertEqual([i["id"] for i in mine["invites"]], [link_id])
        r = self.post(f"/api/family/parents/{link_id}/accept/", share={"time": True, "progress": True, "tests": False, "goals": True, "attention": False})
        self.assertEqual(len(r.json()["links"]), 1)
        self.as_(self.parent)
        self.assertEqual(self.client.get(f"/api/family/invites/{link_id}/").json()["link"]["status"], "active")
        self.assertTrue(Notification.objects.filter(user=self.parent, key=f"accepted:{link_id}").exists())

    def test_invite_validation(self):
        self.assertIn("own email", self.invite(email="dana@example.com").json()["email"][0])
        make_user("other-parent@example.com", "parent")
        self.assertIn("parent account", self.invite(email="other-parent@example.com").json()["email"][0])
        self.assertEqual(self.invite().status_code, 201)
        self.assertIn("already invited", self.invite().json()["email"][0])

    def test_invite_to_new_email_then_signup_sees_it(self):
        self.assertEqual(self.invite(email="new.kid@example.com", name="Ava").status_code, 201)
        self.assertIn("/signup?email=", mail.outbox[0].body)
        kid = make_user("new.kid@example.com", first="Ava")
        self.as_(kid)
        self.assertEqual(len(self.client.get("/api/family/parents/").json()["invites"]), 1)

    def test_only_the_invited_email_can_accept(self):
        link_id = self.invite().json()["link"]["id"]
        other = make_user("someone@example.com")
        self.as_(other)
        self.assertEqual(self.post(f"/api/family/parents/{link_id}/accept/").status_code, 400)

    def test_expired_invite_cannot_be_accepted_and_can_be_resent(self):
        link_id = self.invite().json()["link"]["id"]
        ParentLink.objects.filter(id=link_id).update(sent_at=timezone.now() - timedelta(days=15))
        self.as_(self.student)
        self.assertEqual(self.post(f"/api/family/parents/{link_id}/accept/").status_code, 400)
        self.as_(self.parent)
        self.assertEqual(self.client.get(f"/api/family/invites/{link_id}/").json()["link"]["status"], "expired")
        self.assertEqual(self.post(f"/api/family/invites/{link_id}/resend/").status_code, 200)
        self.as_(self.student)
        self.assertEqual(self.post(f"/api/family/parents/{link_id}/accept/").status_code, 200)

    def test_cancel_and_decline(self):
        link_id = self.invite().json()["link"]["id"]
        self.post(f"/api/family/invites/{link_id}/cancel/")
        self.as_(self.student)
        self.assertEqual(self.client.get("/api/family/parents/").json()["invites"], [])
        link2 = self.invite().json()["link"]["id"]
        self.as_(self.student)
        self.post(f"/api/family/parents/{link2}/decline/")
        self.assertEqual(ParentLink.objects.get(id=link2).status, "declined")

    def test_roles_are_enforced(self):
        self.as_(self.student)
        self.assertEqual(self.client.get("/api/family/students/").status_code, 403)
        self.as_(self.parent)
        self.assertEqual(self.client.get("/api/family/parents/").status_code, 403)


class SharingTests(Base):
    def setUp(self):
        super().setUp()
        q = Question.objects.filter(diagnostic=False).first()
        for i in range(4):
            Answer.objects.create(user=self.student, question=q, correct=i % 2 == 0, source="practice")
        DailyActivity.objects.create(user=self.student, date=timezone.localdate(), seconds=1800)
        PersonalGoal.objects.create(user=self.student, text="secret goal")
        TutorConversation.objects.create(user=self.student, title="private chat")

    def test_overview_respects_sharing(self):
        link_id = self.connect({"time": True, "progress": False, "tests": False, "goals": False, "attention": False})
        self.as_(self.parent)
        o = self.client.get(f"/api/family/students/{link_id}/overview/").json()
        self.assertIn("time", o)
        self.assertEqual(o["time"]["label"], "30m")
        for hidden in ("score", "test", "attention", "wins"):
            self.assertNotIn(hidden, o)
        d = self.client.get(f"/api/family/students/{link_id}/detail/").json()
        self.assertNotIn("activity", d)
        self.assertNotIn("tests", d)
        self.assertNotIn("private chat", str(d))
        self.assertNotIn("secret goal", str(d))

    def test_everything_shared(self):
        link_id = self.connect({k: True for k in ("time", "progress", "tests", "goals", "attention")})
        self.as_(self.parent)
        o = self.client.get(f"/api/family/students/{link_id}/overview/").json()
        self.assertIn("attention", o)
        self.assertIn("answered 4 questions", o["headline"])
        r = self.client.get(f"/api/family/students/{link_id}/reports/?kind=weekly").json()
        self.assertEqual(r["report"]["stats"][2]["v"], "4")
        m = self.client.get(f"/api/family/students/{link_id}/reports/?kind=monthly").json()
        self.assertTrue(m["list"])

    def test_overview_and_detail_use_the_presets_announced_day(self):
        StudyProfile.objects.filter(user=self.student).update(exam="act", test_preset="ky_state_2027", test_date=None, target_score=28)
        link_id = self.connect({k: True for k in ("time", "progress", "tests", "goals", "attention")})
        self.as_(self.parent)
        with patch.dict(test_dates.PRESETS["ky_state_2027"], {"date": date(2027, 3, 9)}):
            o = self.client.get(f"/api/family/students/{link_id}/overview/").json()
            d = self.client.get(f"/api/family/students/{link_id}/detail/").json()
        self.assertEqual(o["test"]["date"], "2027-03-09", "the stored test_date is empty; the preset's day wins")
        self.assertIn("March 9, 2027", str(d))

    def test_parents_see_the_preset_label_before_its_day_is_set(self):
        StudyProfile.objects.filter(user=self.student).update(exam="act", test_preset="ky_state_2027", test_date=None, target_score=28)
        link_id = self.connect({k: True for k in ("time", "progress", "tests", "goals", "attention")})
        self.as_(self.parent)
        with patch.dict(test_dates.PRESETS["ky_state_2027"], {"date": None}):
            o = self.client.get(f"/api/family/students/{link_id}/overview/").json()
            d = self.client.get(f"/api/family/students/{link_id}/detail/").json()
        self.assertEqual(o["test"]["label"], "Kentucky state ACT, March 2027 (TBC)")
        self.assertIsNone(o["test"]["date"])
        self.assertIsNone(o["test"]["days"], "no day count until the day is announced")
        self.assertIn("Kentucky state ACT, March 2027 (TBC)", d["meta"])

    def test_student_changes_sharing_and_disconnects(self):
        link_id = self.connect()
        self.as_(self.student)
        self.post(f"/api/family/parents/{link_id}/share/", share={"time": False, "progress": False, "tests": False, "goals": False, "attention": False})
        self.as_(self.parent)
        self.assertNotIn("time", self.client.get(f"/api/family/students/{link_id}/overview/").json())
        self.assertEqual(self.post(f"/api/family/students/{link_id}/ask/").status_code, 200)
        self.assertEqual(self.post(f"/api/family/students/{link_id}/ask/").status_code, 400)  # once a week
        self.as_(self.student)
        self.post(f"/api/family/parents/{link_id}/disconnect/")
        self.as_(self.parent)
        self.assertEqual(self.client.get(f"/api/family/students/{link_id}/overview/").status_code, 404)

    def test_weekly_digest_sends_once(self):
        self.connect()
        mail.outbox.clear()
        sunday = timezone.localdate() + timedelta(days=(6 - timezone.localdate().weekday()))
        call_command("send_digests", date=sunday.isoformat(), stdout=open("/dev/null", "w"))
        call_command("send_digests", date=sunday.isoformat(), stdout=open("/dev/null", "w"))
        reports = [m for m in mail.outbox if "Weekly Aptora report" in m.subject]
        self.assertEqual(len(reports), 1)
        self.assertEqual(DigestLog.objects.filter(kind__startswith="weekly:").count(), 1)

    def test_streak_alert(self):
        link_id = self.connect()
        self.as_(self.parent)
        self.post("/api/auth/prefs/", n_streak_broken=True)
        today = timezone.localdate()
        DailyActivity.objects.filter(user=self.student).update(date=today - timedelta(days=3))
        mail.outbox.clear()
        call_command("send_digests", stdout=open("/dev/null", "w"))
        self.assertTrue(any("hasn't studied" in m.subject for m in mail.outbox))
        self.assertTrue(link_id)


class AccountTests(Base):
    def test_prefs_validate_and_apply(self):
        self.as_(self.student)
        r = self.post("/api/auth/prefs/", timer=False, ace_color="teal", nope=1)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.json()["prefs"]["timer"])
        self.assertEqual(self.client.get("/api/auth/me/").json()["user"]["prefs"]["ace_color"], "teal")
        self.assertEqual(self.post("/api/auth/prefs/", ace_color="pink").status_code, 400)

    def test_extended_time(self):
        self.as_(self.student)
        base = self.post("/api/learning/practice/sessions/", mode="timed").json()
        self.post("/api/auth/prefs/", extended_time=True)
        ext = self.post("/api/learning/practice/sessions/", mode="timed").json()
        t1 = self.client.get(f"/api/learning/practice/sessions/{base['id']}/").json()["time_limit"]
        t2 = self.client.get(f"/api/learning/practice/sessions/{ext['id']}/").json()["time_limit"]
        self.assertGreater(t2, t1)

    def test_change_name_email_and_password(self):
        self.as_(self.student)
        r = self.post("/api/auth/account/", name="Jordan  Rivera", grade="12th")
        self.assertEqual(r.json()["user"]["name"], "Jordan Rivera")
        bad = self.post("/api/auth/account/", email="jr@example.com")
        self.assertIn("password", bad.json())
        r = self.post("/api/auth/account/", email="jr@example.com", password="Secret-pass-77")
        self.assertTrue(r.json()["verify"])
        self.assertFalse(r.json()["user"]["email_verified"])
        self.assertEqual(self.post("/api/auth/password/change/", current="wrong", new="Another-pass-88").status_code, 400)
        self.assertEqual(self.post("/api/auth/password/change/", current="Secret-pass-77", new="Another-pass-88").status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me/").json()["user"]["email"], "jr@example.com")  # still signed in

    def test_export_and_delete(self):
        self.connect()
        self.as_(self.student)
        r = self.client.get("/api/auth/export/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("attachment", r["Content-Disposition"])
        self.assertEqual(r.json()["account"]["email"], "jordan@example.com")
        self.assertEqual(len(r.json()["parent_connections"]), 1)
        self.assertEqual(self.post("/api/auth/account/delete/", password="nope").status_code, 400)
        self.assertEqual(self.post("/api/auth/account/delete/", password="Secret-pass-77").status_code, 200)
        self.assertFalse(User.objects.filter(email="jordan@example.com").exists())
        self.assertFalse(ParentLink.objects.exists())

    def test_notification_feed(self):
        self.as_(self.student)
        r = self.client.get("/api/auth/notifications/").json()
        keys = [i["title"] for i in r["items"]]
        self.assertTrue(any(k.startswith("Today's challenge") for k in keys))
        self.assertGreater(r["unread"], 0)
        r = self.post("/api/auth/notifications/read/", all=True).json()
        self.assertEqual(r["unread"], 0)
        self.post("/api/auth/prefs/", n_challenges=False, n_reminder=False, n_streak=False)
        self.assertEqual(self.client.get("/api/learning/summary/").json()["unread"], 0)

    def test_search(self):
        self.as_(self.student)
        r = self.client.get("/api/learning/search/?q=comma").json()
        labels = [g["key"] for g in r["groups"]]
        self.assertIn("skills", labels)
        self.assertEqual(self.client.get("/api/learning/search/?q=a").json()["groups"], [])
