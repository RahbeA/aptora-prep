from django.conf import settings
from django.db import models
from django.utils import timezone

# Stripe statuses that keep Pro until the paid period ends. There's no free trial, so "trialing" isn't here.
# "past_due" means a renewal payment failed and Stripe is retrying it (Smart Retries, up to the dunning
# settings in the Stripe dashboard); Pro stays on during that window. If the retries fail, Stripe cancels
# the subscription and the "deleted" event removes Pro.
PRO_STATUSES = ("active", "past_due")


class Subscription(models.Model):
    """A user's Stripe subscription, written only by verified webhooks (billing/webhooks.py).
    Together with Founding 100 it decides the Pro entitlement (accounts.entitlements.has_pro)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription")
    stripe_customer_id = models.CharField(max_length=64, blank=True, db_index=True)
    stripe_subscription_id = models.CharField(max_length=64, blank=True, db_index=True)
    status = models.CharField(max_length=24, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    # B2: a parent who pays for this student's Pro. Only the payer can open the customer portal.
    payer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="paid_subscriptions")
    # What this subscriber pays ({"amount", "currency", "interval"}, from the subscription item), so the app
    # shows their own price, not whatever the configured price is today. None until an event carries it.
    price = models.JSONField(null=True, blank=True)
    # `created` of the newest Stripe event applied, so an older event delivered late can't undo a newer one.
    last_event_at = models.PositiveBigIntegerField(default=0)
    # The Checkout session this user has open, if any. One at a time, so a double click or two tabs can't
    # start two subscriptions. Cleared when the session completes or expires.
    checkout_session_id = models.CharField(max_length=80, blank=True)
    checkout_url = models.TextField(blank=True)
    checkout_expires_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user_id}: {self.status or 'none'}"

    def open_checkout(self):
        """True while the stored Checkout session can still be paid."""
        return bool(self.checkout_session_id and self.checkout_expires_at and self.checkout_expires_at > timezone.now())

    @property
    def active(self):
        # No period end means the event didn't say how long Pro lasts: no Pro (fails closed), never Pro for good.
        if self.status not in PRO_STATUSES or self.current_period_end is None:
            return False
        return self.current_period_end > timezone.now()


class EndedSubscription(models.Model):
    """Stripe subscription ids that have been canceled. A canceled subscription can't come back, so no
    later or same-second event may make one of these active again."""

    stripe_subscription_id = models.CharField(max_length=64, unique=True)
    ended_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.stripe_subscription_id


class StripeEvent(models.Model):
    """Every Stripe event id handled once. Saved in the same transaction as its effects, so a failure
    leaves no row and Stripe's retry runs it again."""

    event_id = models.CharField(max_length=80, unique=True)
    type = models.CharField(max_length=80)
    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event_id} ({self.type})"


class PayRequest(models.Model):
    """B2: a student's link asking a parent to pay for Pro. Only a hash of the link's token is stored."""

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        PAID = "paid", "Paid"
        CANCELLED = "cancelled", "Cancelled"

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pay_requests")
    token_hash = models.CharField(max_length=64, unique=True)
    note = models.CharField(max_length=300, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    paid_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    paid_at = models.DateTimeField(null=True, blank=True)
    # The one Checkout session paying this request. While it's open, no other parent can start one.
    checkout_session_id = models.CharField(max_length=80, blank=True)
    checkout_url = models.TextField(blank=True)
    checkout_payer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    checkout_expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Pay request {self.pk} ({self.status})"

    @property
    def live(self):
        return self.status == self.Status.OPEN and timezone.now() < self.expires_at

    def open_checkout(self):
        return bool(self.checkout_session_id and self.checkout_expires_at and self.checkout_expires_at > timezone.now())
