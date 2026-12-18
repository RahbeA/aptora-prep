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
    from . import pay
    from .cancel import expire_checkout, stop_billing
    from .models import PayRequest, Subscription

    has_links = PayRequest.objects.filter(student_id=instance.pk).exists() or PayRequest.objects.filter(checkout_payer_id=instance.pk).exists()
    if not Subscription.objects.filter(user_id=instance.pk).exists() and not has_links:
        return
    # A parent's open Checkout on this student's link: expire it, or it stays payable after the delete. One that
    # already completed is canceled by the webhook's orphan path, which emails the payer about the refund.
    links = pay.end_links(instance) if has_links else pay.EXPIRED
    expired = expire_checkout(instance)
    if not (stop_billing(instance) and expired and links != pay.UNREACHABLE):
        from ops.audit import record

        log.error("Account deleted but its Stripe subscription couldn't be canceled")
        record(None, "billing.cancel_failed", "user", instance.pk, "", actor_type="system", actor_label="user delete", risk=True)
