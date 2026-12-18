"""Founding 100: the first 100 waitlist signups by created_at get permanent Pro (LAUNCH_PLAN decision 4).

Frozen and append-only. Every spot granted gets a FoundingSpot row, and those rows are never deleted,
so at most 100 spots are ever given out: deleting a flagged signup does not free its spot, and a flag
is never removed. assign() runs after every new signup and after a CSV import, so the spots fill in as
signups arrive. It sends no email.

Decision (orchestrator, 2026-12-18): once all 100 spots are taken, a row imported later with an
earlier created_at does not get one. The F7 cutover copies the whole waitlist with its exact
created_at before go-live, so this can't happen in practice.
"""
from django.db import connection, transaction

FOUNDING_SPOTS = 100
_LOCK_KEY = 4_100_100  # pg_advisory_xact_lock key: one assign() at a time


def _lock():
    if connection.vendor == "postgresql":
        with connection.cursor() as c:
            c.execute("SELECT pg_advisory_xact_lock(%s)", [_LOCK_KEY])


def grant(signup_model, spot_model, limit=FOUNDING_SPOTS):
    """Flag the earliest unflagged signups while spots remain, and give Pro to any account already linked
    to a newly flagged row. Call inside a transaction. Returns how many were newly flagged.
    Migration 0005 keeps its own frozen copy of the flagging part, so changes here don't alter it."""
    open_spots = limit - spot_model.objects.count()
    if open_spots <= 0:
        return 0
    new = list(
        signup_model.objects.select_for_update().filter(founding_100=False).order_by("created_at", "id").values_list("id", flat=True)[:open_spots]
    )
    if new:
        signup_model.objects.filter(pk__in=new).update(founding_100=True)
        spot_model.objects.bulk_create([spot_model(signup_id=pk) for pk in new])
        _grant_linked_accounts(signup_model, new)
    return len(new)


def _grant_linked_accounts(signup_model, ids):
    """Rows already linked to an account give that account Pro now, not at its next sign-in
    (accounts/entitlements.py does the same when a row is linked later)."""
    from accounts.models import Profile

    linked = signup_model.objects.filter(pk__in=ids, account__isnull=False).values("account_id")
    Profile.objects.filter(user_id__in=linked, founding_100=False).update(founding_100=True)


@transaction.atomic
def assign() -> int:
    """Flag the earliest signups until 100 spots have been granted. Returns how many were newly flagged."""
    from .models import FoundingSpot, WaitlistSignup

    if FoundingSpot.objects.count() >= FOUNDING_SPOTS:
        return 0
    _lock()  # concurrent calls take turns; the count is re-read under the lock
    return grant(WaitlistSignup, FoundingSpot)
