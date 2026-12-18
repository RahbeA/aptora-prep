from datetime import timedelta

from django.conf import settings
from django.db import models
from django.db.models.functions import Upper
from django.utils import timezone

SHARE_KEYS = ("time", "progress", "tests", "goals", "attention")
SHARE_LABELS = {
    "time": "Study time and streaks",
    "progress": "Course and skill progress",
    "tests": "Practice test results",
    "goals": "Goals and milestones",
    "attention": "Areas needing attention",
}
DEFAULT_SHARE = {"time": True, "progress": True, "tests": True, "goals": True, "attention": False}
INVITE_DAYS = 14


def clean_share(data):
    data = data if isinstance(data, dict) else {}
    return {k: bool(data.get(k, DEFAULT_SHARE[k])) for k in SHARE_KEYS}


class ParentLink(models.Model):
    """A parent's invite to a student and, once accepted, the connection. The student controls `share`."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Connected"
        DECLINED = "declined", "Declined"
        CANCELLED = "cancelled", "Cancelled"
        ENDED = "ended", "Disconnected"

    parent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_links")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="parent_links")
    student_name = models.CharField(max_length=80)
    email = models.EmailField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    share = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    sent_at = models.DateTimeField(default=timezone.now)  # last time the invite email went out
    responded_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    asked_at = models.DateTimeField(null=True, blank=True)  # parent last asked the student to share more

    class Meta:
        ordering = ["created_at", "id"]
        indexes = [models.Index(Upper("email"), name="parentlink_email_upper_idx")]  # email__iexact lookups
        constraints = [
            # Backstop for the student-row lock in JoinView / ParentActionView: one active link per pair.
            models.UniqueConstraint(fields=["parent", "student"], condition=models.Q(status="active"),
                                    name="parentlink_one_active_per_pair"),
        ]

    def __str__(self):
        return f"{self.parent.email} → {self.email} ({self.status})"

    @property
    def expires_at(self):
        return self.sent_at + timedelta(days=INVITE_DAYS)

    @property
    def expired(self):
        return self.status == self.Status.PENDING and timezone.now() >= self.expires_at

    @property
    def live_pending(self):
        return self.status == self.Status.PENDING and not self.expired

    def shares(self, key):
        return self.status == self.Status.ACTIVE and clean_share(self.share).get(key, False)


class DigestLog(models.Model):
    """Which scheduled emails went out, so the daily job never sends one twice."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    kind = models.CharField(max_length=40)
    period = models.CharField(max_length=20)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "kind", "period"], name="one_digest_per_period")]


class JoinGuessCount(models.Model):
    """Join attempts per student or per IP in the current window (family/linking.py). A row is counted up
    under a row lock before the code is looked up and counted down when the code turns out right, so
    concurrent wrong guesses can't get past the cap."""

    key = models.CharField(max_length=80, unique=True)  # "u:<user id>" or "iph:<keyed hash of the IP>"
    count = models.PositiveIntegerField(default=0)
    window_start = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.key}: {self.count}"
