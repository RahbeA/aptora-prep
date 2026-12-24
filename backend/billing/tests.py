import json
import time
from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, TransactionTestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.entitlements import has_pro
from accounts.models import Profile

from . import cancel, gating, stripe_api
from .models import EndedSubscription, StripeEvent, Subscription

User = get_user_model()
SECRET = "whsec_test_123"
TEST_ENV = {"STRIPE_SECRET_KEY": "sk_test_abc", "STRIPE_WEBHOOK_SECRET": SECRET, "STRIPE_PRICE_PRO": "price_pro"}
REAL_CALL = stripe_api.call


class FakeStripe:
    """Stands in for stripe_api.call in every test: no request ever leaves the machine.
    `subs` maps subscription id -> status for the customer; `fail` maps (method, path) -> StripeError."""

    def __init__(self):
        self.calls, self.subs, self.fail, self.sessions = [], {}, {}, 0

    def __call__(self, method, path, params=None, idempotency_key=None):
        self.calls.append((method, path, params))
        if (method, path) in self.fail:
            raise self.fail[(method, path)]
        if (method, path) == ("POST", "customers"):
            return {"id": "cus_new"}
        if (method, path) == ("POST", "checkout/sessions"):
            self.sessions += 1
            return {"id": f"cs_{self.sessions}", "url": f"https://checkout.stripe.com/c/{self.sessions}"}
        if (method, path) == ("GET", "subscriptions"):
            return {"data": [{"id": k, "status": v} for k, v in self.subs.items()]}
        if path.startswith("subscriptions/"):
            sid = path.split("/", 1)[1]
            if method == "DELETE":
                self.subs[sid] = "canceled"
            return {"id": sid, "status": self.subs.get(sid, "active")}
        if path.startswith("prices/"):
            return {"id": "price_pro", "unit_amount": 2500, "currency": "usd", "recurring": {"interval": "month"}}
        return {}

    def made(self, method, path):
        return [c for c in self.calls if c[0] == method and c[1] == path]


def make_user(email="sam@example.com", role="student", verified=True, founding=False):
    u = User.objects.create_user(email, email, "Secret-pass-77", first_name="Sam")
    Profile.objects.create(user=u, role=role, email_verified=verified, founding_100=founding)
    return u


def meta(**kw):
    """Object metadata as this deployment writes it: with the environment marker webhooks require."""
    return {stripe_api.ENV_KEY: stripe_api.env_marker(), **kw}


def sub_event(user, status="active", kind="customer.subscription.updated", eid="evt_1", created=None, period_days=30,
              cancel=False, customer="cus_1", livemode=False, new_shape=False):
    end = int(time.time()) + period_days * 86400
    obj = {"id": "sub_1", "object": "subscription", "customer": customer, "status": status,
           "cancel_at_period_end": cancel, "metadata": meta(user_id=str(user.pk))}
    if new_shape:
        obj["items"] = {"data": [{"current_period_end": end}]}
    else:
        obj["current_period_end"] = end
    return {"id": eid, "type": kind, "created": created or int(time.time()), "livemode": livemode, "data": {"object": obj}}


