"""Shared helpers for the SQLite -> Postgres cutover commands (pg_preflight, pg_verify_cutover, pg_check_empty).

The SQLite copy is opened as a second, read-only database alias, so both sides are read through the same
Django models and their values can be compared field by field.
"""
import json
from pathlib import Path

from django.apps import apps
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import CommandError
from django.db import connections
from django.db.migrations.executor import MigrationExecutor
from django.db.models import Max

SOURCE_ALIAS = "cutover_src"

# Not copied: Django recreates them (contenttypes, permissions, migrations) or they are disposable
# (sessions: everyone signs in again; the admin action log).
SKIP_TABLES = {
    "django_migrations",
    "django_session",
    "django_admin_log",
    "django_content_type",
    "auth_permission",
}

# Postgres integer column ranges (SQLite stores any size in any INTEGER column).
INT_RANGES = {
    "SmallIntegerField": (-32768, 32767),
    "IntegerField": (-2147483648, 2147483647),
    "BigIntegerField": (-9223372036854775808, 9223372036854775807),
    "PositiveSmallIntegerField": (0, 32767),
    "PositiveIntegerField": (0, 2147483647),
    "PositiveBigIntegerField": (0, 9223372036854775807),
    "SmallAutoField": (-32768, 32767),
    "AutoField": (-2147483648, 2147483647),
    "BigAutoField": (-9223372036854775808, 9223372036854775807),
}


def open_sqlite(path, alias=SOURCE_ALIAS, read_only=True):
    """Register a SQLite file as a database alias. Read-only by default, so the copy can't be changed."""
    path = Path(path).resolve()
    if not path.is_file():
        raise CommandError(f"SQLite file not found: {path}")
    name = f"file:{path}?mode=ro" if read_only else str(path)
    cfg = connections.configure_settings({"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": name}})
    close(alias)
    connections.settings[alias] = cfg["default"]
    return alias


def close(alias=SOURCE_ALIAS):
    if hasattr(connections._connections, alias):
        connections[alias].close()
        delattr(connections._connections, alias)
    connections.settings.pop(alias, None)


def unapplied_migrations(alias):
    executor = MigrationExecutor(connections[alias])
    plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
    return [f"{m.app_label}.{m.name}" for m, backwards in plan if not backwards]


def copied_models():
    """Every table the cutover copies, as (model, table)."""
    for model in apps.get_models(include_auto_created=True):
        table = model._meta.db_table
        if table not in SKIP_TABLES and model._meta.managed and not model._meta.proxy:
            yield model, table


def _rows(model, alias):
    return model._base_manager.using(alias)


def preflight_problems(alias):
    """Values SQLite accepted that Postgres would reject: broken FKs, NUL bytes, over-long strings,
    bad choices and out-of-range integers."""
    from django.db import models

    problems = []
    for model, table in copied_models():
        qs = _rows(model, alias)
        for f in model._meta.concrete_fields:
            att = f.attname
            if isinstance(f, models.ForeignKey):
                target = f.target_field.attname
                ids = set(qs.exclude(**{att: None}).values_list(att, flat=True))
                if ids:
                    found = set(
                        _rows(f.related_model, alias).filter(**{f"{target}__in": ids}).values_list(target, flat=True)
                    )
                    for value in sorted(ids - found, key=str)[:50]:
                        problems.append(f"{table}.{att}: points at {value!r}, missing from {f.related_model._meta.db_table}")
                continue
            rng = INT_RANGES.get(f.get_internal_type())
            if rng:
                low, high = rng
                bad = qs.exclude(**{f"{att}__gte": low, f"{att}__lte": high}).exclude(**{att: None})
                for pk, val in bad.values_list("pk", att)[:50]:
                    problems.append(f"{table}.{att} pk={pk}: {val} is out of range for Postgres ({low}..{high})")
                continue
            if not isinstance(f, (models.CharField, models.TextField)):
                continue
            choices = {str(k) for k, _ in f.flatchoices} if f.choices else None
            max_len = None if isinstance(f, models.TextField) else f.max_length
            values = qs.exclude(**{att: None}).exclude(**{att: ""}).values_list("pk", att)
            for pk, val in values.iterator(chunk_size=1000):
                if not isinstance(val, str):
                    continue
                if "\x00" in val:
                    problems.append(f"{table}.{att} pk={pk}: NUL byte in text")
                if max_len is not None and len(val) > max_len:
                    problems.append(f"{table}.{att} pk={pk}: length {len(val)} > max_length {max_len}")
                if choices is not None and val not in choices:
                    problems.append(f"{table}.{att} pk={pk}: {val!r} is not a valid choice")
    return problems


def _norm(value):
    return json.dumps(value, sort_keys=True, default=str, ensure_ascii=False)


def _compares_by_value(model):
    """Rows pointing at contenttypes or permissions are re-keyed on load (natural keys), so only count them."""
    return not any(
        f.is_relation and f.related_model in (ContentType, Permission) for f in model._meta.concrete_fields
    )


def compare(model, src, dst):
    """None if both sides hold the same rows, otherwise a one-line reason."""
    a, b = _rows(model, src), _rows(model, dst)
    na, nb = a.count(), b.count()
    if na != nb:
        return f"sqlite={na} postgres={nb}"
    if not _compares_by_value(model):
        return None
    fields = [f.attname for f in model._meta.concrete_fields]
    left = a.order_by("pk").values_list(*fields).iterator(chunk_size=2000)
    right = b.order_by("pk").values_list(*fields).iterator(chunk_size=2000)
    for row_a, row_b in zip(left, right):
        ka, kb = _norm(row_a), _norm(row_b)
        if ka != kb:
            diff = [n for n, x, y in zip(fields, row_a, row_b) if _norm(x) != _norm(y)]
            return f"row pk={row_a[0]!r} differs in {', '.join(diff)}"
    return None


def sqlite_tables_without_model(alias):
    """Non-empty SQLite tables no model accounts for (a removed app, a hand-made table)."""
    known = {table for _, table in copied_models()} | SKIP_TABLES
    out = []
    with connections[alias].cursor() as cursor:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        for (name,) in cursor.fetchall():
            if name in known:
                continue
            cursor.execute(f'SELECT COUNT(*) FROM "{name}"')
            n = cursor.fetchone()[0]
            if n:
                out.append((name, n))
    return out


def sequence_problems(alias="default", app_labels=None):
    """Postgres only: every serial/identity sequence must hand out an id above the current MAX(pk)."""
    conn = connections[alias]
    problems = []
    with conn.cursor() as cursor:
        for model, table in copied_models():
            if app_labels and model._meta.app_label not in app_labels:
                continue
            pk = model._meta.pk
            if pk.get_internal_type() not in ("AutoField", "BigAutoField", "SmallAutoField"):
                continue
            cursor.execute("SELECT pg_get_serial_sequence(%s, %s)", [conn.ops.quote_name(table), pk.column])
            seq = cursor.fetchone()[0]
            if not seq:
                continue
            cursor.execute(f"SELECT last_value, is_called FROM {seq}")
            last, called = cursor.fetchone()
            nxt = last + 1 if called else last
            top = _rows(model, alias).aggregate(m=Max("pk"))["m"] or 0
            if nxt <= top:
                problems.append(f"{table}: next id would be {nxt} but MAX(id) is {top}")
    return problems


def user_tables(alias="default"):
    conn = connections[alias]
    with conn.cursor() as cursor:
        return sorted(conn.introspection.table_names(cursor))
