from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

admin.site.site_header = "Aptora admin"

urlpatterns = [
    path("healthz", lambda request: JsonResponse({"ok": True})),
    path("admin/", admin.site.urls),
    path("api/", include("waitlist.urls")),
]
