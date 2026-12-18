import time
from datetime import timedelta
from unittest import mock

from django.test import override_settings
from django.utils import timezone

from accounts.entitlements import has_pro

from . import pay, stripe_api
from .models import PayRequest, Subscription
from .tests import Base, make_user, sub_event


def paid_event(student, parent, req, kind="customer.subscription.created", eid="evt_p1", customer="cus_parent", status="active", created=None):
    ev = sub_event(student, kind=kind, eid=eid, customer=customer, status=status, created=created)
    ev["data"]["object"]["metadata"].update({"payer_id": str(parent.pk), "pay_request": str(req.pk)})
    return ev


@override_settings(SITE_URL="https://example.test")
class PayTests(Base):
    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")

    def ask(self, note="Please? It's for the SAT in March."):
        self.c.force_login(self.user)
        res = self.c.post("/api/billing/ask/", {"note": note}, format="json")
        self.assertEqual(res.status_code, 201, res.content)
        return res.json()["url"].rsplit("/", 1)[1]

    def test_student_makes_a_link_with_a_note_and_only_the_hash_is_stored(self):
        token = self.ask()
        req = PayRequest.objects.get()
        self.assertNotEqual(req.token_hash, token)
        self.assertEqual(req.token_hash, pay.token_hash(token))
        self.assertEqual(req.note, "Please? It's for the SAT in March.")
        got = self.c.get("/api/billing/ask/").json()["request"]
        self.assertEqual(got["status"], "open")
        self.assertNotIn(token, str(got))

    def test_new_link_replaces_the_old_one_and_cancel_turns_it_off(self):
        old = self.ask()
        new = self.ask()
        self.c.force_login(self.parent)
        self.assertEqual(self.c.get(f"/api/billing/pay/{old}/").json()["status"], "cancelled")
        self.assertEqual(self.c.get(f"/api/billing/pay/{new}/").json()["status"], "open")
        self.c.force_login(self.user)
        self.c.post("/api/billing/ask/", {"cancel": True}, format="json")
        self.c.force_login(self.parent)
        self.assertEqual(self.c.get(f"/api/billing/pay/{new}/").json()["status"], "cancelled")

    def test_note_is_cleaned(self):
        self.ask("hi‮ there\x00\n\n  second   line " + "x" * 400)
        note = PayRequest.objects.get().note
        self.assertTrue(note.startswith("hi there\nsecond line x"))
        self.assertEqual(len(note), pay.NOTE_MAX)

    def test_who_can_ask(self):
        self.c.force_login(self.parent)
        self.assertEqual(self.c.post("/api/billing/ask/", {"note": ""}, format="json").status_code, 403)
        self.c.force_login(make_user("f@example.com", founding=True))
        self.assertEqual(self.c.post("/api/billing/ask/", {"note": ""}, format="json").json()["code"], "already_pro")
        self.c.force_login(make_user("u@example.com", verified=False))
        self.assertEqual(self.c.post("/api/billing/ask/", {"note": ""}, format="json").status_code, 403)
        self.c.logout()
        self.assertEqual(self.c.post("/api/billing/ask/", {"note": ""}, format="json").status_code, 403)

    def test_preview_needs_sign_in_and_shows_first_name_and_note_only(self):
        token = self.ask()
        self.c.logout()
        self.assertEqual(self.c.get(f"/api/billing/pay/{token}/").status_code, 403)
        self.c.force_login(self.parent)
        d = self.c.get(f"/api/billing/pay/{token}/").json()
        self.assertEqual((d["student"], d["status"], d["can_pay"]), ("Sam", "open", True))
        self.assertNotIn("sam@example.com", str(d))
        self.assertEqual(self.c.get("/api/billing/pay/not-a-real-token-at-all-xx/").status_code, 404)

    def test_expired_link(self):
        token = self.ask()
        PayRequest.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        self.c.force_login(self.parent)
        self.assertEqual(self.c.get(f"/api/billing/pay/{token}/").json()["status"], "expired")
        self.assertEqual(self.c.post(f"/api/billing/pay/{token}/checkout/", {}, format="json").status_code, 400)

    def test_parent_checkout_is_for_the_student_and_grants_nothing(self):
        token = self.ask()
        req = PayRequest.objects.get()
        self.c.force_login(self.parent)
        with mock.patch.object(stripe_api, "call", return_value={"url": "https://checkout.stripe.com/c/p"}) as call:
            res = self.c.post(f"/api/billing/pay/{token}/checkout/", {}, format="json")
        self.assertEqual(res.json()["url"], "https://checkout.stripe.com/c/p")
        params = call.call_args.args[2]
        ids = {"user_id": str(self.user.pk), "payer_id": str(self.parent.pk), "pay_request": str(req.pk)}
        self.assertEqual(params["subscription_data"]["metadata"], ids)
        self.assertEqual(params["metadata"], ids)
        self.assertEqual(params["customer_email"], "dana@example.com")
        self.assertEqual(params["success_url"], f"https://example.test/pay/{token}?checkout=success")
        self.assertFalse(has_pro(self.user))

    def test_only_verified_parents_pay_and_test_mode_guard(self):
        token = self.ask()
        with mock.patch.object(stripe_api, "call") as call:
            self.c.force_login(make_user("other@example.com"))  # a student
            self.assertEqual(self.c.post(f"/api/billing/pay/{token}/checkout/", {}, format="json").status_code, 403)
            self.c.force_login(make_user("p2@example.com", "parent", verified=False))
            self.assertEqual(self.c.post(f"/api/billing/pay/{token}/checkout/", {}, format="json").status_code, 403)
            with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_x"}):
                self.c.force_login(self.parent)
                self.assertEqual(self.c.post(f"/api/billing/pay/{token}/checkout/", {}, format="json").status_code, 503)
            call.assert_not_called()

    def test_webhook_gives_the_student_pro_records_the_payer_and_closes_the_link(self):
        token = self.ask()
        req = PayRequest.objects.get()
        cs = {"id": "evt_cs", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
              "data": {"object": {"client_reference_id": str(self.user.pk), "customer": "cus_parent", "subscription": "sub_1",
                                  "metadata": {"user_id": str(self.user.pk), "payer_id": str(self.parent.pk), "pay_request": str(req.pk)}}}}
        self.hook(cs)
        self.hook(paid_event(self.user, self.parent, req))
        self.assertTrue(has_pro(self.user))
        self.assertFalse(has_pro(self.parent))
        req.refresh_from_db()
        self.assertEqual((req.status, req.paid_by), ("paid", self.parent))
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual(sub.payer, self.parent)
        # The student sees who pays and can't open the portal; the parent can.
        self.c.force_login(self.user)
        d = self.c.get("/api/billing/").json()
        self.assertEqual((d["paid_by"], d["can_manage"]), ("Sam", False))  # make_user names everyone Sam
        self.assertEqual(self.c.post("/api/billing/portal/", {}, format="json").status_code, 400)
        self.c.force_login(self.parent)
        d = self.c.get("/api/billing/").json()
        self.assertEqual(len(d["paying_for"]), 1)
        self.assertTrue(d["paying_for"][0]["active"])
        with mock.patch.object(stripe_api, "call", return_value={"url": "https://billing.stripe.com/x"}) as call:
            self.assertEqual(self.c.post("/api/billing/portal/", {}, format="json").json()["url"], "https://billing.stripe.com/x")
        self.assertEqual(call.call_args.args[2]["customer"], "cus_parent")
        self.assertTrue(self.c.get(f"/api/billing/pay/{token}/").json()["paid_by_you"])

    def test_a_student_cannot_be_named_as_payer(self):
        token = self.ask()  # noqa: F841
        req = PayRequest.objects.get()
        other = make_user("s2@example.com")
        self.hook(paid_event(self.user, other, req))
        self.assertIsNone(Subscription.objects.get(user=self.user).payer)

    def test_parent_takes_over_after_the_students_own_subscription_ended(self):
        now = int(time.time())
        self.hook(sub_event(self.user, eid="own", customer="cus_student", created=now))
        self.hook(sub_event(self.user, eid="own_end", customer="cus_student", kind="customer.subscription.deleted", status="canceled", created=now + 1))
        self.ask()
        req = PayRequest.objects.get()
        self.hook(paid_event(self.user, self.parent, req, customer="cus_parent", created=now + 2))
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual((sub.stripe_customer_id, sub.payer), ("cus_parent", self.parent))
        self.assertTrue(has_pro(self.user))

    def test_active_own_subscription_is_not_taken_over(self):
        self.hook(sub_event(self.user, eid="own", customer="cus_student"))
        req = PayRequest.objects.create(student=self.user, token_hash="x" * 64, expires_at=timezone.now() + timedelta(days=1))
        self.assertEqual(self.hook(paid_event(self.user, self.parent, req, eid="p", customer="cus_parent")).json()["result"], "ignored")

    def test_deleting_the_parent_cancels_what_they_pay_for(self):
        self.ask()
        req = PayRequest.objects.get()
        self.hook(paid_event(self.user, self.parent, req))
        self.c.force_login(self.parent)
        with mock.patch.object(stripe_api, "call", return_value={}) as call:
            res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 200)
        call.assert_called_once_with("DELETE", "subscriptions/sub_1")
