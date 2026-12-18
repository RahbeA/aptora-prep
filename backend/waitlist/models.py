from django.conf import settings
from django.db import models


class WaitlistSignup(models.Model):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent"
        EDUCATOR = "educator", "Educator"

    first_name = models.CharField(max_length=80)
    email = models.EmailField(unique=True)  # always stored lowercase
    role = models.CharField(max_length=16, choices=Role.choices, blank=True)

    # Attribution. `referred_by_code` is the raw ?ref= value, ready for a referral program.
    signup_location = models.CharField(max_length=40, blank=True)
    utm_source = models.CharField(max_length=100, blank=True)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    referrer = models.CharField(max_length=300, blank=True)
    referred_by_code = models.CharField(max_length=64, blank=True)
    # First-touch extras (A1). Same caps as accounts.SignupSource; cleaned by accounts.attribution.
    utm_content = models.CharField(max_length=100, blank=True)
    utm_term = models.CharField(max_length=100, blank=True)
    series = models.CharField(max_length=64, blank=True)
    ep = models.CharField(max_length=16, blank=True)
    landing_path = models.CharField(max_length=200, blank=True)

    # Which piece of content brought them in, e.g. "diagnostic_math" or "simulator_sat".
    # First touch wins: a repeat signup only fills it in if it was blank.
    source_content = models.CharField(max_length=40, blank=True, db_index=True)
    # Their result on that content, e.g. "7/10".
    source_score = models.CharField(max_length=20, blank=True)

    # Founding 100 (A5): set by waitlist/founding.py, never removed. Grants permanent Pro to the
    # account that verifies this email. `account` is that account, once matched.
    founding_100 = models.BooleanField(default=False, db_index=True)
    account = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="waitlist_signup"
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.email
