from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from django.utils import timezone

from . import prefs as prefs_mod
from .consent import BirthSerializer, TERMS_VERSION
from .entitlements import has_pro
from .models import Profile

User = get_user_model()


def full_name(user):
    return " ".join(p for p in (user.first_name, user.last_name) if p).strip()


def user_payload(user):
    profile = getattr(user, "profile", None)
    return {
        "first_name": user.first_name,
        "name": full_name(user),
        "email": user.email,
        "role": profile.role if profile else None,
        "grade": profile.grade if profile else "",
        "email_verified": profile.email_verified if profile else True,
        "joined": timezone.localtime(user.date_joined).date().isoformat(),
        "prefs": prefs_mod.effective(profile),
        "has_password": user.has_usable_password(),
        "google": hasattr(user, "google_identity"),
        # Accounts made before the age gate are asked once, after login, for birth month/year and terms.
        "needs_details": bool(profile and profile.needs_details),
        "needs_birth": bool(profile and profile.birth_year is None),
        "pro": has_pro(user),
        "founding_100": bool(profile and profile.founding_100),
    }


def check_password_strength(password, user=None):
    try:
        validate_password(password, user)
    except DjangoValidationError as e:
        raise serializers.ValidationError(list(e.messages))
    return password


class SignupSerializer(BirthSerializer):
    role = serializers.ChoiceField(choices=Profile.Role.choices)
    first_name = serializers.CharField(max_length=80, trim_whitespace=True)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=128, trim_whitespace=False)
    grade = serializers.ChoiceField(choices=Profile.Grade.choices, required=False, allow_blank=True)
    agree = serializers.BooleanField()

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(username__iexact=email).exists() or User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email already exists. Log in instead.")
        return email

    def validate_agree(self, value):
        if not value:
            raise serializers.ValidationError("Please accept the terms to continue.")
        return value

    def validate(self, data):
        data = super().validate(data)
        if data["role"] == Profile.Role.STUDENT and not data.get("grade"):
            raise serializers.ValidationError({"grade": "Choose your grade."})
        if data["role"] == Profile.Role.PARENT:
            data["grade"] = ""
        candidate = User(username=data["email"], email=data["email"], first_name=data["first_name"])
        try:
            check_password_strength(data["password"], candidate)
        except serializers.ValidationError as e:
            raise serializers.ValidationError({"password": e.detail})
        return data

    def create(self, data):
        user = User.objects.create_user(
            username=data["email"], email=data["email"], password=data["password"], first_name=data["first_name"]
        )
        Profile.objects.create(user=user, role=data["role"], grade=data.get("grade", ""), **consent_fields(data))
        return user


def consent_fields(data):
    """Birth month and year plus terms acceptance for a new profile (age already checked)."""
    return {"birth_month": data["birth_month"], "birth_year": data["birth_year"],
            "terms_accepted_at": timezone.now(), "terms_version": TERMS_VERSION}


class DetailsSerializer(BirthSerializer):
    """Birth month and year plus terms acceptance for an account made before A2."""

    agree = serializers.BooleanField()

    def validate_agree(self, value):
        if not value:
            raise serializers.ValidationError("Please accept the terms to continue.")
        return value


class TermsSerializer(serializers.Serializer):
    """Terms acceptance only, when birth details are already stored."""

    agree = serializers.BooleanField()

    def validate_agree(self, value):
        if not value:
            raise serializers.ValidationError("Please accept the terms to continue.")
        return value


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=128, trim_whitespace=False)
    remember = serializers.BooleanField(default=True)


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class CodeSerializer(serializers.Serializer):
    code = serializers.RegexField(r"^[0-9]{6}$", error_messages={"invalid": "Enter the 6-digit code."})


class ResetCheckSerializer(serializers.Serializer):
    uid = serializers.CharField(max_length=64)
    token = serializers.CharField(max_length=128)


class ResetSerializer(ResetCheckSerializer):
    password = serializers.CharField(max_length=128, trim_whitespace=False)


class AccountSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, trim_whitespace=True, required=False)
    grade = serializers.ChoiceField(choices=Profile.Grade.choices, required=False)
    email = serializers.EmailField(max_length=254, required=False)
    password = serializers.CharField(max_length=128, trim_whitespace=False, required=False, allow_blank=True)

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Enter your name.")
        return " ".join(value.split())

    def validate(self, data):
        user = self.context["user"]
        email = data.get("email")
        if email is not None:
            email = email.strip().lower()
            if email == user.email.lower():
                data.pop("email")
            else:
                taken = User.objects.filter(username__iexact=email).exclude(pk=user.pk).exists() or \
                    User.objects.filter(email__iexact=email).exclude(pk=user.pk).exists()
                if taken:
                    raise serializers.ValidationError({"email": "Another account already uses this email."})
                if not user.has_usable_password():
                    raise serializers.ValidationError({"email": "Set a password first (below), then you can change your email."})
                if not user.check_password(data.get("password") or ""):
                    raise serializers.ValidationError({"password": "Enter your current password to change your email."})
                data["email"] = email
        return data


class PasswordChangeSerializer(serializers.Serializer):
    current = serializers.CharField(max_length=128, trim_whitespace=False, required=False, allow_blank=True)
    new = serializers.CharField(max_length=128, trim_whitespace=False)

    def validate(self, data):
        user = self.context["user"]
        # Accounts made with Google have no password yet; they can set one without a current one.
        if user.has_usable_password() and not user.check_password(data.get("current") or ""):
            raise serializers.ValidationError({"current": "That isn't your current password."})
        try:
            check_password_strength(data["new"], user)
        except serializers.ValidationError as e:
            raise serializers.ValidationError({"new": e.detail})
        return data


class GoogleSignupSerializer(BirthSerializer):
    """The extra details a brand-new Google user picks before their account is created."""

    role = serializers.ChoiceField(choices=Profile.Role.choices)
    first_name = serializers.CharField(max_length=80, trim_whitespace=True, required=False, allow_blank=True)
    grade = serializers.ChoiceField(choices=Profile.Grade.choices, required=False, allow_blank=True)
    agree = serializers.BooleanField()

    def validate_agree(self, value):
        if not value:
            raise serializers.ValidationError("Please accept the terms to continue.")
        return value

    def validate(self, data):
        data = super().validate(data)
        if data["role"] == Profile.Role.STUDENT and not data.get("grade"):
            raise serializers.ValidationError({"grade": "Choose your grade."})
        if data["role"] == Profile.Role.PARENT:
            data["grade"] = ""
        return data
