import time
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.test import override_settings
from django.utils import timezone

from accounts.entitlements import has_pro

from . import pay, stripe_api
from .models import PayRequest, Subscription
from .tests import Base, make_user, meta, sub_event

REAL_STRIPE_CALL = stripe_api.call  # before any test patches it


def paid_event(student, parent, req, kind="customer.subscription.created", eid="evt_p1", customer="cus_parent", status="active",
               created=None, sub_id="sub_1"):
    ev = sub_event(student, kind=kind, eid=eid, customer=customer, status=status, created=created)
    ev["data"]["object"]["id"] = sub_id
    ev["data"]["object"]["metadata"].update({"payer_id": str(parent.pk), "pay_request": str(req.pk)})
    return ev


@override_settings(SITE_URL="https://example.test")
class PayTests(Base):
    customer_on_row = False

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        self.parent.first_name = "Dana"
        self.parent.save()

    def ask(self, note="Please? It's for the SAT in March."):
        self.c.force_login(self.user)
        res = self.c.post("/api/billing/ask/", {"note": note}, format="json")
        self.assertEqual(res.status_code, 201, res.content)
        url = res.json()["url"]
        self.assertTrue(url.startswith("https://example.test/pay#t="), url)  # the token is only in the fragment
        return url.split("#t=", 1)[1]

    def preview(self, token, user=None):
        if user is not None:
            self.c.force_login(user)
        return self.c.post("/api/billing/pay/preview/", {"token": token}, format="json")

    def checkout(self, token, user=None):
        if user is not None:
            self.c.force_login(user)
        return self.c.post("/api/billing/pay/checkout/", {"token": token}, format="json")

    def parent_paid(self, req, parent=None, sub_id="sub_1", customer="cus_parent"):
        parent = parent or self.parent
        Subscription.objects.update_or_create(user=parent, defaults={"stripe_customer_id": customer})
        cs = {"id": f"evt_cs_{sub_id}", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
              "data": {"object": {"id": "cs_1", "client_reference_id": str(self.user.pk), "customer": customer, "subscription": sub_id,
                                  "metadata": meta(user_id=str(self.user.pk), payer_id=str(parent.pk), pay_request=str(req.pk))}}}
        self.hook(cs)
        return self.hook(paid_event(self.user, parent, req, eid=f"evt_{sub_id}", customer=customer, sub_id=sub_id)).json()["result"]

    # Rahbe's Dec 18 decision: a parent can pay through a student's pay link without being connected first,
    # and unlinking never cancels the subscription (it keeps going until the payer cancels it).
    def links(self):
        from family.models import ParentLink

        return ParentLink.objects.filter(parent=self.parent, student=self.user)

    def test_an_unconnected_parent_can_pay_and_paying_connects_nobody(self):
        self.assertFalse(self.links().exists())
        token = self.ask()
        d = self.preview(token, self.parent).json()
        self.assertTrue(d["can_pay"])
        self.assertEqual(d["student"], "Sam")
        res = self.checkout(token, self.parent)
        self.assertEqual(res.status_code, 200, res.content)
        self.assertEqual(self.parent_paid(PayRequest.objects.get()), "applied")
        self.assertTrue(has_pro(self.user))
        self.assertFalse(self.links().exists())  # paying shares nothing: no connection is made
        self.c.force_login(self.parent)
        d = self.c.get("/api/billing/").json()
        self.assertEqual(([p["name"] for p in d["paying_for"]], d["can_manage"]), (["Sam"], True))
        self.assertEqual(self.c.get("/api/family/students/").json()["links"], [])  # and no progress to see

    def test_unlinking_from_either_side_never_cancels(self):
        from family.models import ParentLink

        token = self.ask()
        self.checkout(token, self.parent)
        self.parent_paid(PayRequest.objects.get())
        for who in ("parent", "student"):
            link = ParentLink.objects.create(parent=self.parent, student=self.user, email=self.user.email,
                                             student_name="Sam", status=ParentLink.Status.ACTIVE)
            if who == "parent":
                self.c.force_login(self.parent)
                res = self.c.post(f"/api/family/students/{link.pk}/remove/", {}, format="json")
            else:
                self.c.force_login(self.user)
                res = self.c.post(f"/api/family/parents/{link.pk}/disconnect/", {}, format="json")
            self.assertEqual(res.status_code, 200, (who, res.content))
            link.refresh_from_db()
            self.assertEqual(link.status, ParentLink.Status.ENDED, who)
            sub = Subscription.objects.get(user=self.user)
            self.assertEqual((sub.status, sub.payer), ("active", self.parent), who)
            self.assertTrue(has_pro(self.user), who)
        self.assertEqual(self.stripe.made("DELETE", "subscriptions/sub_1"), [])  # Stripe was never asked to cancel

    def test_student_makes_a_link_with_a_note_and_only_the_hash_is_stored(self):
        token = self.ask()
        req = PayRequest.objects.get()
        self.assertEqual(req.token_hash, pay.token_hash(token))
        self.assertEqual(req.note, "Please? It's for the SAT in March.")
        got = self.c.get("/api/billing/ask/").json()["request"]
        self.assertEqual(got["status"], "open")
        self.assertNotIn(token, str(got))

    def test_new_link_replaces_the_old_one_and_cancel_turns_it_off(self):
        old = self.ask()
        new = self.ask()
        self.assertEqual(self.preview(old, self.parent).json()["status"], "cancelled")
        self.assertEqual(self.preview(new).json()["status"], "open")
        self.c.force_login(self.user)
        self.c.post("/api/billing/ask/", {"cancel": True}, format="json")
        self.assertEqual(self.preview(new, self.parent).json()["status"], "cancelled")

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

    def test_name_and_note_only_for_parents_and_the_student_who_made_it(self):
        token = self.ask()
        self.c.logout()
        self.assertEqual(self.preview(token).status_code, 403)
        d = self.preview(token, self.parent).json()
        self.assertEqual((d["student"], d["note"], d["status"], d["can_pay"]), ("Sam", "Please? It's for the SAT in March.", "open", True))
        self.assertNotIn("sam@example.com", str(d))
        self.assertEqual(self.preview(token, self.user).json()["note"], "Please? It's for the SAT in March.")
        other = self.preview(token, make_user("nosy@example.com")).json()
        self.assertEqual(other["status"], "open")
        self.assertNotIn("student", other)
        self.assertNotIn("note", other)
        self.assertEqual(self.preview("not-a-real-token-at-all-xx", self.parent).status_code, 404)

    def test_expired_link(self):
        token = self.ask()
        PayRequest.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        self.assertEqual(self.preview(token, self.parent).json()["status"], "expired")
        self.assertEqual(self.checkout(token).status_code, 400)

    def test_parent_checkout_is_for_the_student_with_the_parents_own_customer_and_no_token_in_urls(self):
        token = self.ask()
        req = PayRequest.objects.get()
        res = self.checkout(token, self.parent)
        self.assertEqual(res.json()["url"], "https://checkout.stripe.com/c/1")
        params = self.stripe.made("POST", "checkout/sessions")[0][2]
        ids = meta(user_id=str(self.user.pk), payer_id=str(self.parent.pk), pay_request=str(req.pk))
        self.assertEqual(params["subscription_data"]["metadata"], ids)
        self.assertEqual(params["metadata"], ids)
        self.assertEqual(params["customer"], "cus_new")
        self.assertEqual(Subscription.objects.get(user=self.parent).stripe_customer_id, "cus_new")
        self.assertEqual((params["success_url"], params["cancel_url"]), ("https://example.test/pay?checkout=success", "https://example.test/pay"))
        self.assertNotIn(token, str(params))
        self.assertFalse(has_pro(self.user))

    def test_one_checkout_per_link_at_a_time(self):
        token = self.ask()
        first = self.checkout(token, self.parent)
        again = self.checkout(token)
        self.assertEqual((again.status_code, again.json()["code"], again.json()["url"]), (409, "checkout_open", first.json()["url"]))
        other = self.checkout(token, make_user("dad@example.com", "parent"))
        self.assertEqual((other.status_code, other.json()["code"]), (409, "someone_paying"))
        self.assertIn("Someone is already paying", other.json()["detail"])
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions")), 1)
        # Expired: the other parent can start one.
        self.hook({"id": "evt_x", "type": "checkout.session.expired", "created": int(time.time()),
                   "data": {"object": {"id": "cs_1", "client_reference_id": str(self.user.pk), "metadata": meta()}}})
        self.assertEqual(self.checkout(token, make_user("dad2@example.com", "parent")).status_code, 200)

    def test_two_parents_paying_the_second_is_canceled(self):
        self.ask()
        req = PayRequest.objects.get()
        self.assertEqual(self.parent_paid(req), "applied")
        dad = make_user("dad@example.com", "parent")
        self.assertEqual(self.parent_paid(req, dad, sub_id="sub_2", customer="cus_dad"), "canceled")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_2")), 1)
        self.assertEqual(Subscription.objects.get(user=self.user).payer, self.parent)

    def test_only_verified_parents_pay_and_test_mode_guard(self):
        token = self.ask()
        self.assertEqual(self.checkout(token, make_user("other@example.com")).status_code, 403)
        self.assertEqual(self.checkout(token, make_user("p2@example.com", "parent", verified=False)).status_code, 403)
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_x"}):
            self.assertEqual(self.checkout(token, self.parent).status_code, 503)
        self.assertEqual(self.stripe.calls, [])

    def test_webhook_gives_the_student_pro_records_the_payer_and_closes_the_link(self):
        token = self.ask()
        req = PayRequest.objects.get()
        PayRequest.objects.update(checkout_session_id="cs_1", checkout_payer=self.parent,
                                  checkout_expires_at=timezone.now() + timedelta(minutes=20))
        self.assertEqual(self.parent_paid(req), "applied")
        self.assertTrue(has_pro(self.user))
        self.assertFalse(has_pro(self.parent))
        req.refresh_from_db()
        self.assertEqual((req.status, req.paid_by, req.checkout_session_id), ("paid", self.parent, ""))
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual((sub.payer, sub.stripe_customer_id), (self.parent, ""))  # never the parent's customer
        self.c.force_login(self.user)
        d = self.c.get("/api/billing/").json()
        self.assertEqual((d["paid_by"], d["can_manage"]), ("Dana", False))
        self.assertEqual(self.c.post("/api/billing/portal/", {}, format="json").status_code, 400)
        self.c.force_login(self.parent)
        d = self.c.get("/api/billing/").json()
        self.assertEqual(len(d["paying_for"]), 1)
        self.assertTrue(d["paying_for"][0]["active"])
        with mock.patch.object(stripe_api, "call", return_value={"url": "https://billing.stripe.com/x"}) as call:
            self.assertEqual(self.c.post("/api/billing/portal/", {}, format="json").json()["url"], "https://billing.stripe.com/x")
        self.assertEqual(call.call_args.args[2]["customer"], "cus_parent")
        self.assertTrue(self.preview(token).json()["paid_by_you"])

    def test_portal_uses_the_parents_own_customer_when_paying_for_several(self):
        self.ask()
        req = PayRequest.objects.get()
        self.parent_paid(req)
        kid2 = make_user("kid2@example.com")
        Subscription.objects.create(user=kid2, payer=self.parent, stripe_subscription_id="sub_k2", status="canceled")
        self.c.force_login(self.parent)
        with mock.patch.object(stripe_api, "call", return_value={"url": "u"}) as call:
            self.c.post("/api/billing/portal/", {}, format="json")
        self.assertEqual(call.call_args.args[2]["customer"], "cus_parent")

    def test_a_student_cannot_be_named_as_payer(self):
        self.ask()
        req = PayRequest.objects.get()
        other = make_user("s2@example.com")
        self.hook(paid_event(self.user, other, req, customer=""))
        self.assertIsNone(Subscription.objects.get(user=self.user).payer)

    def test_parent_pays_after_the_students_own_subscription_ended(self):
        now = int(time.time())
        Subscription.objects.create(user=self.user, stripe_customer_id="cus_student")
        self.hook(sub_event(self.user, eid="own", customer="cus_student", created=now))
        self.hook(sub_event(self.user, eid="own_end", customer="cus_student", kind="customer.subscription.deleted", status="canceled", created=now + 1))
        self.ask()
        req = PayRequest.objects.get()
        self.assertEqual(self.parent_paid(req, sub_id="sub_p"), "applied")
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual((sub.stripe_customer_id, sub.stripe_subscription_id, sub.payer), ("cus_student", "sub_p", self.parent))
        self.assertTrue(has_pro(self.user))

    def test_parent_payment_while_the_student_already_pays_is_canceled(self):
        Subscription.objects.create(user=self.user, stripe_customer_id="cus_student")
        self.hook(sub_event(self.user, eid="own", customer="cus_student"))
        req = PayRequest.objects.create(student=self.user, token_hash="x" * 64, expires_at=timezone.now() + timedelta(days=1))
        self.assertEqual(self.parent_paid(req, sub_id="sub_p"), "canceled")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_p")), 1)

    def test_deleting_the_parent_cancels_what_they_pay_for_and_tells_the_student(self):
        self.ask()
        req = PayRequest.objects.get()
        self.parent_paid(req)
        self.stripe.subs = {"sub_1": "active"}
        mail.outbox.clear()
        self.c.force_login(self.parent)
        with self.captureOnCommitCallbacks(execute=True):  # the email goes out once the delete commits
            res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertFalse(has_pro(self.user))
        self.assertEqual([m.to for m in mail.outbox], [["sam@example.com"]])
        self.assertIn("parent account that paid for your Aptora Pro was deleted", mail.outbox[0].body)

    def test_deleting_the_student_cancels_and_tells_the_parent(self):
        self.ask()
        req = PayRequest.objects.get()
        self.parent_paid(req)
        mail.outbox.clear()
        self.c.force_login(self.user)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 200)
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertEqual([m.to for m in mail.outbox], [["dana@example.com"]])
        self.assertIn("Sam's Aptora account was deleted", mail.outbox[0].body)

    def test_the_email_kill_switch_applies(self):
        from ops.models import config

        self.ask()
        req = PayRequest.objects.get()
        self.parent_paid(req)
        cfg = config()
        cfg.email_enabled = False
        cfg.save()
        mail.outbox.clear()
        with override_settings(EMAIL_BACKEND="ops.mail.SwitchableBackend", EMAIL_BACKEND_REAL="django.core.mail.backends.locmem.EmailBackend"):
            self.c.force_login(self.user)
            self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 200)
        self.assertEqual(mail.outbox, [])

    def test_parent_with_an_open_pay_checkout_cannot_delete_yet(self):
        token = self.ask()
        self.checkout(token, self.parent)
        res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual((res.status_code, res.json()["code"]), (409, "checkout_pending"))


