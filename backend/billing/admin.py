from django.contrib import admin

from .models import StripeEvent, Subscription


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    """Read-only: only verified Stripe webhooks change subscriptions."""

    list_display = ["user", "status", "current_period_end", "cancel_at_period_end", "updated_at"]
    list_filter = ["status", "cancel_at_period_end"]
    readonly_fields = [f.name for f in Subscription._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(StripeEvent)
class StripeEventAdmin(admin.ModelAdmin):
    list_display = ["event_id", "type", "received_at"]
    readonly_fields = ["event_id", "type", "received_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import PayRequest  # noqa: E402


@admin.register(PayRequest)
class PayRequestAdmin(admin.ModelAdmin):
    """B2 links. The token itself is never stored, only its hash (not shown)."""

    list_display = ["id", "student", "status", "created_at", "expires_at", "paid_by", "paid_at"]
    list_filter = ["status"]
    fields = ["student", "note", "status", "created_at", "expires_at", "paid_by", "paid_at"]
    readonly_fields = fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
