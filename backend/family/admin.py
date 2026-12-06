from django.contrib import admin

from .models import DigestLog, ParentLink


@admin.register(ParentLink)
class ParentLinkAdmin(admin.ModelAdmin):
    list_display = ("parent", "email", "student", "status", "created_at", "responded_at")
    list_filter = ("status",)
    search_fields = ("parent__email", "email", "student__email")


@admin.register(DigestLog)
class DigestLogAdmin(admin.ModelAdmin):
    list_display = ("user", "kind", "period", "sent_at")