@override_settings(SITE_URL="https://example.test")
class PayRound3Tests(Base):
    """#55 review round 3."""

    customer_on_row = False
    ask, checkout = PayTests.ask, PayTests.checkout

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")

    def ask_raw(self, note="hi"):
        self.c.force_login(self.user)
        return self.c.post("/api/billing/ask/", {"note": note}, format="json")

    # 1. A new link is refused while a parent is paying through the old one.
    def test_a_new_link_is_refused_while_a_parent_pays_through_the_old_one(self):
        token = self.ask()
        self.assertEqual(self.checkout(token, self.parent).status_code, 200)
        res = self.ask_raw()
        self.assertEqual((res.status_code, res.json()["code"]), (409, "parent_paying"))
        self.assertIn("a parent is paying through your earlier link", res.json()["detail"].lower())
        self.assertEqual(PayRequest.objects.get().status, PayRequest.Status.OPEN)  # the old link still works
        PayRequest.objects.update(checkout_expires_at=timezone.now() - timedelta(minutes=1))
        self.assertEqual(self.ask_raw().status_code, 201)

    # 2. The student's own Checkout and a parent's pay Checkout block each other.
    def test_a_parent_cannot_pay_while_the_students_own_checkout_is_open(self):
        token = self.ask()
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/billing/checkout/", {}, format="json").status_code, 200)
        res = self.checkout(token, self.parent)
        self.assertEqual((res.status_code, res.json()["code"]), (409, "student_paying"))
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions")), 1)

    def test_the_student_cannot_start_checkout_while_a_parent_pays(self):
        token = self.ask()
        self.assertEqual(self.checkout(token, self.parent).status_code, 200)
        self.c.force_login(self.user)
        res = self.c.post("/api/billing/checkout/", {}, format="json")
        self.assertEqual((res.status_code, res.json()["code"]), (409, "parent_paying"))
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions")), 1)

    def test_a_parent_cannot_pay_while_the_students_subscription_is_recorded(self):
        token = self.ask()
        Subscription.objects.update_or_create(user=self.user, defaults={"stripe_customer_id": "cus_s", "stripe_subscription_id": "sub_s", "status": ""})
        res = self.checkout(token, self.parent)
        self.assertEqual((res.status_code, res.json()["code"]), (409, "subscription_exists"))

    # 3. Cancelling a link expires its open Checkout.
    def test_cancelling_a_link_expires_its_open_checkout(self):
        token = self.ask()
        self.assertEqual(self.checkout(token, self.parent).status_code, 200)
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/billing/ask/", {"cancel": True}, format="json").status_code, 200)
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions/cs_1/expire")), 1)
        req = PayRequest.objects.get()
        self.assertEqual((req.status, req.checkout_session_id), (PayRequest.Status.CANCELLED, ""))

    def test_cancelling_is_refused_when_stripe_cannot_be_reached(self):
        token = self.ask()
        self.checkout(token, self.parent)
        self.stripe.fail[("POST", "checkout/sessions/cs_1/expire")] = stripe_api.StripeError("down")
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/billing/ask/", {"cancel": True}, format="json").status_code, 502)
        self.assertEqual(PayRequest.objects.get().status, PayRequest.Status.OPEN)



