import logging

from django.db import transaction

from .events import ALL_EVENTS
from .models import Event
from .props import PropsTooLarge, clean_props
from .sources import signup_source_for

logger = logging.getLogger(__name__)


def role_of(user) -> str:
    if user is None or not getattr(user, "is_authenticated", False):
        return ""
    profile = getattr(user, "profile", None)
    if profile is not None and getattr(profile, "role", ""):
        return profile.role
    if hasattr(user, "admin_account"):
        return "admin"
    return ""


def record(name, user, props) -> Event | None:
    """Write one event (name already validated). Shared by track() and the endpoint."""
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None
    try:
        clean, _ = clean_props(props)
    except PropsTooLarge:
        logger.warning("analytics: props for %s too large; stored without props", name)
        clean = {"_props_dropped": True}
    try:
        with transaction.atomic():
            return Event.objects.create(
                user=user, role=role_of(user), name=name, props=clean, signup_source=signup_source_for(user)
            )
    except Exception:
        logger.exception("analytics: could not record %s", name)
        return None


def track(name, user=None, props=None) -> Event | None:
    if name not in ALL_EVENTS:
        raise ValueError(f"Unknown analytics event {name!r}. Add it to analytics/events.py first.")
    return record(name, user, props)
