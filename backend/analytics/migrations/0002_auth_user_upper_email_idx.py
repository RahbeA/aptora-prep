"""F6: case-insensitive lookups on auth_user.

Django compiles `email__iexact` / `username__iexact` on Postgres to `UPPER("col"::text) = UPPER(%s)`, so the
indexes are on UPPER(...) (a lower() index would never be used). auth_user belongs to Django, so these are raw
SQL with no model state. Postgres only; SQLite skips them.

It lives in Lane 1's `analytics` app, not `accounts`, so it can't collide with the accounts migrations that
open PRs (#28, #31) are adding. It only depends on Django's auth app.
"""
from django.db import migrations

from config.migration_ops import RunSQLOnPostgres


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ("analytics", "0001_event"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        RunSQLOnPostgres(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS auth_user_email_upper_idx ON auth_user (UPPER(email));",
            "DROP INDEX CONCURRENTLY IF EXISTS auth_user_email_upper_idx;",
        ),
        RunSQLOnPostgres(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS auth_user_username_upper_idx ON auth_user (UPPER(username));",
            "DROP INDEX CONCURRENTLY IF EXISTS auth_user_username_upper_idx;",
        ),
    ]
