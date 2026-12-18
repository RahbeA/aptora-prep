"""Admin sign-in, invites and the signed-in admin's own settings."""
import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout, update_session_auth_hash
from django.contrib.sessions.models import Session
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from accounts.serializers import check_password_strength
from . import totp
from .audit import client_ip, record
from .core import OpsView, admin_of
from .models import AdminAccount, AdminInvite, AdminSession

User = get_user_model()
SESSION_HOURS = 12
BAD = "That email, password or code isn't right."
COLORS = ("#2563eb", "#101c38", "#16a34a", "#d97706", "#dc2626", "#7c3aed", "#0891b2")
RANGES = ("7", "30", "90")


def me_payload(admin):
    u = admin.user
    p = admin.prefs or {}
    return {
        "id": admin.id, "name": " ".join(x for x in (u.first_name, u.last_name) if x) or u.email, "first_name": u.first_name,
        "last_name": u.last_name, "email": u.email, "role": admin.role, "color": admin.color,
        "totp_enabled": admin.totp_enabled, "require_2fa": admin.require_2fa,
        "needs_2fa_setup": admin.require_2fa and not admin.totp_enabled, "pending_email": admin.pending_email,
        "recovery_left": len(admin.recovery_codes or []),
        "env": settings.APP_ENV,
        "prefs": {"timezone": p.get("timezone", "America/New_York"), "range": p.get("range", "30"),
                  "density": p.get("density", "compact"), "alert_risk": bool(p.get("alert_risk", False))},
    }


def start_session(request, admin):
    login(request, admin.user, backend="django.contrib.auth.backends.ModelBackend")
    request.session.set_expiry(SESSION_HOURS * 3600)
    request.session.save()
    AdminSession.objects.create(admin=admin, session_key=request.session.session_key, ip=client_ip(request),
                                user_agent=request.META.get("HTTP_USER_AGENT", "")[:300])


def end_sessions(user, keep=None):
    """Sign a user out everywhere (optionally keeping one session key). Returns how many sessions ended."""
    n = 0
    for s in Session.objects.filter(expire_date__gt=timezone.now()):
        if s.session_key != keep and str(s.get_decoded().get("_auth_user_id")) == str(user.pk):
            s.delete()
            n += 1
    AdminSession.objects.filter(admin__user=user).exclude(session_key=keep or "").delete()
    return n


class PublicOpsView(OpsView):
    permission_classes = [AllowAny]


class LoginView(PublicOpsView):
    throttle_scope = "ops_login"

    def post(self, request):
        email = str(request.data.get("email") or "").strip().lower()
        password = str(request.data.get("password") or "")
        code = str(request.data.get("code") or "").strip()
        user = User.objects.filter(email__iexact=email).first() if email else None
        admin = getattr(user, "admin_account", None) if user else None
        if not admin or not user.is_active or not user.check_password(password):
            record(request, "admin.sign_in_failed", "admin", "", email, actor=None, actor_type="user", actor_label=email or "(blank)",
                   after={"step": "password"})
            return Response({"detail": BAD}, status=400)
        if admin.totp_enabled:
            if not code:
                return Response({"needs_code": True})
            ok = totp.verify(admin.totp_secret, code)
            if not ok and totp.hash_code(code) in (admin.recovery_codes or []):
                admin.recovery_codes = [c for c in admin.recovery_codes if c != totp.hash_code(code)]
                admin.save(update_fields=["recovery_codes"])
                ok = True
                record(request, "admin.recovery_code_used", "admin", admin.id, email, actor=user, risk=True)
            if not ok:
                record(request, "admin.sign_in_failed", "admin", admin.id, email, actor=None, actor_type="user", actor_label=email,
                       after={"step": "code"})
                return Response({"detail": BAD, "needs_code": True}, status=400)
        start_session(request, admin)
        record(request, "admin.sign_in", "admin", admin.id, email, actor=user)
        return Response({"admin": me_payload(admin)})


class LogoutView(PublicOpsView):
    def post(self, request):
        admin = admin_of(request)
        if admin and request.session.session_key:
            AdminSession.objects.filter(session_key=request.session.session_key).delete()
            record(request, "admin.sign_out", "admin", admin.id, admin.user.email)
        logout(request)
        return Response({"ok": True})


class MeView(OpsView):
    allow_without_2fa = True

    def get(self, request):
        return Response({"admin": me_payload(self.admin)})


def find_invite(token):
    if not token:
        return None
    inv = AdminInvite.objects.filter(token_hash=hashlib.sha256(token.encode()).hexdigest()).first()
    return inv if inv and inv.open else None