class Base(TestCase):
    customer_on_row = True

    def setUp(self):
        env = mock.patch.dict("os.environ", TEST_ENV)
        env.start()
        self.addCleanup(env.stop)
        for k in ("STRIPE_LIVE_OK", "STRIPE_OFFLINE"):
            __import__("os").environ.pop(k, None)
        cache.clear()
        self.stripe = FakeStripe()
        patcher = mock.patch.object(stripe_api, "call", self.stripe)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.c = APIClient()
        self.user = make_user()
        if self.customer_on_row:  # as CheckoutView leaves it: the Stripe customer is made first and stored
            Subscription.objects.create(user=self.user, stripe_customer_id="cus_1")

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
              "data": {"object": {"client_reference_id": str(self.user.pk), "customer": "cus_1", "subscription": "sub_9",
                                  "metadata": meta(user_id=str(self.user.pk))}}}
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        sub = Subscription.objects.get(user=self.user)
        self.assertEqual((sub.stripe_customer_id, sub.stripe_subscription_id), ("cus_1", "sub_9"))
        self.assertFalse(has_pro(self.user))

    def test_live_event_refused_without_live_ok(self):
        self.assertEqual(self.hook(sub_event(self.user, livemode=True)).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))

    def test_other_events_and_ownerless_objects_are_ignored(self):
        self.assertEqual(self.hook({"id": "evt_x", "type": "invoice.paid", "data": {"object": {}}}).json()["result"], "ignored")
        ev = sub_event(self.user)
        ev["data"]["object"]["metadata"], ev["data"]["object"]["customer"] = meta(), ""
        self.assertEqual(self.hook(ev).json()["result"], "ignored")
        self.assertFalse(Subscription.objects.exclude(stripe_subscription_id="").exists())
        self.assertEqual(self.stripe.calls, [])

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
    customer_on_row = False
    def post(self, url, user=None):
        self.c.force_login(user or self.user)
        return self.c.post(url, {}, format="json")

    def test_checkout_returns_stripe_url_and_grants_nothing(self):
        res = self.post("/api/billing/checkout/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["url"], "https://checkout.stripe.com/c/1")
        method, path, params = self.stripe.calls[-1]
        self.assertEqual((method, path), ("POST", "checkout/sessions"))
        self.assertEqual(params["mode"], "subscription")
        self.assertEqual(params["line_items"][0], {"price": "price_pro", "quantity": 1})
        self.assertEqual(params["subscription_data"]["metadata"]["user_id"], str(self.user.pk))
        self.assertEqual(params["client_reference_id"], str(self.user.pk))
        self.assertTrue(params["success_url"].startswith("https://example.test/app/settings?checkout=success"))
        self.assertEqual(params["customer"], "cus_new")  # always a customer, never customer_email
        self.assertNotIn("customer_email", params)
        self.assertGreaterEqual(params["expires_at"] - time.time(), 30 * 60)
        self.assertFalse(has_pro(self.user))  # only the webhook grants Pro

    def test_refuses_non_test_key_unless_live_ok(self):
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_abc"}), mock.patch.object(stripe_api, "call") as call:
            res = self.post("/api/billing/checkout/")
            self.assertEqual(res.status_code, 503)
            self.assertEqual(res.json()["code"], "billing_off")
            call.assert_not_called()
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "rk_test_abc"}):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 503)
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_abc", "STRIPE_LIVE_OK": "1"}):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 200)

    def test_offline_switch_blocks_every_request(self):
        with mock.patch.dict("os.environ", {"STRIPE_OFFLINE": "1"}), mock.patch("urllib.request.urlopen") as op:
            with self.assertRaises(stripe_api.StripeError):
                REAL_CALL("GET", "prices")
            op.assert_not_called()

    def test_live_ok_must_be_exactly_1(self):
        for v in (" 1", "1 ", "true", "yes", "01", ""):
            with mock.patch.dict("os.environ", {"STRIPE_LIVE_OK": v}):
                self.assertFalse(stripe_api.live_ok(), repr(v))
        with mock.patch.dict("os.environ", {"STRIPE_LIVE_OK": "1"}):
            self.assertTrue(stripe_api.live_ok())

    def test_low_level_client_refuses_live_key_too(self):
        with mock.patch.dict("os.environ", {"STRIPE_SECRET_KEY": "sk_live_abc"}), mock.patch("urllib.request.urlopen") as op:
            with self.assertRaises(stripe_api.StripeError):
                REAL_CALL("GET", "prices")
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
        self.post("/api/billing/checkout/")
        self.assertEqual(self.stripe.made("POST", "customers"), [])
        params = self.stripe.made("POST", "checkout/sessions")[0][2]
        self.assertEqual(params["customer"], "cus_1")
        self.assertNotIn("customer_email", params)

    def test_customer_is_made_once_with_an_idempotency_key(self):
        with mock.patch.object(stripe_api, "call", wraps=self.stripe) as call:
            self.post("/api/billing/checkout/")
        self.assertEqual(call.call_args_list[0].kwargs["idempotency_key"], f"aptora-customer-{self.user.pk}")
        self.assertEqual(Subscription.objects.get(user=self.user).stripe_customer_id, "cus_new")

    def test_second_checkout_while_one_is_open_is_refused(self):
        first = self.post("/api/billing/checkout/")
        again = self.post("/api/billing/checkout/")
        self.assertEqual(again.status_code, 409)
        self.assertEqual(again.json()["code"], "checkout_open")
        self.assertEqual(again.json()["url"], first.json()["url"])  # the card sends them back to that one
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions")), 1)
        self.assertEqual(len(self.stripe.made("POST", "customers")), 1)

    def test_checkout_can_start_again_after_the_session_expires_or_ends(self):
        self.post("/api/billing/checkout/")
        row = Subscription.objects.get(user=self.user)
        row.checkout_expires_at = row.checkout_expires_at - __import__("datetime").timedelta(minutes=40)
        row.save()
        self.assertEqual(self.post("/api/billing/checkout/").status_code, 200)
        # Stripe's "expired" event also frees it straight away.
        self.hook({"id": "evt_exp", "type": "checkout.session.expired", "created": int(time.time()),
                   "data": {"object": {"id": "cs_2", "client_reference_id": str(self.user.pk), "customer": "cus_new",
                                       "metadata": meta(user_id=str(self.user.pk))}}})
        self.assertFalse(Subscription.objects.get(user=self.user).open_checkout())
        self.assertEqual(self.post("/api/billing/checkout/").status_code, 200)

    def test_stripe_failure(self):
        with mock.patch.object(stripe_api, "call", side_effect=stripe_api.StripeError("HTTP 500")):
            self.assertEqual(self.post("/api/billing/checkout/").status_code, 502)
        self.assertFalse(Subscription.objects.get(user=self.user).open_checkout())

    def test_portal(self):
        self.assertEqual(self.post("/api/billing/portal/").status_code, 400)
        Subscription.objects.create(user=self.user, stripe_customer_id="cus_1", status="active")
        with mock.patch.object(stripe_api, "call", return_value={"url": "https://billing.stripe.com/p"}) as call:
            res = self.post("/api/billing/portal/")
        self.assertEqual(res.json()["url"], "https://billing.stripe.com/p")
        self.assertEqual(call.call_args.args[2]["customer"], "cus_1")

    def test_status_payload(self):
        Subscription.objects.create(user=self.user, stripe_customer_id="cus_1")
        self.hook(sub_event(self.user, cancel=True))
        self.c.force_login(self.user)
        d = self.c.get("/api/billing/").json()
        self.assertEqual((d["pro"], d["source"], d["cancel_at_period_end"], d["can_manage"]), (True, "stripe", True, True))
        self.assertEqual(d["price"]["amount"], 2500)

    def test_price_is_read_from_stripe_with_a_fallback(self):
        self.c.force_login(self.user)
        with mock.patch.object(stripe_api, "call", return_value={"unit_amount": 2900, "currency": "usd", "recurring": {"interval": "month"}}):
            self.assertEqual(self.c.get("/api/billing/").json()["price"]["amount"], 2900)
        cache.clear()
        with mock.patch.object(stripe_api, "call", side_effect=stripe_api.StripeError("x")):
            self.assertEqual(self.c.get("/api/billing/").json()["price"]["amount"], 2500)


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

    def test_free_sitting_can_always_be_resumed_but_not_restarted(self):
        self.assertTrue(gating.may_start_full_test(self.user, 0))
        self.assertTrue(gating.may_start_full_test(self.user, 1, resuming=True))
        self.assertTrue(gating.may_start_full_test(self.user, 5, resuming=True))
        self.assertFalse(gating.may_start_full_test(self.user, 1))  # abandoning gives no second sitting

    def test_trialing_is_not_pro_and_past_due_is(self):
        self.hook(sub_event(self.user, status="trialing"))
        self.assertFalse(has_pro(self.user))
        self.hook(sub_event(self.user, status="past_due", eid="evt_2", created=int(time.time()) + 1))
        self.assertTrue(has_pro(self.user))

    def test_anonymous_has_no_pro(self):
        from django.contrib.auth.models import AnonymousUser

        self.assertFalse(has_pro(AnonymousUser()))


