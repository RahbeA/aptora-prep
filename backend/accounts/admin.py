from django.contrib import admin

from .models import GoogleIdentity, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "grade", "email_verified", "created_at"]
    list_filter = ["role", "grade", "email_verified"]
    search_fields = ["user__email", "user__first_name"]
    raw_id_fields = ["user"]


@admin.register(GoogleIdentity)
class GoogleIdentityAdmin(admin.ModelAdmin):
    list_display = ["user", "email", "created_at", "last_used_at"]
    search_fields = ["user__email", "email", "uid"]
    raw_id_fields = ["user"]
