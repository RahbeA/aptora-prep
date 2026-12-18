from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.models import Notification
from config.permissions import IsStudent
from accounts.notify import notify

from . import data, linking
from .emails import parent_name, send_invite
from .models import SHARE_LABELS, ParentLink, clean_share

User = get_user_model()
MAX_PENDING = 5
RESEND_GAP = timedelta(hours=1)
ASK_GAP = timedelta(days=7)


def role_of(user):
    return getattr(getattr(user, "profile", None), "role", "student")


class IsParent(BasePermission):
    message = "This area is for parent accounts."

    def has_permission(self, request, view):
        return role_of(request.user) == "parent"


class ParentView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsParent]


class StudentSideView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsStudent]


def _iso(v):
    return v.isoformat() if v else None


def link_payload(link):
    st = "expired" if link.expired else link.status
    out = {"id": link.id, "status": st, "name": link.student_name, "email": link.email, "created": _iso(link.created_at),
           "sent": _iso(link.sent_at), "expires": _iso(link.expires_at), "responded": _iso(link.responded_at),
           "share": clean_share(link.share), "student": None}
    if link.status == ParentLink.Status.ACTIVE and link.student:
        out["student"] = data.student_card(link)
        out["name"] = link.student.first_name or link.student_name
        out["shared"] = data.shared_list(link)
        out["asked"] = _iso(link.asked_at)
    return out


def parent_links(user):
    recent = timezone.now() - timedelta(days=30)
    qs = ParentLink.objects.filter(parent=user).select_related("student__profile")
    return [l for l in qs if l.status in (ParentLink.Status.ACTIVE, ParentLink.Status.PENDING)
            or (l.status == ParentLink.Status.DECLINED and l.responded_at and l.responded_at >= recent)]


# ---------- Parent side ----------


class InviteSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=80, trim_whitespace=True)
    email = serializers.EmailField(max_length=254)


class StudentsView(ParentView):
    def get(self, request):
        return Response({"links": [link_payload(l) for l in parent_links(request.user)]})


