from django.apps import AppConfig


class FamilyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "family"
    verbose_name = "Parents and students"

    def ready(self):
        from django.contrib.auth import get_user_model
        from django.db.models.signals import post_delete

        from .models import JoinGuessCount

        def forget_guesses(sender, instance, **kwargs):  # a deleted account leaves no "u:<id>" row behind
            JoinGuessCount.objects.filter(key=f"u:{instance.pk}").delete()

        post_delete.connect(forget_guesses, sender=get_user_model(), dispatch_uid="family.forget_guesses", weak=False)
