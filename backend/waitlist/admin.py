import csv

from django.contrib import admin, messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path

from .importer import import_signups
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
    change_list_template = "admin/waitlist/waitlistsignup/change_list.html"

    def get_urls(self):
        extra = [path("import/", self.admin_site.admin_view(self.import_view), name="waitlist_waitlistsignup_import")]
        return extra + super().get_urls()

    def import_view(self, request):
        """Upload a CSV from "Export selected signups as CSV" to add those signups here."""
        if not self.has_add_permission(request):
            return redirect("admin:waitlist_waitlistsignup_changelist")
        if request.method == "POST" and request.FILES.get("csv_file"):
            upload = request.FILES["csv_file"]
            if upload.size > 5 * 1024 * 1024:
                messages.error(request, "That file is over 5 MB. Split it and try again.")
            else:
                try:
                    added, skipped, errors = import_signups(upload.read())
                except (ValueError, UnicodeDecodeError) as exc:
                    messages.error(request, f"Could not read that file: {exc}")
                else:
                    messages.success(request, f"Imported {added} signups. {skipped} were already here and left as they were.")
                    for error in errors[:20]:
                        messages.warning(request, error)
                    return redirect("admin:waitlist_waitlistsignup_changelist")
        context = {**self.admin_site.each_context(request), "opts": self.model._meta, "title": "Import signups from CSV"}
        return render(request, "admin/waitlist/waitlistsignup/import.html", context)
