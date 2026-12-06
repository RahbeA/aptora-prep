"""Create notification feed items. Safe to call repeatedly: one item per (user, key)."""
from django.utils import timezone

from .models import Notification


def notify(user, key, category, title, body="", href="", icon="bell", when=None):
    obj, created = Notification.objects.get_or_create(
        user=user, key=key[:80],
        defaults={"category": category, "title": title[:140], "body": body[:300], "href": href[:200], "icon": icon,
                  "created_at": when or timezone.now()},
    )
    return obj if created else None


def unread_count(user):
    return Notification.objects.filter(user=user, read_at__isnull=True).count()
