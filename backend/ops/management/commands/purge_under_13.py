"""Delete accounts closed because their owner answered the age prompt as under 13, with their data.

    python manage.py purge_under_13            # dry run: lists what would be deleted
    python manage.py purge_under_13 --delete   # deletes

An account qualifies when it is deactivated and the audit log has its `user.reported_under_13`
event (accounts.views.DetailsView). Staff, superusers and admin accounts are never touched, nor is
an account someone has reactivated since.

Deleting the user cascades to the profile, study data, notifications, codes, Google link, signup
source and parent connections. This command also deletes the rows that don't cascade: the user's
analytics events, and any waitlist signup, parent invite or contact message sent from or to
their email. Audit events stay: the log is append-only.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from analytics.models import Event
from contact.models import ContactMessage
from family.models import ParentLink
from ops.audit import record
from ops.auth_views import end_sessions
from ops.models import AuditEvent
from waitlist.models import WaitlistSignup

REPORTED = "user.reported_under_13"


def candidates():
    ids = AuditEvent.objects.filter(action=REPORTED, target_type="user").values_list("target_id", flat=True)
    pks = {int(i) for i in ids if str(i).isdigit()}
    return (get_user_model().objects.filter(pk__in=pks, is_active=False, is_staff=False, is_superuser=False,
                                            admin_account__isnull=True).order_by("pk"))


def related(user):
    email = user.email
    return {
        "analytics events": Event.objects.filter(user=user),
        "waitlist signups": WaitlistSignup.objects.filter(email__iexact=email),
        "parent invites to this email": ParentLink.objects.filter(email__iexact=email, student__isnull=True),
        "contact messages": ContactMessage.objects.filter(email__iexact=email),
    }


class Command(BaseCommand):
    help = "Delete deactivated under-13 accounts and their data. Dry run unless --delete is given."

    def add_arguments(self, parser):
        parser.add_argument("--delete", action="store_true", help="Delete. Without it, only list what would go.")

    def handle(self, *args, **opts):
        delete = opts["delete"]
        users = list(candidates())
        verb = "Deleting" if delete else "Would delete"
        for u in users:
            extras = {k: q.count() for k, q in related(u).items()}
            detail = ", ".join(f"{n} {k}" for k, n in extras.items() if n) or "no other rows"
            self.stdout.write(f"{verb} user {u.pk} <{u.email}> joined {u.date_joined:%Y-%m-%d}; {detail}.")
            if delete:
                self.purge(u, extras)
        if delete:
            self.stdout.write(f"Deleted {len(users)} under-13 account(s).")
        else:
            self.stdout.write(f"Dry run: {len(users)} under-13 account(s) would be deleted. Run with --delete to delete.")

    @transaction.atomic
    def purge(self, user, extras):
        pk = user.pk
        for q in related(user).values():
            q.delete()
        end_sessions(user)
        user.delete()
        record(None, "user.purge_under_13", "user", pk, "", "manage.py purge_under_13", after=extras,
               actor_type="system", actor_label="manage.py purge_under_13", risk=True)