class CanceledIsFinalTests(Base):
    def test_deleted_then_updated_in_the_same_second_stays_canceled(self):
        t = int(time.time())
        self.hook(sub_event(self.user, eid="a", created=t))
        self.hook(sub_event(self.user, eid="b", kind="customer.subscription.deleted", status="canceled", created=t))
        self.assertEqual(self.hook(sub_event(self.user, eid="c", created=t)).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))
        self.assertEqual(Subscription.objects.get(user=self.user).status, "canceled")

    def test_a_later_event_cannot_revive_a_canceled_id_either(self):
        t = int(time.time())
        self.hook(sub_event(self.user, eid="a", kind="customer.subscription.deleted", status="canceled", created=t))
        self.assertEqual(self.hook(sub_event(self.user, eid="b", created=t + 60)).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))
        self.assertTrue(EndedSubscription.objects.filter(stripe_subscription_id="sub_1").exists())

    def test_a_new_subscription_after_a_canceled_one_works(self):
        t = int(time.time())
        self.hook(sub_event(self.user, eid="a", kind="customer.subscription.deleted", status="canceled", created=t))
        ev = sub_event(self.user, eid="b", kind="customer.subscription.created", created=t + 60)
        ev["data"]["object"]["id"] = "sub_2"
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        self.assertTrue(has_pro(self.user))


class NewSubscriptionClockTests(Base):
    def test_a_new_subscription_is_not_judged_by_the_old_ones_timestamps(self):
        t = int(time.time())
        self.hook(sub_event(self.user, eid="a", created=t + 100))
        self.hook(sub_event(self.user, eid="b", kind="customer.subscription.deleted", status="canceled", created=t + 101))
        ev = sub_event(self.user, eid="c", kind="customer.subscription.created", created=t)
        ev["data"]["object"]["id"] = "sub_2"
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        self.assertTrue(has_pro(self.user))


class DuplicateSubscriptionTests(Base):
    def second(self, eid="evt_2", status="active"):
        ev = sub_event(self.user, eid=eid, kind="customer.subscription.created", status=status, created=int(time.time()) + 5)
        ev["data"]["object"]["id"] = "sub_2"
        return ev

    def test_a_second_active_subscription_is_canceled_and_audited(self):
        from ops.models import AuditEvent

        self.hook(sub_event(self.user))
        self.assertEqual(self.hook(self.second()).json()["result"], "canceled")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_2")), 1)
        row = Subscription.objects.get(user=self.user)
        self.assertEqual((row.stripe_subscription_id, row.status), ("sub_1", "active"))
        ev = AuditEvent.objects.get(action="billing.duplicate_canceled")
        self.assertEqual(ev.after, {"kept": "sub_1", "canceled": "sub_2", "needs_refund": True, "notice": "payer emailed"})
        # Its own "deleted" event later is recorded and changes nothing for the kept one.
        gone = self.second(eid="evt_3", status="canceled")
        gone["type"] = "customer.subscription.deleted"
        self.hook(gone)
        self.assertTrue(has_pro(self.user))

    def test_if_stripe_cannot_cancel_the_duplicate_the_event_is_retried(self):
        self.hook(sub_event(self.user))
        self.stripe.fail[("DELETE", "subscriptions/sub_2")] = stripe_api.StripeError("x")
        res = self.hook(self.second())
        self.assertEqual(res.status_code, 503)
        self.assertFalse(StripeEvent.objects.filter(event_id="evt_2").exists())  # Stripe sends it again
        del self.stripe.fail[("DELETE", "subscriptions/sub_2")]
        self.assertEqual(self.hook(self.second()).json()["result"], "canceled")


class OrphanTests(Base):
    def test_subscription_for_a_deleted_user_is_canceled(self):
        from ops.models import AuditEvent

        ev = sub_event(self.user)
        ev["data"]["object"]["metadata"] = meta(user_id="999999")
        self.assertEqual(self.hook(ev).json()["result"], "canceled")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertTrue(AuditEvent.objects.filter(action="billing.orphan_canceled").exists())

    def test_subscription_for_an_unknown_customer_is_canceled(self):
        ev = sub_event(self.user, customer="cus_gone")
        ev["data"]["object"]["metadata"] = meta()
        self.assertEqual(self.hook(ev).json()["result"], "canceled")

    def test_checkout_completed_for_a_deleted_user_cancels_its_subscription(self):
        obj = {"id": "cs_1", "client_reference_id": "999999", "customer": "cus_x", "subscription": "sub_9", "metadata": meta(user_id="999999")}
        res = self.hook({"id": "evt_c", "type": "checkout.session.completed", "created": int(time.time()), "data": {"object": obj}})
        self.assertEqual(res.json()["result"], "canceled")
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_9")), 1)

    def test_an_orphans_deleted_event_needs_no_call(self):
        ev = sub_event(self.user, kind="customer.subscription.deleted", status="canceled")
        ev["data"]["object"]["metadata"] = meta(user_id="999999")
        self.assertEqual(self.hook(ev).json()["result"], "ignored")
        self.assertEqual(self.stripe.calls, [])


