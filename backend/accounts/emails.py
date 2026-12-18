"""Outgoing account emails. With no EMAIL_HOST set, Django prints them to the console."""
from django.conf import settings
from django.core.mail import send_mail

from .mailing import can_email


def send_verification_code(user, code):
    if not can_email(user):
        return
    send_mail(
        subject=f"{code} is your Aptora verification code",
        message=(
            f"Hi {user.first_name},\n\n"
            f"Your Aptora verification code is {code}. It expires in 15 minutes.\n\n"
            "If you didn't create an Aptora account, you can ignore this email.\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )


def send_password_reset(user, link):
    if not can_email(user):
        return
    send_mail(
        subject="Reset your Aptora password",
        message=(
            f"Hi {user.first_name},\n\n"
            f"Use this link to choose a new password. It expires in 30 minutes:\n{link}\n\n"
            "If you didn't ask to reset your password, you can ignore this email.\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
