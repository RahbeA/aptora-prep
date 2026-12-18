"""Maintenance mode. Set MAINTENANCE_MODE=1 (and optionally MAINTENANCE_UNTIL / MAINTENANCE_MESSAGE).

Every page returns the maintenance screen with HTTP 503 and every API call a 503 JSON error.
The admin, the Railway health check, /api/status/ and static files keep working.

CUTOVER_HOLD=1 is stricter, for the database cutover: it never touches the database (which may be empty),
so the admin and the ops console are down too and /api/status/ answers from settings alone.
"""
import re

from django.conf import settings
from django.http import FileResponse, HttpResponse, JsonResponse

ALLOWED = ("/admin/", "/static/", "/assets/", "/healthz", "/api/status/", "/api/ops/", "/ops")
HOLD_ALLOWED = ("/static/", "/assets/", "/healthz")
FILE = re.compile(r"\.[a-zA-Z0-9]{1,8}$")


def _console():
    from ops.models import config

    return config()


def maintenance_on():
    return settings.MAINTENANCE_MODE or _console().maintenance


def status_payload():
    c = _console()
    return {
        "maintenance": maintenance_on(),
        "until": settings.MAINTENANCE_UNTIL or c.maintenance_until,
        "message": settings.MAINTENANCE_MESSAGE or c.maintenance_message,
    }


def status_view(request):
    """Public status: maintenance, the announcement banner and the feature flags on for this visitor."""
    from django.utils import timezone

    from ops.models import FeatureFlag

    c = _console()
    now = timezone.now()
    banner = None
    if c.banner_text and (not c.banner_start or c.banner_start <= now) and (not c.banner_end or now < c.banner_end):
        banner = {"text": c.banner_text, "audience": c.banner_audience, "tone": c.banner_tone}
    flags = []
    uid = request.user.pk if request.user.is_authenticated else None
    for f in FeatureFlag.objects.filter(enabled=True):
        if f.rollout >= 100 or (uid is not None and (uid * 2654435761 + sum(map(ord, f.key))) % 100 < f.rollout):
            flags.append(f.key)
    return JsonResponse({**status_payload(), "banner": banner, "flags": flags})


class MaintenanceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if settings.CUTOVER_HOLD:
            if path.startswith(HOLD_ALLOWED) or FILE.search(path):
                return self.get_response(request)
            if path == "/api/status/":
                return JsonResponse({
                    "maintenance": True, "until": settings.MAINTENANCE_UNTIL, "message": settings.MAINTENANCE_MESSAGE,
                    "banner": None, "flags": [],
                })
            return self.down(path)
        if path.startswith(ALLOWED) or FILE.search(path) or not maintenance_on():
            return self.get_response(request)
        return self.down(path)

    @staticmethod
    def down(path):
        if path.startswith("/api/"):
            response = JsonResponse({"detail": "Aptora is down for maintenance. Please try again soon."}, status=503)
        else:
            page = settings.FRONTEND_DIST / "_pages" / "maintenance.html"
            response = (
                FileResponse(page.open("rb"), content_type="text/html; charset=utf-8", status=503)
                if page.is_file()
                else HttpResponse("Aptora is down for maintenance. Please try again soon.", status=503)
            )
        response["Retry-After"] = "600"
        response["Cache-Control"] = "no-store"
        return response
