import time
from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import signing
from django.core.cache import cache
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from accounts.models import Notification, Profile

from ops.models import AuditEvent

from . import linking
from . import views as linking_views
from .models import ParentLink

User = get_user_model()
SHARE = {"time": True, "progress": False, "tests": True, "goals": False, "attention": False}


def make_user(email, role="student", first="Jo", verified=True):
    u = User.objects.create_user(username=email, email=email, password="Secret-pass-77", first_name=first)
    Profile.objects.create(user=u, role=role, email_verified=verified)
    return u


class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.parent = make_user("dana@example.com", "parent", "Dana")
        self.student = make_user("jordan@example.com", "student", "Jordan")

    def post(self, user, url, **data):
        self.client.force_login(user)
        return self.client.post(url, data, content_type="application/json")

    def code(self):
        self.client.force_login(self.parent)
        return self.client.get("/api/family/code/").json()


class CodeTests(Base):
    def test_parent_gets_a_stable_six_character_code_and_link_token(self):
        a, b = self.code(), self.code()
        self.assertEqual(a["code"], b["code"])
        self.assertEqual(len(a["code"]), 6)
        self.assertTrue(all(c in linking.ALPHABET for c in a["code"]))
        self.assertEqual(linking.parent_from_token(a["token"]), self.parent)
        self.assertEqual(Profile.objects.get(user=self.parent).parent_code, a["code"])

    def test_token_does_not_contain_the_code(self):
        a = self.code()
        data = signing.loads(a["token"], salt=linking.SALT)
        self.assertEqual(set(data), {"p", "h"})
        self.assertNotIn(a["code"], repr(data))

    def test_new_code_turns_off_old_code_and_old_links(self):
        old = self.code()
        new = self.post(self.parent, "/api/family/code/").json()
        self.assertNotEqual(old["code"], new["code"])
        r = self.post(self.student, "/api/family/join/", code=old["code"])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["code"], "bad_code")
        r = self.post(self.student, "/api/family/join/", token=old["token"])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["code"], "bad_code")
        self.assertEqual(self.post(self.student, "/api/family/join/", token=new["token"]).status_code, 200)

    def test_students_have_no_code(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get("/api/family/code/").status_code, 403)

    def test_signed_out_is_refused(self):
        self.assertEqual(self.client.get("/api/family/code/").status_code, 403)
        self.assertEqual(self.client.post("/api/family/join/", {"code": "ABCDEF"}, content_type="application/json").status_code, 403)

    def test_code_collision_retries(self):
        other = make_user("other@example.com", "parent", "Pat")
        Profile.objects.filter(user=other).update(parent_code="AAAAAA")
        with mock.patch.object(linking, "_new_code", side_effect=["AAAAAA", "BBBBBB"]):
            self.assertEqual(linking.set_code(self.parent.profile), "BBBBBB")

    def test_normalize(self):
        self.assertEqual(linking.normalize(" abc-def "), "ABCDEF")
        self.assertEqual(linking.normalize("ab cd 23"), "ABCD23")
        for bad in ("ABCDE", "ABCDEFG", "ABCDE0", "ABCDEI", "ÀBCDEF", None, 123456, ["ABCDEF"]):
            self.assertEqual(linking.normalize(bad), "", bad)


