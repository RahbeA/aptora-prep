from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .models import EndedSubscription, StripeEvent, Subscription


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


@admin.register(EndedSubscription)
class EndedSubscriptionAdmin(admin.ModelAdmin):
    list_display = ["stripe_subscription_id", "ended_at"]
    readonly_fields = ["stripe_subscription_id", "ended_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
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


# Django admin's user delete goes through the same gate as every other delete path (billing.cancel.before_delete).
User = get_user_model()
_base = type(admin.site._registry[User]) if admin.site.is_registered(User) else UserAdmin
if admin.site.is_registered(User):
    admin.site.unregister(User)


@admin.register(User)
class BillingSafeUserAdmin(_base):
    """Django calls log_deletion(s) before delete_model / delete_queryset, so the billing gate runs at the first of
    those and its answer is kept on the request: a blocked account is neither logged as deleted nor deleted."""

    def _may_delete(self, request, obj):
        from .cancel import before_delete

        gate = request.__dict__.setdefault("_billing_gate", {})
        if obj.pk not in gate:
            blocked = before_delete(obj)
            gate[obj.pk] = blocked is None
            if blocked:
                request._billing_blocked = True
                self.message_user(request, f"{obj.email} was not deleted: {blocked[0]['detail']}", messages.ERROR)
        return gate[obj.pk]

    def message_user(self, request, message, level=messages.INFO, *args, **kwargs):
        # Django's own "deleted successfully" counts blocked rows too; when any delete was blocked it is replaced
        # by ours (sent straight through the messages framework below).
        if getattr(request, "_billing_blocked", False) and level == messages.SUCCESS:
            return
        super().message_user(request, message, level, *args, **kwargs)

    def log_deletion(self, request, obj, object_repr):
        if self._may_delete(request, obj):
            return super().log_deletion(request, obj, object_repr)
        return None

    def log_deletions(self, request, queryset):
        # Django passes a list from the delete view and a queryset from the bulk action.
        return super().log_deletions(request, [u for u in queryset if self._may_delete(request, u)])

    def delete_model(self, request, obj):
        if self._may_delete(request, obj):
            super().delete_model(request, obj)
            if getattr(request, "_billing_blocked", False):
                messages.success(request, f"{obj.email} was deleted.")

    def delete_queryset(self, request, queryset):
        allowed = [u.pk for u in queryset if self._may_delete(request, u)]
        n = len(allowed)
        super().delete_queryset(request, queryset.filter(pk__in=allowed))
        if getattr(request, "_billing_blocked", False) and n:
            messages.success(request, f"Deleted {n} account{'s' if n != 1 else ''}.")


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
