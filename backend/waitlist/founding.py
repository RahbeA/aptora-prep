"""Founding 100: the first 100 waitlist signups by created_at get permanent Pro (LAUNCH_PLAN decision 4).

The flag is frozen: once a row has it, it keeps it, and no more than 100 rows ever have it. assign()
runs after every new signup and after a CSV import, so the first 100 fill in as they arrive. Rows
imported with an earlier created_at after all 100 spots are taken don't get one, so import the old
waitlist before the new one passes 100 signups.
"""
from django.db import transaction

FOUNDING_SPOTS = 100


@transaction.atomic
def assign() -> int:
    """Flag the earliest signups until 100 rows have the flag. Returns how many were newly flagged."""
    from .models import WaitlistSignup

    if WaitlistSignup.objects.filter(founding_100=True).count() >= FOUNDING_SPOTS:
        return 0
    # Locking the earliest rows makes concurrent calls take turns; the count is re-read under the lock.
    first = list(
        WaitlistSignup.objects.select_for_update().order_by("created_at", "id").values_list("id", "founding_100")[:FOUNDING_SPOTS]
    )
    open_spots = FOUNDING_SPOTS - WaitlistSignup.objects.filter(founding_100=True).count()
    new = [pk for pk, flagged in first if not flagged][: max(open_spots, 0)]
    if new:
        WaitlistSignup.objects.filter(pk__in=new).update(founding_100=True)
    return len(new)