class JoinTests(Base):
    def test_preview_shows_parent_name_and_stores_nothing(self):
        code = self.code()["code"]
        r = self.post(self.student, "/api/family/join/", code=code.lower())
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"parent": {"name": "Dana", "initials": "D"}})
        self.assertFalse(ParentLink.objects.exists())

    def test_preview_never_shows_parent_email(self):
        User.objects.filter(pk=self.parent.pk).update(first_name="")
        code = self.code()["code"]
        r = self.post(self.student, "/api/family/join/", code=code)
        self.assertEqual(r.json()["parent"]["name"], "A parent")
        self.assertNotIn("dana@example.com", r.content.decode())

    def test_accept_with_code_makes_an_active_link_with_chosen_sharing(self):
        code = self.code()["code"]
        r = self.post(self.student, "/api/family/join/", code=code, accept=True, share=SHARE)
        self.assertEqual(r.status_code, 200)
        link = ParentLink.objects.get()
        self.assertEqual((link.parent, link.student, link.status), (self.parent, self.student, ParentLink.Status.ACTIVE))
        self.assertEqual(link.share, SHARE)
        self.assertEqual(link.email, "jordan@example.com")
        self.assertEqual(r.json()["links"][0]["parent"], "Dana")
        n = Notification.objects.get(user=self.parent)
        self.assertIn("Jordan connected", n.title)
        # The parent sees the student straight away.
        self.client.force_login(self.parent)
        links = self.client.get("/api/family/students/").json()["links"]
        self.assertEqual([l["status"] for l in links], ["active"])
        self.assertEqual(self.client.get(f"/api/family/students/{link.id}/overview/").status_code, 200)

    def test_accept_with_invite_link(self):
        token = self.code()["token"]
        r = self.post(self.student, "/api/family/join/", token=token, accept=True, share=SHARE)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(ParentLink.objects.get().status, ParentLink.Status.ACTIVE)

    def test_expired_or_tampered_link_is_refused(self):
        token = self.code()["token"]
        with mock.patch.object(linking, "MAX_AGE", -1):
            self.assertEqual(self.post(self.student, "/api/family/join/", token=token).status_code, 400)
        self.assertEqual(self.post(self.student, "/api/family/join/", token=token[:-2] + "xx").status_code, 400)
        forged = signing.dumps({"p": self.parent.profile.pk, "h": "0" * 24}, salt=linking.SALT)
        self.assertEqual(self.post(self.student, "/api/family/join/", token=forged).status_code, 400)
        old_style = signing.dumps({"c": self.code()["code"]}, salt=linking.SALT, compress=True)
        self.assertEqual(self.post(self.student, "/api/family/join/", token=old_style).status_code, 400)
        self.assertEqual(self.post(self.student, "/api/family/join/", token=["x"]).status_code, 400)
        self.assertFalse(ParentLink.objects.exists())

    def test_wrong_code(self):
        self.code()
        r = self.post(self.student, "/api/family/join/", code="ZZZZZZ", accept=True)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"detail": linking_views.BAD_JOIN, "code": "bad_code"})
        self.assertFalse(ParentLink.objects.exists())

    def test_parent_cannot_join(self):
        other = make_user("pat@example.com", "parent", "Pat")
        r = self.post(other, "/api/family/join/", code=self.code()["code"], accept=True)
        self.assertEqual(r.status_code, 403)

    def test_unverified_student_is_refused_before_any_lookup(self):
        code = self.code()["code"]
        s = make_user("new@example.com", verified=False)
        good = self.post(s, "/api/family/join/", code=code, accept=True)
        bad = self.post(s, "/api/family/join/", code="ZZZZZZ", accept=True)
        self.assertEqual((good.status_code, bad.status_code), (403, 403))
        self.assertEqual(good.json(), bad.json())
        self.assertFalse(ParentLink.objects.exists())
        self.assertFalse(AuditEvent.objects.filter(action="family.join_failed").exists())

    def test_inactive_parent_code_does_not_match(self):
        code = self.code()["code"]
        User.objects.filter(pk=self.parent.pk).update(is_active=False)
        self.assertEqual(self.post(self.student, "/api/family/join/", code=code).status_code, 400)

    def test_already_connected(self):
        code = self.code()["code"]
        self.post(self.student, "/api/family/join/", code=code, accept=True)
        r = self.post(self.student, "/api/family/join/", code=code, accept=True)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["code"], "connected")
        self.assertEqual(ParentLink.objects.count(), 1)

    def test_open_email_invite_becomes_the_connection(self):
        self.post(self.parent, "/api/family/invites/", name="Jordan", email="Jordan@example.com")
        invite = ParentLink.objects.get()
        code = self.code()["code"]
        self.post(self.student, "/api/family/join/", code=code, accept=True, share=SHARE)
        self.assertEqual(ParentLink.objects.count(), 1)
        invite.refresh_from_db()
        self.assertEqual((invite.status, invite.student), (ParentLink.Status.ACTIVE, self.student))
        self.assertIsNotNone(Notification.objects.get(user=self.student, key=f"invite:{invite.id}").read_at)

    def test_expired_email_invite_is_left_alone(self):
        self.post(self.parent, "/api/family/invites/", name="Jordan", email="jordan@example.com")
        ParentLink.objects.update(sent_at=ParentLink.objects.get().sent_at - timedelta(days=30))
        self.post(self.student, "/api/family/join/", code=self.code()["code"], accept=True)
        self.assertEqual(ParentLink.objects.filter(status=ParentLink.Status.ACTIVE).count(), 1)
        self.assertEqual(ParentLink.objects.filter(status=ParentLink.Status.PENDING).count(), 1)

    def test_reconnect_after_disconnect(self):
        code = self.code()["code"]
        self.post(self.student, "/api/family/join/", code=code, accept=True)
        link = ParentLink.objects.get()
        self.post(self.student, f"/api/family/parents/{link.id}/disconnect/")
        r = self.post(self.student, "/api/family/join/", code=code, accept=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(ParentLink.objects.filter(status=ParentLink.Status.ACTIVE).count(), 1)

    def test_bad_share_is_cleaned(self):
        self.post(self.student, "/api/family/join/", code=self.code()["code"], accept=True, share={"time": "yes", "evil": True})
        self.assertNotIn("evil", ParentLink.objects.get().share)

    def test_every_failure_looks_the_same(self):
        good = self.code()
        self.post(self.parent, "/api/family/code/")  # rotate: the old code and link stop working
        with mock.patch.object(linking, "MAX_AGE", -1):
            expired = self.post(self.student, "/api/family/join/", token=self.code()["token"]).json()
        answers = [
            self.post(self.student, "/api/family/join/", code="ZZZZZZ").json(),
            self.post(self.student, "/api/family/join/", code="nonsense").json(),
            self.post(self.student, "/api/family/join/", code=good["code"]).json(),
            self.post(self.student, "/api/family/join/", token=good["token"]).json(),
            self.post(self.student, "/api/family/join/", token="garbage").json(),
            expired,
        ]
        self.assertTrue(all(a == answers[0] for a in answers), answers)

    def test_failed_codes_are_capped_per_student_per_day(self):
        code = self.code()["code"]
        for _ in range(linking.FAILS_PER_USER):
            self.assertEqual(self.post(self.student, "/api/family/join/", code="ZZZZZZ").status_code, 400)
        r = self.post(self.student, "/api/family/join/", code=code)  # even the right code, once blocked
        self.assertEqual(r.status_code, 429)
        self.assertEqual(r.json()["code"], "too_many")
        # Another student is not affected by this student's count (the IP cap is higher).
        other = make_user("sam@example.com", "student", "Sam")
        self.assertEqual(self.post(other, "/api/family/join/", code=code).status_code, 200)

    def test_failed_codes_are_capped_per_ip(self):
        self.code()
        self.assertEqual(linking.FAILS_PER_IP, 200)  # one student can't lock out a school network
        with mock.patch.object(linking, "FAILS_PER_USER", 1000), mock.patch.object(linking, "FAILS_PER_IP", 30):
            for i in range(linking.FAILS_PER_IP):
                s = self.student if i % 2 else make_user(f"s{i}@example.com")
                self.post(s, "/api/family/join/", code="ZZZZZZ")
            self.assertEqual(self.post(self.student, "/api/family/join/", code=self.code()["code"]).status_code, 429)

    def test_successful_joins_do_not_count(self):
        code = self.code()["code"]
        for _ in range(linking.FAILS_PER_USER + 2):
            self.assertEqual(self.post(self.student, "/api/family/join/", code=code).status_code, 200)

    def test_failed_joins_go_to_the_audit_log_without_the_guess(self):
        self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        self.post(self.student, "/api/family/join/", token="garbage")
        evs = list(AuditEvent.objects.filter(action="family.join_failed").order_by("id"))
        self.assertEqual([e.after for e in evs], [{"via": "code"}, {"via": "link"}])
        self.assertEqual(evs[0].target_id, str(self.student.id))
        self.assertFalse(evs[0].risk)
        self.assertNotIn("ZZZZZZ", repr([(e.after, e.reason, e.target_label) for e in evs]))

    def test_join_requests_have_their_own_throttle(self):
        from .views import JoinView, CodeView
        self.assertEqual((JoinView.throttle_scope, CodeView.throttle_scope), ("family_join", "family_invite"))


class DeleteParentAccountTests(Base):
    def test_deleting_a_parent_ends_links_and_keeps_the_student(self):
        self.post(self.student, "/api/family/join/", code=self.code()["code"], accept=True)
        r = self.post(self.parent, "/api/auth/account/delete/", password="Secret-pass-77")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(email="dana@example.com").exists())
        self.assertFalse(ParentLink.objects.exists())
        self.assertTrue(User.objects.filter(pk=self.student.pk).exists())
        self.client.force_login(self.student)
        self.assertEqual(self.client.get("/api/family/parents/").json()["links"], [])


