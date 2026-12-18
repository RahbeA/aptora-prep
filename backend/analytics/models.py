from django.conf import settings
from django.db import models


class Event(models.Model):
    """One product event. Append-only; written by `analytics.track()` or POST /api/events/."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    # Snapshot at the time of the event ("student", "parent", "admin" or "" when signed out).
    role = models.CharField(max_length=16, blank=True, default="")
    name = models.CharField(max_length=40)
    props = models.JSONField(default=dict, blank=True)
    # Short first-touch label such as "utm:tiktok/organic" or "ref:ABC123". Filled by the
    # resolver Lane 3 registers (see analytics/sources.py); blank until then.
    signup_source = models.CharField(max_length=120, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["name", "created_at"], name="analytics_event_name_at")]

    def __str__(self):
        return f"{self.name} · {self.user_id or 'anon'} · {self.created_at:%Y-%m-%d %H:%M}"