class AcceptInviteView(PublicOpsView):
    throttle_scope = "ops_login"

    def get(self, request):
        inv = find_invite(request.query_params.get("token", ""))
        if not inv:
            return Response({"detail": "This invite link is invalid or has expired. Ask for a new one."}, status=400)
        return Response({"email": inv.email, "role": inv.role})

    @transaction.atomic
    def post(self, request):
        inv = find_invite(str(request.data.get("token") or ""))
        if not inv:
            return Response({"detail": "This invite link is invalid or has expired. Ask for a new one."}, status=400)
        name = " ".join(str(request.data.get("name") or "").split())
        password = str(request.data.get("password") or "")
        if not name:
            return Response({"name": ["Enter your name."]}, status=400)
        if User.objects.filter(email__iexact=inv.email).exists():
            return Response({"detail": "An account with this email already exists. Admin accounts need their own email."}, status=400)
        user = User(username=inv.email, email=inv.email, first_name=name.split(" ")[0][:150], last_name=" ".join(name.split(" ")[1:])[:150])
        try:
            check_password_strength(password, user)
        except Exception as e:
            return Response({"password": getattr(e, "detail", ["Choose a stronger password."])}, status=400)
        user.set_password(password)
        user.save()
        admin = AdminAccount.objects.create(user=user, role=inv.role)
        inv.accepted_at = timezone.now()
        inv.save(update_fields=["accepted_at"])
        start_session(request, admin)
        record(request, "admin.invite_accepted", "admin", admin.id, inv.email, actor=user)
        return Response({"admin": me_payload(admin)})


# ---------- Settings ----------


class SettingsView(OpsView):
    allow_without_2fa = True


class ProfileView(SettingsView):
    def post(self, request):
        admin = self.admin
        u = admin.user
        before = me_payload(admin)
        if "name" in request.data:
            name = " ".join(str(request.data["name"] or "").split())
            if not name:
                return Response({"name": ["Enter your name."]}, status=400)
            u.first_name, _, u.last_name = name.partition(" ")
            u.save(update_fields=["first_name", "last_name"])
        if "color" in request.data:
            if request.data["color"] not in COLORS:
                return Response({"color": ["Pick one of the colors."]}, status=400)
            admin.color = request.data["color"]
        p = dict(admin.prefs or {})
        for k, v in (request.data.get("prefs") or {}).items():
            if k == "timezone" and isinstance(v, str) and 0 < len(v) < 60:
                p[k] = v
            elif k == "range" and v in RANGES:
                p[k] = v
            elif k == "density" and v in ("compact", "comfortable"):
                p[k] = v
            elif k == "alert_risk" and isinstance(v, bool):
                p[k] = v
        admin.prefs = p
        admin.save(update_fields=["color", "prefs"])
        record(request, "admin.settings", "admin", admin.id, u.email, before=before, after=me_payload(admin), risk=False)
        return Response({"admin": me_payload(admin)})


class EmailChangeView(SettingsView):
    throttle_scope = "ops_login"

    def post(self, request):
        admin = self.admin
        email = str(request.data.get("email") or "").strip().lower()
        if "@" not in email or "." not in email.split("@")[-1]:
            return Response({"email": ["Enter a valid email address."]}, status=400)
        if not admin.user.check_password(str(request.data.get("password") or "")):
            return Response({"password": ["That isn't your current password."]}, status=400)
        if User.objects.filter(email__iexact=email).exclude(pk=admin.user_id).exists():
            return Response({"email": ["Another account already uses this email."]}, status=400)
        code = f"{secrets.randbelow(1_000_000):06d}"
        admin.pending_email = email
        admin.email_code = hashlib.sha256(code.encode()).hexdigest()
        admin.email_code_expires = timezone.now() + timedelta(minutes=15)
        admin.save(update_fields=["pending_email", "email_code", "email_code_expires"])
        send_mail("Confirm your new Aptora admin email", f"Your code is {code}. It expires in 15 minutes.", settings.DEFAULT_FROM_EMAIL, [email])
        return Response({"admin": me_payload(admin)})