@override_settings(SITE_URL="https://example.test")
class PayRound4Tests(Base):
    """#55 review round 4: closed students, a parent's Checkout on a deleted student's link, and the lows."""

    customer_on_row = False
    ask, preview, checkout, parent_paid = PayTests.ask, PayTests.preview, PayTests.checkout, PayTests.parent_paid

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        self.parent.first_name = "Dana"
        self.parent.save()

    def complete_on_stripe(self, state="complete", expire_error=None):
        """Stripe refuses to expire cs_1 (a 4xx unless `expire_error`) and reports the session as `state`
        (None: the GET fails too, with `expire_error`)."""
        self.stripe.fail[("POST", "checkout/sessions/cs_1/expire")] = expire_error or stripe_api.StripeError(state, status=400)
        fake = self.stripe
        orig = fake.__class__.__call__

        def call(method, path, params=None, idempotency_key=None):
            if (method, path) == ("GET", "checkout/sessions/cs_1"):
                fake.calls.append((method, path, params))
                if state is None:
                    raise expire_error
                return {"id": "cs_1", "status": state}
            return orig(fake, method, path, params, idempotency_key)

        patcher = mock.patch.object(stripe_api, "call", call)
        patcher.start()
        self.addCleanup(patcher.stop)

    def close_under_13(self):
        from accounts.models import Profile

        Profile.objects.filter(user=self.user).update(birth_year=None)
        self.c.force_login(self.user)
        with mock.patch("accounts.views.under_13_response", return_value=True):
            self.assertEqual(self.c.post("/api/auth/details/", {}, format="json").status_code, 403)

    # HIGH: a closed under-13 account can't be paid for.
    def test_closing_turns_off_open_links_and_expires_a_parents_checkout(self):
        token = self.ask()
        self.assertEqual(self.checkout(token, self.parent).status_code, 200)
        self.close_under_13()
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions/cs_1/expire")), 1)
        req = PayRequest.objects.get()
        self.assertEqual((req.status, req.checkout_session_id), (PayRequest.Status.CANCELLED, ""))

    def test_preview_and_checkout_refuse_an_inactive_student(self):
        token = self.ask()
        type(self.user).objects.filter(pk=self.user.pk).update(is_active=False)  # suspended or closed
        self.assertEqual(self.preview(token, self.parent).json()["code"], "bad_link")
        res = self.checkout(token, self.parent)
        self.assertEqual((res.status_code, res.json()["code"]), (400, "bad_link"))
        self.assertEqual(self.stripe.made("POST", "checkout/sessions"), [])

    def test_a_payment_that_lands_after_closing_is_canceled_refunded_and_the_parent_told(self):
        from ops.models import AuditEvent

        token = self.ask()
        self.checkout(token, self.parent)
        req = PayRequest.objects.get()
        # Stripe already completed the Checkout, so it can't be expired; closing goes ahead anyway.
        self.complete_on_stripe()
        self.close_under_13()
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            # The Checkout event cancels it (round 2 M1); the subscription event that follows is then ignored.
            self.assertEqual(self.parent_paid(req), "ignored")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertEqual([m.to for m in mail.outbox], [[self.parent.email]])
        self.assertIn("closed", mail.outbox[0].body)
        self.assertFalse(has_pro(type(self.user).objects.get(pk=self.user.pk)))
        self.assertTrue(AuditEvent.objects.filter(action="billing.closed_account_canceled", after__needs_refund=True).exists())

    def test_a_suspended_student_keeps_billing_and_is_only_audited(self):
        token = self.ask()
        self.checkout(token, self.parent)
        req = PayRequest.objects.get()
        type(self.user).objects.filter(pk=self.user.pk).update(is_active=False)  # suspension, which ops can undo
        self.assertEqual(self.parent_paid(req), "applied")
        self.assertEqual(self.stripe.made("DELETE", "subscriptions/sub_1"), [])

    # MEDIUM: deleting a student expires a parent's open Checkout on the student's own link.
    def test_student_delete_expires_a_parents_checkout_on_their_link(self):
        token = self.ask()
        self.checkout(token, self.parent)
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 200)
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions/cs_1/expire")), 1)
        self.assertFalse(PayRequest.objects.exists())

    def test_student_delete_waits_while_stripe_cannot_expire_the_parents_checkout(self):
        token = self.ask()
        self.checkout(token, self.parent)
        self.stripe.fail[("POST", "checkout/sessions/cs_1/expire")] = stripe_api.StripeError("down")
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 502)
        self.assertTrue(type(self.user).objects.filter(pk=self.user.pk).exists())

    def test_the_pre_delete_net_expires_it_too(self):
        token = self.ask()
        self.checkout(token, self.parent)
        self.user.delete()  # a path that skipped before_delete
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions/cs_1/expire")), 1)

    def test_the_orphan_path_emails_the_payer(self):
        token = self.ask()
        self.checkout(token, self.parent)
        req = PayRequest.objects.get()
        student_pk = self.user.pk
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})
        type(self.user).objects.filter(pk=student_pk).delete()
        mail.outbox.clear()
        ev = {"id": "evt_orphan", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
              "data": {"object": {"id": "cs_1", "client_reference_id": str(student_pk), "customer": "cus_parent", "subscription": "sub_9",
                                  "metadata": meta(user_id=str(student_pk), payer_id=str(self.parent.pk), pay_request=str(req.pk))}}}
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(ev).json()["result"], "canceled")
        self.assertEqual([m.to for m in mail.outbox], [[self.parent.email]])
        self.assertIn("refund", mail.outbox[0].body)

    # LOWs
    def test_non_object_bodies_are_400s(self):
        for url, who in (("/api/billing/ask/", self.user), ("/api/billing/pay/preview/", self.parent), ("/api/billing/pay/checkout/", self.parent)):
            self.c.force_login(who)
            for body in ("[]", '"x"', "5"):
                res = self.c.post(url, body, content_type="application/json")
                self.assertEqual(res.status_code, 400, (url, body))

    def test_cancel_must_be_a_real_boolean(self):
        self.ask()
        self.c.force_login(self.user)
        for bad in ("false", "yes", 1, [], {}):
            self.assertEqual(self.c.post("/api/billing/ask/", {"cancel": bad}, format="json").status_code, 400, repr(bad))
        self.assertEqual(PayRequest.objects.get().status, PayRequest.Status.OPEN)

    def test_a_completed_checkout_is_not_treated_as_none_open(self):
        token = self.ask()
        self.checkout(token, self.parent)
        self.complete_on_stripe()
        self.c.force_login(self.user)
        res = self.c.post("/api/billing/ask/", {"cancel": True}, format="json")
        self.assertEqual((res.status_code, res.json()["code"]), (409, "parent_just_paid"))
        req = PayRequest.objects.get()
        self.assertEqual((req.status, req.checkout_session_id), (PayRequest.Status.OPEN, "cs_1"))  # left for the webhook

    def test_an_already_expired_checkout_still_counts_as_none_open(self):
        token = self.ask()
        self.checkout(token, self.parent)
        self.complete_on_stripe("expired")
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/billing/ask/", {"cancel": True}, format="json").status_code, 200)
        self.assertEqual(PayRequest.objects.get().status, PayRequest.Status.CANCELLED)

    def test_can_manage_needs_a_subscription_not_just_a_customer(self):
        Subscription.objects.update_or_create(user=self.user, defaults={"stripe_customer_id": "cus_s"})
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})
        for who in (self.user, self.parent):
            self.c.force_login(who)
            self.assertFalse(self.c.get("/api/billing/").json()["can_manage"], who.email)

    def test_partial_cancel_failure_still_emails_the_students_whose_subscriptions_ended(self):
        kid2 = make_user("kid2@example.com")
        for kid, sub_id in ((self.user, "sub_a"), (kid2, "sub_b")):
            Subscription.objects.update_or_create(user=kid, defaults={
                "payer": self.parent, "stripe_subscription_id": sub_id, "status": "active",
                "current_period_end": timezone.now() + timedelta(days=10)})
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})
        self.stripe.fail[("DELETE", "subscriptions/sub_b")] = stripe_api.StripeError("down")
        mail.outbox.clear()
        self.c.force_login(self.parent)
        with self.captureOnCommitCallbacks(execute=True):
            res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 502)
        self.assertEqual([m.to for m in mail.outbox], [[self.user.email]])  # sub_a was canceled; sub_b wasn't
        self.assertIn("back on the free plan", mail.outbox[0].body)
        self.assertNotIn("deleted", mail.outbox[0].body)  # round 2 L3: the account wasn't deleted after all
        self.assertEqual(Subscription.objects.get(user=self.user).status, "canceled")

    def test_a_founding_100_student_is_not_told_they_are_on_the_free_plan(self):
        from accounts.models import Profile

        Profile.objects.filter(user=self.user).update(founding_100=True)
        Subscription.objects.update_or_create(user=self.user, defaults={
            "payer": self.parent, "stripe_subscription_id": "sub_a", "status": "active",
            "current_period_end": timezone.now() + timedelta(days=10)})
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})
        mail.outbox.clear()
        self.c.force_login(self.parent)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 200)
        self.assertIn("Founding 100", mail.outbox[0].body)
        self.assertNotIn("free plan", mail.outbox[0].body)


