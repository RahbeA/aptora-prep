"""Control page: platform switches, feature flags, user actions, scheduled jobs and system health."""
import io
import os
from datetime import timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.http import Http404
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.response import Response

from config.parsing import ascii_int
from accounts.emails import send_password_reset
from accounts.views import issue_code
from family.models import ParentLink
from .audit import record
from .auth_views import end_sessions
from .core import OpsView, OwnerView, need_reason
from .models import ErrorEvent, FeatureFlag, JobRun, SiteConfig, config

User = get_user_model()
SWITCHES = ("maintenance", "signups_open", "invites_open", "tutor_enabled", "email_enabled")
TEXT = ("maintenance_message", "maintenance_until", "banner_text", "banner_audience", "banner_tone")


def config_payload():
    c = config()
    from learning.tutor import provider_ready

    return {**{k: getattr(c, k) for k in SWITCHES + TEXT},
            "banner_start": c.banner_start.isoformat() if c.banner_start else None,
            "banner_end": c.banner_end.isoformat() if c.banner_end else None,
            "env_maintenance": settings.MAINTENANCE_MODE, "provider": settings.AI_PROVIDER or "", "provider_ready": provider_ready(),
            "email_backend": settings.EMAIL_BACKEND_REAL.rsplit(".", 1)[-1] if hasattr(settings, "EMAIL_BACKEND_REAL") else "",
            "updated_at": c.updated_at.isoformat() if c.updated_at else None}


def flags_payload():
    return [{"id": f.id, "key": f.key, "description": f.description, "enabled": f.enabled, "rollout": f.rollout,
             "updated_at": f.updated_at.isoformat()} for f in FeatureFlag.objects.all()]


class ControlView(OpsView):
    def get(self, request):
        return Response({"config": config_payload(), "flags": flags_payload()})

    def post(self, request):
        reason, err = need_reason(request)
        if err:
            return err
        c = SiteConfig.objects.get_or_create(pk=1)[0]
        before = config_payload()
        changes = {}
        for k in SWITCHES:
            if k in request.data and isinstance(request.data[k], bool):
                changes[k] = request.data[k]
        for k in TEXT:
            if k in request.data:
                v = " ".join(str(request.data[k] or "").split())[:300]
                if k == "banner_audience" and v not in ("all", "student", "parent"):
                    return Response({k: ["Pick an audience."]}, status=400)
                if k == "banner_tone" and v not in ("info", "warning"):
                    return Response({k: ["Pick a tone."]}, status=400)
                changes[k] = v
        for k in ("banner_start", "banner_end"):
            if k in request.data:
                v = request.data[k]
                dt = parse_datetime(v) if v else None
                if v and not dt:
                    return Response({k: ["Use a date and time."]}, status=400)
                changes[k] = timezone.make_aware(dt) if dt and timezone.is_naive(dt) else dt
        if not changes:
            return Response({"detail": "Nothing to change."}, status=400)
        for k, v in changes.items():
            setattr(c, k, v)
        c.save()
        after = config_payload()
        action = "control.maintenance" if "maintenance" in changes else "control.banner" if any(k.startswith("banner") for k in changes) else "control.switch"
        record(request, action, "config", "site", ", ".join(changes), reason,
               before={k: before.get(k) for k in changes}, after={k: after.get(k) for k in changes})
        return Response({"config": after, "flags": flags_payload()})


class FlagsView(OpsView):
    def post(self, request):
        reason, err = need_reason(request)
        if err:
            return err
        raw = request.data.get("id")
        fid = ascii_int(raw) if raw not in (None, "") else None
        if raw not in (None, "") and not fid:
            return Response({"detail": "Flag not found."}, status=404)
        f = FeatureFlag.objects.filter(pk=fid).first() if fid else FeatureFlag()
        if fid and not f:
            return Response({"detail": "Flag not found."}, status=404)
        before = None if not fid else {"enabled": f.enabled, "rollout": f.rollout, "description": f.description}
        if request.data.get("delete") and fid:
            record(request, "control.flag_deleted", "flag", f.id, f.key, reason, before=before)
            f.delete()
            return Response({"flags": flags_payload()})
        if not fid:
            key = str(request.data.get("key") or "").strip().lower().replace(" ", "-")
            if not key or not all(ch.isalnum() or ch in "-_" for ch in key):
                return Response({"key": ["Use letters, numbers and dashes."]}, status=400)
            if FeatureFlag.objects.filter(key=key).exists():
                return Response({"key": ["That flag exists already."]}, status=400)
            f.key = key
        if "description" in request.data:
            f.description = str(request.data["description"] or "")[:200]
        if "enabled" in request.data:
            f.enabled = bool(request.data["enabled"])
        if "rollout" in request.data:
            n = ascii_int(request.data["rollout"])
            if n is None or n > 100:
                return Response({"rollout": ["Enter 0 to 100."]}, status=400)
            f.rollout = n
        f.save()
        record(request, "control.flag", "flag", f.id, f.key, reason, before=before,
               after={"enabled": f.enabled, "rollout": f.rollout, "description": f.description})
        return Response({"flags": flags_payload()})


