from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"

    def ready(self):
        # Lane 1's analytics fills Event.signup_source through this (a short label, cut to 120 chars).
        from analytics.sources import set_signup_source_resolver

        from .attribution import source_for

        set_signup_source_resolver(source_for)