@override_settings(SITE_URL="https://example.test")
class PayRound5Tests(Base):
    """#55 review round 2 (after round 4): closure order, unknown session states, unsuspended accounts."""

    customer_on_row = False
    ask, preview, checkout, parent_paid = PayTests.ask, PayTests.preview, PayTests.checkout, PayTests.parent_paid
    complete_on_stripe, close_under_13 = PayRound4Tests.complete_on_stripe, PayRound4Tests.close_under_13

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        self.parent.first_name = "Dana"
        self.parent.save()

    # M1: the account is inactive before on_close calls Stripe, and a Checkout that completes then is canceled.
    def test_a_webhook_during_closure_already_sees_a_closed_account(self):
        from billing.cancel import closed_for_good

        seen = []
        real = stripe_api.call

        def call(method, path, *a, **kw):
            seen.append(closed_for_good(self.user.pk))
            return real(method, path, *a, **kw)

        token = self.ask()
        self.checkout(token, self.parent)
        with mock.patch.object(stripe_api, "call", call):
            self.close_under_13()
        self.assertTrue(seen)
        self.assertTrue(all(seen))

    def test_the_checkout_event_alone_cancels_a_closed_accounts_payment(self):
        from ops.models import AuditEvent

        token = self.ask()
        self.checkout(token, self.parent)
        req = PayRequest.objects.get()
        self.complete_on_stripe()
        self.close_under_13()
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})
        cs = {"id": "evt_cs_only", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
              "data": {"object": {"id": "cs_1", "client_reference_id": str(self.user.pk), "customer": "cus_parent",
                                  "subscription": "sub_9", "metadata": meta(user_id=str(self.user.pk),
                                                                            payer_id=str(self.parent.pk), pay_request=str(req.pk))}}}
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(cs).json()["result"], "canceled")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_9")), 1)
        self.assertEqual([m.to for m in mail.outbox], [[self.parent.email]])
        self.assertTrue(AuditEvent.objects.filter(action="billing.closed_account_canceled").exists())
        self.assertFalse(has_pro(type(self.user).objects.get(pk=self.user.pk)))

    # M2: only "complete" and "expired" are answers; anything else means we can't tell.
    def test_a_session_we_cannot_read_is_unreachable_not_expired(self):
        cases = [("open", None), (None, stripe_api.StripeError("server", status=500)),
                 (None, stripe_api.StripeError("slow down", status=429)), (None, stripe_api.StripeError("offline"))]
        from billing import pay

        token = self.ask()
        self.checkout(token, self.parent)
        req = PayRequest.objects.get()
        fake = self.stripe
        for state, err in cases:
            with self.subTest(state=state, err=err and err.status):
                def call(method, path, params=None, idempotency_key=None, state=state, err=err):
                    fake.calls.append((method, path, params))
                    if path.endswith("/expire"):
                        raise err or stripe_api.StripeError("refused", status=400)
                    if state is None:
                        raise err
                    return {"id": "cs_1", "status": state}

                with mock.patch.object(stripe_api, "call", call):
                    self.assertEqual(pay.expire_link_checkout(req), pay.UNREACHABLE)
                req.refresh_from_db()
                self.assertEqual((req.status, req.checkout_session_id), (PayRequest.Status.OPEN, "cs_1"))  # kept

    # L2: ops reinstating an account after an under-13 report means it's no longer closed for good.
    def test_an_unsuspended_account_is_not_closed_for_good(self):
        from billing.cancel import closed_for_good
        from ops.models import AuditEvent

        self.close_under_13()
        self.assertTrue(closed_for_good(self.user.pk))
        AuditEvent.objects.create(action="user.unsuspend", target_type="user", target_id=str(self.user.pk),
                                  at=timezone.now() + timedelta(seconds=1))
        self.assertFalse(closed_for_good(self.user.pk))  # inactive again later = a suspension: billing carries on
        AuditEvent.objects.create(action="user.reported_under_13", target_type="user", target_id=str(self.user.pk),
                                  at=timezone.now() + timedelta(seconds=2))
        self.assertTrue(closed_for_good(self.user.pk))  # a new report closes it again



