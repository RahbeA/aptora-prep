from config.parsing import ascii_int
from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from ops.core import OpsView

from .events import ALL_EVENTS, ANONYMOUS_CLIENT_EVENTS, CLIENT_EVENTS, SERVER_EVENTS
from .models import Event
from .props import PropsTooLarge, clean_props
from .tracking import record

MAX_ECHOED_DROPPED = 20


class EventView(APIView):
    """POST /api/events/ {"name": "landing_view", "props": {...}}

    Client events only (CLIENT_EVENTS). Server-only names and unknown names get 400.
    `landing_view` may be sent signed out (stored with user=null); other events need a session.
    Session auth enforces CSRF for signed-in users, so the browser must send X-CSRFToken.
    """

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "events"

    def get_throttles(self):
        # Signed-out posts get their own, lower scope: each one is a row anyone can write.
        self.throttle_scope = "events" if self.request.user.is_authenticated else "events_anon"
        return super().get_throttles()

    def post(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        name = data.get("name")
        if not isinstance(name, str) or name not in CLIENT_EVENTS:
            detail = "This event can only be recorded by the server." if isinstance(name, str) and name in SERVER_EVENTS else "Unknown event."
            return Response({"name": [detail]}, status=400)
        if not request.user.is_authenticated and name not in ANONYMOUS_CLIENT_EVENTS:
            return Response({"detail": "Sign in to record this event."}, status=403)
        props = data.get("props", {})
        if props is not None and not isinstance(props, dict):
            return Response({"props": ["Must be an object."]}, status=400)
        try:
            clean, dropped = clean_props(props or {})
        except PropsTooLarge as e:
            return Response({"props": [str(e)]}, status=400)
        event = record(name, request.user, clean)
        return Response({"ok": event is not None, "dropped": dropped[:MAX_ECHOED_DROPPED]}, status=201 if event else 503)


def _iso(dt):
    return dt.isoformat() if dt else None


class OpsEventsView(OpsView):
    """GET /api/ops/events/?days=30&name=lesson_complete — ops console Events page."""

    def get(self, request):
        p = request.query_params
        days = ascii_int(p.get("days"), signed=True)  # 0 and negatives clamp to 1; anything unreadable is 30
        days = 30 if days is None else max(1, min(days, 365))
        name = p.get("name", "")
        since = timezone.now() - timedelta(days=days)
        qs = Event.objects.filter(created_at__gte=since)
        counts = {r["name"]: r["n"] for r in qs.values("name").annotate(n=Count("id")).order_by()}
        if name:
            qs = qs.filter(name=name)
        per_day = {r["d"]: r["n"] for r in qs.annotate(d=TruncDate("created_at")).values("d").annotate(n=Count("id")).order_by()}
        today = timezone.localdate()
        series = [{"date": (d := today - timedelta(days=i)).isoformat(), "n": per_day.get(d, 0)} for i in range(days - 1, -1, -1)]
        sources = list(qs.exclude(signup_source="").values("signup_source").annotate(n=Count("id")).order_by("-n")[:10])
        recent = [
            {"id": e.id, "name": e.name, "user": e.user_id, "role": e.role, "props": e.props,
             "signup_source": e.signup_source, "created_at": _iso(e.created_at)}
            for e in qs[:100]
        ]
        return Response({
            "days": days,
            "name": name,
            "events": [
                {"name": n, "kind": "server" if n in SERVER_EVENTS else "client", "description": d, "count": counts.get(n, 0)}
                for n, d in ALL_EVENTS.items()
            ],
            "series": series,
            "sources": [{"source": s["signup_source"], "n": s["n"]} for s in sources],
            "recent": recent,
        })
