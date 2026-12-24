"""Who may be emailed. Every email to a person goes through these checks: an inactive account (suspended by ops,
or closed because its owner said they're under 13) is never emailed, so a closed child's address isn't
contacted again."""
from django.contrib.auth import get_user_model


def can_email(user) -> bool:
    """An active account with an address."""
    return bool(user is not None and getattr(user, "is_active", False) and (getattr(user, "email", "") or "").strip())


def can_email_address(address) -> bool:
    """For an email sent to an address rather than an account (an invite): never one an inactive account owns."""
    address = (address or "").strip()
    return bool(address) and not get_user_model().objects.filter(email__iexact=address, is_active=False).exists()
