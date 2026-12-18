import logging
from urllib.parse import urlencode

from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from analytics import track

from . import serializers as s
from .attribution import record_signup_source
from .consent import ACCOUNT_CLOSED, accept_current_terms, accept_terms, under_13_response
from .entitlements import match_waitlist
from .emails import send_password_reset, send_verification_code
from .models import EmailCode, Profile

logger = logging.getLogger(__name__)
User = get_user_model()

BAD_LOGIN = "That email and password don't match. Check for typos or reset your password."
BAD_RESET_LINK = "This reset link is invalid or has expired. Request a new one."


class AuthView(APIView):
    """Session-authenticated JSON view that checks CSRF on every unsafe request, logged in or not
    (DRF only checks it for logged-in users, which would leave login itself open to CSRF)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            SessionAuthentication().enforce_csrf(request)


def find_user(email):
    email = email.strip().lower()
    return User.objects.filter(username__iexact=email).first() or User.objects.filter(email__iexact=email).first()


def issue_code(user):
    try:
        send_verification_code(user, EmailCode.issue(user))
    except Exception:  # A mail outage must not break signup; the user can resend.
        logger.exception("Could not send verification code")


@method_decorator(ensure_csrf_cookie, name="dispatch")
class MeView(AuthView):
    """GET /api/auth/me/  ->  {"user": {...} | null}. Also sets the csrftoken cookie."""

    def get(self, request):
        user = request.user
        return Response({"user": s.user_payload(user) if user.is_authenticated else None})


class SignupView(AuthView):
    throttle_scope = "auth_signup"

    def post(self, request):
        from ops.models import config

        if not config().signups_open:
            return Response({"detail": "New sign-ups are paused right now. Please try again later."}, status=status.HTTP_403_FORBIDDEN)
        blocked = under_13_response(request.data)
        if blocked:
            return blocked
        ser = s.SignupSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        with transaction.atomic():
            user = ser.save()
            record_signup_source(user, request)
        track("signup_complete", user, {"method": "password", "role": user.profile.role})
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        issue_code(user)
        return Response({"user": s.user_payload(user)}, status=status.HTTP_201_CREATED)


class LoginView(AuthView):
    throttle_scope = "auth_login"

    def post(self, request):
        ser = s.LoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"detail": BAD_LOGIN}, status=status.HTTP_400_BAD_REQUEST)
        user = find_user(ser.validated_data["email"])
        if not user or not user.is_active or not user.check_password(ser.validated_data["password"]):
            return Response({"detail": BAD_LOGIN}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        match_waitlist(user)
        if not ser.validated_data["remember"]:
            request.session.set_expiry(0)  # Ends when the browser closes.
        return Response({"user": s.user_payload(user)})


GOOGLE_FAILED = "Google sign-in didn't go through. Please try again."


class ProvidersView(AuthView):
    """GET /api/auth/providers/ : which sign-in options this server offers, plus the public Firebase config."""

    def get(self, request):
        from . import google

        return Response({"google": google.public_config()})


class GoogleView(AuthView):
    """POST /api/auth/google/ {id_token, role?, first_name?, grade?, agree?}

    Known Google account -> signed in. Existing Aptora email -> Google is linked, then signed in.
    New email without details -> {needs_profile: true}; the page asks for role/grade and posts again.
    """

    throttle_scope = "auth_google"

    def post(self, request):
        from django.db import IntegrityError
        from django.utils import timezone

        from ops.models import config

        from . import google
        from .models import GoogleIdentity

        if not google.configured():
            return Response({"detail": "Google sign-in isn't available right now."}, status=status.HTTP_404_NOT_FOUND)
        try:
            info = google.verify(request.data.get("id_token"))
        except google.InvalidToken as e:
            logger.info("Rejected Google token: %s", e)
            return Response({"detail": GOOGLE_FAILED}, status=status.HTTP_400_BAD_REQUEST)

        created = False
        identity = GoogleIdentity.objects.select_related("user").filter(uid=info["uid"]).first()
        if identity:
            user = identity.user
        else:
            user = find_user(info["email"])
            if user is not None:
                if hasattr(user, "admin_account"):
                    return Response({"detail": "Admin accounts sign in at the admin console."}, status=status.HTTP_403_FORBIDDEN)
                if not user.is_active:
                    return Response({"detail": BAD_LOGIN}, status=status.HTTP_400_BAD_REQUEST)
                if GoogleIdentity.objects.filter(user=user).exists():
                    # A different Google account already owns this Aptora account.
                    return Response({"detail": "This account is linked to a different Google account."}, status=status.HTTP_409_CONFLICT)
                with transaction.atomic():
                    profile = get_profile(user)
                    if not profile.email_verified:
                        # Google just proved who owns this address. If the account was never verified,
                        # whoever set its password may not have been the owner, so that password is dropped.
                        user.set_unusable_password()
                        user.save(update_fields=["password"])
                        profile.email_verified = True
                        profile.save(update_fields=["email_verified"])
                    identity = GoogleIdentity.objects.create(user=user, uid=info["uid"], email=info["email"])
                from ops.audit import record

                record(request, "user.google_linked", "user", user.pk, user.email, actor=user, actor_type="user")
            else:
                if not config().signups_open:
                    return Response({"detail": "New sign-ups are paused right now. Please try again later."}, status=status.HTTP_403_FORBIDDEN)
                if not request.data.get("role"):
                    given = info["name"].split(" ")[0] if info["name"] else ""
                    return Response({"needs_profile": True, "email": info["email"], "first_name": given[:80]})
                blocked = under_13_response(request.data)
                if blocked:
                    return blocked
                ser = s.GoogleSignupSerializer(data=request.data)
                ser.is_valid(raise_exception=True)
                first = ser.validated_data.get("first_name") or (info["name"].split(" ")[0] if info["name"] else "")
                try:
                    with transaction.atomic():
                        user = User.objects.create_user(username=info["email"], email=info["email"], first_name=first[:80])
                        user.set_unusable_password()
                        user.save(update_fields=["password"])
                        Profile.objects.create(user=user, role=ser.validated_data["role"],
                                               grade=ser.validated_data.get("grade", ""), email_verified=True,
                                               **s.consent_fields(ser.validated_data))
                        identity = GoogleIdentity.objects.create(user=user, uid=info["uid"], email=info["email"])
                        record_signup_source(user, request)
                except IntegrityError:  # a double click raced us; the other request made the account
                    return Response({"detail": "Your account was just created. Please try again."}, status=status.HTTP_409_CONFLICT)
                created = True
                track("signup_complete", user, {"method": "google", "role": ser.validated_data["role"]})

        if not user.is_active:
            return Response({"detail": BAD_LOGIN}, status=status.HTTP_400_BAD_REQUEST)
        if hasattr(user, "admin_account"):
            return Response({"detail": "Admin accounts sign in at the admin console."}, status=status.HTTP_403_FORBIDDEN)
        GoogleIdentity.objects.filter(pk=identity.pk).update(last_used_at=timezone.now())
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        match_waitlist(user)
        return Response({"user": s.user_payload(user), "created": created},
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class GoogleLinkView(AuthView):
    """POST /api/auth/google/link/ {id_token} : connect a Google account to the signed-in user."""

    permission_classes = [IsAuthenticated]
    throttle_scope = "auth_account"

    def post(self, request):
        from . import google
        from .models import GoogleIdentity

        if not google.configured():
            return Response({"detail": "Google sign-in isn't available right now."}, status=status.HTTP_404_NOT_FOUND)
        try:
            info = google.verify(request.data.get("id_token"))
        except google.InvalidToken as e:
            logger.info("Rejected Google token: %s", e)
            return Response({"detail": GOOGLE_FAILED}, status=status.HTTP_400_BAD_REQUEST)
        user = request.user
        if GoogleIdentity.objects.filter(user=user).exists():
            return Response({"detail": "A Google account is already connected. Disconnect it first."}, status=status.HTTP_409_CONFLICT)
        if GoogleIdentity.objects.filter(uid=info["uid"]).exists():
            return Response({"detail": "That Google account is already connected to another Aptora account."}, status=status.HTTP_409_CONFLICT)
        GoogleIdentity.objects.create(user=user, uid=info["uid"], email=info["email"])
        from ops.audit import record

        record(request, "user.google_linked", "user", user.pk, user.email, actor=user, actor_type="user")
        return Response({"user": s.user_payload(user)})


class GoogleUnlinkView(AuthView):
    """POST /api/auth/google/unlink/ : only allowed once the account has a password to fall back on."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .models import GoogleIdentity

        if not request.user.has_usable_password():
            return Response({"detail": "Set a password first so you can still sign in."}, status=status.HTTP_400_BAD_REQUEST)
        GoogleIdentity.objects.filter(user=request.user).delete()
        return Response({"user": s.user_payload(request.user)})


