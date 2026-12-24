"""Admins page (owners manage admin accounts) and the Audit log page."""
import csv
import hashlib
import io
import secrets
from datetime import datetime, timedelta

from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.mail import send_mail
from django.db.models import Q
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.response import Response

from config.parsing import ascii_int
from .analytics import FIRST_DAY, LAST_DAY, BadRange
from .audit import record
from .auth_views import end_sessions, session_payload
from .core import OpsView, OwnerView
from .models import AdminAccount, AdminInvite, AdminSession, AuditEvent, AuditPin, SavedSearch

INVITE_DAYS = 7


def admin_row(a, me):
    u = a.user
    last = AuditEvent.objects.filter(actor=u, action="admin.sign_in").first()
    return {"id": a.id, "name": " ".join(x for x in (u.first_name, u.last_name) if x) or u.email, "email": u.email, "role": a.role,
            "color": a.color, "totp_enabled": a.totp_enabled, "require_2fa": a.require_2fa, "active": u.is_active,
            "last_sign_in": last.at.isoformat() if last else None, "me": a.id == me.id,
            "sessions": [session_payload(s, None) for s in a.sessions.all()]}


def invite_row(i):
    return {"id": i.id, "email": i.email, "role": i.role, "created": i.created_at.isoformat(), "expires": i.expires_at.isoformat(),
            "expired": timezone.now() >= i.expires_at, "by": i.invited_by.email if i.invited_by else ""}


def admins_payload(me):
    owners = AdminAccount.objects.filter(role="owner", user__is_active=True).count()
    return {"admins": [admin_row(a, me) for a in AdminAccount.objects.select_related("user").order_by("created_at")],
            "invites": [invite_row(i) for i in AdminInvite.objects.filter(accepted_at__isnull=True, cancelled_at__isnull=True)],
            "owners": owners, "can_manage": me.is_owner}


class AdminsView(OpsView):
    def get(self, request):
        return Response(admins_payload(self.admin))


def send_invite(request, inv, token):
    from accounts.mailing import can_email_address

    if not can_email_address(inv.email):
        return
    link = f"{settings.SITE_URL}/ops/accept?token={token}"
    send_mail("You're invited to the Aptora admin console", (
        f"{request.user.first_name or request.user.email} invited you to the Aptora admin console as {inv.get_role_display()}.\n\n"
        f"Set up your account: {link}\n\nThe link expires in {INVITE_DAYS} days. You'll set up two-factor sign-in after your first sign-in.\n"
    ), settings.DEFAULT_FROM_EMAIL, [inv.email])


class InviteView(OwnerView):
    def post(self, request):
        email = str(request.data.get("email") or "").strip().lower()
        role = request.data.get("role") if request.data.get("role") in ("owner", "admin") else "admin"
        if "@" not in email:
            return Response({"email": ["Enter a valid email address."]}, status=400)
        if AdminAccount.objects.filter(user__email__iexact=email).exists():
            return Response({"email": ["That person is already an admin."]}, status=400)
        if AdminInvite.objects.filter(email__iexact=email, accepted_at__isnull=True, cancelled_at__isnull=True, expires_at__gt=timezone.now()).exists():
            return Response({"email": ["There's already an open invite for this email."]}, status=400)
        token = secrets.token_urlsafe(32)
        inv = AdminInvite.objects.create(email=email, role=role, token_hash=hashlib.sha256(token.encode()).hexdigest(),
                                         invited_by=request.user, expires_at=timezone.now() + timedelta(days=INVITE_DAYS))
        send_invite(request, inv, token)
        record(request, "admin.invite", "admin_invite", inv.id, email, after={"role": role})
        return Response(admins_payload(self.admin), status=201)


