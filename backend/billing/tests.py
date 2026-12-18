import json
import time
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from accounts.entitlements import has_pro
from accounts.models import Profile

from . import gating, stripe_api
from .models import StripeEvent, Subscription

User = get_user_model()
SECRET = "whsec_test_123"
TEST_ENV = {"STRIPE_SECRET_KEY": "sk_test_abc", "STRIPE_WEBHOOK_SECRET": SECRET, "STRIPE_PRICE_PRO": "price_pro"}


def make_user(email="sam@example.com", role="student", verified=True, founding=False):
    u = User.objects.create_user(email, email, "Secret-pass-77", first_name="Sam")
    Profile.objects.create(user=u, role=role, email_verified=verified, founding_100=founding)
    return u


def sub_event(user, status="active", kind="customer.subscription.updated", eid="evt_1", created=None, period_days=30,
              cancel=False, customer="cus_1", livemode=False, new_shape=False):
    end = int(time.time()) + period_days * 86400
    obj = {"id": "sub_1", "object": "subscription", "customer": customer, "status": status,
           "cancel_at_period_end": cancel, "metadata": {"user_id": str(user.pk)}}
    if new_shape:
        obj["items"] = {"data": [{"current_period_end": end}]}
    else:
        obj["current_period_end"] = end
    return {"id": eid, "type": kind, "created": created or int(time.time()), "livemode": livemode, "data": {"object": obj}}


class Base(TestCase):
    def setUp(self):
        env = mock.patch.dict("os.environ", TEST_ENV)
        env.start()
        self.addCleanup(env.stop)
        for k in ("STRIPE_LIVE_OK",):
            __import__("os").environ.pop(k, None)
        cache.clear()
        self.c = APIClient()
        self.user = make_user()

    def hook(self, event, secret=SECRET, header=None):
        body = json.dumps(event).encode()
        sig = header if header is not None else stripe_api.sign(body, secret)
        return self.c.post("/api/billing/webhook/", body, content_type="application/json", HTTP_STRIPE_SIGNATURE=sig)


class SignatureTests(Base):
    def test_valid_signature(self):
        body = b'{"a":1}'
        self.assertTrue(stripe_api.verify_signature(body, stripe_api.sign(body, SECRET), SECRET))

    def test_wrong_secret_tampered_body_old_timestamp_and_junk(self):
        body = b'{"a":1}'
        self.assertFalse(stripe_api.verify_signature(body, stripe_api.sign(body, "whsec_other"), SECRET))
        self.assertFalse(stripe_api.verify_signature(b'{"a":2}', stripe_api.sign(body, SECRET), SECRET))
        self.assertFalse(stripe_api.verify_signature(body, stripe_api.sign(body, SECRET, t=int(time.time()) - 3600), SECRET))
        for h in ("", "garbage", "t=abc,v1=00", "v1=00", "t=123"):
            self.assertFalse(stripe_api.verify_signature(body, h, SECRET), h)

    def test_webhook_rejects_bad_signature_and_grants_nothing(self):
        res = self.hook(sub_event(self.user), secret="whsec_wrong")
        self.assertEqual(res.status_code, 400)
        self.assertFalse(has_pro(self.user))
        self.assertFalse(StripeEvent.objects.exists())
        self.assertEqual(self.hook(sub_event(self.user), header="").status_code, 400)

    def test_webhook_refused_without_secret(self):
        with mock.patch.dict("os.environ", {"STRIPE_WEBHOOK_SECRET": ""}):
            self.assertEqual(self.hook(sub_event(self.user)).status_code, 400)

    def test_webhook_is_public_but_csrf_free(self):
        c = APIClient(enforce_csrf_checks=True)
        body = json.dumps(sub_event(self.user)).encode()
        res = c.post("/api/billing/webhook/", body, content_type="application/json", HTTP_STRIPE_SIGNATURE=stripe_api.sign(body, SECRET))
        self.assertEqual(res.status_code, 200)


