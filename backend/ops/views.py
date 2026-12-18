from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework.response import Response

from config.parsing import ascii_int
from learning.models import Lesson, Question, Skill

from . import analytics
from .core import OpsView, mask_email
from .models import AuditEvent

User = get_user_model()


class AnalyticsView(OpsView):
    def get(self, request):
        try:
            return Response(analytics.payload(request.query_params))
        except analytics.BadRange as e:
            return Response({"detail": str(e)}, status=400)


class GlobalSearchView(OpsView):
    """⌘K: users, content and audit entries."""

    def get(self, request):
        q = (request.query_params.get("q") or "").strip()
        if len(q) < 2:
            return Response({"results": []})
        out = []
        uq = Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        if (pk := ascii_int(q)) is not None:
            uq |= Q(pk=pk)
        for u in User.objects.filter(uq).filter(admin_account__isnull=True).select_related("profile")[:6]:
            role = getattr(getattr(u, "profile", None), "role", "")
            out.append({"type": "user", "id": u.id, "label": " ".join(x for x in (u.first_name, u.last_name) if x) or "(no name)",
                        "meta": f"{role} · {mask_email(u.email)}", "to": f"/ops/database/users/{u.id}"})
        for s in Skill.objects.filter(name__icontains=q, code__isnull=True)[:4]:
            out.append({"type": "content", "label": s.name, "meta": "Skill", "to": f"/ops/content?kind=skill&key={s.slug}"})
        for l in Lesson.all_objects.filter(title__icontains=q)[:4]:
            out.append({"type": "content", "label": l.title, "meta": "Lesson", "to": f"/ops/content?kind=lesson&key={l.slug}"})
        for x in Question.all_objects.filter(Q(prompt__icontains=q) | Q(slug__icontains=q))[:4]:
            out.append({"type": "content", "label": " ".join(x.prompt.split())[:80], "meta": f"Question · {x.slug}", "to": f"/ops/content?kind=question&key={x.slug}"})
        for e in AuditEvent.objects.filter(Q(action__icontains=q) | Q(target_label__icontains=q) | Q(reason__icontains=q))[:5]:
            out.append({"type": "audit", "label": f"{e.action} · {e.target_label}", "meta": f"{e.actor_label} · {e.at:%b %d %H:%M}", "to": f"/ops/audit?q={e.id}"})
        return Response({"results": out})
