import csv
import logging

from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db import DatabaseError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path

from .admin_csv import spreadsheet_safe
from .importer import import_signups
from .models import FoundingSpot, WaitlistSignup

logger = logging.getLogger(__name__)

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
    "utm_content",
    "utm_term",
    "series",
    "ep",
    "landing_path",
    "source_content",
    "source_score",
    "created_at",
    "founding_100",  # computed (waitlist/founding.py): exported for reference, never imported
]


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
        "series",
        "ep",
        "signup_location",
        "founding_100",
        "created_at",
    ]
    readonly_fields = ["founding_100", "account"]

    def get_readonly_fields(self, request, obj=None):
        """The email is what matches a row to an account (accounts/entitlements.py), so it can't change once
        the row holds a Founding 100 spot or is linked to an account."""
        fields = list(super().get_readonly_fields(request, obj))
        if obj is not None and (obj.founding_100 or obj.account_id):
            fields.append("email")
        return fields
    list_filter = ["founding_100", "source_content", "role", "utm_source", "series", "signup_location", "created_at"]
    search_fields = ["email", "first_name"]
    actions = [export_csv]
    change_list_template = "admin/waitlist/waitlistsignup/change_list.html"

    def get_urls(self):
        extra = [path("import/", self.admin_site.admin_view(self.import_view), name="waitlist_waitlistsignup_import")]
        return extra + super().get_urls()

    def import_view(self, request):
        """Upload a CSV from "Export selected signups as CSV" to add those signups here."""
        if not self.has_add_permission(request):
            raise PermissionDenied
        if request.method == "POST":
            upload = request.FILES.get("csv_file")
            if not upload:
                messages.error(request, "Choose a CSV file to import.")
            elif upload.size > 5 * 1024 * 1024:
                messages.error(request, "That file is over 5 MB. Split it and try again.")
            else:
                try:
                    result = import_signups(upload.read())
                except (ValueError, UnicodeDecodeError) as exc:
                    messages.error(request, f"Could not read that file, so nothing was imported: {exc}")
                except DatabaseError as exc:
                    # Log the error type only: the database's message can quote a signup's email.
                    logger.error("Waitlist CSV import refused by the database: %s", type(exc).__name__)
                    messages.error(request, "The database refused that file, so nothing was imported.")
                else:
                    summary = (
                        f"Imported {result.added} signups. {result.existing} were already here and left as they were."
                    )
                    if result.duplicates:
                        summary += f" {result.duplicates} repeated an email from earlier in the file and were skipped."
                    messages.success(request, summary)
                    if result.errors:
                        shown = result.errors[:20]
                        messages.warning(
                            request,
                            f"{len(result.errors)} rows had problems and were not imported"
                            + (f" (first {len(shown)} shown)." if len(result.errors) > len(shown) else "."),
                        )
                        for error in shown:
                            messages.warning(request, error)
                    return redirect("admin:waitlist_waitlistsignup_changelist")
        context = {**self.admin_site.each_context(request), "opts": self.model._meta, "title": "Import signups from CSV"}
        return render(request, "admin/waitlist/waitlistsignup/import.html", context)


@admin.register(FoundingSpot)
class FoundingSpotAdmin(admin.ModelAdmin):
    """Read-only: spots are append-only so the Founding 100 count never goes down."""

    list_display = ["id", "signup", "granted_at"]
    readonly_fields = ["signup", "granted_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
