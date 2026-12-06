"""Read-only database browser. Only whitelisted tables and fields; private text is masked unless revealed."""
import csv
import io
import json
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Count, Q
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.response import Response

from accounts.models import Notification, Profile
from contact.models import ContactMessage
from family.data import activity
from family.models import DigestLog, ParentLink
from learning import models as L
from waitlist.models import WaitlistSignup

from .audit import record
from .core import OpsView, OwnerView, mask_email, need_reason
from .models import AuditEvent, RevealGrant

User = get_user_model()

# key: (model, group, label, columns shown by default, private fields, email fields)
TABLES = {
    "users": (User, "Accounts", "Users", ["id", "email", "first_name", "last_name", "is_active", "date_joined", "last_login"], [], ["email", "username"]),
    "profiles": (Profile, "Accounts", "Profiles", ["id", "user", "role", "grade", "email_verified", "created_at"], [], []),
    "notifications": (Notification, "Accounts", "Notifications", ["id", "user", "category", "title", "created_at", "read_at"], [], []),
    "waitlist": (WaitlistSignup, "Accounts", "Waitlist", None, [], ["email"]),
    "contact_messages": (ContactMessage, "Accounts", "Contact messages", None, [], ["email"]),
    "study_profiles": (L.StudyProfile, "Learning", "Study profiles", ["id", "user", "exam", "test_date", "target_score", "daily_minutes", "xp", "onboarded"], [], []),
    "attempts": (L.Attempt, "Learning", "Attempts", ["id", "user", "kind", "exam", "status", "started_at", "submitted_at"], [], []),
    "answers": (L.Answer, "Learning", "Answers", ["id", "user", "question", "choice", "text", "correct", "source", "created_at"], [], []),
    "skill_mastery": (L.SkillMastery, "Learning", "Skill mastery", ["id", "user", "skill", "level", "correct", "attempted", "mastered_at"], [], []),
    "lesson_progress": (L.LessonProgress, "Learning", "Lesson progress", ["id", "user", "lesson", "step", "completed_at", "bookmarked", "seconds"], ["notes"], []),
    "practice_sessions": (L.PracticeSession, "Learning", "Practice sessions", ["id", "user", "mode", "title", "seconds", "started_at", "finished_at"], [], []),
    "review_items": (L.ReviewItem, "Learning", "Review items", ["id", "user", "question", "times_missed", "right_count", "saved", "cleared_at"], [], []),
    "card_states": (L.CardState, "Learning", "Card states", ["id", "user", "card", "interval", "due_on", "reps", "lapses", "reviewed_at"], [], []),
    "game_rounds": (L.GameRound, "Learning", "Game rounds", ["id", "user", "game", "score", "correct", "answered", "daily", "created_at"], [], []),
    "achievements": (L.Achievement, "Learning", "Achievements", ["id", "user", "key", "earned_at"], [], []),
    "daily_activity": (L.DailyActivity, "Learning", "Daily activity", ["id", "user", "date", "seconds"], [], []),
    "personal_goals": (L.PersonalGoal, "Learning", "Personal goals", ["id", "user", "text", "done", "created_at"], ["text"], []),
    "tutor_conversations": (L.TutorConversation, "Learning", "Tutor conversations", ["id", "user", "title", "hints", "created_at", "updated_at"], ["title", "context"], []),
    "tutor_messages": (L.TutorMessage, "Learning", "Tutor messages", ["id", "conversation", "role", "text", "created_at"], ["text"], []),
    "parent_links": (ParentLink, "Family", "Parent links", ["id", "parent", "student", "email", "status", "created_at", "responded_at"], [], ["email"]),
    "digest_log": (DigestLog, "Family", "Digest log", ["id", "user", "kind", "period", "sent_at"], [], []),
}
HIDDEN = {"password", "totp_secret", "recovery_codes", "token_hash"}
MODEL_TABLE = {spec[0]: key for key, spec in TABLES.items()}
OPS = {"eq": "exact", "contains": "icontains", "gt": "gt", "gte": "gte", "lt": "lt", "lte": "lte", "isnull": "isnull", "ne": "exact"}
MASK = "•••• private"


