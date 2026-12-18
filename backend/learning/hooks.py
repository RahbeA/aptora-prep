"""Calls into other lanes' apps that may not be installed yet (knowledge: Lane 6, analytics: Lane 1).

Both run after the surrounding transaction commits and never break the caller: a failure is logged by
exception type only (no payloads, so nothing personal reaches the logs).
"""
import logging

from django.apps import apps
from django.db import transaction

logger = logging.getLogger(__name__)


def _apply_knowledge(attempt):
    if not apps.is_installed("knowledge"):
        return
    try:
        from knowledge.seed import forget
        from knowledge.services import apply_attempt

        # A just-submitted diagnostic can change the user's seed: drop the cached one for this request (by user
        # id, so the request user's own object reads fresh too, not only attempt.user).
        forget(attempt.user)
        apply_attempt(attempt)
    except Exception as e:  # noqa: BLE001 - knowledge must never break grading
        logger.warning("knowledge.apply_attempt failed for attempt %s: %s", attempt.pk, type(e).__name__)


def track(name, user, props=None):
    """analytics.track, if the analytics app is installed."""
    if not apps.is_installed("analytics"):
        return
    try:
        from analytics import track as _track

        _track(name, user, props or {})
    except Exception as e:  # noqa: BLE001 - analytics must never break the caller
        logger.warning("analytics.track(%s) failed: %s", name, type(e).__name__)


def attempt_graded(attempt, event, props=None):
    """After an attempt is graded: update the knowledge model and record the analytics event."""

    def run():
        _apply_knowledge(attempt)
        track(event, attempt.user, props)

    transaction.on_commit(run)
