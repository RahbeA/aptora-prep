"""Email backend with an on/off switch (Control page) that records delivery failures for System health."""
from django.conf import settings
from django.core.mail import get_connection
from django.core.mail.backends.base import BaseEmailBackend


class SwitchableBackend(BaseEmailBackend):
    def send_messages(self, messages):
        from .models import ErrorEvent, config

        if not config().email_enabled:
            return 0
        real = get_connection(settings.EMAIL_BACKEND_REAL, fail_silently=self.fail_silently)
        try:
            return real.send_messages(messages)
        except Exception as e:
            ErrorEvent.objects.create(kind="email", path=", ".join(m.subject for m in messages)[:300], message=f"{type(e).__name__}: {e}")
            raise