def fields_of(model):
    return [f for f in model._meta.concrete_fields if f.name not in HIDDEN]


def ftype(f):
    if isinstance(f, models.ForeignKey):
        return "fk"
    if isinstance(f, models.BooleanField):
        return "bool"
    if isinstance(f, (models.DateTimeField,)):
        return "datetime"
    if isinstance(f, models.DateField):
        return "date"
    if isinstance(f, (models.IntegerField, models.FloatField, models.DecimalField, models.AutoField, models.BigAutoField)):
        return "number"
    if isinstance(f, models.JSONField):
        return "json"
    return "text"


def tables_payload():
    groups = {}
    for key, (model, group, label, cols, private, emails) in TABLES.items():
        fs = fields_of(model)
        groups.setdefault(group, []).append({
            "key": key, "label": label, "count": model._default_manager.count(),
            "fields": [{"name": f.name, "type": ftype(f), "private": f.name in private, "email": f.name in emails,
                        "to": MODEL_TABLE.get(f.related_model) if isinstance(f, models.ForeignKey) else None} for f in fs],
            "default": cols or [f.name for f in fs][:8],
        })
    return [{"group": g, "tables": t} for g, t in groups.items()]


def owner_user_id(obj):
    """The student or parent a row belongs to, for 'reveal everything for this user' grants."""
    if isinstance(obj, User):
        return obj.pk
    if isinstance(obj, L.TutorMessage):
        return obj.conversation.user_id
    return getattr(obj, "user_id", None)


def grants(admin):
    return {(g.table, g.row_id) for g in RevealGrant.objects.filter(admin=admin, expires_at__gt=timezone.now())}


def is_revealed(gr, table, obj):
    uid = owner_user_id(obj)
    if (table, str(obj.pk)) in gr or ("user", str(uid)) in gr:
        return True
    return table == "tutor_messages" and ("tutor_conversations", str(obj.conversation_id)) in gr


def label_of(obj):
    if obj is None:
        return None
    if isinstance(obj, User):
        return mask_email(obj.email)
    return str(obj)[:80]


def cell(obj, f, private, emails, revealed, full_email):
    v = getattr(obj, f.attname)
    if f.name in private and not revealed:
        return MASK if v not in (None, "", {}, []) else v
    if isinstance(f, models.ForeignKey):
        if v is None:
            return None
        rel = getattr(obj, f.name)
        return {"id": v, "label": label_of(rel), "table": MODEL_TABLE.get(f.related_model)}
    if f.name in emails and not full_email:
        return mask_email(v)
    if hasattr(v, "isoformat"):
        return v.isoformat()
    return v


def row(obj, table, gr, cols=None, full_email=False):
    model, _, _, _, private, emails = TABLES[table]
    revealed = is_revealed(gr, table, obj)
    out = {"_id": obj.pk, "_revealed": revealed and bool(private)}
    for f in fields_of(model):
        if cols is None or f.name in cols:
            out[f.name] = cell(obj, f, private, emails, revealed, full_email)
    return out


def apply_filters(model, table, qs, raw):
    try:
        filters = json.loads(raw or "[]")
    except ValueError:
        raise ValueError("Filters aren't valid.")
    names = {f.name: f for f in fields_of(model)}
    private = TABLES[table][4]
    for flt in filters if isinstance(filters, list) else []:
        name, op, value = flt.get("field"), flt.get("op", "eq"), flt.get("value")
        if name not in names or op not in OPS:
            raise ValueError(f"Can't filter on {name}.")
        if name in private:
            raise ValueError("Private fields can't be filtered.")
        f = names[name]
        lookup = f"{f.attname if isinstance(f, models.ForeignKey) else name}__{OPS[op]}"
        if op == "isnull":
            value = str(value).lower() in ("1", "true", "yes")
        elif ftype(f) == "bool":
            value = str(value).lower() in ("1", "true", "yes")
        cond = Q(**{lookup: value})
        qs = qs.exclude(cond) if op == "ne" else qs.filter(cond)
    return qs


