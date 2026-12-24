from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, Http404, HttpResponsePermanentRedirect, JsonResponse
from django.urls import include, path, re_path
from django.utils.encoding import escape_uri_path
from django.views.generic import RedirectView

from .maintenance import status_view

from actillion.views import invite_landing
from analytics.views import OpsEventsView

admin.site.site_header = "Aptora admin"


def spa_page(request):
    """Pages owned by the React router.

    Pre-rendered pages (dist/_pages/<path>.html, e.g. /about) are returned as-is; every other
    route (e.g. /signup) gets the app shell, which renders in the browser. "/" and assets are
    served earlier by WhiteNoise.
    """
    if request.method in ("GET", "HEAD") and request.path != "/" and request.path.endswith("/"):
        # One canonical URL per page, without the trailing slash (Lane 4, P1). Only GET/HEAD: a 301 would turn
        # any other method into a GET. 301 keeps the query string
        # (UTM and ref). The path is re-encoded and its leading slashes collapsed, so "//evil.com/",
        # "/%5Cevil.com/" or "/%09/evil.com/" can only ever lead to a path on this site.
        target = "/" + escape_uri_path(request.path).strip("/")
        qs = request.META.get("QUERY_STRING", "")
        return HttpResponsePermanentRedirect(f"{target}?{qs}" if qs else target)
    dist = settings.FRONTEND_DIST.resolve()
    route = request.path.strip("/")
    # /dev/* (design system, game kit, course kit) exists only in DEBUG builds.
    if not settings.DEBUG and (route == "dev" or route.startswith("dev/")):
        raise Http404("Not found")
    page = (dist / "_pages" / f"{route}.html").resolve() if route else None
    if page and page.is_file() and page.is_relative_to(dist / "_pages"):
        return FileResponse(page.open("rb"), content_type="text/html; charset=utf-8")
    shell = dist / "app.html"
    if not shell.is_file():
        raise Http404("Front end not built")
    return FileResponse(shell.open("rb"), content_type="text/html; charset=utf-8")


urlpatterns = [
    path("healthz", lambda request: JsonResponse({"ok": True})),
    path("admin/", admin.site.urls),
    path("api/actillion/", include("actillion.urls")),
    path("api/", include("waitlist.urls")),
    # Actillion invite links (must sit before the SPA catch-all).
    path("actillion/f/<str:code>/", invite_landing),
    path("actillion/f/<str:code>", invite_landing),
    path("api/auth/", include("accounts.urls")),
    path("api/contact/", include("contact.urls")),
    path("api/learning/", include("learning.urls")),
    path("api/knowledge/", include("knowledge.urls")),
    path("api/family/", include("family.urls")),
    path("api/billing/", include("billing.urls")),
    path("api/events/", include("analytics.urls")),
    path("api/ops/events/", OpsEventsView.as_view()),
    path("api/ops/", include("ops.urls")),
    path("api/status/", status_view),
    # Old static legal pages moved into the app.
    path("terms.html", RedirectView.as_view(url="/terms", permanent=True)),
    # ACT Science is "coming soon": its mini-diagnostic isn't offered (frontend/src/diagnostics/index.ts).
    re_path(r"^diagnostics/science/?$", RedirectView.as_view(url="/diagnostics", permanent=False, query_string=True)),
    path("privacy.html", RedirectView.as_view(url="/privacy", permanent=True)),
    # Everything else, except API/admin/static and paths that look like files.
    re_path(r"^(?!api/|admin/|static/)(?!.*\.[a-zA-Z0-9]{1,8}/?$).*$", spa_page),
]
