"""Push the open ACT diagnostic module past its deadline. DEBUG only."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from learning.act_dx import _open_act, expire_open_module


class Command(BaseCommand):
    help = "Expire the current ACT-DX1 module for a user (DEBUG only)."

    def add_arguments(self, parser):
        parser.add_argument("email")

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("expire_act_dx_module only runs when DJANGO_DEBUG=1.")
        User = get_user_model()
        try:
            user = User.objects.get(email=options["email"])
        except User.DoesNotExist as e:
            raise CommandError("No user with that email.") from e
        attempt = _open_act(user)
        if not attempt:
            raise CommandError("No in-progress ACT diagnostic.")
        expire_open_module(attempt)
        self.stdout.write(f"expired module {attempt.current_module} on attempt {attempt.id}")