class TablesView(OpsView):
    def get(self, request):
        return Response({"groups": tables_payload()})


class TableView(OpsView):
    def get(self, request, table):
        if table not in TABLES:
            return Response({"detail": "Unknown table."}, status=404)
        model = TABLES[table][0]
        p = request.query_params
        qs = model._default_manager.all()
        if hasattr(model, "all_objects"):
            qs = model.all_objects.all()
        try:
            qs = apply_filters(model, table, qs, p.get("filters"))
        except (ValueError, Exception) as e:  # bad value types (e.g. text in a number field)
            return Response({"detail": str(e) if isinstance(e, ValueError) else "Check the filter values."}, status=400)
        sort = p.get("sort") or "-pk"
        if sort.lstrip("-") not in {f.name for f in fields_of(model)} | {"pk"}:
            sort = "-pk"
        qs = qs.order_by(sort)
        fks = [f.name for f in fields_of(model) if isinstance(f, models.ForeignKey)]
        qs = qs.select_related(*fks)
        cols = [c for c in (p.get("cols") or "").split(",") if c] or None
        gr = grants(self.admin)
        if p.get("format") == "csv":
            reason, err = need_reason(request)
            if err:
                return err
            buf = io.StringIO()
            w = csv.writer(buf)
            names = [f.name for f in fields_of(model) if cols is None or f.name in cols]
            w.writerow(names)
            n = 0
            for obj in qs[:50000]:
                r = row(obj, table, gr, cols)
                w.writerow([(v["id"] if isinstance(v, dict) and "table" in v else json.dumps(v) if isinstance(v, (dict, list)) else v) for v in (r[c] for c in names)])
                n += 1
            record(request, "db.export", "table", table, f"{TABLES[table][2]} ({n} rows)", reason, after={"filters": p.get("filters"), "cols": cols})
            resp = HttpResponse(buf.getvalue(), content_type="text/csv")
            resp["Content-Disposition"] = f'attachment; filename="aptora-{table}-{timezone.localdate()}.csv"'
            return resp
        try:
            page = max(1, int(p.get("page", 1)))
            size = min(200, max(10, int(p.get("size", 50))))
        except ValueError:
            page, size = 1, 50
        try:
            total = qs.count()
            items = [row(o, table, gr, cols) for o in qs[(page - 1) * size: page * size]]
        except Exception:
            return Response({"detail": "Check the filter values."}, status=400)
        return Response({"table": table, "total": total, "page": page, "pages": max(1, -(-total // size)), "rows": items})


def related(obj, model):
    out = []
    for key, (m, _, label, *_rest) in TABLES.items():
        for f in fields_of(m):
            if isinstance(f, models.ForeignKey) and f.related_model is model:
                n = m._default_manager.filter(**{f.attname: obj.pk}).count()
                if n:
                    out.append({"table": key, "label": label, "field": f.name, "count": n})
    return out


class RowView(OpsView):
    def get(self, request, table, pk):
        if table not in TABLES:
            return Response({"detail": "Unknown table."}, status=404)
        model = TABLES[table][0]
        manager = getattr(model, "all_objects", model._default_manager)
        obj = manager.filter(pk=pk).first()
        if not obj:
            return Response({"detail": "Row not found."}, status=404)
        gr = grants(self.admin)
        data = {"row": row(obj, table, gr, full_email=True), "related": related(obj, model), "private": TABLES[table][4],
                "owner": owner_user_id(obj)}
        if table == "tutor_conversations":
            rev = is_revealed(gr, table, obj)
            data["messages"] = [{"role": m.role, "text": m.text if rev else MASK, "at": m.created_at.isoformat()} for m in obj.messages.all()]
        return Response(data)


class RevealView(OwnerView):
    """POST {table, row_id, reason}: unmask private fields of one row (or "user" + id: all of one user's) for 15 minutes."""

    def post(self, request):
        reason, err = need_reason(request)
        if err:
            return err
        table, rid = str(request.data.get("table") or ""), str(request.data.get("row_id") or "")
        if table != "user" and (table not in TABLES or not TABLES[table][4]):
            return Response({"detail": "Nothing private to reveal here."}, status=400)
        g = RevealGrant.objects.create(admin=self.admin, table=table, row_id=rid, reason=reason, expires_at=timezone.now() + timedelta(minutes=15))
        record(request, "privacy.reveal", table, rid, f"{table} #{rid}", reason, after={"expires": g.expires_at.isoformat()})
        return Response({"expires": g.expires_at.isoformat()})


class UserDetailView(OpsView):
    def get(self, request, pk):
        u = User.objects.filter(pk=pk).select_related("profile").first()
        if not u:
            return Response({"detail": "User not found."}, status=404)
        from .control_views import parent_links, user_card

        sp = L.StudyProfile.objects.filter(user=u).first()
        by_sec = {}
        for sid, lvl, n in L.SkillMastery.objects.filter(user=u).values_list("skill__domain__section_id", "level").annotate(n=Count("id")):
            by_sec.setdefault(sid, [0, 0, 0, 0])[lvl] += n
        exams = {"sat": ["sat"], "act": ["act"], "both": ["sat", "act"]}.get(sp.exam if sp else "", ["sat"])
        mastery = []
        for sec in L.Section.objects.annotate(n=Count("domains__skills")).order_by("exam", "order"):
            if sec.exam not in exams and sec.id not in by_sec:
                continue
            counts = by_sec.get(sec.id, [0, 0, 0, 0])
            counts[0] = max(0, sec.n - sum(counts[1:]))
            mastery.append({"course": f"{sec.exam.upper()} {sec.name}", "levels": counts, "total": sec.n})
        diags = [{"exam": a.exam, "date": a.submitted_at.isoformat(), "low": a.results.get("low"), "high": a.results.get("high")}
                 for a in L.Attempt.objects.filter(user=u, status="submitted").order_by("submitted_at") if a.results]
        gr = grants(self.admin)
        revealed = ("user", str(u.pk)) in gr
        return Response({
            "user": user_card(u, full=True),
            "profile": {"role": getattr(getattr(u, "profile", None), "role", None), "grade": getattr(getattr(u, "profile", None), "grade", "")},
            "study": sp and {"exam": sp.exam, "test_date": sp.test_date and sp.test_date.isoformat(), "target": sp.target_score,
                             "daily_minutes": sp.daily_minutes, "study_days": sp.study_days, "xp": sp.xp, "onboarded": sp.onboarded},
            "diagnostics": diags, "mastery": mastery, "activity": activity(u, limit=15), "links": parent_links(u),
            "notifications": [{"title": n.title, "at": n.created_at.isoformat(), "read": bool(n.read_at)} for n in Notification.objects.filter(user=u)[:15]],
            "audit": [{"id": e.id, "at": e.at.isoformat(), "action": e.action, "actor": e.actor_label, "reason": e.reason}
                      for e in AuditEvent.objects.filter(Q(target_type="user", target_id=str(u.pk)) | Q(actor=u))[:30]],
            "private": {
                "revealed": revealed,
                "tutor_chats": L.TutorConversation.objects.filter(user=u).count(),
                "notes": L.LessonProgress.objects.filter(user=u).exclude(notes="").count(),
                "goals": L.PersonalGoal.objects.filter(user=u).count(),
                "items": ([{"kind": "Tutor chat", "text": c.title, "id": c.id} for c in L.TutorConversation.objects.filter(user=u)[:20]]
                          + [{"kind": "Lesson note", "text": p.notes, "id": p.id} for p in L.LessonProgress.objects.filter(user=u).exclude(notes="")[:20]]
                          + [{"kind": "Personal goal", "text": g.text, "id": g.id} for g in L.PersonalGoal.objects.filter(user=u)[:20]]) if revealed else [],
            },
            "stats": {"answers": L.Answer.objects.filter(user=u).count(), "lessons": L.LessonProgress.objects.filter(user=u, completed_at__isnull=False).count(),
                      "minutes": sum(L.DailyActivity.objects.filter(user=u).values_list("seconds", flat=True)) // 60},
        })