class DetailsView(AuthView):
    """POST /api/auth/details/ {birth_month, birth_year, agree}: for accounts with no birth details or no
    acceptance of the current terms. Asked after login and in the app, and skippable.

    Birth details are stored once: after that only {agree} is taken (when the terms change) and otherwise 409.
    An answer under 13 stores nothing, closes the account (inactive, signed out on every device) and is written to the audit
    log. Whether such accounts are deleted is Rahbe's call; nothing here deletes them.
    """

    permission_classes = [IsAuthenticated]
    throttle_scope = "auth_account"

    def post(self, request):
        from ops.audit import record

        user = request.user
        profile = getattr(user, "profile", None)
        if profile is None:
            return Response({"detail": "This account has no profile."}, status=status.HTTP_400_BAD_REQUEST)
        if profile.birth_year is not None:
            if not profile.needs_details:
                return Response({"detail": "Your details are already saved.", "code": "details_saved"},
                                status=status.HTTP_409_CONFLICT)
            s.TermsSerializer(data=request.data).is_valid(raise_exception=True)
            profile.save(update_fields=accept_current_terms(profile))
            return Response({"user": s.user_payload(user)})
        if under_13_response(request.data):
            from ops.auth_views import end_sessions

            record(request, "user.reported_under_13", "user", user.pk, user.email, actor=user, actor_type="user")
            from billing.cancel import on_close

            user.is_active = False  # saved first: a webhook that lands during on_close's Stripe calls sees it closed
            user.save(update_fields=["is_active"])
            on_close(user, request)  # no charges after closing; a failure is audited for ops
            logout(request)
            end_sessions(user)  # every other device too, as ops suspend does
            return Response({"detail": ACCOUNT_CLOSED, "code": "under_13_closed"}, status=status.HTTP_403_FORBIDDEN)
        ser = s.DetailsSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        fields = accept_terms(profile, ser.validated_data["birth_month"], ser.validated_data["birth_year"])
        profile.save(update_fields=fields)
        return Response({"user": s.user_payload(user)})


