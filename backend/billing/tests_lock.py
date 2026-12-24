"""Real row-lock contention between a closure or a pay-link cancel and a Stripe webhook: two threads, two
database connections (TransactionTestCase, so each commit is real)."""
import json
import threading
import time
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.db import close_old_connections, connection
from django.test import TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient

from . import cancel, pay, stripe_api
from .models import PayRequest, Subscription
from .test_pay import paid_event
from .tests import SECRET, TEST_ENV, FakeStripe, make_user, meta


class LockContentionTests(TransactionTestCase):
    def setUp(self):
        env = mock.patch.dict("os.environ", TEST_ENV)
        env.start()
        self.addCleanup(env.stop)
        cache.clear()
        self.stripe = FakeStripe()
        patcher = mock.patch.object(stripe_api, "call", self.stripe)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.user = make_user()
        self.parent = make_user("dana@example.com", "parent")
        Subscription.objects.create(user=self.parent, stripe_customer_id="cus_parent")
        self.errors, self.results, self.done, self.waited = [], [], {}, []

    def hook(self, event):
        body = json.dumps(event).encode()
        return APIClient().post("/api/billing/webhook/", body, content_type="application/json",
                                HTTP_STRIPE_SIGNATURE=stripe_api.sign(body, SECRET))

    def thread(self, name, fn):
        def run():
            try:
                fn()
            except Exception as e:  # a deadlock or any other failure fails the test below
                self.errors.append((name, repr(e)))
            finally:
                self.done[name] = time.monotonic()
                close_old_connections()
                connection.close()

        return threading.Thread(target=run, daemon=True)  # a stuck thread can't hang the test run

    def run_both(self, a, b):
        ta, tb = self.thread("a", a), self.thread("b", b)
        ta.start()
        tb.start()
        ta.join(20)
        tb.join(20)
        self.assertFalse(ta.is_alive() or tb.is_alive(), "a thread is still running (stuck on a lock?)")
        self.assertEqual(self.errors, [])
        self.assertTrue(self.waited and all(self.waited), f"a hand-off timed out: {self.waited}")

    def test_a_subscription_event_waits_for_the_closure_and_is_not_doubled(self):
        """The closure holds the student's lock across _stop; the webhook blocks on it, then sees the
        subscription already ended: one cancel, one refund flag, one email."""
        from ops.audit import record
        from ops.models import AuditEvent

        Subscription.objects.create(user=self.user, stripe_subscription_id="sub_1", status="", payer=self.parent)
        req, _ = pay.create(self.user, "")
        record(None, "user.reported_under_13", "user", self.user.pk, "", actor=self.user, actor_type="user")
        type(self.user).objects.filter(pk=self.user.pk).update(is_active=False)
        in_stop, webhook_sent = threading.Event(), threading.Event()
        real_stop = cancel._stop

        def stop(user, seen=None):
            in_stop.set()
            self.waited.append(webhook_sent.wait(5))
            time.sleep(0.7)  # the webhook is now waiting on the student's row lock
            return real_stop(user, seen)

        def closure():
            with mock.patch.object(cancel, "_stop", stop):
                cancel.on_close(type(self.user).objects.get(pk=self.user.pk))

        def webhook():
            self.waited.append(in_stop.wait(5))
            webhook_sent.set()
            self.results.append(self.hook(paid_event(self.user, self.parent, req)).json().get("result"))

        mail.outbox.clear()
        self.run_both(closure, webhook)
        self.assertEqual(self.results, ["ignored"])
        self.assertGreater(self.done["b"], self.done["a"] - 0.05)  # it waited for the closure to commit
        self.assertEqual(len(self.stripe.made("DELETE", "subscriptions/sub_1")), 1)
        self.assertEqual(AuditEvent.objects.filter(action="billing.closed_account_canceled").count(), 1)
        self.assertEqual([m.to for m in mail.outbox], [[self.parent.email]])

    def test_a_checkout_event_and_a_link_cancel_lock_in_the_same_order(self):
        """end_links locks the student, then the pay link; the Checkout webhook must lock in the same order,
        or the two deadlock."""
        req, _ = pay.create(self.user, "")
        PayRequest.objects.filter(pk=req.pk).update(checkout_session_id="cs_1", checkout_payer=self.parent,
                                                    checkout_expires_at=timezone.now() + timedelta(minutes=30))
        locked, webhook_sent = threading.Event(), threading.Event()
        real_lock = pay.lock_student

        def lock_student(student):
            row = real_lock(student)
            locked.set()
            self.waited.append(webhook_sent.wait(5))
            time.sleep(0.7)  # the webhook is now inside its transaction, waiting on a lock
            return row

        def cancel_links():
            with mock.patch.object(pay, "lock_student", lock_student):
                pay.end_links(type(self.user).objects.get(pk=self.user.pk))

        event = {"id": "evt_cs", "type": "checkout.session.completed", "created": int(time.time()), "livemode": False,
                 "data": {"object": {"id": "cs_1", "client_reference_id": str(self.user.pk), "customer": "cus_parent",
                                     "subscription": "sub_9", "metadata": meta(user_id=str(self.user.pk),
                                                                               payer_id=str(self.parent.pk),
                                                                               pay_request=str(req.pk))}}}

        def webhook():
            self.waited.append(locked.wait(5))
            webhook_sent.set()
            res = self.hook(event)
            self.results.append((res.status_code, res.json().get("result")))

        self.run_both(cancel_links, webhook)
        self.assertEqual(self.results, [(200, "applied")])
