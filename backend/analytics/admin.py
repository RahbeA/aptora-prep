from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "name", "user", "role", "signup_source")
    list_filter = ("name", "role")
    readonly_fields = ("user", "role", "name", "props", "signup_source", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