@override_settings(SITE_URL="https://example.test")
class PayRound6Tests(Base):
    """#55 review round 2, second pass: closing an account a parent has just paid for."""

    customer_on_row = False
    ask, checkout = PayTests.ask, PayTests.checkout
    close_under_13 = PayRound4Tests.close_under_13

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        self.parent.first_name = "Dana"
        self.parent.save()
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})

    def checkout_event(self, req):
        return {"id": "evt_cs_sub_1", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
                "data": {"object": {"id": "cs_1", "client_reference_id": str(self.user.pk), "customer": "cus_parent",
                                    "subscription": "sub_1", "metadata": meta(user_id=str(self.user.pk),
                                                                              payer_id=str(self.parent.pk), pay_request=str(req.pk))}}}

    def assert_one_refund_and_one_email(self):
        from ops.models import AuditEvent

        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertEqual([m.to for m in mail.outbox], [[self.parent.email]])
        self.assertIn("refund", mail.outbox[0].body)
        self.assertEqual(AuditEvent.objects.filter(action="billing.closed_account_canceled", after__needs_refund=True,
                                                   after__notice="parent emailed").count(), 1)
        self.assertFalse(has_pro(type(self.user).objects.get(pk=self.user.pk)))

    def test_closing_right_after_a_parent_paid_refunds_and_tells_the_parent(self):
        """The Checkout webhook landed before the closure (status still empty), the subscription event after it."""
        self.checkout(self.ask(), self.parent)
        req = PayRequest.objects.get()
        self.assertEqual(self.hook(self.checkout_event(req)).json()["result"], "applied")
        self.assertEqual(Subscription.objects.get(user=self.user).status, "")
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.close_under_13()
            self.assertEqual(self.hook(paid_event(self.user, self.parent, req)).json()["result"], "ignored")
        self.assert_one_refund_and_one_email()

    def test_a_payment_recorded_while_closure_waits_on_the_lock_is_refunded_too(self):
        """A webhook commits the just-paid subscription while on_close is inside end_links."""
        self.checkout(self.ask(), self.parent)
        req = PayRequest.objects.get()
        real = pay.end_links

        def end_links(user, cancel=True):
            out = real(user, cancel)
            Subscription.objects.filter(user=self.user).update(stripe_subscription_id="sub_1", status="", payer=self.parent)
            return out

        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True), mock.patch.object(pay, "end_links", end_links):
            self.close_under_13()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(paid_event(self.user, self.parent, req)).json()["result"], "ignored")
        self.assert_one_refund_and_one_email()

    def test_a_webhook_that_already_canceled_it_is_not_doubled(self):
        """The Checkout webhook lands during closure (account already inactive): it cancels; on_close doesn't again."""
        self.checkout(self.ask(), self.parent)
        req = PayRequest.objects.get()
        real = pay.end_links

        def end_links(user, cancel=True):
            out = real(user, cancel)
            self.assertEqual(self.hook(self.checkout_event(req)).json()["result"], "canceled")
            return out

        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True), mock.patch.object(pay, "end_links", end_links):
            self.close_under_13()
        self.assert_one_refund_and_one_email()


