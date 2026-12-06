"""Create the first admin console owner (or make an existing admin an owner).

    python manage.py create_owner you@example.com --name "Your Name"

Prompts for a password. Two-factor setup is required at first sign-in.
"""
import getpass

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from accounts.serializers import check_password_strength
from ops.audit import record
from ops.models import AdminAccount

User = get_user_model()


class Command(BaseCommand):
    help = "Create an admin console owner."

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("--name", default="")
        parser.add_argument("--password", help="Skip the prompt (avoid in shared shells).")

    def handle(self, *args, **opts):
        email = opts["email"].strip().lower()
        user = User.objects.filter(email__iexact=email).first()
        if user and not hasattr(user, "admin_account") and hasattr(user, "profile"):
            raise CommandError("That email belongs to a student or parent account. Use a separate email for admin access.")
        if not user:
            first, _, last = (opts["name"] or "").partition(" ")
            user = User(username=email, email=email, first_name=first, last_name=last)
            pw = opts.get("password") or getpass.getpass("Password: ")
            try:
                check_password_strength(pw, user)
            except Exception as e:
                raise CommandError(f"Password: {' '.join(map(str, getattr(e, 'detail', [e])))}")
            user.set_password(pw)
            user.save()
        admin, _ = AdminAccount.objects.get_or_create(user=user)
        admin.role = AdminAccount.Role.OWNER
        admin.save(update_fields=["role"])
        record(None, "admin.owner_created", "admin", admin.id, email, actor_type="system", actor_label="manage.py create_owner")
        self.stdout.write(f"{email} is an owner. Sign in at /ops/login and set up two-factor.")