class StopBillingTests(Base):
    def setUp(self):
        super().setUp()
        self.hook(sub_event(self.user))
        self.stripe.calls.clear()

    def test_cancels_every_live_subscription_on_the_customer(self):
        self.stripe.subs = {"sub_1": "active", "sub_2": "past_due", "sub_3": "canceled"}
        self.assertTrue(cancel.stop_billing(self.user))
        self.assertEqual(sorted(c[1] for c in self.stripe.calls if c[0] == "DELETE"), ["subscriptions/sub_1", "subscriptions/sub_2"])
        self.assertFalse(has_pro(self.user))

    def test_leaves_alone_a_subscription_whose_metadata_names_someone_else(self):
        listed = {"data": [{"id": "sub_1", "status": "active", "metadata": {"user_id": str(self.user.pk)}},
                           {"id": "sub_x", "status": "active", "metadata": {"user_id": "424242"}}]}
        with mock.patch.object(stripe_api, "call", side_effect=lambda m, p, *a, **k: listed if p == "subscriptions" else {}) as call:
            self.assertTrue(cancel.stop_billing(self.user))
        self.assertNotIn("subscriptions/sub_x", [c.args[1] for c in call.call_args_list])

    def test_already_gone_counts_as_success(self):
        """404 resource_missing, or an error from Stripe on a subscription that turns out to be canceled."""
        listed = {"data": [{"id": "sub_1", "status": "active"}, {"id": "sub_2", "status": "active"}]}

        def fake(method, path, params=None, idempotency_key=None):
            if path == "subscriptions":
                return listed
            if path == "subscriptions/sub_1":
                raise stripe_api.StripeError("HTTP 404", status=404, code="resource_missing")
            if (method, path) == ("DELETE", "subscriptions/sub_2"):
                raise stripe_api.StripeError("HTTP 400", status=400)
            return {"status": "canceled"}

        with mock.patch.object(stripe_api, "call", side_effect=fake):
            self.assertTrue(cancel.stop_billing(self.user))
        self.assertEqual(set(EndedSubscription.objects.values_list("stripe_subscription_id", flat=True)), {"sub_1", "sub_2"})

    def test_keeps_going_after_a_failure_and_reports_it(self):
        self.stripe.subs = {"sub_1": "active", "sub_2": "active"}
        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("timeout")
        self.assertFalse(cancel.stop_billing(self.user))
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_2")), 1)  # still tried
        self.assertTrue(has_pro(self.user))  # not marked canceled while one may still charge

    def test_list_failure_is_a_failure(self):
        self.stripe.fail[("GET", "subscriptions")] = stripe_api.StripeError("timeout")
        self.assertFalse(cancel.stop_billing(self.user))

    def test_stripe_error_carries_status_and_code(self):
        import io
        import urllib.error

        err = urllib.error.HTTPError("u", 404, "nf", {}, io.BytesIO(b'{"error": {"code": "resource_missing", "message": "x"}}'))
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(stripe_api.StripeError) as ctx:
                REAL_CALL("DELETE", "subscriptions/sub_1")
        self.assertEqual((ctx.exception.status, ctx.exception.code), (404, "resource_missing"))


class DeleteAccountTests(Base):
    def setUp(self):
        super().setUp()
        self.hook(sub_event(self.user))
        self.stripe.subs = {"sub_1": "active"}
        self.stripe.calls.clear()

    def delete(self):
        self.c.force_login(self.user)
        return self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")

    def test_deleting_cancels_the_subscription_first(self):
        self.assertEqual(self.delete().status_code, 200)
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())

    def test_deletion_stops_if_stripe_cannot_cancel(self):
        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("x")
        res = self.delete()
        self.assertEqual(res.status_code, 502)
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())

    def test_no_subscription_no_stripe_call(self):
        u = make_user("free@example.com")
        self.c.force_login(u)
        self.assertEqual(self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json").status_code, 200)
        self.assertEqual(self.stripe.calls, [])

    def test_deletion_is_blocked_while_a_checkout_is_open(self):
        u = make_user("new@example.com")
        self.c.force_login(u)
        self.assertEqual(self.c.post("/api/billing/checkout/", {}, format="json").status_code, 200)
        res = self.c.post("/api/auth/account/delete/", {"password": "Secret-pass-77"}, format="json")
        self.assertEqual(res.status_code, 409)
        self.assertEqual(res.json()["code"], "checkout_pending")
        self.assertTrue(User.objects.filter(pk=u.pk).exists())

    def test_under_13_closure_cancels_billing_and_open_checkout(self):
        Subscription.objects.filter(user=self.user).update(checkout_session_id="cs_open", checkout_url="https://checkout.stripe.com/c/x",
                                                           checkout_expires_at=__import__("django.utils.timezone", fromlist=["now"]).now()
                                                           + __import__("datetime").timedelta(minutes=20))
        Profile.objects.filter(user=self.user).update(birth_year=None)
        self.c.force_login(self.user)
        with mock.patch("accounts.views.under_13_response", return_value=True):
            res = self.c.post("/api/auth/details/", {}, format="json")
        self.assertEqual(res.status_code, 403)
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions/cs_open/expire")), 1)
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertFalse(has_pro(self.user))

    def test_under_13_closure_still_closes_if_stripe_fails_and_audits_it(self):
        from ops.models import AuditEvent

        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("x")
        Profile.objects.filter(user=self.user).update(birth_year=None)
        self.c.force_login(self.user)
        with mock.patch("accounts.views.under_13_response", return_value=True):
            self.assertEqual(self.c.post("/api/auth/details/", {}, format="json").status_code, 403)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(AuditEvent.objects.filter(action="billing.cancel_failed").exists())

    def test_django_admin_delete_goes_through_the_same_gate(self):
        from django.contrib import admin as dj_admin

        staff = User.objects.create_superuser("root@example.com", "root@example.com", "Secret-pass-77")
        self.c.force_login(staff)
        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("x")
        model_admin = dj_admin.site._registry[User]
        url = f"/{__import__('django.urls', fromlist=['reverse']).reverse('admin:auth_user_delete', args=[self.user.pk]).lstrip('/')}"
        self.c.post(url, {"post": "yes"})
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        del self.stripe.fail[("DELETE", "subscriptions/sub_1")]
        self.c.post(url, {"post": "yes"})
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())
        self.assertEqual(type(model_admin).__name__, "BillingSafeUserAdmin")

    def test_any_other_delete_path_still_cancels_through_the_signal(self):
        self.user.delete()
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)


class WebhookSizeTests(Base):
    def test_large_events_up_to_256_kb_are_accepted_and_bigger_are_refused(self):
        ev = sub_event(self.user)
        ev["data"]["object"]["padding"] = "x" * 100_000
        self.assertEqual(self.hook(ev).status_code, 200)
        self.assertTrue(has_pro(self.user))
        ev = sub_event(self.user, eid="big")
        ev["data"]["object"]["padding"] = "x" * 300_000
        self.assertEqual(self.hook(ev).status_code, 413)