class WebhookTests(Base):
    def test_active_subscription_grants_pro_immediately(self):
        self.assertFalse(has_pro(self.user))
        self.assertEqual(self.hook(sub_event(self.user, kind="customer.subscription.created")).json()["result"], "applied")
        self.assertTrue(has_pro(self.user))
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual((sub.stripe_customer_id, sub.stripe_subscription_id, sub.status), ("cus_1", "sub_1", "active"))
        self.c.force_login(self.user)
        self.assertTrue(self.c.get("/api/auth/me/").json()["user"]["pro"])

    def test_newer_api_shape_period_end_on_items(self):
        self.hook(sub_event(self.user, new_shape=True))
        self.assertIsNotNone(Subscription.objects.get(user=self.user).current_period_end)
        self.assertTrue(has_pro(self.user))

    def test_idempotent_by_event_id(self):
        ev = sub_event(self.user, eid="evt_same")
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        Subscription.objects.filter(user=self.user).update(status="canceled")
        self.assertEqual(self.hook(ev).json()["result"], "duplicate")  # not re-applied
        self.assertEqual(Subscription.objects.get(user=self.user).status, "canceled")
        self.assertEqual(StripeEvent.objects.filter(event_id="evt_same").count(), 1)

    def test_cancel_in_portal_keeps_pro_until_period_end_then_removes_it(self):
        now = int(time.time())
        self.hook(sub_event(self.user, eid="e1", created=now))
        self.hook(sub_event(self.user, eid="e2", created=now + 1, cancel=True))
        sub = Subscription.objects.get(user=self.user)
        self.assertTrue(sub.cancel_at_period_end)
        self.assertTrue(has_pro(self.user))  # still paid up
        self.hook(sub_event(self.user, eid="e3", created=now + 2, kind="customer.subscription.deleted", status="canceled"))
        self.assertFalse(has_pro(self.user))

    def test_period_end_passing_removes_pro_even_without_an_event(self):
        self.hook(sub_event(self.user))
        Subscription.objects.filter(user=self.user).update(current_period_end="2020-01-01T00:00:00Z")
        self.assertFalse(has_pro(self.user))

    def test_out_of_order_event_does_not_undo_newer_state(self):
        now = int(time.time())
        self.hook(sub_event(self.user, eid="new", created=now, kind="customer.subscription.deleted", status="canceled"))
        self.assertEqual(self.hook(sub_event(self.user, eid="old", created=now - 60)).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))

    def test_incomplete_and_unpaid_do_not_grant(self):
        for i, st in enumerate(("incomplete", "unpaid", "incomplete_expired", "paused")):
            self.hook(sub_event(self.user, eid=f"e{i}", status=st, created=int(time.time()) + i))
            self.assertFalse(has_pro(self.user), st)

    def test_checkout_completed_records_customer_but_grants_nothing(self):
        ev = {"id": "evt_cs", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
              "data": {"object": {"client_reference_id": str(self.user.pk), "customer": "cus_9", "subscription": "sub_9",
                                  "metadata": {"user_id": str(self.user.pk)}}}}
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual((sub.stripe_customer_id, sub.stripe_subscription_id), ("cus_9", "sub_9"))
        self.assertFalse(has_pro(self.user))

    def test_live_event_refused_without_live_ok(self):
        self.assertEqual(self.hook(sub_event(self.user, livemode=True)).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))

    def test_unknown_user_and_other_events_are_ignored(self):
        ev = sub_event(self.user)
        ev["data"]["object"]["metadata"] = {"user_id": "999999"}
        ev["data"]["object"]["customer"] = "cus_unknown"
        self.assertEqual(self.hook(ev).json()["result"], "ignored")
        self.assertEqual(self.hook({"id": "evt_x", "type": "invoice.paid", "data": {"object": {}}}).json()["result"], "ignored")
        self.assertFalse(Subscription.objects.exists())

    def test_customer_mismatch_is_ignored(self):
        self.hook(sub_event(self.user, eid="a"))
        ev = sub_event(self.user, eid="b", customer="cus_other", status="canceled", created=int(time.time()) + 5)
        self.assertEqual(self.hook(ev).json()["result"], "ignored")
        self.assertTrue(has_pro(self.user))

    def test_bad_json_body(self):
        body = b"not json"
        res = self.c.post("/api/billing/webhook/", body, content_type="application/json", HTTP_STRIPE_SIGNATURE=stripe_api.sign(body, SECRET))
        self.assertEqual(res.status_code, 400)