class LogoutView(AuthView):
    def post(self, request):
        logout(request)
        return Response({"ok": True})


class VerifyView(AuthView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "auth_verify"

    def post(self, request):
        ser = s.CodeSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        profile, _ = Profile.objects.get_or_create(user=request.user, defaults={"role": Profile.Role.STUDENT})
        if profile.email_verified:
            return Response({"user": s.user_payload(request.user)})
        latest = request.user.email_codes.first()
        if not latest or not latest.usable:
            return Response(
                {"detail": "That code has expired. Send a new one."}, status=status.HTTP_400_BAD_REQUEST
            )
        if not latest.matches(ser.validated_data["code"]):
            latest.attempts += 1
            latest.save(update_fields=["attempts"])
            return Response({"detail": "That code isn't right. Check the email and try again."}, status=400)
        latest.used = True
        latest.save(update_fields=["used"])
        profile.email_verified = True
        profile.save(update_fields=["email_verified"])
        match_waitlist(request.user)
        return Response({"user": s.user_payload(request.user)})


class ResendView(AuthView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "auth_email"

    def post(self, request):
        issue_code(request.user)
        return Response({"ok": True})


class ForgotView(AuthView):
    throttle_scope = "auth_email"

    def post(self, request):
        ser = s.EmailSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = find_user(ser.validated_data["email"])
        if user and user.is_active and user.has_usable_password():
            query = urlencode(
                {"uid": urlsafe_base64_encode(force_bytes(user.pk)), "token": default_token_generator.make_token(user)}
            )
            try:
                send_password_reset(user, request.build_absolute_uri(f"/reset-password?{query}"))
            except Exception:
                logger.exception("Could not send password reset")
        # Same answer either way, so this can't be used to find out who has an account.
        return Response({"ok": True})


def user_from_reset(data):
    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(data["uid"])))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None
    return user if default_token_generator.check_token(user, data["token"]) else None


class ResetCheckView(AuthView):
    throttle_scope = "auth_login"

    def post(self, request):
        ser = s.ResetCheckSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = user_from_reset(ser.validated_data)
        if not user:
            return Response({"detail": BAD_RESET_LINK}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"email": user.email})


class ResetView(AuthView):
    throttle_scope = "auth_login"

    def post(self, request):
        ser = s.ResetSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = user_from_reset(ser.validated_data)
        if not user:
            return Response({"detail": BAD_RESET_LINK}, status=status.HTTP_400_BAD_REQUEST)
        try:
            s.check_password_strength(ser.validated_data["password"], user)
        except s.serializers.ValidationError as e:
            return Response({"password": e.detail}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(ser.validated_data["password"])
        user.save(update_fields=["password"])  # Also invalidates the token and other sessions' hashes.
        return Response({"ok": True})


# ---------- Signed-in account management ----------

from django.contrib.auth import update_session_auth_hash  # noqa: E402
from django.http import JsonResponse  # noqa: E402
from datetime import timedelta  # noqa: E402

from django.utils import timezone  # noqa: E402

from . import prefs as prefs_mod  # noqa: E402
from .models import Notification  # noqa: E402
from .notify import unread_count  # noqa: E402


class SignedInView(AuthView):
    permission_classes = [IsAuthenticated]


def get_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user, defaults={"role": Profile.Role.STUDENT})
    return profile


