"""Email the team when someone new joins the waitlist.

Configured entirely by environment variables, so nothing personal lives in the repo:

- WAITLIST_NOTIFY_EMAILS: comma-separated addresses to alert. Empty means no alerts.
- RESEND_API_KEY: sends through Resend's HTTP API (works on Railway, which blocks SMTP
  on its free and hobby plans).
- WAITLIST_NOTIFY_FROM: the sender, e.g. "Aptora <waitlist@aptoraprep.com>". Its domain
  must be verified in Resend.
- Without RESEND_API_KEY, Django's own email settings (EMAIL_HOST etc.) are used if set.

Sending runs on a background thread after the signup is saved, so a slow or failing
email provider never slows down or breaks a signup.
"""

import json
import logging
import threading
import urllib.request

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

logger = logging.getLogger(__name__)

RESEND_URL = "https://api.resend.com/emails"


def _one_line(value, limit=120):
    return " ".join(str(value or "").split())[:limit]


def build_message(signup):
    name = _one_line(signup.first_name, 80) or "Someone"
    subject = f"New waitlist signup: {name}"
    if signup.source_content:
        subject += f" (from {_one_line(signup.source_content, 40)})"

    rows = [
        ("Name", signup.first_name),
        ("Email", signup.email),
        ("Role", signup.get_role_display() if signup.role else ""),
        ("Came from", signup.source_content),
        ("Score", signup.source_score),
        ("Signed up on", signup.signup_location),
        ("UTM", " / ".join(v for v in (signup.utm_source, signup.utm_medium, signup.utm_campaign) if v)),
        ("Referrer", signup.referrer),
        ("Referred by code", signup.referred_by_code),
        ("Time", timezone.localtime(signup.created_at).strftime("%Y-%m-%d %H:%M %Z")),
    ]
    body = "Someone just joined the Aptora waitlist.\n\n"
    body += "\n".join(f"{label}: {_one_line(value, 300)}" for label, value in rows if value)
    total = type(signup).objects.count()
    body += f"\n\nTotal signups: {total}\n"
    return subject, body


def deliver(subject, body, recipients):
    api_key = getattr(settings, "RESEND_API_KEY", "")
    sender = settings.WAITLIST_NOTIFY_FROM
    if api_key:
        payload = json.dumps(
            {"from": sender, "to": recipients, "subject": subject, "text": body}
        ).encode()
        request = urllib.request.Request(
            RESEND_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "aptora-waitlist",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            response.read()
    elif getattr(settings, "EMAIL_HOST", ""):
        send_mail(subject, body, sender, recipients)
    else:
        logger.warning("Waitlist alert not sent: set RESEND_API_KEY or EMAIL_HOST")


def _send(signup_id):
    from .models import WaitlistSignup

    try:
        signup = WaitlistSignup.objects.get(pk=signup_id)
        subject, body = build_message(signup)
        deliver(subject, body, settings.WAITLIST_NOTIFY_EMAILS)
    except Exception:
        logger.exception("Waitlist alert email failed for signup %s", signup_id)


def notify_new_signup(signup):
    """Queue an alert for a brand-new signup. Never raises."""
    if not settings.WAITLIST_NOTIFY_EMAILS:
        return

    def start():
        if getattr(settings, "WAITLIST_NOTIFY_SYNC", False):
            _send(signup.pk)
        else:
            threading.Thread(target=_send, args=(signup.pk,), daemon=True).start()

    transaction.on_commit(start)