class GuessCountTests(Base):
    def test_right_codes_give_their_attempt_back(self):
        from .models import JoinGuessCount

        code = self.code()["code"]
        self.post(self.student, "/api/family/join/", code=code)
        self.assertEqual(set(JoinGuessCount.objects.values_list("count", flat=True)), {0})
        self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        self.assertEqual(JoinGuessCount.objects.get(key=f"u:{self.student.id}").count, 1)

    def test_the_window_resets_after_a_day(self):
        from .models import JoinGuessCount

        for _ in range(linking.FAILS_PER_USER):
            self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        self.assertEqual(self.post(self.student, "/api/family/join/", code="ZZZZZZ").status_code, 429)
        JoinGuessCount.objects.update(window_start=timezone.now() - timedelta(seconds=linking.FAIL_WINDOW + 1))
        self.assertEqual(self.post(self.student, "/api/family/join/", code="ZZZZZZ").status_code, 400)
        self.assertEqual(JoinGuessCount.objects.get(key=f"u:{self.student.id}").count, 1)

    def test_a_refused_attempt_is_not_counted(self):
        from .models import JoinGuessCount

        for _ in range(linking.FAILS_PER_USER + 5):
            self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        self.assertEqual(JoinGuessCount.objects.get(key=f"u:{self.student.id}").count, linking.FAILS_PER_USER)