class FounderInEveryBillingStateTests(TestCase):
    """has_pro: Founding 100 wins whatever the subscription says; without it, only a live paid status counts."""

    STATES = ["", "active", "past_due", "trialing", "incomplete", "incomplete_expired", "unpaid", "paused", "canceled"]

    def check(self, founding):
        now = timezone.now()
        out = {}
        for i, status in enumerate(self.STATES):
            for label, end in (("open", now + timedelta(days=5)), ("lapsed", now - timedelta(seconds=1)), ("no_end", None)):
                u = make_user(f"f{int(founding)}-{i}-{label}@example.com", founding=founding)
                Subscription.objects.create(user=u, status=status, current_period_end=end, stripe_customer_id=f"cus_{i}")
                out[(status, label)] = has_pro(u)
        none = make_user(f"f{int(founding)}-nosub@example.com", founding=founding)
        out[("no row", "")] = has_pro(none)
        return out

    def test_a_founder_has_pro_in_every_state(self):
        self.assertTrue(all(self.check(founding=True).values()))

    def test_without_founding_only_a_live_active_or_past_due_counts(self):
        for (status, label), pro in self.check(founding=False).items():
            want = status in ("active", "past_due") and label == "open"  # no period end is no Pro (fails closed)
            self.assertEqual(pro, want, (status, label))

    def test_anonymous_never_has_pro(self):
        from django.contrib.auth.models import AnonymousUser

        self.assertFalse(has_pro(AnonymousUser()))
        self.assertFalse(has_pro(None))


class Round3Tests(Base):
    """#50 review round 3."""

    def checkout_completed(self, sub_id="sub_1", customer="cus_1", eid="evt_cs"):
        return {"id": eid, "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
                "data": {"object": {"id": "cs_1", "client_reference_id": str(self.user.pk), "customer": customer,
                                    "subscription": sub_id, "metadata": meta(user_id=str(self.user.pk))}}}

    # 2. A late `deleted` for the subscription the row tracks always applies.
    def test_an_older_deleted_event_still_ends_the_current_subscription(self):
        now = int(time.time())
        self.hook(sub_event(self.user, eid="upd", created=now))
        self.assertTrue(has_pro(self.user))
        res = self.hook(sub_event(self.user, eid="del", created=now - 60, kind="customer.subscription.deleted", status="canceled"))
        self.assertEqual(res.json()["result"], "applied")
        self.assertEqual(Subscription.objects.get(user=self.user).status, "canceled")
        self.assertFalse(has_pro(self.user))
        # ...and it doesn't move the clock back for later events.
        self.assertEqual(Subscription.objects.get(user=self.user).last_event_at, now)

    # 3. No second Checkout between checkout.session.completed and the first subscription event.
    def test_checkout_is_refused_while_a_subscription_is_recorded_but_not_ended(self):
        self.c.force_login(self.user)
        self.hook(self.checkout_completed())
        for status in ("", "incomplete", "unpaid", "paused"):  # (active and past_due get "already_pro")
            Subscription.objects.filter(user=self.user).update(status=status)
            res = self.c.post("/api/billing/checkout/", {}, format="json")
            self.assertEqual((res.status_code, res.json().get("code")), (409, "subscription_exists"), status)
        self.assertEqual(self.stripe.made("POST", "checkout/sessions"), [])
        Subscription.objects.filter(user=self.user).update(status="canceled")
        self.assertEqual(self.c.post("/api/billing/checkout/", {}, format="json").status_code, 200)

    # 4. Refunds stay manual: audited as needing one, and the payer is told.
    def test_a_canceled_duplicate_is_audited_for_a_refund_and_the_payer_is_emailed(self):
        from django.core import mail

        from ops.models import AuditEvent

        self.hook(sub_event(self.user))
        ev = sub_event(self.user, eid="evt_2")
        ev["data"]["object"]["id"] = "sub_2"
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(ev).json()["result"], "canceled")
        self.assertTrue(AuditEvent.objects.get(action="billing.duplicate_canceled").after["needs_refund"])
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        self.assertIn("refund", mail.outbox[0].body)
        self.assertEqual(self.stripe.made("POST", "refunds"), [])  # no automatic refunds

    def test_a_retried_duplicate_event_emails_once(self):
        from django.core import mail

        self.hook(sub_event(self.user))
        ev = sub_event(self.user, eid="evt_2")
        ev["data"]["object"]["id"] = "sub_2"
        self.stripe.fail[("DELETE", "subscriptions/sub_2")] = stripe_api.StripeError("down")
        self.stripe.fail[("GET", "subscriptions/sub_2")] = stripe_api.StripeError("down")
        with self.captureOnCommitCallbacks(execute=True):
            self.assertNotEqual(self.hook(ev).status_code, 200)  # Stripe will retry
        self.assertEqual(len(mail.outbox), 0)
        self.stripe.fail.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.hook(ev).json()["result"], "canceled")
        self.assertEqual(len(mail.outbox), 1)

    def test_a_canceled_orphan_is_audited_for_a_refund(self):
        from ops.models import AuditEvent

        ev = sub_event(self.user)
        ev["data"]["object"]["metadata"] = meta(user_id="999999")
        self.hook(ev)
        self.assertTrue(AuditEvent.objects.get(action="billing.orphan_canceled").after["needs_refund"])

    # 5. Environments never cross.
    def test_checkout_marks_the_customer_session_and_subscription_with_this_environment(self):
        Subscription.objects.filter(user=self.user).update(stripe_customer_id="")
        self.c.force_login(self.user)
        self.assertEqual(self.c.post("/api/billing/checkout/", {}, format="json").status_code, 200)
        customer = self.stripe.made("POST", "customers")[0][2]
        session = self.stripe.made("POST", "checkout/sessions")[0][2]
        for m in (customer["metadata"], session["metadata"], session["subscription_data"]["metadata"]):
            self.assertEqual(m[stripe_api.ENV_KEY], stripe_api.env_marker())

    def test_events_without_our_marker_are_never_applied_or_canceled(self):
        for i, marker in enumerate((None, "elsewhere|https://staging.example.test", "")):
            for kind in ("customer.subscription.updated", "customer.subscription.created"):
                ev = sub_event(self.user, eid=f"e{i}{kind}", kind=kind)
                ev["data"]["object"]["metadata"] = {"user_id": str(self.user.pk)}
                if marker is not None:
                    self.assertNotEqual(marker, stripe_api.env_marker())
                    ev["data"]["object"]["metadata"][stripe_api.ENV_KEY] = marker
                self.assertEqual(self.hook(ev).json()["result"], "ignored")
            orphan = sub_event(self.user, eid=f"o{i}")
            orphan["data"]["object"]["metadata"] = {"user_id": "999999"}
            self.assertEqual(self.hook(orphan).json()["result"], "ignored")
            done = self.checkout_completed(sub_id="sub_x", eid=f"cs{i}")
            done["data"]["object"]["metadata"] = {"user_id": "999999"}
            self.assertEqual(self.hook(done).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))
        self.assertEqual(self.stripe.calls, [])

    def test_pro_is_never_granted_from_another_customer(self):
        # B2: ours (it has the marker) but on a customer that's neither the student's nor a paying parent's:
        # a second payment for the student, so it is canceled as a duplicate. Pro is never granted from it.
        # With no customer at all nobody paid, so there's nothing to cancel or refund: it is ignored (#50 round 5).
        for n, (customer, result) in enumerate((("cus_other", "canceled"), ("", "ignored"))):
            ev = sub_event(self.user, eid=f"e{n}", customer=customer)
            ev["data"]["object"]["id"] = f"sub_x{n}"
            self.assertEqual(self.hook(ev).json()["result"], result)
        self.assertFalse(has_pro(self.user))
        Subscription.objects.filter(user=self.user).update(stripe_customer_id="")
        self.assertEqual(self.hook(sub_event(self.user, eid="nocus")).json()["result"], "canceled")
        self.assertFalse(has_pro(self.user))

    # 6. on_close runs both steps.
    def test_on_close_still_cancels_when_the_checkout_expire_fails(self):
        self.hook(sub_event(self.user))
        self.stripe.subs = {"sub_1": "active"}
        Subscription.objects.filter(user=self.user).update(
            checkout_session_id="cs_open", checkout_url="u", checkout_expires_at=timezone.now() + timedelta(minutes=20))
        self.stripe.fail[("POST", "checkout/sessions/cs_open/expire")] = stripe_api.StripeError("down")
        self.assertFalse(cancel.on_close(self.user))
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)

    # 7. A live subscription on an inactive account is recorded and flagged for review, never canceled.
    def test_a_live_subscription_on_an_inactive_account_is_audited_not_canceled(self):
        from ops.models import AuditEvent

        self.hook(sub_event(self.user, eid="first"))
        self.assertFalse(AuditEvent.objects.filter(action="billing.inactive_payer").exists())
        User.objects.filter(pk=self.user.pk).update(is_active=False)  # suspended or closed
        res = self.hook(sub_event(self.user, eid="renewal", period_days=60))
        self.assertEqual(res.json()["result"], "applied")
        self.assertEqual(self.stripe.made("DELETE", "subscriptions/sub_1"), [])
        row = Subscription.objects.get(user=self.user)
        self.assertEqual(row.status, "active")
        self.assertGreater(row.current_period_end, timezone.now() + timedelta(days=59))
        ev = AuditEvent.objects.get(action="billing.inactive_payer")
        self.assertEqual((ev.target_id, ev.after), (str(self.user.pk), {"subscription": "sub_1", "status": "active"}))
        self.assertTrue(ev.risk)
        # Its end is recorded without another flag.
        self.hook(sub_event(self.user, eid="gone", kind="customer.subscription.deleted", status="canceled"))
        self.assertEqual(AuditEvent.objects.filter(action="billing.inactive_payer").count(), 1)
        self.assertEqual(self.stripe.made("DELETE", "subscriptions/sub_1"), [])

    # 8. The pre_delete net also expires an open Checkout.
    def test_a_direct_delete_also_expires_the_open_checkout(self):
        Subscription.objects.filter(user=self.user).update(
            checkout_session_id="cs_open", checkout_url="u", checkout_expires_at=timezone.now() + timedelta(minutes=20))
        User.objects.get(pk=self.user.pk).delete()
        self.assertEqual(len(self.stripe.made("POST", "checkout/sessions/cs_open/expire")), 1)