@override_settings(SITE_URL="https://example.test")
class PayRound7Tests(Base):
    """#55 review round 3: a webhook racing the closure, self-paid and months-old subscriptions."""

    customer_on_row = False
    ask, checkout = PayTests.ask, PayTests.checkout
    close_under_13 = PayRound4Tests.close_under_13
    checkout_event = PayRound6Tests.checkout_event
    assert_one_refund_and_one_email = PayRound6Tests.assert_one_refund_and_one_email

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        self.parent.first_name = "Dana"
        self.parent.save()
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})

    def test_a_subscription_event_during_stop_is_flagged_and_emailed_once(self):
        from billing import cancel

        self.checkout(self.ask(), self.parent)
        req = PayRequest.objects.get()
        self.hook(self.checkout_event(req))  # just paid: the row has sub_1, status still empty
        real = cancel._stop

        def stop(user, seen=None):
            # customer.subscription.created lands mid-_stop (the account is already closed).
            self.assertEqual(self.hook(paid_event(self.user, self.parent, req)).json()["result"], "canceled")
            return real(user, seen)

        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True), mock.patch.object(cancel, "_stop", stop):
            self.close_under_13()
        self.assert_one_refund_and_one_email()

    def test_a_months_old_parent_paid_subscription_is_flagged_for_a_refund(self):
        Subscription.objects.update_or_create(user=self.user, defaults={
            "payer": self.parent, "stripe_subscription_id": "sub_1", "status": "active",
            "current_period_end": timezone.now() + timedelta(days=12)})
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.close_under_13()
        self.assert_one_refund_and_one_email()
        self.assertIn("current billing period", mail.outbox[0].body)

    def test_a_self_paid_subscription_on_a_closed_account_is_flagged_and_nobody_is_emailed(self):
        """A closed under-13 account is never contacted again: the refund goes to the paying card without notice."""
        from ops.models import AuditEvent

        Subscription.objects.update_or_create(user=self.user, defaults={
            "stripe_customer_id": "cus_s", "stripe_subscription_id": "sub_s", "status": "active",
            "current_period_end": timezone.now() + timedelta(days=12)})
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.close_under_13()
        from billing.webhooks import SELF_PAID_NOTICE

        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_s")), 1)
        self.assertEqual(mail.outbox, [])
        flags = AuditEvent.objects.filter(action="billing.closed_account_canceled", after__needs_refund=True)
        self.assertEqual([(f.after["subscription"], f.after["notice"]) for f in flags], [("sub_s", SELF_PAID_NOTICE)])
        # The webhook path treats a self-paid payment the same: flagged, no email.
        mail.outbox.clear()
        ev = sub_event(self.user, kind="customer.subscription.created", eid="evt_self", customer="cus_s")
        ev["data"]["object"]["id"] = "sub_t"
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(ev).json()["result"], "canceled")
        self.assertEqual(mail.outbox, [])
        self.assertTrue(flags.filter(after__subscription="sub_t", after__notice=SELF_PAID_NOTICE).exists())

    def test_a_subscription_event_right_after_stop_cancels_is_not_doubled(self):
        from billing import cancel

        self.checkout(self.ask(), self.parent)
        req = PayRequest.objects.get()
        self.hook(self.checkout_event(req))
        real = cancel._stop

        def stop(user, seen=None):
            out = real(user, seen)  # canceled on Stripe; the event for it lands before the closure flags it
            self.assertEqual(self.hook(paid_event(self.user, self.parent, req)).json()["result"], "ignored")
            return out

        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True), mock.patch.object(cancel, "_stop", stop):
            self.close_under_13()
        self.assert_one_refund_and_one_email()


