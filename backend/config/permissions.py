"""Shared DRF permission classes for role-gated API areas."""
from rest_framework.permissions import BasePermission


def role_of(user):
    """The account's role ("student" or "parent"), or None for users without a profile (ops admins, scripts)."""
    profile = getattr(user, "profile", None) if user and user.is_authenticated else None
    return getattr(profile, "role", None)


class IsStudent(BasePermission):
    """Student accounts only. A signed-in user with no profile (an ops admin, a createsuperuser account) is refused."""

    message = "This area is for student accounts."

    def has_permission(self, request, view):
        return role_of(request.user) == "student"


class IsParent(BasePermission):
    message = "This area is for parent accounts."

    def has_permission(self, request, view):
        return role_of(request.user) == "parent"
