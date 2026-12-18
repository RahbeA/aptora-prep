"""Server-side Pro gating rules (B1). Every check goes through accounts.entitlements.has_pro, so Founding 100
and paid subscriptions unlock the same things.

Wired in: full-length ACT practice tests (learning/act_runner.start). Free: one full-length sitting, which can
be resumed any time (abandoning it doesn't give a second one). Pro: every full-length test.
Not wired in yet: course units. The course map marks no unit as Pro (its "locked" means prerequisites not met,
which is not a plan limit), so may_open_unit has nothing to check until Rahbe decides which units are Pro.
"""
from rest_framework.exceptions import APIException
from rest_framework.permissions import BasePermission

from accounts.entitlements import has_pro

FREE_FULL_TESTS = 1
PRO_REQUIRED = {"detail": "This is part of Aptora Pro.", "code": "pro_required"}
FULL_TEST_PRO = {"detail": "Your free plan includes one full-length practice test. Upgrade to Pro to take the rest.",
                 "code": "pro_required"}


class ProRequired(APIException):
    """403 with code pro_required, so the app shows an upgrade prompt instead of an error."""

    status_code = 403
    default_detail = PRO_REQUIRED
    default_code = "pro_required"


class HasPro(BasePermission):
    """DRF permission for Pro-only endpoints. Returns 403 with code pro_required."""

    message = PRO_REQUIRED

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and has_pro(request.user))


def full_tests_started(user) -> int:
    """Full-length test sittings this user has ever started, finished or not (the diagnostic isn't one)."""
    from learning.models import Attempt

    return Attempt.objects.filter(user=user, kind=Attempt.Kind.FULL_LENGTH).count()


def full_test_access(user) -> dict:
    """For the practice-test page: whether a new full-length test can start, and why not."""
    pro = has_pro(user)
    started = full_tests_started(user)
    return {"pro": pro, "free_full_tests": FREE_FULL_TESTS, "full_tests_started": started,
            "can_start_full": may_start_full_test(user, started)}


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
