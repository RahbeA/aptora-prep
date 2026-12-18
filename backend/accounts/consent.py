"""Age gate and terms acceptance (A2).

Signup asks for birth month and year only. Anyone who may be under 13 is turned away before
anything is saved. With only a month we can't know the day, so we assume the birthday is at the
end of the month: someone is let in from the month after the one in which they turn 13.
"""
from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response

from config.parsing import AsciiIntegerField

MIN_AGE = 13
# Bump when the Terms or Privacy Policy change; keep in step with frontend/src/content/legal.ts.
TERMS_VERSION = "2026-12-draft"
# An existing account whose owner answers under 13 (DetailsView): closed, never deleted automatically.
ACCOUNT_CLOSED = (
    "Aptora is only for people 13 and older, so we've closed this account. "
    "A parent or guardian can contact us through the Contact page to have it deleted."
)
UNDER_13 = (
    "Sorry, Aptora is only for people 13 and older, so we can't create an account for you. "
    "We haven't saved anything you entered."
)


def may_be_under_13(month: int, year: int, today=None) -> bool:
    today = today or timezone.localdate()
    return (today.year - year) * 12 + (today.month - month) <= MIN_AGE * 12


class BirthSerializer(serializers.Serializer):
    birth_month = AsciiIntegerField(min_value=1, max_value=12, error_messages={
        "required": "Choose your birth month.", "null": "Choose your birth month.", "invalid": "Choose your birth month.",
        "min_value": "Choose your birth month.", "max_value": "Choose your birth month."})
    birth_year = AsciiIntegerField(error_messages={
        "required": "Choose your birth year.", "null": "Choose your birth year.", "invalid": "Choose your birth year."})

    def validate_birth_year(self, value):
        this_year = timezone.localdate().year
        if not this_year - 120 <= value <= this_year:
            raise serializers.ValidationError("Choose your birth year.")
        return value

    def validate(self, data):
        today = timezone.localdate()
        if (data["birth_year"], data["birth_month"]) > (today.year, today.month):
            raise serializers.ValidationError({"birth_month": "That date is in the future."})
        return data


def under_13_response(data):
    """A 400 for anyone who may be under 13, or None. Checked before anything else is validated or saved."""
    birth = BirthSerializer(data=data if isinstance(data, dict) else {})
    if birth.is_valid() and may_be_under_13(birth.validated_data["birth_month"], birth.validated_data["birth_year"]):
        return Response({"detail": UNDER_13, "code": "under_13"}, status=400)
    return None


def accept_current_terms(profile):
    """Terms acceptance only, for someone whose birth details are already stored. Caller saves."""
    profile.terms_accepted_at = timezone.now()
    profile.terms_version = TERMS_VERSION
    return ["terms_accepted_at", "terms_version"]


def accept_terms(profile, birth_month, birth_year):
    """Store birth month and year plus terms acceptance (time and version) on a profile. Caller saves."""
    profile.birth_month = birth_month
    profile.birth_year = birth_year
    profile.terms_accepted_at = timezone.now()
    profile.terms_version = TERMS_VERSION
    return ["birth_month", "birth_year", "terms_accepted_at", "terms_version"]
