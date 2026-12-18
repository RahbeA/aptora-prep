"""Server-side Pro gating rules (B1). Defined here; not wired in yet. Lane 2 calls may_start_full_test
and HasPro from the T1 test start and the course units once B1 merges. Every check goes through
accounts.entitlements.has_pro, so Founding 100 and paid subscriptions unlock the same things.

Free plan at launch (LAUNCH_PLAN B1): one full-length test sitting, and course units that aren't locked.
The free sitting can be resumed any time; abandoning it doesn't give a second one.
Pro: all 20 full tests and every unit.
"""
from rest_framework.permissions import BasePermission

from accounts.entitlements import has_pro

FREE_FULL_TESTS = 1
PRO_REQUIRED = {"detail": "This is part of Aptora Pro.", "code": "pro_required"}


class HasPro(BasePermission):
    """DRF permission for Pro-only endpoints. Returns 403 with code pro_required."""

    message = PRO_REQUIRED

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and has_pro(request.user))


def may_start_full_test(user, full_tests_started: int, resuming: bool = False) -> bool:
    """`full_tests_started`: how many full-length test attempts this user has ever started (any exam,
    finished or not). `resuming`: the user is going back into an attempt they already started, which is
    always allowed. Starting a new attempt is allowed for the first one, or with Pro."""
    if resuming:
        return True
    return full_tests_started < FREE_FULL_TESTS or has_pro(user)


def may_open_unit(user, unit_is_locked: bool) -> bool:
    """`unit_is_locked`: the unit is marked Pro-only in the course map."""
    return not unit_is_locked or has_pro(user)