@override_settings(SITE_URL="https://example.test")
class PayFollowupTests(Base):
    """After #55: emails only to active people, and a closure that can't fail."""

    customer_on_row = False
    close_under_13 = PayRound4Tests.close_under_13

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})

    def paid_by_parent(self, sub_id="sub_1"):
        Subscription.objects.update_or_create(user=self.user, defaults={
            "payer": self.parent, "stripe_subscription_id": sub_id, "status": "active",
            "current_period_end": timezone.now() + timedelta(days=12)})

    def test_a_suspended_parent_is_not_emailed_and_the_audit_says_to_reach_them_another_way(self):
        from ops.models import AuditEvent

        from .webhooks import PARENT_NOT_EMAILED_NOTICE

        self.paid_by_parent()
        type(self.parent).objects.filter(pk=self.parent.pk).update(is_active=False)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.close_under_13()
        self.assertEqual(mail.outbox, [])
        flag = AuditEvent.objects.get(action="billing.closed_account_canceled")
        self.assertEqual((flag.after["needs_refund"], flag.after["notice"]), (True, PARENT_NOT_EMAILED_NOTICE))

    def test_a_closure_whose_billing_cleanup_errors_still_closes_cleanly_and_is_audited(self):
        from ops.models import AuditEvent

        from . import cancel

        self.paid_by_parent()
        with mock.patch.object(cancel, "_stop", side_effect=RuntimeError("boom")):
            self.close_under_13()  # still the 403 "account closed" answer, not a 500
        self.assertFalse(type(self.user).objects.get(pk=self.user.pk).is_active)
        self.assertTrue(AuditEvent.objects.filter(action="billing.cancel_failed", target_id=str(self.user.pk)).exists())

    def test_a_parent_delete_does_not_email_a_suspended_student(self):
        self.paid_by_parent()
        type(self.user).objects.filter(pk=self.user.pk).update(is_active=False)  # suspended by ops
        mail.outbox.clear()
        self.c.force_login(self.parent)
        with self.captureOnCommitCallbacks(execute=True):
            res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertEqual(mail.outbox, [])


