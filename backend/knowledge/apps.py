from django.apps import AppConfig


class KnowledgeConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "knowledge"

    def ready(self):
        from django.core.signals import request_finished, request_started

        from . import content, signals  # noqa: F401

        request_started.connect(content.start_request, dispatch_uid="knowledge-content-start")
        request_finished.connect(content.end_request, dispatch_uid="knowledge-content-end")

        from .seed import seed_since

        seed_since()  # parse KNOWLEDGE_SEED_SINCE once at startup: a bad value logs a warning and turns seeding off
