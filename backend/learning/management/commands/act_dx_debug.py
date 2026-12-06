"""DEBUG-only helpers for ACT-DX1 Playwright runs."""
import json

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from learning.act_dx import _open_act, _questions, active_dx, expire_open_module, _module


class Command(BaseCommand):
    help = "DEBUG helpers: answers | expire"

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["answers", "expire"])
        parser.add_argument("email")

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("act_dx_debug only runs when DJANGO_DEBUG=1.")
        User = get_user_model()
        try:
            user = User.objects.get(email=options["email"])
        except User.DoesNotExist as e:
            raise CommandError("No user with that email.") from e
        attempt = _open_act(user)
        if not attempt:
            raise CommandError("No in-progress ACT diagnostic.")
        if options["action"] == "expire":
            expire_open_module(attempt)
            self.stdout.write(json.dumps({"ok": True, "module": attempt.current_module}))
            return
        if not attempt.current_module:
            self.stdout.write(json.dumps({"module": "", "questions": []}))
            return
        module = _module(active_dx(), attempt.current_module)
        rows = [
            {"id": q.id, "num": q.num, "origin": q.origin, "answer": q.answer, "n_choices": len(q.choices)}
            for q in _questions(module)
        ]
        self.stdout.write(json.dumps({"module": module.code, "questions": rows}))
