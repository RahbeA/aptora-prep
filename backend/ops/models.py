"""Admin console: admin accounts, the audit log, platform switches and content drafts."""
from django.conf import settings
from django.core.cache import cache
from django.db import models
from django.utils import timezone


class AdminAccount(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Admin"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="admin_account")
    role = models.CharField(max_length=8, choices=Role.choices, default=Role.ADMIN)
    color = models.CharField(max_length=7, default="#2563eb")
    totp_secret = models.CharField(max_length=64, blank=True)
    totp_enabled = models.BooleanField(default=False)
    require_2fa = models.BooleanField(default=True)
    recovery_codes = models.JSONField(default=list, blank=True)  # sha256 hashes; used codes are removed
    prefs = models.JSONField(default=dict, blank=True)
    pending_email = models.EmailField(blank=True)
    email_code = models.CharField(max_length=128, blank=True)  # sha256 of the code sent to pending_email
    email_code_expires = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} ({self.role})"

    @property
    def is_owner(self):
        return self.role == self.Role.OWNER


class AdminInvite(models.Model):
    email = models.EmailField()
    role = models.CharField(max_length=8, choices=AdminAccount.Role.choices, default=AdminAccount.Role.ADMIN)
    token_hash = models.CharField(max_length=128, unique=True)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+")
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def open(self):
        return not self.accepted_at and not self.cancelled_at and timezone.now() < self.expires_at


class AdminSession(models.Model):
    admin = models.ForeignKey(AdminAccount, on_delete=models.CASCADE, related_name="sessions")
    session_key = models.CharField(max_length=64, unique=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-last_seen"]


class AuditEvent(models.Model):
    """Append-only. Saving an existing row or deleting one raises."""

    class Actor(models.TextChoices):
        ADMIN = "admin", "Admin"
        SYSTEM = "system", "System"
        USER = "user", "User"

    at = models.DateTimeField(default=timezone.now, db_index=True)
    actor_type = models.CharField(max_length=8, choices=Actor.choices)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    actor_label = models.CharField(max_length=200, blank=True)
    action = models.CharField(max_length=60, db_index=True)
    target_type = models.CharField(max_length=40, blank=True, db_index=True)
    target_id = models.CharField(max_length=60, blank=True, db_index=True)
    target_label = models.CharField(max_length=200, blank=True)
    reason = models.TextField(blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)
    before = models.JSONField(null=True, blank=True)
    after = models.JSONField(null=True, blank=True)
    risk = models.BooleanField(default=False)

    class Meta:
        ordering = ["-at", "-id"]

    def save(self, *args, **kwargs):
        if self.pk:
            raise RuntimeError("Audit events can't be changed.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise RuntimeError("Audit events can't be deleted.")


class AuditPin(models.Model):
    admin = models.ForeignKey(AdminAccount, on_delete=models.CASCADE, related_name="pins")
    event = models.ForeignKey(AuditEvent, on_delete=models.DO_NOTHING, related_name="+", db_constraint=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["admin", "event"], name="one_pin_per_event")]


class SavedSearch(models.Model):
    admin = models.ForeignKey(AdminAccount, on_delete=models.CASCADE, related_name="saved_searches")
    name = models.CharField(max_length=80)
    query = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]


class RevealGrant(models.Model):
    """Lets one admin see one masked record for 15 minutes."""

    admin = models.ForeignKey(AdminAccount, on_delete=models.CASCADE, related_name="reveals")
    table = models.CharField(max_length=40)
    row_id = models.CharField(max_length=40)
    reason = models.TextField()
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)


class SiteConfig(models.Model):
    """Single row of platform switches. Read through `config()`, which caches for a few seconds."""

    maintenance = models.BooleanField(default=False)
    maintenance_message = models.CharField(max_length=300, blank=True)
    maintenance_until = models.CharField(max_length=80, blank=True)
    signups_open = models.BooleanField(default=True)
    invites_open = models.BooleanField(default=True)
    tutor_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    banner_text = models.CharField(max_length=300, blank=True)
    banner_audience = models.CharField(max_length=8, default="all")  # all / student / parent
    banner_tone = models.CharField(max_length=8, default="info")  # info / warning
    banner_start = models.DateTimeField(null=True, blank=True)
    banner_end = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
        cache.delete("ops:config")


def config():
    c = cache.get("ops:config")
    if c is None:
        try:
            c = SiteConfig.objects.get_or_create(pk=1)[0]
        except Exception:  # table missing during first migrate
            c = SiteConfig()
        cache.set("ops:config", c, 10)
    return c


class FeatureFlag(models.Model):
    key = models.SlugField(max_length=60, unique=True)
    description = models.CharField(max_length=200, blank=True)
    enabled = models.BooleanField(default=False)
    rollout = models.PositiveSmallIntegerField(default=100)  # % of signed-in users, by a stable hash of their id
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["key"]


class JobRun(models.Model):
    job = models.CharField(max_length=40)
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    ok = models.BooleanField(default=True)
    dry_run = models.BooleanField(default=False)
    sent = models.PositiveIntegerField(default=0)
    output = models.TextField(blank=True)
    triggered_by = models.CharField(max_length=120, default="schedule")

    class Meta:
        ordering = ["-started_at"]


class ErrorEvent(models.Model):
    kind = models.CharField(max_length=10)  # server / email
    path = models.CharField(max_length=300, blank=True)
    message = models.TextField(blank=True)
    at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-at"]


class ContentDraft(models.Model):
    """Unpublished edits to one content item. `key` is the item's slug ("new:<uuid>" for a new item)."""

    kind = models.CharField(max_length=12)
    key = models.CharField(max_length=80)
    data = models.JSONField()
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["kind", "key"], name="one_draft_per_item")]


class ContentVersion(models.Model):
    """A published snapshot. Version 1 is the item as it was before its first console edit."""

    kind = models.CharField(max_length=12)
    key = models.CharField(max_length=80)
    number = models.PositiveIntegerField()
    data = models.JSONField()
    by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+")
    note = models.CharField(max_length=200, blank=True)
    at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-number"]
        constraints = [models.UniqueConstraint(fields=["kind", "key", "number"], name="one_version_number")]