class EmailConfirmView(SettingsView):
    throttle_scope = "ops_login"

    def post(self, request):
        admin = self.admin
        code = "".join(c for c in str(request.data.get("code") or "") if c in "0123456789")
        if not admin.pending_email or not admin.email_code_expires or timezone.now() > admin.email_code_expires:
            return Response({"detail": "The code expired. Start the change again."}, status=400)
        if hashlib.sha256(code.encode()).hexdigest() != admin.email_code:
            return Response({"code": ["That code isn't right."]}, status=400)
        old = admin.user.email
        admin.user.email = admin.user.username = admin.pending_email
        admin.user.save(update_fields=["email", "username"])
        admin.pending_email = admin.email_code = ""
        admin.email_code_expires = None
        admin.save(update_fields=["pending_email", "email_code", "email_code_expires"])
        record(request, "admin.email_changed", "admin", admin.id, admin.user.email, before={"email": old}, after={"email": admin.user.email}, risk=True)
        return Response({"admin": me_payload(admin)})


class PasswordView(SettingsView):
    throttle_scope = "ops_login"

    def post(self, request):
        u = self.admin.user
        if not u.check_password(str(request.data.get("current") or "")):
            return Response({"current": ["That isn't your current password."]}, status=400)
        new = str(request.data.get("new") or "")
        try:
            check_password_strength(new, u)
        except Exception as e:
            return Response({"new": getattr(e, "detail", ["Choose a stronger password."])}, status=400)
        u.set_password(new)
        u.save(update_fields=["password"])
        update_session_auth_hash(request, u)
        end_sessions(u, keep=request.session.session_key)
        record(request, "admin.password_changed", "admin", self.admin.id, u.email)
        return Response({"ok": True})


class TwoFactorView(SettingsView):
    throttle_scope = "ops_login"

    def post(self, request, step):
        admin = self.admin
        if step == "start":
            if admin.totp_enabled:
                return Response({"detail": "Two-factor is already on."}, status=400)
            admin.totp_secret = totp.new_secret()
            admin.save(update_fields=["totp_secret"])
            return Response({"secret": admin.totp_secret, "uri": totp.uri(admin.totp_secret, admin.user.email)})
        if step == "confirm":
            if admin.totp_enabled or not admin.totp_secret:
                return Response({"detail": "Start setup first."}, status=400)
            if not totp.verify(admin.totp_secret, request.data.get("code")):
                return Response({"code": ["That code isn't right. Check the time on your phone and try the newest code."]}, status=400)
            plain, hashed = totp.recovery_codes()
            admin.totp_enabled, admin.recovery_codes = True, hashed
            admin.save(update_fields=["totp_enabled", "recovery_codes"])
            record(request, "admin.2fa_enabled", "admin", admin.id, admin.user.email)
            return Response({"admin": me_payload(admin), "recovery_codes": plain})
        if step == "recovery":
            if not admin.totp_enabled or not totp.verify(admin.totp_secret, request.data.get("code")):
                return Response({"code": ["Enter a current code from your authenticator app."]}, status=400)
            plain, hashed = totp.recovery_codes()
            admin.recovery_codes = hashed
            admin.save(update_fields=["recovery_codes"])
            record(request, "admin.recovery_codes_reset", "admin", admin.id, admin.user.email)
            return Response({"admin": me_payload(admin), "recovery_codes": plain})
        if step == "disable":
            if admin.require_2fa:
                return Response({"detail": "Two-factor is required for your account. An owner can change that on the Admins page."}, status=400)
            if not admin.user.check_password(str(request.data.get("password") or "")):
                return Response({"password": ["That isn't your current password."]}, status=400)
            admin.totp_enabled, admin.totp_secret, admin.recovery_codes = False, "", []
            admin.save(update_fields=["totp_enabled", "totp_secret", "recovery_codes"])
            record(request, "admin.2fa_disable", "admin", admin.id, admin.user.email)
            return Response({"admin": me_payload(admin)})
        return Response({"detail": "Unknown step."}, status=404)


def session_payload(s, current):
    return {"id": s.id, "ip": s.ip, "device": s.user_agent, "created": s.created_at.isoformat(), "last_seen": s.last_seen.isoformat(),
            "current": s.session_key == current}


class SessionsView(SettingsView):
    def get(self, request):
        return Response({"sessions": [session_payload(s, request.session.session_key) for s in self.admin.sessions.all()]})


class SessionRevokeView(SettingsView):
    def post(self, request, pk):
        s = self.admin.sessions.filter(pk=pk).first()
        if not s:
            return Response({"detail": "Session not found."}, status=404)
        Session.objects.filter(session_key=s.session_key).delete()
        s.delete()
        record(request, "admin.session_revoked", "admin", self.admin.id, self.admin.user.email, after={"ip": s.ip})
        return Response({"sessions": [session_payload(x, request.session.session_key) for x in self.admin.sessions.all()]})
