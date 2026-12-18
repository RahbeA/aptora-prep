"""Write to the audit log. Every admin change goes through `record`."""
import logging

from django.conf import settings
from django.core.mail import send_mail

from accounts.mailing import can_email
from config.security import client_ip as _client_ip

from .models import AdminAccount, AuditEvent

logger = logging.getLogger(__name__)

RISKY = {
    "user.delete", "user.suspend", "user.export", "user.self_delete", "privacy.reveal", "admin.invite", "admin.remove",
    "admin.role", "admin.2fa_disable", "admin.sign_in_failed", "control.maintenance", "content.archive", "db.export",
}


def client_ip(request):
    """Right-most X-Forwarded-For hop added by a trusted proxy (NUM_PROXIES); see config/security.py."""
    return _client_ip(request)


def record(request, action, target_type="", target_id="", target_label="", reason="", before=None, after=None,
           actor=None, actor_type=None, actor_label=None, risk=None):
    user = actor if actor is not None else (getattr(request, "user", None) if request is not None else None)
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None
    if actor_type is None:
        actor_type = AuditEvent.Actor.ADMIN if user is not None and hasattr(user, "admin_account") else (
            AuditEvent.Actor.USER if user is not None else AuditEvent.Actor.SYSTEM)
    ev = AuditEvent.objects.create(
        actor_type=actor_type, actor=user, actor_label=actor_label or (user.email if user else "system"),
        action=action, target_type=target_type, target_id=str(target_id or ""), target_label=str(target_label or "")[:200],
        reason=reason or "", ip=client_ip(request), user_agent=(request.META.get("HTTP_USER_AGENT", "")[:300] if request else ""),
        before=before, after=after, risk=action in RISKY if risk is None else risk,
    )
    if ev.risk:
        _alert(ev)
    return ev


def _alert(ev):
    """Email admins who asked for high-risk alerts (except the one who did it)."""
    for a in AdminAccount.objects.select_related("user"):
        if not (a.prefs or {}).get("alert_risk") or a.user_id == ev.actor_id or not can_email(a.user):
            continue  # (a suspended admin isn't alerted)
        try:
            send_mail(f"Aptora admin: {ev.action}", (
                f"{ev.actor_label} · {ev.action} · {ev.target_type} {ev.target_label}\n"
                f"Reason: {ev.reason or '(none)'}\nTime: {ev.at:%Y-%m-%d %H:%M} UTC\n\n{settings.SITE_URL}/ops/audit?q={ev.id}\n"
            ), settings.DEFAULT_FROM_EMAIL, [a.user.email])
        except Exception:
            logger.exception("Could not send audit alert")