class InviteView(ParentView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "family_invite"

    def post(self, request):
        from ops.models import config

        if not config().invites_open:
            return Response({"detail": "Parent invites are paused right now. Please try again later."}, status=403)
        ser = InviteSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        name = " ".join(ser.validated_data["name"].split())
        email = ser.validated_data["email"].strip().lower()
        parent = request.user
        if email == parent.email.lower():
            return Response({"email": ["That's your own email. Enter your student's account email."]}, status=400)
        target = User.objects.filter(email__iexact=email).select_related("profile").first()
        if target and role_of(target) == "parent":
            return Response({"email": ["That email belongs to a parent account. Use your student's own email."]}, status=400)
        existing = ParentLink.objects.filter(parent=parent, email__iexact=email).exclude(
            status__in=[ParentLink.Status.CANCELLED, ParentLink.Status.ENDED, ParentLink.Status.DECLINED]).first()
        if existing and existing.status == ParentLink.Status.ACTIVE:
            return Response({"email": ["You're already connected to this student."]}, status=400)
        if existing and existing.live_pending:
            return Response({"email": ["You already invited this email. You can resend it from Settings."]}, status=400)
        if existing:  # expired invite to the same email: start over
            existing.status = ParentLink.Status.CANCELLED
            existing.save(update_fields=["status"])
        if sum(1 for l in ParentLink.objects.filter(parent=parent, status=ParentLink.Status.PENDING) if l.live_pending) >= MAX_PENDING:
            return Response({"detail": "You have too many invites waiting. Cancel one or wait for a reply."}, status=400)
        link = ParentLink.objects.create(parent=parent, student_name=name, email=email)
        send_invite(link, has_account=bool(target))
        if target:
            notify(target, f"invite:{link.id}", Notification.Category.ACCOUNT, f"{parent_name(parent)} wants to connect",
                   "Accept to share your progress. You choose what they see.", "/app/settings#parent", "users")
        return Response({"link": link_payload(link)}, status=status.HTTP_201_CREATED)


def own_link(request, pk, *statuses):
    link = get_object_or_404(ParentLink.objects.select_related("student__profile"), pk=pk, parent=request.user)
    return link if (not statuses or link.status in statuses) else None


class InviteDetailView(ParentView):
    def get(self, request, pk):
        return Response({"link": link_payload(get_object_or_404(ParentLink, pk=pk, parent=request.user))})


class InviteActionView(ParentView):
    def post(self, request, pk, action):
        link = own_link(request, pk, ParentLink.Status.PENDING)
        if not link:
            return Response({"detail": "This invite was already answered."}, status=400)
        if action == "resend":
            if timezone.now() - link.sent_at < RESEND_GAP and not link.expired:
                return Response({"detail": "The invite was sent less than an hour ago. Check spam, or try again later."}, status=400)
            link.sent_at = timezone.now()
            link.save(update_fields=["sent_at"])
            send_invite(link, has_account=User.objects.filter(email__iexact=link.email).exists())
        elif action == "cancel":
            link.status = ParentLink.Status.CANCELLED
            link.responded_at = timezone.now()
            link.save(update_fields=["status", "responded_at"])
            Notification.objects.filter(key=f"invite:{link.id}").delete()
        else:
            return Response({"detail": "Unknown action."}, status=404)
        return Response({"link": link_payload(link)})


class CodeView(ParentView):
    """The parent's 6-character code and invite link token. POST makes a new code, which turns off the old
    code and every link made with it."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "family_invite"

    def get(self, request):
        return Response(code_payload(request.user.profile))

    def post(self, request):
        linking.set_code(request.user.profile, rotate=True)
        return Response(code_payload(request.user.profile))

    def get_throttles(self):  # only making a new code is rate limited
        return super().get_throttles() if self.request.method == "POST" else []


def code_payload(profile):
    token = linking.token_for(profile)
    return {"code": profile.parent_code, "token": token, "days": linking.INVITE_DAYS}


def active_link(request, pk):
    return get_object_or_404(ParentLink.objects.select_related("student__profile"), pk=pk, parent=request.user, status=ParentLink.Status.ACTIVE)


class OverviewView(ParentView):
    def get(self, request, pk):
        return Response(data.overview(active_link(request, pk)))


class DetailView(ParentView):
    def get(self, request, pk):
        return Response(data.detail(active_link(request, pk)))


class ReportsView(ParentView):
    def get(self, request, pk):
        kind = "monthly" if request.query_params.get("kind") == "monthly" else "weekly"
        return Response(data.report(active_link(request, pk), kind, request.query_params.get("key")))


class AskView(ParentView):
    def post(self, request, pk):
        link = active_link(request, pk)
        off = [k for k, v in clean_share(link.share).items() if not v]
        if not off:
            return Response({"detail": "This student already shares everything."}, status=400)
        if link.asked_at and timezone.now() - link.asked_at < ASK_GAP:
            return Response({"detail": "You asked recently. You can ask again a week after your last request."}, status=400)
        link.asked_at = timezone.now()
        link.save(update_fields=["asked_at"])
        notify(link.student, f"ask:{link.id}:{timezone.localdate().isoformat()}", Notification.Category.ACCOUNT,
               f"{parent_name(request.user)} asked you to share more",
               "Not shared right now: " + ", ".join(SHARE_LABELS[k].lower() for k in off) + ". It's your choice.",
               "/app/settings#parent", "users")
        return Response({"link": link_payload(link)})


class RemoveView(ParentView):
    def post(self, request, pk):
        link = active_link(request, pk)
        link.status = ParentLink.Status.ENDED
        link.ended_at = timezone.now()
        link.save(update_fields=["status", "ended_at"])
        notify(link.student, f"ended:{link.id}", Notification.Category.ACCOUNT, f"{parent_name(request.user)} disconnected",
               "They no longer see your progress.", "/app/settings#parent", "users")
        return Response({"ok": True})


# ---------- Student side ----------


def student_payload(user):
    links = ParentLink.objects.filter(student=user, status=ParentLink.Status.ACTIVE).select_related("parent")
    invites = [l for l in ParentLink.objects.filter(email__iexact=user.email, status=ParentLink.Status.PENDING).select_related("parent") if l.live_pending]
    row = lambda l: {"id": l.id, "parent": parent_name(l.parent), "parent_email": l.parent.email,  # noqa: E731
                     "initials": data.initials(l.parent), "share": clean_share(l.share), "since": _iso(l.responded_at),
                     "sent": _iso(l.sent_at), "expires": _iso(l.expires_at)}
    return {"links": [row(l) for l in links], "invites": [row(l) for l in invites],
            "labels": [{"key": k, "label": v} for k, v in SHARE_LABELS.items()]}


class ParentsView(StudentSideView):
    def get(self, request):
        return Response(student_payload(request.user))


def _preview_name(user):
    return " ".join(p for p in (user.first_name, user.last_name) if p) or "A parent"


BAD_JOIN = "That code or link doesn't work. Check the code, or ask your parent for a new one."
TOO_MANY = ("Too many tries from this account or network. Codes are paused for the next 24 hours. Your parent's "
            "invite link still works.")


class JoinView(StudentSideView):
    """A student connects with a parent's code or invite link. Without `accept` it only says whose code it is;
    with `accept` it connects with the chosen sharing. Nothing is stored before the student accepts.

    Guessing is limited: every failed lookup gets the same answer, counts toward a per-student and per-IP
    daily limit (`linking.reserve`), and goes to the ops audit log so spikes show up. The email check runs
    before the lookup so an unverified account can't use this to test codes."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "family_join"

    def get_throttles(self):
        # A valid signed invite link can't be guessed: it skips the hourly throttle as well as the daily cap.
        data = self.request.data if isinstance(self.request.data, dict) else {}
        token = data.get("token")
        self._token_parent = linking.parent_from_token(token) if token else None
        return [] if self._token_parent else super().get_throttles()

    def post(self, request):
        from ops.audit import client_ip, record

        user = request.user
        if not isinstance(request.data, dict):
            return Response({"detail": "Send the code or link as a JSON object."}, status=400)
        accept = request.data.get("accept", False)
        if not isinstance(accept, bool):  # a strict JSON boolean: the string "false" must never connect anyone
            return Response({"accept": ["Must be true or false."]}, status=400)
        if not getattr(getattr(user, "profile", None), "email_verified", False):
            return Response({"detail": "Verify your email before connecting to a parent."}, status=403)
        ip = client_ip(request)
        token = request.data.get("token")
        # A valid signed invite link can't be guessed, so it never counts and is never capped.
        parent = getattr(self, "_token_parent", None) if token else None
        if parent is None:
            if not linking.reserve(user.id, ip):  # counts this attempt; given back below if the code is right
                return Response({"detail": TOO_MANY, "code": "too_many"}, status=429)
            if not token:
                parent = linking.parent_for(linking.normalize(request.data.get("code")))
            if parent:
                linking.release(user.id, ip)
        if parent is None:
            record(request, "family.join_failed", target_type="user", target_id=user.id, risk=False,
                   after={"via": "link" if token else "code"})
            return Response({"detail": BAD_JOIN, "code": "bad_code"}, status=400)
        if parent.id == user.id:
            return Response({"detail": "You can't connect to yourself."}, status=400)
        if ParentLink.objects.filter(parent=parent, student=user, status=ParentLink.Status.ACTIVE).exists():
            return Response({"detail": "You're already connected to this parent.", "code": "connected"}, status=400)
        if not accept:
            return Response({"parent": {"name": _preview_name(parent), "initials": data.initials(parent)}})

        now = timezone.now()
        with transaction.atomic():
            # One accept at a time per student. NO KEY UPDATE, so it doesn't block (or deadlock with) a ParentLink
            # save elsewhere that only needs a key-share lock on this user row for its foreign key.
            User.objects.select_for_update(no_key=True).filter(pk=user.pk).first()
            if ParentLink.objects.filter(parent=parent, student=user, status=ParentLink.Status.ACTIVE).exists():
                return Response({"detail": "You're already connected to this parent.", "code": "connected"}, status=400)
            # An open email invite from the same parent becomes this connection instead of a second row.
            link = next((l for l in ParentLink.objects.select_for_update().filter(
                parent=parent, email__iexact=user.email, status=ParentLink.Status.PENDING) if l.live_pending), None)
            if link is None:
                link = ParentLink(parent=parent, email=user.email.lower(), student_name=(user.first_name or "Student")[:80])
            link.student = user
            link.status = ParentLink.Status.ACTIVE
            link.share = clean_share(request.data.get("share"))
            link.responded_at = now
            link.save()
        Notification.objects.filter(user=user, key=f"invite:{link.id}").update(read_at=now)
        name = user.first_name or "Your student"
        count = sum(link.share.values())
        notify(parent, f"accepted:{link.id}", Notification.Category.ACCOUNT, f"{name} connected with you",
               f"{name} is sharing {count} of {len(SHARE_LABELS)} categories.", f"/parent/dashboard?s={link.id}", "user-check")
        return Response(student_payload(user))


class ParentActionView(StudentSideView):
    @transaction.atomic
    def post(self, request, pk, action):
        user = request.user
        # The student row first, as JoinView does: one accept at a time per student, in one lock order.
        User.objects.select_for_update(no_key=True).filter(pk=user.pk).first()
        link = get_object_or_404(ParentLink.objects.select_for_update().select_related("parent"), pk=pk)
        name = user.first_name or "Your student"
        if action in ("accept", "decline"):
            if link.email.lower() != user.email.lower() or not link.live_pending:
                return Response({"detail": "This invite is no longer open."}, status=400)
            if link.parent_id == user.id:
                return Response({"detail": "You can't connect to yourself."}, status=400)
            link.responded_at = timezone.now()
            Notification.objects.filter(user=user, key=f"invite:{link.id}").update(read_at=timezone.now())
            if action == "accept":
                if ParentLink.objects.filter(parent=link.parent, student=user, status=ParentLink.Status.ACTIVE).exists():
                    return Response({"detail": "You're already connected to this parent."}, status=400)
                link.status = ParentLink.Status.ACTIVE
                link.student = user
                link.share = clean_share(request.data.get("share"))
                link.save()
                count = sum(link.share.values())
                notify(link.parent, f"accepted:{link.id}", Notification.Category.ACCOUNT, f"{name} accepted your invite",
                       f"{name} is sharing {count} of {len(SHARE_LABELS)} categories.", f"/parent/dashboard?s={link.id}", "user-check")
            else:
                link.status = ParentLink.Status.DECLINED
                link.save()
                notify(link.parent, f"declined:{link.id}", Notification.Category.ACCOUNT, f"{link.student_name} declined your invite",
                       "You can talk with them and send a new invite later.", "/parent/settings", "user-x")
            return Response(student_payload(user))

        if link.student_id != user.id or link.status != ParentLink.Status.ACTIVE:
            return Response({"detail": "You're not connected to this parent."}, status=400)
        if action == "share":
            link.share = clean_share(request.data.get("share"))
            link.save(update_fields=["share"])
        elif action == "disconnect":
            link.status = ParentLink.Status.ENDED
            link.ended_at = timezone.now()
            link.save(update_fields=["status", "ended_at"])
            notify(link.parent, f"ended:{link.id}", Notification.Category.ACCOUNT, f"{name} disconnected",
                   f"You no longer see {name}'s progress. They can accept a new invite any time.", "/parent/settings", "user-x")
        else:
            return Response({"detail": "Unknown action."}, status=404)
        return Response(student_payload(user))
