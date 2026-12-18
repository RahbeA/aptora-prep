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
from django.template.loader import render_to_string
from django.db import connection, transaction
from django.utils import timezone

logger = logging.getLogger(__name__)

RESEND_URL = "https://api.resend.com/emails"


def _one_line(value, limit=120):
    return " ".join(str(value or "").split())[:limit]


SOURCE_LABELS = {
    "diagnostic_math": "Beat Ace math",
    "diagnostic_english": "English diagnostic",
    "diagnostic_reading": "Reading diagnostic",
    "diagnostic_science": "Science diagnostic",
    "simulator_balance": "Balance simulator",
    "actillion": "Actillion",
}
FOUNDING_SPOTS = 100


def source_label(source):
    if not source:
        return "Direct signup"
    if source in SOURCE_LABELS:
        return SOURCE_LABELS[source]
    return source.replace("_", " ").capitalize()


def build_message(signup):
    """Returns (subject, plain text body, HTML body)."""
    name = _one_line(signup.first_name, 80) or "Someone"
    subject = f"New waitlist signup: {name}"
    if signup.source_content:
        subject += f" (from {_one_line(source_label(signup.source_content), 40)})"

    role = signup.get_role_display() if signup.role else ""
    when = timezone.localtime(signup.created_at).strftime("%b %-d, %Y at %-I:%M %p %Z")
    details = [
        (label, _one_line(value, 300))
        for label, value in [
            ("Email", signup.email),
            ("Signed up on", signup.signup_location),
            ("UTM", " / ".join(v for v in (signup.utm_source, signup.utm_medium, signup.utm_campaign) if v)),
            ("Series", " ep ".join(v for v in (signup.series, signup.ep) if v)),
            ("Landing page", signup.landing_path),
            ("Referrer", signup.referrer),
            ("Referred by code", signup.referred_by_code),
            ("Time", when),
        ]
        if value
    ]
    tiles = [
        {"label": "Came from", "value": source_label(signup.source_content)},
        {"label": "Score", "value": signup.source_score or "\u2014"},
        {"label": "Role", "value": role or "\u2014"},
    ]
    total = type(signup).objects.count()
    site_url = settings.SITE_URL.rstrip("/")

    text = f"{name} just joined the Aptora waitlist.\n\n"
    text += "\n".join(f"{t['label']}: {t['value']}" for t in tiles) + "\n"
    text += "\n".join(f"{label}: {value}" for label, value in details)
    text += f"\n\nTotal signups: {total}\n{site_url}/admin/waitlist/waitlistsignup/\n"

    html = render_to_string(
        "waitlist/email/new_signup.html",
        {
            "subject": subject,
            "preheader": f"{tiles[0]['value']} \u00b7 {total} on the waitlist",
            "name": name,
            "tiles": tiles,
            "details": details,
            "total": total,
            "remaining": max(FOUNDING_SPOTS - total, 0),
            "site_url": site_url,
            "admin_url": f"{site_url}/admin/waitlist/waitlistsignup/{signup.pk}/change/",
        },
    )
    return subject, text, html


def deliver(subject, body, recipients, html=None):
    api_key = getattr(settings, "RESEND_API_KEY", "")
    sender = settings.WAITLIST_NOTIFY_FROM
    if api_key:
        payload = json.dumps(
            {"from": sender, "to": recipients, "subject": subject, "text": body, "html": html}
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
        send_mail(subject, body, sender, recipients, html_message=html)
    else:
        logger.warning("Waitlist alert not sent: set RESEND_API_KEY or EMAIL_HOST")


def _send(signup_id):
    from .models import WaitlistSignup

    try:
        signup = WaitlistSignup.objects.get(pk=signup_id)
        subject, text, html = build_message(signup)
        deliver(subject, text, settings.WAITLIST_NOTIFY_EMAILS, html=html)
    except Exception:
        logger.exception("Waitlist alert email failed for signup %s", signup_id)


def _send_in_thread(signup_id):
    try:
        _send(signup_id)
    finally:
        # Each thread gets its own database connection; release it instead of leaving it open.
        connection.close()


def notify_new_signup(signup):
    """Queue an alert for a brand-new signup. Never raises."""
    if not settings.WAITLIST_NOTIFY_EMAILS:
        return

    def start():
        if getattr(settings, "WAITLIST_NOTIFY_SYNC", False):
            _send(signup.pk)
        else:
            threading.Thread(target=_send_in_thread, args=(signup.pk,), daemon=True).start()

    transaction.on_commit(start)