class Round4Tests(Base):
    def test_a_valid_invite_link_works_even_after_the_guess_cap(self):
        token = self.code()["token"]
        for _ in range(linking.FAILS_PER_USER):
            self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        r = self.post(self.student, "/api/family/join/", code=self.code()["code"])
        self.assertEqual((r.status_code, r.json()["code"]), (429, "too_many"))
        self.assertIn("invite link", r.json()["detail"])
        self.assertEqual(self.post(self.student, "/api/family/join/", token=token, accept=True, share=SHARE).status_code, 200)
        # A bad token still counts and is still capped.
        self.assertEqual(self.post(self.student, "/api/family/join/", token="garbage" * 4).status_code, 429)

    def test_the_database_allows_one_active_link_per_parent_and_student(self):
        from django.db import IntegrityError, transaction

        ParentLink.objects.create(parent=self.parent, student=self.student, email=self.student.email, student_name="J",
                                  status=ParentLink.Status.ACTIVE)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ParentLink.objects.create(parent=self.parent, student=self.student, email=self.student.email, student_name="J",
                                      status=ParentLink.Status.ACTIVE)
        ParentLink.objects.create(parent=self.parent, student=self.student, email=self.student.email, student_name="J",
                                  status=ParentLink.Status.ENDED)  # ended rows don't count


class Round5Tests(Base):
    def test_a_valid_invite_link_skips_the_hourly_throttle(self):
        from rest_framework.throttling import ScopedRateThrottle

        token = self.code()["token"]
        with mock.patch.dict(ScopedRateThrottle.THROTTLE_RATES, {"family_join": "2/hour"}):
            for _ in range(2):
                self.post(self.student, "/api/family/join/", code="ZZZZZZ")
            self.assertEqual(self.post(self.student, "/api/family/join/", code="ZZZZZZ").status_code, 429)  # throttled
            self.assertEqual(self.post(self.student, "/api/family/join/", token="x" * 30).status_code, 429)  # bad link too
            self.assertEqual(self.post(self.student, "/api/family/join/", token=token).status_code, 200)  # preview
            self.assertEqual(self.post(self.student, "/api/family/join/", token=token, accept=True, share=SHARE).status_code, 200)

    def test_the_daily_cap_message(self):
        for _ in range(linking.FAILS_PER_USER):
            self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        detail = self.post(self.student, "/api/family/join/", code="ZZZZZZ").json()["detail"]
        self.assertIn("Too many tries from this account or network", detail)
        self.assertIn("for the next 24 hours", detail)