class AccountView(SignedInView):
    """POST /api/auth/account/ {name?, grade?, email?, password?}. A new email must be verified again."""

    throttle_scope = "auth_account"

    def post(self, request):
        user = request.user
        ser = s.AccountSerializer(data=request.data, context={"user": user})
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        profile = get_profile(user)
        fields = []
        if "name" in data:
            first, _, last = data["name"].partition(" ")
            user.first_name, user.last_name = first[:150], last[:150]
            fields += ["first_name", "last_name"]
        changed_email = "email" in data
        if changed_email:
            user.email = user.username = data["email"]
            fields += ["email", "username"]
        if fields:
            user.save(update_fields=fields)
        if "grade" in data and profile.role == Profile.Role.STUDENT:
            profile.grade = data["grade"]
            profile.save(update_fields=["grade"])
        if changed_email:
            profile.email_verified = False
            profile.save(update_fields=["email_verified"])
            issue_code(user)
        return Response({"user": s.user_payload(user), "verify": changed_email})


class PasswordChangeView(SignedInView):
    throttle_scope = "auth_login"

    def post(self, request):
        ser = s.PasswordChangeSerializer(data=request.data, context={"user": request.user})
        ser.is_valid(raise_exception=True)
        request.user.set_password(ser.validated_data["new"])
        request.user.save(update_fields=["password"])
        update_session_auth_hash(request, request.user)  # keep this session; other sessions are signed out
        return Response({"ok": True})


class PrefsView(SignedInView):
    """POST /api/auth/prefs/ with any subset of the role's keys."""

    def post(self, request):
        profile = get_profile(request.user)
        try:
            changes = prefs_mod.clean(profile.role, request.data)
        except ValueError as e:
            return Response({"detail": f"That setting isn't valid ({e})."}, status=status.HTTP_400_BAD_REQUEST)
        profile.prefs = {**(profile.prefs or {}), **changes}
        profile.save(update_fields=["prefs"])
        return Response({"prefs": prefs_mod.effective(profile)})


class ExportView(SignedInView):
    """GET /api/auth/export/ downloads everything Aptora stores about the account as JSON."""

    throttle_scope = "auth_email"

    def get(self, request):
        from .export import export_data

        resp = JsonResponse(export_data(request.user), json_dumps_params={"indent": 2})
        resp["Content-Disposition"] = f'attachment; filename="aptora-data-{timezone.localdate().isoformat()}.json"'
        return resp


class DeleteAccountView(SignedInView):
    throttle_scope = "auth_login"

    def post(self, request):
        user = request.user
        if user.has_usable_password():
            if not user.check_password(request.data.get("password") or ""):
                return Response({"password": ["That isn't your password."]}, status=status.HTTP_400_BAD_REQUEST)
        elif (request.data.get("confirm") or "").strip().lower() != user.email.lower():
            # Google-only accounts have no password, so they confirm by typing their email.
            return Response({"confirm": ["Type your account email exactly to confirm."]}, status=status.HTTP_400_BAD_REQUEST)
        from billing.cancel import before_delete
        from ops.audit import record

        blocked = before_delete(user)
        if blocked:
            return Response(blocked[0], status=blocked[1])
        record(request, "user.self_delete", "user", user.pk, user.email, actor=user, actor_type="user")
        logout(request)
        user.delete()  # cascades to the profile, study data and parent connections
        return Response({"ok": True})


# ---------- Notifications ----------


def refresh_feed(user, force=False):
    """Students get reminder and achievement items generated from their study data."""
    if getattr(getattr(user, "profile", None), "role", "student") == "parent":
        return
    from learning.notify import refresh

    refresh(user, force=force)


def notification_payload(n):
    return {"id": n.id, "category": n.category, "icon": n.icon, "title": n.title, "body": n.body, "href": n.href,
            "at": n.created_at.isoformat(), "date": timezone.localtime(n.created_at).date().isoformat(), "unread": n.read_at is None}


class NotificationsView(SignedInView):
    def get(self, request):
        refresh_feed(request.user, force=True)
        since = timezone.now() - timedelta(days=60)
        items = Notification.objects.filter(user=request.user, created_at__gte=since)[:100]
        return Response({"items": [notification_payload(n) for n in items], "unread": unread_count(request.user)})


class NotificationsReadView(SignedInView):
    """POST {ids: [...]} or {all: true}."""

    def post(self, request):
        qs = Notification.objects.filter(user=request.user, read_at__isnull=True)
        if not request.data.get("all"):
            ids = [i for i in request.data.get("ids") or [] if isinstance(i, int)]
            qs = qs.filter(id__in=ids)
        qs.update(read_at=timezone.now())
        return Response({"unread": unread_count(request.user)})


class NotificationsCountView(SignedInView):
    def get(self, request):
        refresh_feed(request.user)
        return Response({"unread": unread_count(request.user)})
