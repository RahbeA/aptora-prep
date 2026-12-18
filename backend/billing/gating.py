"""Server-side Pro gating rules (B1), for the owners of the gated features to call. Every check goes
through accounts.entitlements.has_pro, so Founding 100 and paid subscriptions unlock the same things.

Free plan at launch (LAUNCH_PLAN B1): the first full-length test, and course units that aren't locked.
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


def may_start_full_test(user, full_tests_started: int) -> bool:
    """`full_tests_started`: how many full-length tests this user has already started (any exam)."""
    return full_tests_started < FREE_FULL_TESTS or has_pro(user)


def may_open_unit(user, unit_is_locked: bool) -> bool:
    """`unit_is_locked`: the unit is marked Pro-only in the course map."""
    return not unit_is_locked or has_pro(user)
