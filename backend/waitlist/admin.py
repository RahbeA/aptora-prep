import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import WaitlistSignup

EXPORT_FIELDS = [
    "first_name",
    "email",
    "role",
    "signup_location",
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "referrer",
    "referred_by_code",
    "source_content",
    "source_score",
    "created_at",
]


def spreadsheet_safe(value):
    """Stop a hostile name like =HYPERLINK(...) from running as a formula."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


@admin.action(description="Export selected signups as CSV")
def export_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="aptora-waitlist.csv"'
    writer = csv.writer(response)
    writer.writerow(EXPORT_FIELDS)
    for signup in queryset:
        writer.writerow([spreadsheet_safe(getattr(signup, f)) for f in EXPORT_FIELDS])
    return response


@admin.register(WaitlistSignup)
class WaitlistSignupAdmin(admin.ModelAdmin):
    list_display = [
        "email",
        "first_name",
        "role",
        "source_content",
        "source_score",
        "utm_source",
        "signup_location",
        "created_at",
    ]
    list_filter = ["source_content", "role", "utm_source", "signup_location", "created_at"]
    search_fields = ["email", "first_name"]
    actions = [export_csv]
