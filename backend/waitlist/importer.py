"""Load signups from a CSV made by the admin's "Export selected signups as CSV" action.

Built for moving the waitlist between databases, so it never invents or quietly changes data:
a row that can't be imported exactly as written is reported and skipped.
"""
import csv
import io
from dataclasses import dataclass, field

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .admin_csv import unguard
from .founding import assign as assign_founding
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
    "utm_content",
    "utm_term",
    "series",
    "ep",
    "landing_path",
    "source_content",
    "source_score",
]
ROLES = {choice for choice, _ in WaitlistSignup.Role.choices}
EMAIL_MAX = WaitlistSignup._meta.get_field("email").max_length
MAX_LEN = {name: WaitlistSignup._meta.get_field(name).max_length for name in TEXT_FIELDS}


@dataclass
class ImportResult:
    added: int = 0
    existing: int = 0  # already in the database: left untouched
    duplicates: int = 0  # the same email appeared earlier in this file
    errors: list[str] = field(default_factory=list)  # rows skipped, with the reason


def _row_errors(email, fields, created_raw):
    if not email:
        yield "no email"
    elif len(email) > EMAIL_MAX:
        yield f"email is longer than {EMAIL_MAX} characters"
    else:
        try:
            validate_email(email)
        except ValidationError:
            yield f"“{email}” is not a valid email"
    if not fields["first_name"]:
        yield "no first name"
    if fields["role"] not in ROLES and fields["role"] != "":
        yield f"unknown role “{fields['role']}”"
    for name, value in fields.items():
        if len(value) > MAX_LEN[name]:
            yield f"{name} is longer than {MAX_LEN[name]} characters"
    if not created_raw:
        yield "no created_at"


def _parse_when(raw):
    try:
        when = parse_datetime(raw)
    except ValueError:
        when = None
    if when is None:
        raise ValueError(f"created_at “{raw}” is not a date and time like 2026-12-03 04:15:41+00:00")
    if not timezone.is_aware(when):
        raise ValueError(f"created_at “{raw}” has no time zone offset")
    return when


@transaction.atomic
def import_signups(raw: bytes) -> ImportResult:
    """Add every signup in the file whose email isn't already here, keeping its original created_at.

    All or nothing: if the database refuses the batch, nothing is added.
    """
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    try:
        if not reader.fieldnames or "email" not in reader.fieldnames:
            raise ValueError("That file has no email column. Use a CSV exported from this admin.")
        rows = []
        start = 2
        for row in reader:
            rows.append((start, row))
            start = reader.line_num + 1
    except csv.Error as exc:
        raise ValueError(f"Line {reader.line_num + 1}: {exc}") from exc

    existing = set(WaitlistSignup.objects.values_list("email", flat=True))
    existing |= {e.lower() for e in existing}
    result, seen, new = ImportResult(), set(), []
    for line, row in rows:
        values = {k: (v or "") for k, v in row.items() if k is not None}
        if any("\x00" in v for v in values.values()):
            result.errors.append(f"Row {line}: contains a NUL character.")
            continue
        email = unguard(values.get("email", "")).strip().lower()
        fields = {name: unguard(values.get(name, "")) for name in TEXT_FIELDS}
        created_raw = unguard(values.get("created_at", "")).strip()
        problems = list(_row_errors(email, fields, created_raw))
        if not problems:
            try:
                when = _parse_when(created_raw)
            except ValueError as exc:
                problems.append(str(exc))
        if problems:
            result.errors.append(f"Row {line}: " + "; ".join(problems) + ".")
            continue
        if email in seen:
            result.duplicates += 1
            continue
        seen.add(email)
        if email in existing:
            result.existing += 1
            continue
        new.append((WaitlistSignup(email=email, **fields), when))

    objs = WaitlistSignup.objects.bulk_create([obj for obj, _ in new], batch_size=500)
    # created_at is auto_now_add, so bulk_create stamped "now": put the original dates back.
    for obj, (_, when) in zip(objs, new):
        obj.created_at = when
    WaitlistSignup.objects.bulk_update(objs, ["created_at"], batch_size=500)
    result.added = len(objs)
    assign_founding()  # an import can bring in earlier signups while Founding 100 spots are open
    return result

