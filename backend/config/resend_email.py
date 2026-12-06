"""Django email backend that sends through Resend's HTTPS API (https://resend.com).

Railway's Free, Trial and Hobby plans block outbound SMTP, so email has to go over HTTPS.
Set RESEND_API_KEY (and DEFAULT_FROM_EMAIL on a domain you verified in Resend) to use it.
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)
API = "https://api.resend.com/emails"


class ResendBackend(BaseEmailBackend):
    def send_messages(self, messages):
        sent = 0
        for m in messages:
            body = {"from": m.from_email or settings.DEFAULT_FROM_EMAIL, "to": list(m.to), "subject": m.subject, "text": m.body}
            if m.cc:
                body["cc"] = list(m.cc)
            if m.bcc:
                body["bcc"] = list(m.bcc)
            if m.reply_to:
                body["reply_to"] = list(m.reply_to)
            html = next((c for c, mime in getattr(m, "alternatives", []) if mime == "text/html"), None)
            if html:
                body["html"] = html
            req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
                "Authorization": f"Bearer {settings.RESEND_API_KEY}", "Content-Type": "application/json", "User-Agent": "aptora-django",
            })
            try:
                with urllib.request.urlopen(req, timeout=10) as r:
                    if 200 <= r.status < 300:
                        sent += 1
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:300]
                logger.error("Resend rejected %r to %s: %s %s", m.subject, m.to, e.code, detail)
                if not self.fail_silently:
                    raise RuntimeError(f"Resend error {e.code}: {detail}") from e
            except Exception:
                logger.exception("Could not reach Resend")
                if not self.fail_silently:
                    raise
        return sent