@override_settings(SITE_URL="https://example.test")
class StripeErrorAfterCancelTests(Base):
    """An unexpected error after a cancel went through on Stripe must not lose the refund."""

    customer_on_row = False
    close_under_13 = PayRound4Tests.close_under_13

    def setUp(self):
        super().setUp()
        self.parent = make_user("dana@example.com", "parent")
        Subscription.objects.update_or_create(user=self.parent, defaults={"stripe_customer_id": "cus_parent"})
        Subscription.objects.update_or_create(user=self.user, defaults={
            "payer": self.parent, "stripe_subscription_id": "sub_1", "status": "active",
            "current_period_end": timezone.now() + timedelta(days=12)})

    def test_stripe_api_turns_dropped_connections_into_stripe_errors(self):
        import http.client

        for exc in (ConnectionResetError("reset"), http.client.RemoteDisconnected("gone"),
                    http.client.IncompleteRead(b"")):
            # The real stripe_api.call (test keys set), with urlopen failing underneath.
            with self.subTest(exc=type(exc).__name__), mock.patch("urllib.request.urlopen", side_effect=exc) as url:
                with self.assertRaises(stripe_api.StripeError) as caught:
                    REAL_STRIPE_CALL("GET", "subscriptions/sub_1")
                self.assertTrue(url.called)  # it got as far as the request
                self.assertEqual(str(caught.exception), type(exc).__name__)

    def test_an_error_after_the_cancel_audits_the_subscriptions_and_the_refund(self):
        from ops.models import AuditEvent

        from . import cancel

        real = cancel._stop

        def stop(user, seen=None):
            real(user, seen)  # canceled on Stripe ...
            raise RuntimeError("then something unexpected")  # ... and the closure's records roll back

        with mock.patch.object(cancel, "_stop", stop):
            self.close_under_13()
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        failed = AuditEvent.objects.get(action="billing.cancel_failed")
        self.assertEqual((failed.after["subscriptions"], failed.after["needs_refund"]), (["sub_1"], True))
        self.assertFalse(AuditEvent.objects.filter(action="billing.closed_account_canceled").exists())

        # Stripe then reports the cancel: the deleted event flags the refund, and the parent is told once.
        mail.outbox.clear()
        ev = sub_event(self.user, kind="customer.subscription.deleted", eid="evt_del", customer="cus_parent")
        ev["data"]["object"]["metadata"]["payer_id"] = str(self.parent.pk)
        ev["data"]["object"]["ended_at"] = int(time.time())
        with self.captureOnCommitCallbacks(execute=True):
            self.hook(ev)
            self.hook({**ev, "id": "evt_del_again"})  # a second copy doesn't flag it twice
        flags = AuditEvent.objects.filter(action="billing.closed_account_canceled", after__needs_refund=True)
        self.assertEqual([(f.after["subscription"], f.after["notice"]) for f in flags], [("sub_1", "parent emailed")])
        self.assertEqual([m.to for m in mail.outbox], [[self.parent.email]])

    def test_a_deleted_event_from_before_the_closure_is_not_flagged(self):
        from ops.models import AuditEvent

        self.close_under_13()
        AuditEvent.objects.filter(action="billing.closed_account_canceled").delete()  # as if never flagged
        ev = sub_event(self.user, kind="customer.subscription.deleted", eid="evt_old", customer="cus_parent")
        ev["data"]["object"]["metadata"]["payer_id"] = str(self.parent.pk)
        ev["data"]["object"]["ended_at"] = int(time.time()) - 86400  # ended a day before the closure
        self.hook(ev)
        self.assertFalse(AuditEvent.objects.filter(action="billing.closed_account_canceled").exists())

    def test_orphan_and_duplicate_audits_say_whether_the_payer_was_emailed(self):
        from ops.models import AuditEvent

        from .webhooks import CLOSED_PAYER_NOTICE, PARENT_NOT_EMAILED_NOTICE, payer_notice

        type(self.parent).objects.filter(pk=self.parent.pk).update(is_active=False)  # suspended
        ev = paid_event(self.user, self.parent, PayRequest(pk=0), customer="cus_other", sub_id="sub_dup")
        ev["data"]["object"]["metadata"]["payer_id"] = str(self.parent.pk)
        self.hook(ev)
        dup = AuditEvent.objects.get(action="billing.duplicate_canceled")
        self.assertEqual(dup.after["notice"], PARENT_NOT_EMAILED_NOTICE)
        self.assertIn("outside the app", PARENT_NOT_EMAILED_NOTICE)
        self.assertEqual(payer_notice(self.parent.pk, True), "payer emailed")
        self.close_under_13()
        self.assertEqual(payer_notice(self.user.pk, False), CLOSED_PAYER_NOTICE)  # a closed child is never contacted
        self.assertNotIn("contact the payer", CLOSED_PAYER_NOTICE)


@override_settings(SITE_URL="https://example.test")
class RefundNoticeFollowupTests(Base):
    """After #147: no-payer orphans of a closed child, a cut-off error body, and what cancel_failed lists."""

    customer_on_row = False
    close_under_13 = PayRound4Tests.close_under_13

    def test_a_cut_off_error_body_is_still_a_stripe_error_with_its_status(self):
        import http.client
        import io
        import urllib.error

        class Body(io.RawIOBase):
            def read(self, *a):
                raise http.client.IncompleteRead(b"{")

        err = urllib.error.HTTPError("https://api.stripe.com/v1/x", 500, "Server Error", {}, Body())
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(stripe_api.StripeError) as caught:
                REAL_STRIPE_CALL("GET", "subscriptions/sub_1")
        self.assertEqual((caught.exception.status, caught.exception.code), (500, ""))

    def test_a_no_payer_orphan_of_a_closed_child_says_dont_contact(self):
        from ops.models import AuditEvent

        from .webhooks import CLOSED_PAYER_NOTICE

        Subscription.objects.update_or_create(user=self.user, defaults={"stripe_customer_id": "cus_1"})
        self.close_under_13()
        ev = sub_event(self.user, kind="customer.subscription.created", eid="evt_orphan", customer="cus_1")
        type(self.user).objects.filter(pk=self.user.pk).delete()  # then deleted (the purge): its report stays
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(ev).json()["result"], "canceled")
        orphan = AuditEvent.objects.get(action="billing.orphan_canceled")
        self.assertEqual((orphan.after["needs_refund"], orphan.after["notice"]), (True, CLOSED_PAYER_NOTICE))
        self.assertIn("deleted", CLOSED_PAYER_NOTICE)
        self.assertEqual(mail.outbox, [])

    def test_cancel_failed_lists_what_stripe_showed_and_leaves_out_what_had_already_ended(self):
        from ops.models import AuditEvent

        from . import cancel
        from .cancel import CANCEL_FAILED_NOTE
        from .models import EndedSubscription

        Subscription.objects.update_or_create(user=self.user, defaults={
            "stripe_customer_id": "cus_s", "stripe_subscription_id": "sub_1", "status": "active",
            "current_period_end": timezone.now() + timedelta(days=12)})
        # Stripe lists one more live subscription on the customer, and one that ended before the closure.
        self.stripe.subs = {"sub_c": "active", "sub_old": "active"}
        EndedSubscription.objects.create(stripe_subscription_id="sub_old")
        real = cancel._stop

        def stop(user, seen=None):
            real(user, seen)
            raise RuntimeError("after the cancels")

        with mock.patch.object(cancel, "_stop", stop):
            self.close_under_13()
        failed = AuditEvent.objects.get(action="billing.cancel_failed")
        self.assertEqual(failed.after["subscriptions"], ["sub_1", "sub_c"])
        self.assertTrue(failed.after["needs_refund"])
        self.assertEqual(failed.after["note"], CANCEL_FAILED_NOTE)
        self.assertIn("supersedes", CANCEL_FAILED_NOTE)