class OpsConsoleDeleteTests(Base):
    def setUp(self):
        super().setUp()
        from ops import totp
        from ops.models import AdminAccount

        admin_user = User.objects.create_user("owner@aptora.test", "owner@aptora.test", "Secret-pass-77")
        admin = AdminAccount.objects.create(user=admin_user, role="owner", require_2fa=True,
                                            totp_secret=totp.new_secret(), totp_enabled=True)
        ops = APIClient()
        r = ops.post("/api/ops/auth/login/", {"email": admin_user.email, "password": "Secret-pass-77",
                                              "code": totp.now_code(admin.totp_secret)}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.ops = ops
        self.hook(sub_event(self.user))
        self.stripe.subs = {"sub_1": "active"}
        self.stripe.calls.clear()

    def delete(self):
        return self.ops.post(f"/api/ops/control/users/{self.user.pk}/delete/",
                             {"reason": "Requested by the user", "confirm": self.user.email}, format="json")

    def test_ops_delete_cancels_the_subscription_then_deletes(self):
        self.assertEqual(self.delete().status_code, 200)
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())

    def test_ops_delete_is_refused_when_stripe_cannot_cancel(self):
        from ops.models import AuditEvent

        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.stripe.fail[("GET", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        res = self.delete()
        self.assertEqual((res.status_code, res.json()["code"]), (502, "billing_cancel_failed"))
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertFalse(AuditEvent.objects.filter(action="user.delete").exists())


class AdminDeleteMessageTests(Base):
    def test_a_blocked_admin_delete_shows_no_success_message(self):
        from django.contrib.messages import get_messages

        boss = User.objects.create_superuser("boss@aptora.test", "boss@aptora.test", "Secret-pass-77")
        self.hook(sub_event(self.user))
        self.stripe.subs = {"sub_1": "active"}
        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.stripe.fail[("GET", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.client.force_login(boss)
        res = self.client.post(f"/admin/auth/user/{self.user.pk}/delete/", {"post": "yes"})
        self.assertEqual(res.status_code, 302)
        texts = [(m.level_tag, str(m)) for m in get_messages(res.wsgi_request)]
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertTrue(any(t == "error" and "was not deleted" in m for t, m in texts), texts)
        self.assertFalse(any(t == "success" for t, _ in texts), texts)

    def test_a_blocked_bulk_admin_delete_shows_no_success_message(self):
        from django.contrib.messages import get_messages

        boss = User.objects.create_superuser("boss@aptora.test", "boss@aptora.test", "Secret-pass-77")
        self.hook(sub_event(self.user))
        self.stripe.subs = {"sub_1": "active"}
        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.stripe.fail[("GET", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.client.force_login(boss)
        res = self.client.post("/admin/auth/user/", {"action": "delete_selected", "_selected_action": [self.user.pk],
                                                      "post": "yes"})
        texts = [(m.level_tag, str(m)) for m in get_messages(res.wsgi_request)]
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertFalse(any(t == "success" for t, _ in texts), texts)


class ConcurrentDeleteAndUpdateTests(TransactionTestCase):
    """1. A `deleted` and an `updated` for the same subscription handled at the same moment: the update must
    not make it active again. Postgres row locks; the `deleted` is paused while it holds the lock."""

    def test_a_concurrent_update_cannot_revive_a_deleted_subscription(self):
        import threading

        from django.db import connection

        from . import webhooks

        env = mock.patch.dict("os.environ", TEST_ENV)
        env.start()
        self.addCleanup(env.stop)
        user = make_user("race@example.com")
        Subscription.objects.create(user=user, stripe_customer_id="cus_1", stripe_subscription_id="sub_1", status="active",
                                    current_period_end=timezone.now() + timedelta(days=30))
        now = int(time.time())
        deleted = sub_event(user, eid="del", created=now, kind="customer.subscription.deleted", status="canceled")
        updated = sub_event(user, eid="upd", created=now + 1)
        holding, real_period_end, results = threading.Event(), webhooks._period_end, {}

        def slow_period_end(obj):
            if threading.current_thread().name == "deleter":
                holding.set()  # the deleter holds the row lock and its EndedSubscription row isn't committed yet
                time.sleep(1.0)
            return real_period_end(obj)

        def run(name, event, wait=None):
            try:
                if wait:
                    wait.wait(10)
                results[name] = webhooks.handle(event)
            finally:
                connection.close()

        with mock.patch.object(webhooks, "_period_end", slow_period_end), mock.patch.object(stripe_api, "call", FakeStripe()):
            a = threading.Thread(target=run, args=("deleter", deleted), name="deleter")
            b = threading.Thread(target=run, args=("updater", updated, holding), name="updater")
            a.start(), b.start()
            a.join(), b.join()
        self.assertEqual(results, {"deleter": "applied", "updater": "ignored"})
        row = Subscription.objects.get(user=user)
        self.assertEqual(row.status, "canceled")
        self.assertFalse(has_pro(user))


class Round5Tests(Base):
    """#50 review round 5."""

    def completed(self, sub_id, eid):
        return {"id": eid, "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
                "data": {"object": {"id": "cs_x", "client_reference_id": str(self.user.pk), "customer": "cus_1",
                                    "subscription": sub_id, "metadata": meta(user_id=str(self.user.pk))}}}

    def test_a_returning_subscriber_is_recorded_at_checkout_and_cannot_open_another(self):
        now = int(time.time())
        self.hook(sub_event(self.user, eid="a", created=now))
        self.hook(sub_event(self.user, eid="b", created=now + 5, kind="customer.subscription.deleted", status="canceled"))
        self.assertFalse(has_pro(self.user))
        self.assertEqual(self.hook(self.completed("sub_2", "cs_done")).json()["result"], "applied")
        row = Subscription.objects.get(user=self.user)
        self.assertEqual((row.stripe_subscription_id, row.status, row.last_event_at), ("sub_2", "", 0))
        self.c.force_login(self.user)
        res = self.c.post("/api/billing/checkout/", {}, format="json")
        self.assertEqual((res.status_code, res.json()["code"]), (409, "subscription_exists"))
        # The new subscription's own events apply, even when stamped before the old one's last event.
        ev = sub_event(self.user, eid="c", created=now + 1, kind="customer.subscription.created")
        ev["data"]["object"]["id"] = "sub_2"
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        self.assertTrue(has_pro(User.objects.get(pk=self.user.pk)))

    def test_a_completed_checkout_never_replaces_a_live_subscription(self):
        self.hook(sub_event(self.user))
        self.hook(self.completed("sub_9", "cs_dup"))
        self.assertEqual(Subscription.objects.get(user=self.user).stripe_subscription_id, "sub_1")

    def test_an_empty_customer_is_always_a_mismatch(self):
        Subscription.objects.filter(user=self.user).update(stripe_customer_id="")
        self.assertEqual(self.hook(sub_event(self.user, eid="e", customer="")).json()["result"], "ignored")
        self.assertFalse(has_pro(self.user))
        self.assertEqual(self.stripe.calls, [])

    def test_inactive_payer_is_audited_once_per_state(self):
        from ops.models import AuditEvent

        User.objects.filter(pk=self.user.pk).update(is_active=False)
        now = int(time.time())
        for i, st in enumerate(("active", "active", "active", "past_due", "past_due")):
            self.hook(sub_event(self.user, eid=f"r{i}", status=st, created=now + i))
        self.assertEqual(list(AuditEvent.objects.filter(action="billing.inactive_payer").order_by("id")
                              .values_list("after__status", flat=True)), ["active", "past_due"])


class AdminDeleteLogTests(Base):
    def setUp(self):
        super().setUp()
        self.boss = User.objects.create_superuser("boss@aptora.test", "boss@aptora.test", "Secret-pass-77")
        self.hook(sub_event(self.user))
        self.stripe.subs = {"sub_1": "active"}
        self.stripe.fail[("DELETE", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.stripe.fail[("GET", "subscriptions/sub_1")] = stripe_api.StripeError("down")
        self.client.force_login(self.boss)

    def deletions(self):
        from django.contrib.admin.models import DELETION, LogEntry

        return list(LogEntry.objects.filter(action_flag=DELETION).values_list("object_id", flat=True))

    def test_a_blocked_delete_is_not_logged_as_a_deletion(self):
        self.client.post(f"/admin/auth/user/{self.user.pk}/delete/", {"post": "yes"})
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertEqual(self.deletions(), [])

    def test_a_partly_blocked_bulk_delete_logs_and_reports_only_what_went(self):
        from django.contrib.messages import get_messages

        free = make_user("free@example.com")
        res = self.client.post("/admin/auth/user/", {"action": "delete_selected", "_selected_action": [self.user.pk, free.pk],
                                                      "post": "yes"})
        texts = [(m.level_tag, str(m)) for m in get_messages(res.wsgi_request)]
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertFalse(User.objects.filter(pk=free.pk).exists())
        self.assertEqual(self.deletions(), [str(free.pk)])
        self.assertIn(("success", "Deleted 1 account."), texts)
        self.assertEqual([m for t, m in texts if t == "success"], ["Deleted 1 account."])
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)  # the gate ran once per account


class Round6Tests(Base):
    """#50 review round 6: event order at Checkout, malformed signed events, no period end, the subscriber's price."""

    def completed(self, sub_id, eid):
        return Round5Tests.completed(self, sub_id, eid)

    def sub2(self, **kw):
        ev = sub_event(self.user, **kw)
        ev["data"]["object"]["id"] = "sub_2"
        return ev

    def test_deleted_before_completed_records_the_new_one_as_canceled(self):
        now = int(time.time())
        self.hook(sub_event(self.user, eid="a", created=now))
        self.hook(sub_event(self.user, eid="b", created=now + 1, kind="customer.subscription.deleted", status="canceled"))
        # sub_2 is started and canceled at once; its `deleted` arrives before the Checkout session's `completed`.
        self.assertEqual(self.hook(self.sub2(eid="c", created=now + 2, kind="customer.subscription.deleted",
                                             status="canceled")).json()["result"], "ignored")
        self.assertEqual(self.hook(self.completed("sub_2", "cs_late")).json()["result"], "applied")
        row = Subscription.objects.get(user=self.user)
        self.assertEqual((row.stripe_subscription_id, row.status), ("sub_2", "canceled"))
        self.assertFalse(has_pro(self.user))
        self.c.force_login(self.user)
        res = self.c.post("/api/billing/checkout/", {}, format="json")
        self.assertEqual(res.status_code, 200)  # not a 409 "subscription_exists" for good
        # A late `created` for sub_2 can't bring it back either.
        self.assertEqual(self.hook(self.sub2(eid="d", created=now + 3, kind="customer.subscription.created")).json()["result"], "ignored")
        self.assertFalse(has_pro(User.objects.get(pk=self.user.pk)))

    def test_malformed_signed_events_are_never_a_500(self):
        good = sub_event(self.user, eid="ok")
        bad = []
        for created in ("abc", [1], {"a": 1}, 1.5, float("inf"), -1, 10**30, True, "²"):
            bad.append(dict(good, id=f"cr{len(bad)}", created=created))
        for end in ("abc", [1], 1e300, 10**30, -5, True, "٣"):
            ev = sub_event(self.user, eid=f"end{len(bad)}")
            ev["data"]["object"]["current_period_end"] = end
            bad.append(ev)
        ev = sub_event(self.user, eid=f"items{len(bad)}", new_shape=True)
        ev["data"]["object"]["items"] = {"data": ["x"]}
        bad.append(ev)
        for kind in (5, ["customer.subscription.updated"], {"a": 1}, None):
            bad.append(dict(good, id=f"type{len(bad)}", type=kind))
        for eid in (5, ["x"], {"a": 1}):
            bad.append(dict(good, id=eid))
        for data in ("x", [1], {"object": "x"}, {"object": [1]}):
            bad.append(dict(good, id=f"data{len(bad)}", data=data))
        for ev in bad:
            res = self.hook(ev)
            self.assertEqual(res.status_code, 200, repr(ev)[:120])
        self.assertFalse(has_pro(User.objects.get(pk=self.user.pk)))  # an unreadable period end is no Pro

    def test_no_period_end_is_no_pro(self):
        ev = sub_event(self.user)
        del ev["data"]["object"]["current_period_end"]
        self.assertEqual(self.hook(ev).json()["result"], "applied")
        row = Subscription.objects.get(user=self.user)
        self.assertEqual((row.status, row.current_period_end), ("active", None))
        self.assertFalse(row.active)
        self.assertFalse(has_pro(self.user))

    def test_the_card_gets_the_subscribers_own_price(self):
        ev = sub_event(self.user, new_shape=True)
        ev["data"]["object"]["items"]["data"][0]["price"] = {"unit_amount": 1500, "currency": "usd", "recurring": {"interval": "month"}}
        self.hook(ev)
        self.c.force_login(self.user)
        data = self.c.get("/api/billing/").json()
        self.assertEqual(data["price"]["amount"], 2500)  # the configured price, for new subscribers
        self.assertEqual(data["subscribed_price"], {"amount": 1500, "currency": "usd", "interval": "month"})
        # A later event of the same subscription without a price keeps the known one.
        self.hook(sub_event(self.user, eid="evt_2", created=int(time.time()) + 1))
        self.assertEqual(self.c.get("/api/billing/").json()["subscribed_price"]["amount"], 1500)

    def test_metadata_that_is_not_an_object_is_ignored_not_a_500(self):
        for bad in ("aptora", ["x"], 5, True):
            ev = sub_event(self.user, eid=f"m{bad!r}")
            ev["data"]["object"]["metadata"] = bad
            res = self.hook(ev)
            self.assertEqual((res.status_code, res.json()["result"]), (200, "ignored"), repr(bad))
        self.assertEqual(stripe_api.metadata({"metadata": "x"}), {})
        self.assertEqual(stripe_api.metadata("x"), {})

    def test_a_new_subscription_at_checkout_never_shows_the_old_price(self):
        now = int(time.time())
        ev = sub_event(self.user, eid="a", created=now, new_shape=True)
        ev["data"]["object"]["items"]["data"][0]["price"] = {"unit_amount": 1500, "currency": "usd", "recurring": {"interval": "month"}}
        self.hook(ev)
        self.hook(sub_event(self.user, eid="b", created=now + 1, kind="customer.subscription.deleted", status="canceled"))
        self.hook(self.completed("sub_2", "cs_new"))
        row = Subscription.objects.get(user=self.user)
        self.assertEqual((row.stripe_subscription_id, row.price), ("sub_2", None))

    def test_no_subscribed_price_on_the_free_plan(self):
        self.c.force_login(self.user)
        self.assertIsNone(self.c.get("/api/billing/").json()["subscribed_price"])
