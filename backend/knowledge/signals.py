"""Every new learning.Answer updates knowledge, and every finished game round is tracked as `game_played`.
Read-only on learning: we listen, never change its models."""
import logging

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from learning.models import Answer, GameRound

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


@receiver(post_save, sender=GameRound, dispatch_uid="knowledge_game_round_saved")
def game_round_saved(sender, instance, created, raw=False, **kwargs):
    """`game_played`: every finished round, as learning.progress.record_round saves it."""
    if not created or raw:
        return
    from analytics import track

    track("game_played", instance.user, {"game": instance.game, "score": instance.score, "correct": instance.correct,
                                         "answered": instance.answered, "daily": instance.daily})