class InviteActionView(OwnerView):
    def post(self, request, pk, action):
        inv = AdminInvite.objects.filter(pk=pk, accepted_at__isnull=True, cancelled_at__isnull=True).first()
        if not inv:
            return Response({"detail": "Invite not found."}, status=404)
        if action == "cancel":
            inv.cancelled_at = timezone.now()
            inv.save(update_fields=["cancelled_at"])
            record(request, "admin.invite_cancelled", "admin_invite", inv.id, inv.email)
        elif action == "resend":
            token = secrets.token_urlsafe(32)
            inv.token_hash = hashlib.sha256(token.encode()).hexdigest()
            inv.expires_at = timezone.now() + timedelta(days=INVITE_DAYS)
            inv.save(update_fields=["token_hash", "expires_at"])
            send_invite(request, inv, token)
            record(request, "admin.invite_resent", "admin_invite", inv.id, inv.email)
        else:
            return Response({"detail": "Unknown action."}, status=404)
        return Response(admins_payload(self.admin))


class AdminActionView(OwnerView):
    def post(self, request, pk, action):
        target = AdminAccount.objects.select_related("user").filter(pk=pk).first()
        if not target:
            return Response({"detail": "Admin not found."}, status=404)
        owners = AdminAccount.objects.filter(role="owner", user__is_active=True).count()
        last_owner = target.is_owner and owners <= 1
        label = target.user.email
        reason = " ".join(str(request.data.get("reason") or "").split())[:500]
        if action == "role":
            role = request.data.get("role")
            if role not in ("owner", "admin"):
                return Response({"detail": "Pick a role."}, status=400)
            if last_owner and role != "owner":
                return Response({"detail": "There must always be at least one owner."}, status=400)
            before = target.role
            target.role = role
            target.save(update_fields=["role"])
            record(request, "admin.role", "admin", target.id, label, reason, before={"role": before}, after={"role": role})
        elif action == "require_2fa":
            target.require_2fa = bool(request.data.get("value"))
            target.save(update_fields=["require_2fa"])
            record(request, "admin.require_2fa", "admin", target.id, label, reason, after={"require_2fa": target.require_2fa}, risk=not target.require_2fa)
        elif action == "revoke_session":
            s = AdminSession.objects.filter(pk=request.data.get("session"), admin=target).first()
            if not s:
                return Response({"detail": "Session not found."}, status=404)
            Session.objects.filter(session_key=s.session_key).delete()
            s.delete()
            record(request, "admin.session_revoked", "admin", target.id, label, after={"ip": s.ip})
        elif action == "remove":
            if last_owner:
                return Response({"detail": "You can't remove the last owner."}, status=400)
            if target.id == self.admin.id:
                return Response({"detail": "You can't remove yourself. Ask another owner."}, status=400)
            end_sessions(target.user)
            target.user.is_active = False
            target.user.save(update_fields=["is_active"])
            target.delete()  # the user row stays (inactive) so the audit log keeps pointing at it
            record(request, "admin.remove", "admin", pk, label, reason)
        else:
            return Response({"detail": "Unknown action."}, status=404)
        return Response(admins_payload(self.admin))


# ---------- Audit log ----------

RISK_ONLY = "risk"


def event_payload(e, pinned):
    return {"id": e.id, "at": e.at.isoformat(), "actor_type": e.actor_type, "actor": e.actor_label, "action": e.action,
            "target_type": e.target_type, "target_id": e.target_id, "target": e.target_label, "reason": e.reason, "ip": e.ip,
            "device": e.user_agent, "before": e.before, "after": e.after, "risk": e.risk, "pinned": e.id in pinned}


