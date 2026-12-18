"""Delete accounts closed because their owner answered the age prompt as under 13, with their data.

    python manage.py purge_under_13            # dry run: lists what would be deleted
    python manage.py purge_under_13 --delete   # deletes

An account qualifies when it is deactivated and the audit log has its `user.reported_under_13` event
(accounts.views.DetailsView) with no `user.unsuspend` and no sign-in after it. Staff, superusers and admin accounts
are never touched. Output names accounts by id only, never by email. Limit: an account reactivated without an ops
unsuspend (say in the Django admin), never signed in, then closed again, still counts as reported.

Deleting the user cascades to the profile, study data, notifications, codes, Google link, signup source and
parent connections. This command also deletes the rows that don't cascade: the user's analytics events, its
waitlist signup (and unmatched signups under its email), and parent invites and contact messages sent to or
from its email. Earlier emails are matched too where they are recorded: the Google sign-in email and the
labels of this user's audit events. Audit events are kept as they are, email included: the log is append-only.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from accounts.models import GoogleIdentity
from analytics.models import Event
from contact.models import ContactMessage
from family.models import ParentLink
from ops.audit import record
from ops.auth_views import end_sessions
from ops.models import AuditEvent
from waitlist.models import WaitlistSignup

REPORTED = "user.reported_under_13"
HELP = ("Delete deactivated under-13 accounts and their data. Dry run unless --delete is given. "
        "Audit events are kept as they are, including the email in their labels. Accounts with an ops unsuspend or a "
        "sign-in after the report are skipped; a reactivation that left neither (say, in the Django admin) isn't detected.")


def _eligible(users):
    return users.filter(is_active=False, is_staff=False, is_superuser=False, admin_account__isnull=True)


def _reported_and_not_reinstated(user):
    """Reported, and not active since: no ops unsuspend after the report, and no sign-in after it (a closed account
    can't sign in, so a later last_login means it was reactivated some other way, such as the Django admin)."""
    events = AuditEvent.objects.filter(target_type="user", target_id=str(user.pk))
    report = events.filter(action=REPORTED).order_by("-at").values_list("at", flat=True).first()
    if report is None or events.filter(action="user.unsuspend", at__gt=report).exists():
        return False
    return not (user.last_login and user.last_login > report)


def candidates():
    ids = AuditEvent.objects.filter(action=REPORTED, target_type="user").values_list("target_id", flat=True)
    pks = {int(i) for i in ids if str(i).isdigit()}
    users = _eligible(get_user_model().objects.filter(pk__in=pks)).order_by("pk")
    return [u for u in users if _reported_and_not_reinstated(u)]


def emails(user):
    """The account's email and any earlier ones on record, minus any address another account uses now (as its
    email or its Google sign-in): a linked parent's Gmail, or an old address someone else has since signed up with."""
    found = {user.email}
    google = getattr(user, "google_identity", None)  # the missing-row error is an AttributeError
    if google is not None:
        found.add(google.email)
    found.update(AuditEvent.objects.filter(target_type="user", target_id=str(user.pk)).values_list("target_label", flat=True))
    found.update(AuditEvent.objects.filter(actor=user).values_list("actor_label", flat=True))
    found = {e.strip().lower() for e in found if e and "@" in e}
    others = _any_email("email", found) if found else Q(pk__in=[])
    taken = {e.lower() for e in get_user_model().objects.filter(others).exclude(pk=user.pk).values_list("email", flat=True)}
    taken |= {e.lower() for e in GoogleIdentity.objects.filter(others).exclude(user=user).values_list("email", flat=True)}
    return sorted(found - taken)


def _any_email(field, addresses):
    q = Q(pk__in=[])
    for e in addresses:
        q |= Q(**{f"{field}__iexact": e})
    return q


def related(user):
    addresses = emails(user)
    return {
        "analytics events": Event.objects.filter(user=user),
        # A row matched to another account (a parent's founding-100 row) is that account's, whatever its email.
        "waitlist signups": WaitlistSignup.objects.filter(Q(account=user) | (_any_email("email", addresses) & Q(account__isnull=True))),
        "parent invites to this email": ParentLink.objects.filter(_any_email("email", addresses), student__isnull=True),
        "contact messages": ContactMessage.objects.filter(_any_email("email", addresses)),
    }


class Command(BaseCommand):
    help = HELP

    def add_arguments(self, parser):
        parser.add_argument("--delete", action="store_true", help="Delete. Without it, only list what would go.")

    def handle(self, *args, **opts):
        delete = opts["delete"]
        done, found = 0, candidates()
        for u in found:
            extras = {k: q.count() for k, q in related(u).items()}
            detail = ", ".join(f"{n} {k}" for k, n in extras.items() if n) or "no other rows"
            if delete:
                if not self.purge(u.pk):
                    self.stdout.write(f"Skipped user {u.pk}: no longer eligible.")
                    continue
                done += 1
            self.stdout.write(f"{'Deleted' if delete else 'Would delete'} user {u.pk}, joined {u.date_joined:%Y-%m-%d}; {detail}.")
        if delete:
            self.stdout.write(f"Deleted {done} under-13 account(s).")
        else:
            self.stdout.write(f"Dry run: {len(found)} under-13 account(s) would be deleted. Run with --delete to delete.")

    @transaction.atomic
    def purge(self, pk):
        """Lock the account and check it again: it may have changed since the list was made."""
        user = _eligible(get_user_model().objects.select_for_update(of=("self",)).filter(pk=pk)).first()
        if user is None or not _reported_and_not_reinstated(user):
            return False
        rows = related(user)
        extras = {k: q.count() for k, q in rows.items()}
        for q in rows.values():
            q.delete()
        end_sessions(user)
        user.delete()
        record(None, "user.purge_under_13", "user", pk, "", "manage.py purge_under_13", after=extras,
               actor_type="system", actor_label="manage.py purge_under_13", risk=True)
        return True
