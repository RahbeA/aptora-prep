"""Create local demo students for Playwright. Refuses to run when DEBUG is False."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from accounts.consent import accept_terms
from accounts.models import Profile
from learning.models import Attempt, StudyProfile
from learning.services import get_profile

PASSWORD = "Aptora-demo-77"

DEMO = [
    # email, first, role, exam, onboarded
    ("dx1.strong@aptora.test", "Strong", "student", "act", True),
    ("dx1.weak@aptora.test", "Weak", "student", "act", True),
    ("dx1.boundary@aptora.test", "Boundary", "student", "act", True),
    ("dx1.time@aptora.test", "Riley", "student", "act", True),
    ("dx1.rusher@aptora.test", "Rush", "student", "act", True),
    ("dx1.refresh@aptora.test", "Refresh", "student", "act", True),
    ("dx1.known@aptora.test", "Known", "student", "act", True),
    ("dx1.done@aptora.test", "Done", "student", "act", True),
    ("dx1.skip@aptora.test", "Skip", "student", "act", False),
    ("dx1.both@aptora.test", "Both", "student", "both", False),
    ("dx1.lead@aptora.test", "Lead", "student", "both", False),  # e2e: "ACT first" after a SAT setup
    ("dx1.sat@aptora.test", "Sat", "student", "sat", False),
    ("dx1.satrunner@aptora.test", "Sam", "student", "sat", True),  # e2e: SAT practice tests (load_sat_forms --sample)
    ("dx1.ky@aptora.test", "Ky", "student", "act", True),  # e2e: Kentucky preset kept through a profile save
    ("dx1.parent@aptora.test", "Pat", "parent", None, False),
]


class Command(BaseCommand):
    help = "Create demo students with known emails (DEBUG only)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo_students only runs when DJANGO_DEBUG=1.")
        User = get_user_model()
        for email, first, role, exam, onboarded in DEMO:
            user, created = User.objects.get_or_create(username=email, defaults={"email": email, "first_name": first})
            user.email = email
            user.first_name = first
            user.set_password(PASSWORD)
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user, defaults={"role": role, "email_verified": True})
            profile.role = role
            profile.email_verified = True
            accept_terms(profile, 1, timezone.localdate().year - 17)  # so demo logins skip the A2 details prompt
            profile.save()
            if role == "student":
                study = get_profile(user)
                study.exam = exam or StudyProfile.Goal.SAT
                study.onboarded = onboarded
                study.target_score = 28 if exam == "act" else 1400
                study.study_days = "1110110"
                study.daily_minutes = 30
                study.save()
                Attempt.objects.filter(user=user, kind=Attempt.Kind.DIAGNOSTIC).delete()
            self.stdout.write(f"{'created' if created else 'updated'} {email}")
        self.stdout.write(f"Password for all demo accounts: {PASSWORD}")
