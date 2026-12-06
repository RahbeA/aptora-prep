from django.contrib import admin

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["created_at", "name", "email", "topic", "handled"]
    list_filter = ["handled", "topic"]
    list_editable = ["handled"]
    search_fields = ["name", "email", "message"]
    readonly_fields = ["name", "email", "topic", "message", "created_at"]