def user_card(u, full=False):
    profile = getattr(u, "profile", None)
    from .core import mask_email

    return {"id": u.id, "name": " ".join(x for x in (u.first_name, u.last_name) if x) or "(no name)",
            "email": u.email if full else mask_email(u.email), "role": profile.role if profile else ("admin" if hasattr(u, "admin_account") else "?"),
            "active": u.is_active, "joined": u.date_joined.isoformat(), "verified": bool(profile and profile.email_verified)}


class UserSearchView(OpsView):
    def get(self, request):
        q = (request.query_params.get("q") or "").strip()
        qs = User.objects.filter(admin_account__isnull=True).select_related("profile")
        if q:
            cond = Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
            if (pk := ascii_int(q)) is not None:
                cond |= Q(pk=pk)
            qs = qs.filter(cond)
        return Response({"users": [user_card(u) for u in qs.order_by("-date_joined")[:20]]})


OWNER_ACTIONS = {"delete", "export"}


class UserActionView(OpsView):
    def post(self, request, pk, action):
        u = User.objects.filter(pk=pk, admin_account__isnull=True).select_related("profile").first()
        if not u:
            return Response({"detail": "User not found."}, status=404)
        if action in OWNER_ACTIONS and not self.admin.is_owner:
            return Response({"detail": "Only owners can do this."}, status=403)
        if action == "detail":
            return Response({"user": user_card(u, full=True), "links": parent_links(u)})
        reason, err = need_reason(request)
        if err:
            return err
        label = u.email
        if action in ("resend_verification", "password_reset") and not u.is_active:
            return Response({"detail": "This account is suspended or closed, so it isn't emailed."}, status=400)
        if action == "resend_verification":
            issue_code(u)
            record(request, "user.resend_verification", "user", u.id, label, reason)
        elif action == "password_reset":
            query = urlencode({"uid": urlsafe_base64_encode(force_bytes(u.pk)), "token": default_token_generator.make_token(u)})
            send_password_reset(u, f"{settings.SITE_URL}/reset-password?{query}")
            record(request, "user.password_reset", "user", u.id, label, reason)
        elif action == "sign_out":
            n = end_sessions(u)
            record(request, "user.sign_out", "user", u.id, label, reason, after={"sessions_ended": n})
        elif action in ("suspend", "unsuspend"):
            if action == "suspend" and str(request.data.get("confirm") or "").strip().lower() != u.email.lower():
                return Response({"confirm": ["Type the account's email to confirm."]}, status=400)
            u.is_active = action == "unsuspend"
            u.save(update_fields=["is_active"])
            n = end_sessions(u) if action == "suspend" else 0
            record(request, f"user.{action}", "user", u.id, label, reason, before={"active": action == "suspend"}, after={"active": u.is_active, "sessions_ended": n})
        elif action == "disconnect_parent":
            link = ParentLink.objects.filter(pk=request.data.get("link"), status="active").filter(Q(student=u) | Q(parent=u)).first()
            if not link:
                return Response({"detail": "Connection not found."}, status=404)
            link.status, link.ended_at = ParentLink.Status.ENDED, timezone.now()
            link.save(update_fields=["status", "ended_at"])
            record(request, "user.parent_disconnected", "parent_link", link.id, f"{link.parent.email} → {link.email}", reason)
        elif action == "export":
            from accounts.export import export_data

            record(request, "user.export", "user", u.id, label, reason)
            return Response({"data": export_data(u)})
        elif action == "delete":
            if str(request.data.get("confirm") or "").strip().lower() != u.email.lower():
                return Response({"confirm": ["Type the account's email to confirm."]}, status=400)
            from billing.cancel import before_delete

            blocked = before_delete(u)
            if blocked:
                return Response(blocked[0], status=blocked[1])
            before = user_card(u, full=True)
            end_sessions(u)
            u.delete()
            record(request, "user.delete", "user", pk, label, reason, before=before)
            return Response({"deleted": True})
        else:
            return Response({"detail": "Unknown action."}, status=404)
        u.refresh_from_db()
        return Response({"user": user_card(u, full=True), "links": parent_links(u)})


