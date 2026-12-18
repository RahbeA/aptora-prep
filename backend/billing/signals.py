import logging

from django.contrib.auth import get_user_model
from django.db.models.signals import pre_delete
from django.dispatch import receiver

log = logging.getLogger(__name__)


@receiver(pre_delete, sender=get_user_model())
def stop_billing_on_delete(sender, instance, **kwargs):
    """Last net for a delete path that didn't go through cancel.before_delete. Can't stop the delete,
    so a failure is logged and audited for ops to cancel by hand in Stripe."""
    if getattr(instance, "_billing_stopped", False):
        return
    from .cancel import expire_checkout, stop_billing
    from .models import Subscription

    if not Subscription.objects.filter(user_id=instance.pk).exists():
        return
    expired = expire_checkout(instance)
    if not (stop_billing(instance) and expired):
        from ops.audit import record

        log.error("Account deleted but its Stripe subscription couldn't be canceled")
        record(None, "billing.cancel_failed", "user", instance.pk, "", actor_type="system", actor_label="user delete", risk=True)
