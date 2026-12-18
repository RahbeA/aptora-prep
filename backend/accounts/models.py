import secrets
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

CODE_TTL = timedelta(minutes=15)
CODE_MAX_ATTEMPTS = 5


class Profile(models.Model):
    """Aptora-specific account details. The login identity is Django's User (username = email)."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent or guardian"

    class Grade(models.TextChoices):
        G8 = "8th", "8th"
        G9 = "9th", "9th"
        G10 = "10th", "10th"
        G11 = "11th", "11th"
        G12 = "12th", "12th"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=Role.choices)
    grade = models.CharField(max_length=8, choices=Grade.choices, blank=True)
    email_verified = models.BooleanField(default=False)
    prefs = models.JSONField(default=dict, blank=True)  # see accounts/prefs.py for keys and defaults
    # Age gate and terms (A2, see accounts/consent.py). Blank on accounts made before A2.
    birth_month = models.PositiveSmallIntegerField(null=True, blank=True)
    birth_year = models.PositiveSmallIntegerField(null=True, blank=True)
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    terms_version = models.CharField(max_length=32, blank=True)
    # Founding 100 (A5): set once this account's verified email matches a flagged waitlist row. Never removed.
    founding_100 = models.BooleanField(default=False)
    # Parent accounts: the 6-character code a student types to connect (see family/linking.py).
    parent_code = models.CharField(max_length=6, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def needs_details(self):
        """No birth month and year, or no acceptance of the current terms (made before A2, or the terms changed)."""
        from .consent import TERMS_VERSION

        return self.birth_year is None or self.terms_accepted_at is None or self.terms_version != TERMS_VERSION

    def __str__(self):
        return f"{self.user.email} ({self.role})"


class Notification(models.Model):
    """One item in a user's notification feed. `key` keeps generated items from repeating."""

    class Category(models.TextChoices):
        REMINDER = "reminder", "Reminder"
        ACHIEVEMENT = "achievement", "Achievement"
        ACCOUNT = "account", "Account"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    key = models.CharField(max_length=80)
    category = models.CharField(max_length=12, choices=Category.choices)
    icon = models.CharField(max_length=30, default="bell")  # lucide icon name
    title = models.CharField(max_length=140)
    body = models.CharField(max_length=300, blank=True)
    href = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [models.UniqueConstraint(fields=["user", "key"], name="one_notification_per_key")]

    def __str__(self):
        return f"{self.user} · {self.title}"


class EmailCode(models.Model):
    """A 6-digit email verification code. Only a keyed hash is stored."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="email_codes")
    code_hash = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @staticmethod
    def _hash(user_id, code):
        return salted_hmac("aptora.email-code", f"{user_id}:{code}").hexdigest()

    @classmethod
    def issue(cls, user):
        """Invalidate earlier codes and return a fresh plain-text code (to email, never store)."""
        cls.objects.filter(user=user, used=False).update(used=True)
        code = f"{secrets.randbelow(1_000_000):06d}"
        cls.objects.create(user=user, code_hash=cls._hash(user.pk, code), expires_at=timezone.now() + CODE_TTL)
        return code

    def matches(self, code):
        return constant_time_compare(self.code_hash, self._hash(self.user_id, code))

    @property
    def usable(self):
        return not self.used and self.attempts < CODE_MAX_ATTEMPTS and timezone.now() < self.expires_at


class GoogleIdentity(models.Model):
    """A Google account (by its Firebase uid) linked to an Aptora user. One per user."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="google_identity")
    uid = models.CharField(max_length=128, unique=True)
    email = models.EmailField(max_length=254)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.email} (Google)"


class SignupSource(models.Model):
    """Where an account first came from (first-touch attribution, see accounts/attribution.py).

    Made once, when the account is created, from the visitor's first-touch cookie. Never edited.
    """

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="signup_source")
    utm_source = models.CharField(max_length=100, blank=True, db_index=True)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    utm_content = models.CharField(max_length=100, blank=True)
    utm_term = models.CharField(max_length=100, blank=True)
    ref = models.CharField(max_length=64, blank=True)  # the raw ?ref= code, for referrals and teachers later
    series = models.CharField(max_length=64, blank=True)  # e.g. "beat-ace"
    ep = models.CharField(max_length=16, blank=True)  # episode within the series, e.g. "4"
    landing_path = models.CharField(max_length=200, blank=True)  # path only, no query string
    referrer = models.CharField(max_length=300, blank=True)  # origin and path only
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} from {self.utm_source or 'direct'}"
