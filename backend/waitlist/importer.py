"""Load signups from a CSV made by the admin's "Export selected signups as CSV" action."""
import csv
import io

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils.dateparse import parse_datetime

from .models import WaitlistSignup

TEXT_FIELDS = [
    "first_name",
    "role",
    "signup_location",
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "referrer",
    "referred_by_code",
    "source_content",
    "source_score",
]
ROLES = {choice for choice, _ in WaitlistSignup.Role.choices}


def _unsafe(value):
    """Undo the export's formula guard: "'=..." was written for "=..."."""
    value = (value or "").strip()
    if len(value) > 1 and value[0] == "'" and value[1] in "=+-@\t\r":
        return value[1:]
    return value


@transaction.atomic
def import_signups(raw: bytes):
    """Returns (added, skipped_existing, errors). Existing emails are left untouched."""
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "email" not in reader.fieldnames:
        raise ValueError("That file has no email column. Use a CSV exported from this admin.")

    added, skipped, errors = 0, 0, []
    for line, row in enumerate(reader, start=2):
        email = _unsafe(row.get("email")).lower()
        if not email:
            continue
        try:
            validate_email(email)
        except ValidationError:
            errors.append(f"Row {line}: “{email}” is not a valid email.")
            continue
        fields = {}
        for name in TEXT_FIELDS:
            max_len = WaitlistSignup._meta.get_field(name).max_length
            fields[name] = _unsafe(row.get(name))[:max_len]
        if fields["role"] not in ROLES:
            fields["role"] = ""
        if not fields["first_name"]:
            fields["first_name"] = email.split("@")[0][:80]

        signup, created = WaitlistSignup.objects.get_or_create(email=email, defaults=fields)
        if not created:
            skipped += 1
            continue
        added += 1
        when = parse_datetime(_unsafe(row.get("created_at")))
        if when:
            # created_at is auto_now_add, so set the original date after creating the row.
            WaitlistSignup.objects.filter(pk=signup.pk).update(created_at=when)
    return added, skipped, errors