def parent_links(u):
    return [{"id": l.id, "parent": l.parent.email, "student": l.student.email if l.student else l.email, "status": l.status}
            for l in ParentLink.objects.filter(Q(student=u) | Q(parent=u), status="active").select_related("parent", "student")]


def job_payload(j):
    return {"id": j.id, "job": j.job, "started": j.started_at.isoformat(), "finished": j.finished_at.isoformat() if j.finished_at else None,
            "ok": j.ok, "dry_run": j.dry_run, "sent": j.sent, "output": j.output, "by": j.triggered_by}


class JobsView(OpsView):
    def get(self, request):
        runs = JobRun.objects.filter(job="send_digests")[:15]
        last_real = JobRun.objects.filter(job="send_digests", dry_run=False, triggered_by="schedule").first()
        return Response({"runs": [job_payload(j) for j in runs], "last_scheduled": job_payload(last_real) if last_real else None})

    def post(self, request):
        reason, err = need_reason(request)
        if err:
            return err
        dry = bool(request.data.get("dry_run", True))
        out = io.StringIO()
        try:
            call_command("send_digests", dry_run=dry, triggered_by=request.user.email, stdout=out)
        except CommandError:
            pass  # some emails didn't go out; the JobRun is marked failed and the list below shows it
        run = JobRun.objects.filter(job="send_digests").first()
        record(request, "control.job_run", "job", run.id if run else "", "send_digests", reason,
               after={"dry_run": dry, "sent": run.sent if run else 0, "ok": run.ok if run else None})
        return self.get(request)


def db_size():
    try:
        if connection.vendor == "sqlite":
            return os.path.getsize(settings.DATABASES["default"]["NAME"])
        if connection.vendor == "postgresql":
            with connection.cursor() as c:
                c.execute("SELECT pg_database_size(current_database())")
                return c.fetchone()[0]
    except Exception:
        return None
    return None


class HealthView(OpsView):
    def get(self, request):
        now = timezone.now()
        since = now - timedelta(days=7)
        per_day = {r["d"].isoformat(): r for r in ErrorEvent.objects.filter(at__gte=since).annotate(d=TruncDate("at")).values("d")
                   .annotate(server=Count("id", filter=Q(kind="server")), email=Count("id", filter=Q(kind="email")))}
        days = []
        for i in range(6, -1, -1):
            d = (timezone.localdate() - timedelta(days=i)).isoformat()
            r = per_day.get(d, {})
            days.append({"date": d, "server": r.get("server", 0), "email": r.get("email", 0)})
        day = now - timedelta(hours=24)
        return Response({
            "api": "ok", "db_vendor": connection.vendor, "db_bytes": db_size(),
            "server_errors_24h": ErrorEvent.objects.filter(kind="server", at__gte=day).count(),
            "email_failures_24h": ErrorEvent.objects.filter(kind="email", at__gte=day).count(),
            "days": days,
            "recent": [{"kind": e.kind, "path": e.path, "message": e.message[:300], "at": e.at.isoformat()} for e in ErrorEvent.objects.all()[:10]],
            "debug": settings.DEBUG,
        })


class TutorTestView(OpsView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if not settings.FEATURE_TUTOR:  # same gate as the student tutor endpoints
            raise Http404

    def post(self, request):
        from learning import tutor

        if not tutor.provider_ready():
            return Response({"ok": False, "message": "No AI provider is connected. Set AI_PROVIDER, AI_API_KEY and AI_MODEL, then wire the provider in learning/tutor.py."})
        try:
            reply = tutor._call_provider("Reply with the single word: ready", [{"role": "user", "content": "ping"}])
        except Exception as e:
            return Response({"ok": False, "message": f"The provider call failed: {e}"})
        return Response({"ok": True, "message": f"The provider answered: {str(reply)[:120]}"})
