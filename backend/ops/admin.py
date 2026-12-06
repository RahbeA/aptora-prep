from django.contrib import admin

from .models import AdminAccount, AuditEvent, FeatureFlag, JobRun, SiteConfig


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("at", "actor_label", "action", "target_type", "target_label", "risk")
    list_filter = ("actor_type", "risk")
    search_fields = ("action", "actor_label", "target_label", "reason")

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False


admin.site.register(AdminAccount)
admin.site.register(SiteConfig)
admin.site.register(FeatureFlag)
admin.site.register(JobRun)