@override_settings(SITE_URL="https://example.test")
class CheckoutTests(Base):
    def post(self, url, user=None):
        self.c.force_login(user or self.user)
        return self.c.post(url, {}, format="json")

    def test_checkout_returns_stripe_url_and_grants_nothing(self):
        with mock.patch.object(stripe_api, "call", return_value={"url": "https://checkout.stripe.com/c/x"}) as call:
            res = self.post("/api/billing/checkout/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["url"], "https://checkout.stripe.com/c/x")
        method, path, params = call.call_args.args
        self.assertEqual((method, path), ("POST", "checkout/sessions"))
        self.assertEqual(params["mode"], "subscription")
        self.assertEqual(params["line_items"][0], {"price": "price_pro", "quantity": 1})
        self.assertEqual(params["subscription_data"]["metadata"]["user_id"], str(self.user.pk))
        self.assertEqual(params["client_reference_id"], str(self.user.pk))
        self.assertTrue(params["success_url"].startswith("https://example.test/app/settings?checkout=success"))
        self.assertFalse(has_pro(self.user))  # only the webhook grants Pro

    def test_refuses_non_test_key_unless_live_ok(self):
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_abc"}), mock.patch.object(stripe_api, "call") as call:
            res = self.post("/api/billing/checkout/")
            self.assertEqual(res.status_code, 503)
            self.assertEqual(res.json()["code"], "billing_off")
            call.assert_not_called()
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "rk_test_abc"}):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 503)
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_abc", "STRIPE_LIVE_OK": "1"}), \
                mock.patch.object(stripe_api, "call", return_value={"url": "u"}):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 200)

    def test_low_level_client_refuses_live_key_too(self):
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_abc"}), mock.patch("urllib.request.urlopen") as op:
            with self.assertRaises(stripe_api.StripeError):
                stripe_api.call("GET", "prices")
            op.assert_not_called()

    def test_not_configured(self):
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": ""}):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 503)
            self.c.force_login(self.user)
            self.assertFalse(self.c.get("/api/billing/").json()["available"])

    def test_who_can_check_out(self):
        with mock.patch.object(stripe_api, "call", return_value={"url": "u"}) as call:
            self.assertEqual(self.post("/api/billing/checkout/", make_user("p@example.com", "parent")).status_code, 403)
            self.assertEqual(self.post("/api/billing/checkout/", make_user("u@example.com", verified=False)).status_code, 403)
            res = self.post("/api/billing/checkout/", make_user("f@example.com", founding=True))
            self.assertEqual(res.json()["code"], "already_pro")
            call.assert_not_called()
        self.c.logout()
        self.assertEqual(self.c.post("/api/billing/checkout/", {}, format="json").status_code, 403)

    def test_existing_customer_is_reused(self):
        Subscription.objects.create(user=self.user, stripe_customer_id="cus_1", status="canceled")
        with mock.patch.object(stripe_api, "call", return_value={"url": "u"}) as call:
            self.post("/api/billing/checkout/")
        params = call.call_args.args[2]
        self.assertEqual(params["customer"], "cus_1")
        self.assertNotIn("customer_email", params)

    def test_stripe_failure(self):
        with mock.patch.object(stripe_api, "call", side_effect=stripe_api.StripeError("HTTP 500")):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 502)

    def test_portal(self):
        self.assertEqual(self.post("/api/billing/portal/").status_code, 400)
        Subscription.objects.create(user=self.user, stripe_customer_id="cus_1", status="active")
        with mock.patch.object(stripe_api, "call", return_value={"url": "https://billing.stripe.com/p"}) as call:
            res = self.post("/api/billing/portal/")
        self.assertEqual(res.json()["url"], "https://billing.stripe.com/p")
        self.assertEqual(call.call_args.args[2]["customer"], "cus_1")

    def test_status_payload(self):
        self.hook(sub_event(self.user, cancel=True))
        self.c.force_login(self.user)
        d = self.c.get("/api/billing/").json()
        self.assertEqual((d["pro"], d["source"], d["cancel_at_period_end"], d["can_manage"]), (True, "stripe", True, True))
        self.assertEqual(d["price"]["amount"], 2500)


class EntitlementTests(Base):
    def test_founding_100_bypasses_stripe(self):
        u = make_user("f@example.com", founding=True)
        self.assertTrue(has_pro(u))
        self.assertFalse(Subscription.objects.filter(user=u).exists())

    def test_gating_helpers(self):
        self.assertTrue(gating.may_start_full_test(self.user, 0))
        self.assertFalse(gating.may_start_full_test(self.user, 1))
        self.assertTrue(gating.may_open_unit(self.user, False))
        self.assertFalse(gating.may_open_unit(self.user, True))
        self.hook(sub_event(self.user))
        self.assertTrue(gating.may_start_full_test(self.user, 19))
        self.assertTrue(gating.may_open_unit(self.user, True))

    def test_anonymous_has_no_pro(self):
        from django.contrib.auth.models import AnonymousUser

        self.assertFalse(has_pro(AnonymousUser()))


class DeleteAccountTests(Base):
    def test_deleting_cancels_the_subscription_first(self):
        self.hook(sub_event(self.user))
        self.c.force_login(self.user)
        with mock.patch.object(stripe_api, "call", return_value={}) as call:
            res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 200)
        call.assert_called_once_with("DELETE", "subscriptions/sub_1")
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())

    def test_deletion_stops_if_stripe_cannot_cancel(self):
        self.hook(sub_event(self.user))
        self.c.force_login(self.user)
        with mock.patch.object(stripe_api, "call", side_effect=stripe_api.StripeError("x")):
            res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 502)
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())

    def test_no_subscription_no_stripe_call(self):
        self.c.force_login(self.user)
        with mock.patch.object(stripe_api, "call") as call:
            self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 200)
        call.assert_not_called()
