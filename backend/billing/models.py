from django.conf import settings
from django.db import models
from django.utils import timezone

# Stripe statuses that keep Pro until the paid period ends. "past_due" is Stripe retrying a failed renewal.
PRO_STATUSES = ("active", "trialing", "past_due")


class Subscription(models.Model):
    """A user's Stripe subscription, written only by verified webhooks (billing/webhooks.py).
    Together with Founding 100 it decides the Pro entitlement (accounts.entitlements.has_pro)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription")
    stripe_customer_id = models.CharField(max_length=64, blank=True, db_index=True)
    stripe_subscription_id = models.CharField(max_length=64, blank=True, db_index=True)
    status = models.CharField(max_length=24, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancel_at_period_end = models.BooleanField(default=False)
    # `created` of the newest Stripe event applied, so an older event delivered late can't undo a newer one.
    last_event_at = models.PositiveBigIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user_id}: {self.status or 'none'}"

    @property
    def active(self):
        if self.status not in PRO_STATUSES:
            return False
        return self.current_period_end is None or self.current_period_end > timezone.now()


class StripeEvent(models.Model):
    """Every Stripe event id handled once. Saved in the same transaction as its effects, so a failure
    leaves no row and Stripe's retry runs it again."""

    event_id = models.CharField(max_length=80, unique=True)
    type = models.CharField(max_length=80)
    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event_id} ({self.type})"
