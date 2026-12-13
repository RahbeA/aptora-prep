from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

from actillion.views import invite_landing

admin.site.site_header = "Aptora admin"

urlpatterns = [
    path("healthz", lambda request: JsonResponse({"ok": True})),
    path("admin/", admin.site.urls),
    path("api/actillion/", include("actillion.urls")),
    path("api/", include("waitlist.urls")),
    path("actillion/f/<str:code>/", invite_landing),
    path("actillion/f/<str:code>", invite_landing),
]
