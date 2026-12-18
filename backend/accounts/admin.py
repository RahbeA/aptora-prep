from django.contrib import admin

from .models import GoogleIdentity, Profile, SignupSource


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "grade", "email_verified", "birth_year", "terms_version", "founding_100", "created_at"]
    list_filter = ["role", "grade", "email_verified", "terms_version", "founding_100"]
    readonly_fields = ["founding_100"]
    search_fields = ["user__email", "user__first_name"]
    raw_id_fields = ["user"]


@admin.register(GoogleIdentity)
class GoogleIdentityAdmin(admin.ModelAdmin):
    list_display = ["user", "email", "created_at", "last_used_at"]
    search_fields = ["user__email", "email", "uid"]
    raw_id_fields = ["user"]


@admin.register(SignupSource)
class SignupSourceAdmin(admin.ModelAdmin):
    list_display = ["user", "utm_source", "utm_campaign", "series", "ep", "ref", "landing_path", "created_at"]
    list_filter = ["utm_source", "series", "created_at"]
    search_fields = ["user__email", "utm_source", "utm_campaign", "ref"]
    raw_id_fields = ["user"]
    readonly_fields = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "ref",
                       "series", "ep", "landing_path", "referrer", "created_at"]
