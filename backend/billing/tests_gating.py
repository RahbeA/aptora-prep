"""Pro gating wired into the ACT practice tests (billing/gating.py, learning/act_runner.start)."""
from datetime import timedelta
from unittest import mock

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from accounts.models import Profile
from learning.models import Attempt, StudyProfile
from learning.tests import load_content, make_user

from .models import Subscription

BASE = "/api/learning/act-tests/"
# Billing available (test-mode keys), as the Subscription card's `available` sees it.
BILLING_ON = {"STRIPE_SECRET_KEY": "sk_test_gate", "STRIPE_WEBHOOK_SECRET": "whsec_gate", "STRIPE_PRICE_PRO": "price_pro"}
BILLING_OFF = {"STRIPE_SECRET_KEY": "", "STRIPE_WEBHOOK_SECRET": ""}


class FullTestGatingTests(TestCase):
    env = BILLING_ON

    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        patcher = mock.patch.dict("os.environ", self.env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.user = make_user("gate@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def start(self, section=None):
        body = {"form": "A01", **({"section": section} if section else {})}
        return self.client.post(f"{BASE}start/", body, content_type="application/json")

    def finish_open(self):
        Attempt.objects.filter(user=self.user, status=Attempt.Status.IN_PROGRESS).update(
            status=Attempt.Status.SUBMITTED, submitted_at=timezone.now())

    def access(self):
        return self.client.get(BASE).json()["access"]

    def test_free_gets_one_full_test_then_an_upgrade_prompt(self):
        self.assertTrue(self.access()["can_start_full"])
        self.assertEqual(self.start().status_code, 201)
        self.finish_open()
        r = self.start()
        self.assertEqual((r.status_code, r.json()["code"]), (403, "pro_required"))
        self.assertIn("one full-length practice test", r.json()["detail"])
        self.assertEqual(Attempt.objects.filter(user=self.user, kind=Attempt.Kind.FULL_LENGTH).count(), 1)
        a = self.access()
        self.assertEqual((a["available"], a["can_start_full"], a["full_tests_started"], a["free_full_tests"], a["pro"]),
                         (True, False, 1, 1, False))

    def test_an_abandoned_free_test_does_not_give_a_second_one(self):
        self.assertEqual(self.start().status_code, 201)
        Attempt.objects.filter(user=self.user).update(started_at=timezone.now() - timedelta(days=30))  # never finished
        r = self.start()
        self.assertEqual(r.status_code, 200)  # it resumes the open one instead
        self.assertTrue(r.json()["resumed"])

    def test_a_started_test_stays_open_even_after_the_free_one_is_used(self):
        """A sitting begun before gating (or before Pro lapsed) can always be resumed."""
        first = self.start().json()["id"]
        self.finish_open()
        Attempt.objects.create(user=self.user, kind=Attempt.Kind.FULL_LENGTH, exam="act",
                               practice_form=Attempt.objects.get(pk=first).practice_form, time_limit=60, time_left=60)
        r = self.start()
        self.assertEqual((r.status_code, r.json()["resumed"]), (200, True))

    def test_section_tests_are_not_gated(self):
        self.start()
        self.finish_open()
        self.assertEqual(self.start("act-math").status_code, 201)

    def test_founding_100_counts_as_pro(self):
        Profile.objects.filter(user=self.user).update(founding_100=True)
        self.start()
        self.finish_open()
        self.assertEqual(self.start().status_code, 201)
        self.assertTrue(self.access()["can_start_full"])

    def test_a_paid_subscription_counts_as_pro_and_a_lapsed_one_does_not(self):
        sub = Subscription.objects.create(user=self.user, stripe_customer_id="cus_g", stripe_subscription_id="sub_g",
                                          status="active", current_period_end=timezone.now() + timedelta(days=10))
        self.start()
        self.finish_open()
        self.assertEqual(self.start().status_code, 201)
        self.finish_open()
        sub.status = "canceled"
        sub.save()
        self.assertEqual(self.start().status_code, 403)


class NoGateWhileBillingIsOffTests(FullTestGatingTests):
    """Until Stripe keys are set, Pro can't be bought, so nothing is gated (M3)."""

    env = BILLING_OFF

    def test_free_students_keep_every_full_test_while_pro_cannot_be_bought(self):
        for _ in range(3):
            self.assertEqual(self.start().status_code, 201)
            self.finish_open()
        a = self.access()
        self.assertEqual((a["available"], a["can_start_full"], a["full_tests_started"]), (False, True, 3))

    # The gated cases above don't apply here.
    test_free_gets_one_full_test_then_an_upgrade_prompt = None
    test_a_paid_subscription_counts_as_pro_and_a_lapsed_one_does_not = None


class NoGateWithALiveKeyNotYetAllowedTests(NoGateWhileBillingIsOffTests):
    """A live key without STRIPE_LIVE_OK=1 isn't usable (stripe_api.key_allowed), so billing is still off."""

    env = {"STRIPE_SECRET_KEY": "sk_live_placeholder", "STRIPE_WEBHOOK_SECRET": "whsec_gate", "STRIPE_LIVE_OK": ""}


class SatFullTestGatingTests(TestCase):
    """SAT full-length tests share the ACT's free test: full_tests_started counts every exam."""

    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        from learning.tests_sat_forms import load_s99

        load_s99()

    def setUp(self):
        patcher = mock.patch.dict("os.environ", BILLING_ON)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.user = make_user("sat-gate@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def start(self, exam, form, section=None):
        body = {"form": form, **({"section": section} if section else {})}
        return self.client.post(f"/api/learning/{exam}-tests/start/", body, content_type="application/json")

    def test_one_free_full_test_across_act_and_sat(self):
        self.assertEqual(self.start("act", "A01").status_code, 201)
        r = self.start("sat", "S99")
        self.assertEqual((r.status_code, r.json()["code"]), (403, "pro_required"))
        self.assertFalse(self.client.get("/api/learning/sat-tests/").json()["access"]["can_start_full"])
        self.assertEqual(self.start("sat", "S99", "math").status_code, 201)  # section tests are never gated

    def test_the_free_test_can_be_the_sat_and_pro_unlocks_the_rest(self):
        self.assertEqual(self.start("sat", "S99").status_code, 201)
        self.assertEqual(self.start("sat", "S99").status_code, 200)  # resuming the open one is always allowed
        self.assertEqual(self.start("act", "A01").status_code, 403)
        with mock.patch("billing.gating.has_pro", return_value=True):
            self.assertEqual(self.start("act", "A01").status_code, 201)
