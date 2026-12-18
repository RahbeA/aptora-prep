"""Hook for first-touch attribution (Lane 3, task A1).

Events store `signup_source` as a short string so this app never imports the SignupSource
model. When A1 lands, register a resolver once at startup, e.g. in accounts/apps.py:

    def ready(self):
        from analytics.sources import set_signup_source_resolver
        set_signup_source_resolver(lambda user: user.signup_source.label if hasattr(user, "signup_source") else "")

The resolver gets an authenticated user and returns a string (cut to 120 characters). It
must not raise; if it does, the event is still written with a blank source.
"""
import logging
from typing import Callable

logger = logging.getLogger(__name__)

MAX_LEN = 120
_resolver: Callable[[object], str] | None = None


def set_signup_source_resolver(fn: Callable[[object], str] | None) -> None:
    global _resolver
    _resolver = fn


def signup_source_for(user) -> str:
    if _resolver is None or user is None or not getattr(user, "is_authenticated", False):
        return ""
    try:
        return str(_resolver(user) or "")[:MAX_LEN]
    except Exception:
        logger.exception("signup_source resolver failed")
        return ""