def filtered(params):
    qs = AuditEvent.objects.all()
    q = (params.get("q") or "").strip()
    if q:
        cond = (Q(action__icontains=q) | Q(actor_label__icontains=q) | Q(target_label__icontains=q) | Q(reason__icontains=q)
                | Q(target_type__icontains=q) | Q(user_agent__icontains=q))
        if (pk := ascii_int(q)) is not None:
            cond |= Q(id=pk) | Q(target_id=q)
        qs = qs.filter(cond)
    if params.get("actor_type"):
        qs = qs.filter(actor_type=params["actor_type"])
    if params.get("actor"):
        qs = qs.filter(actor_label__icontains=params["actor"])
    if params.get("action"):
        qs = qs.filter(action__istartswith=params["action"])
    if params.get("target_type"):
        qs = qs.filter(target_type=params["target_type"])
    if params.get("target_id"):
        qs = qs.filter(target_id=params["target_id"])
    if params.get("risk") == "1":
        qs = qs.filter(risk=True)
    for key, op in (("from", "gte"), ("to", "lt")):
        if params.get(key):
            try:
                d = datetime.fromisoformat(params[key]).date()
            except ValueError:
                continue
            if not FIRST_DAY <= d <= LAST_DAY:
                raise BadRange(f"Dates must be between {FIRST_DAY} and {LAST_DAY}.")
            if key == "to":
                d += timedelta(days=1)
            qs = qs.filter(**{f"at__{op}": timezone.make_aware(datetime.combine(d, datetime.min.time()))})
    return qs


class AuditView(OpsView):
    def get(self, request):
        p = request.query_params
        try:
            qs = filtered(p)
        except BadRange as e:
            return Response({"detail": str(e)}, status=400)
        pinned = set(AuditPin.objects.filter(admin=self.admin).values_list("event_id", flat=True))
        if p.get("format") == "csv":
            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow(["id", "time", "actor_type", "actor", "action", "target_type", "target_id", "target", "reason", "ip", "risk"])
            for e in qs[:20000]:
                w.writerow([e.id, e.at.isoformat(), e.actor_type, e.actor_label, e.action, e.target_type, e.target_id, e.target_label, e.reason, e.ip, e.risk])
            record(request, "audit.export", "audit", "", f"{qs.count()} rows", after={k: v for k, v in p.items() if k != "format"}, risk=False)
            resp = HttpResponse(buf.getvalue(), content_type="text/csv")
            resp["Content-Disposition"] = f'attachment; filename="aptora-audit-{timezone.localdate()}.csv"'
            return resp
        page = min(ascii_int(p.get("page")) or 1, 100_000) or 1  # typed by hand: never a 500, never a huge OFFSET
        size = 50
        total = qs.count()
        items = qs[(page - 1) * size: page * size]
        pins = [event_payload(e, pinned) for e in AuditEvent.objects.filter(id__in=pinned)] if page == 1 else []
        facets = {
            "actions": sorted({a.split(".")[0] for a in AuditEvent.objects.values_list("action", flat=True).distinct()}),
            "target_types": sorted(t for t in AuditEvent.objects.values_list("target_type", flat=True).distinct() if t),
        }
        saved = [{"id": s.id, "name": s.name, "query": s.query} for s in self.admin.saved_searches.all()]
        return Response({"items": [event_payload(e, pinned) for e in items], "total": total, "page": page, "pages": max(1, -(-total // size)),
                         "pinned": pins, "facets": facets, "saved": saved})


class AuditPinView(OpsView):
    def post(self, request, pk):
        ev = AuditEvent.objects.filter(pk=pk).first()
        if not ev:
            return Response({"detail": "Event not found."}, status=404)
        pin = AuditPin.objects.filter(admin=self.admin, event_id=pk).first()
        if pin:
            pin.delete()
        else:
            AuditPin.objects.create(admin=self.admin, event_id=pk)
        return Response({"pinned": not pin})


class SavedSearchView(OpsView):
    def post(self, request):
        name = " ".join(str(request.data.get("name") or "").split())[:80]
        query = request.data.get("query") if isinstance(request.data.get("query"), dict) else {}
        if not name:
            return Response({"name": ["Name the search."]}, status=400)
        s = SavedSearch.objects.create(admin=self.admin, name=name, query={k: str(v) for k, v in query.items() if v})
        return Response({"id": s.id, "name": s.name, "query": s.query}, status=201)


class SavedSearchDeleteView(OpsView):
    def post(self, request, pk):
        SavedSearch.objects.filter(pk=pk, admin=self.admin).delete()
        return Response({"ok": True})