class ConcurrentGuessTests(TransactionTestCase):
    """Run against Postgres: the row locks are what make the cap hold."""

    def test_concurrent_wrong_guesses_cannot_pass_the_cap(self):
        import threading

        from django.db import connection

        student = make_user("racer@example.com")
        results, start = [], threading.Barrier(25)

        def guess():
            try:
                start.wait()
                results.append(linking.reserve(student.id, "203.0.113.9"))
            finally:
                connection.close()

        threads = [threading.Thread(target=guess) for _ in range(25)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(results.count(True), linking.FAILS_PER_USER)
        self.assertEqual(results.count(False), 25 - linking.FAILS_PER_USER)

    def test_join_lock_does_not_block_a_link_save_for_the_same_student(self):
        """JoinView locks the student's user row; a ParentLink saved in another transaction (ParentActionView)
        needs a key-share lock on that row for its foreign key. With FOR UPDATE they deadlocked."""
        import threading

        from django.db import connection, transaction

        parent, student = make_user("p2@example.com", "parent"), make_user("s2@example.com")
        link = ParentLink.objects.create(parent=parent, email=student.email, student_name="S")
        locked, done, outcome = threading.Event(), threading.Event(), {}

        def joiner():
            try:
                with transaction.atomic():
                    User.objects.select_for_update(no_key=True).filter(pk=student.pk).first()  # as JoinView does
                    locked.set()
                    done.wait(10)
            finally:
                connection.close()

        def action():
            try:
                locked.wait(10)
                with transaction.atomic():
                    with connection.cursor() as c:
                        c.execute("SET LOCAL lock_timeout = '3s'")
                    ParentLink.objects.filter(pk=link.pk).update(student=student)
                outcome["ok"] = True
            except Exception as e:  # noqa: BLE001
                outcome["error"] = type(e).__name__
            finally:
                done.set()
                connection.close()

        a, b = threading.Thread(target=joiner), threading.Thread(target=action)
        a.start(), b.start()
        a.join(), b.join()
        self.assertEqual(outcome, {"ok": True})


class ConcurrentAcceptTests(TransactionTestCase):
    """Accepting an email invite and joining with the code at the same moment made two ACTIVE links in 13 of
    20 review runs. Both views now lock the student row first, so exactly one connection results. The accept is
    held open (inside its transaction, after saving) while the join arrives, so the race happens every time."""

    def test_invite_accept_and_code_join_at_once_make_one_link(self):
        import threading

        from django.db import connection
        from django.test import Client

        parent = make_user("p@example.com", "parent", "Dana")
        student = make_user("s@example.com", "student", "Jordan")
        pc = Client()
        pc.force_login(parent)
        pc.post("/api/family/invites/", {"name": "Jordan", "email": student.email}, content_type="application/json")
        code = pc.get("/api/family/code/").json()["code"]
        invite = ParentLink.objects.get(parent=parent)
        saved, codes, real_notify = threading.Event(), {}, linking_views.notify

        def slow_notify(*a, **k):
            if threading.current_thread().name == "accept":
                saved.set()  # the invite is ACTIVE but not committed yet
                time.sleep(1.0)
            return real_notify(*a, **k)

        def go(name, url, body, wait=None):
            try:
                c = Client()
                c.force_login(student)
                if wait:
                    wait.wait(10)
                codes[name] = c.post(url, body, content_type="application/json").status_code
            finally:
                connection.close()

        threads = [threading.Thread(target=go, name="accept", args=("accept", f"/api/family/parents/{invite.id}/accept/", {"share": SHARE})),
                   threading.Thread(target=go, name="join", args=("join", "/api/family/join/", {"code": code, "accept": True, "share": SHARE}, saved))]
        with mock.patch.object(linking_views, "notify", slow_notify):
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(ParentLink.objects.filter(parent=parent, student=student, status=ParentLink.Status.ACTIVE).count(), 1)
        self.assertEqual(codes, {"accept": 200, "join": 400})  # the join sees the connection; no 500 from the backstop


class DuplicateActiveLinkMigrationTests(TransactionTestCase):
    """family/0004 ends every active link per (parent, student) but the oldest before adding the constraint."""

    def test_duplicates_are_ended_before_the_constraint(self):
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor

        executor = MigrationExecutor(connection)
        executor.migrate([("family", "0003_join_guess_count")])
        apps = executor.loader.project_state([("family", "0003_join_guess_count")]).apps
        Link, U = apps.get_model("family", "ParentLink"), apps.get_model(*User._meta.label.split("."))
        p = U.objects.create(username="mp@example.com", email="mp@example.com")
        s1 = U.objects.create(username="ms@example.com", email="ms@example.com")
        s2 = U.objects.create(username="ms2@example.com", email="ms2@example.com")
        now = timezone.now()
        oldest = Link.objects.create(parent=p, student=s1, email="ms@example.com", student_name="S", status="active",
                                     created_at=now - timedelta(days=2))
        newer = [Link.objects.create(parent=p, student=s1, email="ms@example.com", student_name="S", status="active",
                                     created_at=now - timedelta(days=1)) for _ in range(2)]
        other = Link.objects.create(parent=p, student=s2, email="ms2@example.com", student_name="T", status="active")
        ended = Link.objects.create(parent=p, student=s1, email="ms@example.com", student_name="S", status="ended")

        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(executor.loader.graph.leaf_nodes())
        status = dict(ParentLink.objects.values_list("id", "status"))
        self.assertEqual(status[oldest.id], "active")
        self.assertEqual([status[l.id] for l in newer], ["ended", "ended"])
        self.assertEqual((status[other.id], status[ended.id]), ("active", "ended"))
        self.assertTrue(all(ParentLink.objects.get(pk=l.id).ended_at for l in newer))


class ReviewLowsTests(Base):
    """#45 review lows: odd join bodies, a strict `accept`, no raw IPs kept, the code race."""

    def test_a_join_body_that_is_not_an_object_is_a_400(self):
        self.client.force_login(self.student)
        for body in ("[]", '["x"]', '"x"', "5"):
            r = self.client.post("/api/family/join/", body, content_type="application/json")
            self.assertEqual(r.status_code, 400, body)

    def test_accept_must_be_a_real_boolean(self):
        code = self.code()["code"]
        for accept in ("false", "true", 1, 0, None, [], {}):
            r = self.post(self.student, "/api/family/join/", code=code, accept=accept, share={})
            self.assertEqual(r.status_code, 400, repr(accept))
        self.assertFalse(ParentLink.objects.filter(status=ParentLink.Status.ACTIVE).exists())
        r = self.post(self.student, "/api/family/join/", code=code, accept=False)
        self.assertEqual((r.status_code, "parent" in r.json()), (200, True))  # a preview, nothing made
        self.assertFalse(ParentLink.objects.filter(status=ParentLink.Status.ACTIVE).exists())

    def test_ip_counts_are_hashed_and_expire(self):
        from .models import JoinGuessCount

        self.post(self.student, "/api/family/join/", code="ZZZZZZ")  # from the test client's 127.0.0.1
        keys = list(JoinGuessCount.objects.values_list("key", flat=True))
        self.assertTrue(any(k.startswith("iph:") for k in keys), keys)
        self.assertFalse(any("127.0.0.1" in k or k.startswith("ip:") for k in keys), keys)
        JoinGuessCount.objects.update(window_start=timezone.now() - timedelta(seconds=linking.FAIL_WINDOW + 1))
        other = make_user("casey@example.com", "student", "Casey")
        self.post(other, "/api/family/join/", code="ZZZZZZ")
        self.assertFalse(JoinGuessCount.objects.filter(key=f"u:{self.student.id}").exists())  # its day is over

    def test_deleting_the_account_deletes_its_guess_row(self):
        from .models import JoinGuessCount

        self.post(self.student, "/api/family/join/", code="ZZZZZZ")
        key = f"u:{self.student.id}"
        self.assertTrue(JoinGuessCount.objects.filter(key=key).exists())
        self.student.delete()
        self.assertFalse(JoinGuessCount.objects.filter(key=key).exists())

    def test_a_first_code_is_never_overwritten_by_a_second_request(self):
        prof = Profile.objects.get(user=self.parent)
        stale = Profile.objects.get(pk=prof.pk)  # a second request that read the profile before the code existed
        first = linking.set_code(prof)
        self.assertIsNone(stale.parent_code)
        self.assertEqual(linking.set_code(stale), first)
        self.assertEqual(Profile.objects.get(pk=prof.pk).parent_code, first)
        self.assertNotEqual(linking.set_code(stale, rotate=True), first)  # rotating still makes a new one
