"""Report SQLite rows that Postgres would reject, before any export."""
from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, models


SKIP_APPS = {"contenttypes", "sessions", "admin", "auth"}
# auth.User is production data; permissions/groups are recreated by migrate.
INCLUDE_AUTH_MODELS = {"User"}


def iter_models():
    for model in apps.get_models():
        label = model._meta.app_label
        if label == "auth" and model.__name__ in INCLUDE_AUTH_MODELS:
            yield model
        elif label in SKIP_APPS:
            continue
        else:
            yield model


def manager(model):
    return getattr(model, "all_objects", model._base_manager)


class Command(BaseCommand):
    help = "Check the current database for values Postgres would reject."

    def handle(self, *args, **opts):
        if connection.vendor != "sqlite":
            raise CommandError(f"pg_preflight reads a SQLite copy (got {connection.vendor}).")
        problems = []
        for model in iter_models():
            qs = manager(model)
            table = model._meta.db_table
            fields = [f for f in model._meta.concrete_fields if not f.auto_created or f.primary_key]
            for f in fields:
                att = f.attname
                if isinstance(f, models.ForeignKey):
                    ids = set(qs.exclude(**{att: None}).values_list(att, flat=True))
                    if not ids:
                        continue
                    related = getattr(f.related_model, "all_objects", f.related_model._base_manager)
                    existing = set(related.filter(pk__in=ids).values_list("pk", flat=True))
                    missing = ids - existing
                    for pk in sorted(missing)[:50]:
                        problems.append(f"{table}.{att}: FK {pk} is missing on {f.related_model._meta.db_table}")
                    continue
                if not isinstance(f, (models.CharField, models.TextField)):
                    continue
                values = qs.exclude(**{f.name: None}).exclude(**{f.name: ""}).values_list("pk", f.name)
                choices = set(dict(f.choices)) if f.choices else None
                max_len = getattr(f, "max_length", None) if not isinstance(f, models.TextField) else None
                for pk, val in values.iterator(chunk_size=500):
                    if not isinstance(val, str):
                        continue
                    if "\x00" in val:
                        problems.append(f"{table}.{f.name} pk={pk}: NUL byte in text")
                    if max_len is not None and len(val) > max_len:
                        problems.append(f"{table}.{f.name} pk={pk}: length {len(val)} > max_length {max_len}")
                    if choices is not None and val not in choices:
                        problems.append(f"{table}.{f.name} pk={pk}: {val!r} is not a valid choice")
        if problems:
            for line in problems:
                self.stderr.write(line)
            raise CommandError(f"Preflight failed: {len(problems)} problem(s). Fix them before exporting.")
        self.stdout.write("Preflight OK: no over-length strings, bad choices, NUL bytes, or broken FKs.")
