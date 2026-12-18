"""Emails between parents and students. With no EMAIL_HOST set, Django prints them to the console."""
import logging

from django.conf import settings
from django.core.mail import send_mail

from accounts.mailing import can_email, can_email_address

from .models import INVITE_DAYS, SHARE_LABELS

logger = logging.getLogger(__name__)


def _send(to, subject, body):
    try:
        # 0 means nothing went out (e.g. the ops email switch is off): the caller must not count it as sent.
        return send_mail(subject=subject, message=body, from_email=settings.DEFAULT_FROM_EMAIL, recipient_list=[to]) > 0
    except Exception:  # never let a mail outage break the request
        logger.exception("Could not send %r to %s", subject, to)
        return False


def parent_name(user):
    return " ".join(p for p in (user.first_name, user.last_name) if p) or user.email


def send_invite(link, has_account):
    if not can_email_address(link.email):
        return False  # an inactive (suspended or closed under-13) account owns this address: never emailed
    who = parent_name(link.parent)
    where = (f"{settings.SITE_URL}/app/settings#parent" if has_account
             else f"{settings.SITE_URL}/signup?email={link.email}")
    step = ("Open your Aptora settings to accept or decline:" if has_account
            else "You don't have an Aptora account with this email yet. Create one, then accept the invite in Settings:")
    shared = "\n".join(f"  - {v}" for v in SHARE_LABELS.values())
    return _send(link.email, f"{who} invited you to share your Aptora progress", (
        f"Hi {link.student_name},\n\n"
        f"{who} ({link.parent.email}) wants to see your progress on Aptora.\n\n"
        f"Nothing is shared unless you accept. You choose what they can see from this list, and you can change it or disconnect any time:\n{shared}\n\n"
        "Notes and your individual answers are never shared.\n\n"
        f"{step}\n{where}\n\n"
        f"This invite expires in {INVITE_DAYS} days. If you don't know {who}, you can ignore this email.\n"
    ))


def send_report(parent, student, kind, text):
    if not can_email(parent):
        return False
    word = "Weekly" if kind == "weekly" else "Monthly"
    return _send(parent.email, f"{word} Aptora report for {student.first_name or 'your student'}", (
        f"Hi {parent.first_name},\n\n{text}\n\n"
        f"See the full report: {settings.SITE_URL}/parent/reports\n\n"
        "You can change how often you get these in Settings.\n"
    ))


def send_student_weekly(student, text):
    if not can_email(student):
        return False
    return _send(student.email, "Your week on Aptora", (
        f"Hi {student.first_name},\n\n{text}\n\nKeep going: {settings.SITE_URL}/app/dashboard\n\n"
        "Turn this email off in Settings > Notifications.\n"
    ))


def send_test_done(parent, student, exam, low, high):
    if not can_email(parent):
        return False
    return _send(parent.email, f"{student.first_name or 'Your student'} finished a practice test", (
        f"Hi {parent.first_name},\n\n{student.first_name or 'Your student'} finished the {exam} diagnostic. "
        f"Their practice range is {low}–{high}. Practice ranges are estimates, not official scores.\n\n"
        f"Details: {settings.SITE_URL}/parent/students\n"
    ))


def send_streak_broken(parent, student):
    if not can_email(parent):
        return False
    return _send(parent.email, f"{student.first_name or 'Your student'} hasn't studied in 2 days", (
        f"Hi {parent.first_name},\n\n{student.first_name or 'Your student'} hasn't logged study time on Aptora for the last two days. "
        "A short, low-pressure check-in usually helps more than a reminder about the test.\n\n"
        f"Dashboard: {settings.SITE_URL}/parent/dashboard\n\nTurn these alerts off in Settings.\n"
    ))
