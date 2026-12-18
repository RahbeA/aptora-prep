"""Every new learning.Answer updates knowledge. Read-only on learning: we listen, never change its models."""
import logging

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from learning.models import Answer

from .services import apply_answer

log = logging.getLogger(__name__)


@receiver(post_save, sender=Answer, dispatch_uid="knowledge_answer_saved")
def answer_saved(sender, instance, created, raw=False, **kwargs):
    if not created or raw:
        return
    try:
        with transaction.atomic():  # a knowledge failure must never lose the student's answer
            apply_answer(instance)
    except Exception:
        log.exception("knowledge: update failed for answer %s", instance.pk)
