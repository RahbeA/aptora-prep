from datetime import timedelta

from django.utils import timezone
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import AdminSession


def admin_of(request):
    return getattr(request.user, "admin_account", None) if request.user.is_authenticated else None


class IsAdmin(BasePermission):
    """Signed in through the console (a tracked admin session) and, if required, with two-factor set up."""

    message = "Sign in to the admin console."

    def has_permission(self, request, view):
        admin = admin_of(request)
        key = request.session.session_key
        if not admin or not key or not request.user.is_active:
            return False
        sess = AdminSession.objects.filter(admin=admin, session_key=key).first()
        if not sess:
            return False
        if timezone.now() - sess.last_seen > timedelta(seconds=60):
            AdminSession.objects.filter(pk=sess.pk).update(last_seen=timezone.now())
        if admin.require_2fa and not admin.totp_enabled and not getattr(view, "allow_without_2fa", False):
            self.message = "Set up two-factor sign-in in Settings first."
            return False
        return True


class IsOwner(BasePermission):
    message = "Only owners can do this."

    def has_permission(self, request, view):
        admin = admin_of(request)
        return bool(admin and admin.is_owner)


class OpsView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAdmin]
    throttle_classes = [ScopedRateThrottle]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            SessionAuthentication().enforce_csrf(request)

    @property
    def admin(self):
        return admin_of(self.request)


class OwnerView(OpsView):
    permission_classes = [IsAdmin, IsOwner]


def need_reason(request):
    raw = request.data.get("reason") if request.method != "GET" else request.query_params.get("reason")
    reason = " ".join(str(raw or "").split())
    if len(reason) < 4:
        return None, Response({"reason": ["Give a short reason (it goes in the audit log)."]}, status=400)
    return reason[:500], None


def mask_email(email):
    if not email or "@" not in email:
        return email
    name, _, domain = email.partition("@")
    return f"{name[:1]}***@{domain}"
