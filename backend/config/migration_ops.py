"""Migration operations that build indexes without locking writes on Postgres.

Use them only in migrations with `atomic = False`: CREATE INDEX CONCURRENTLY can't run in a transaction.

Every create is retry-safe:
- a failed CONCURRENTLY build leaves an INVALID index behind, which `IF NOT EXISTS` would silently accept (and a
  unique index that is invalid enforces nothing). So an invalid index of the same name is dropped first;
- a valid index of the same name is kept, so a migration that stopped halfway can simply be run again.

On SQLite (local dev, the cutover's migrated copy) they fall back to the plain operations.
"""
from django.db import migrations, models


def _postgres(schema_editor):
    return schema_editor.connection.vendor == "postgresql"


def index_state(schema_editor, name):
    """None if there's no index called `name`, else whether Postgres considers it valid."""
    with schema_editor.connection.cursor() as cur:
        cur.execute(
            "SELECT i.indisvalid FROM pg_class c JOIN pg_index i ON i.indexrelid = c.oid "
            "WHERE c.relname = %s AND pg_table_is_visible(c.oid)",
            [name],
        )
        row = cur.fetchone()
    return None if row is None else row[0]


def create_index_concurrently(schema_editor, name, create_sql):
    """Run `create_sql` (a plain "CREATE [UNIQUE] INDEX name ON ...") concurrently, idempotently."""
    head = "CREATE UNIQUE INDEX " if create_sql.startswith("CREATE UNIQUE INDEX ") else "CREATE INDEX "
    assert create_sql.startswith(head), create_sql
    quoted = schema_editor.quote_name(name)
    if index_state(schema_editor, name) is False:
        schema_editor.execute(f"DROP INDEX CONCURRENTLY IF EXISTS {quoted}")
    schema_editor.execute(create_sql.replace(head, f"{head}CONCURRENTLY IF NOT EXISTS ", 1))
    if index_state(schema_editor, name) is not True:
        raise RuntimeError(f"index {name} is missing or invalid after CREATE INDEX CONCURRENTLY; run the migration again")


def drop_index_concurrently(schema_editor, name):
    schema_editor.execute(f"DROP INDEX CONCURRENTLY IF EXISTS {schema_editor.quote_name(name)}")


class AddIndexConcurrently(migrations.AddIndex):
    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        if not self.allow_migrate_model(schema_editor.connection.alias, model):
            return
        if not _postgres(schema_editor):
            return super().database_forwards(app_label, schema_editor, from_state, to_state)
        create_index_concurrently(schema_editor, self.index.name, str(self.index.create_sql(model, schema_editor)))

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        model = from_state.apps.get_model(app_label, self.model_name)
        if not self.allow_migrate_model(schema_editor.connection.alias, model):
            return
        if not _postgres(schema_editor):
            return super().database_backwards(app_label, schema_editor, from_state, to_state)
        drop_index_concurrently(schema_editor, self.index.name)


class AddUniqueConstraintConcurrently(migrations.AddConstraint):
    """A conditional UniqueConstraint (Postgres builds it as a partial unique index), created CONCURRENTLY."""

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        if not self.allow_migrate_model(schema_editor.connection.alias, model):
            return
        c = self.constraint
        if not (_postgres(schema_editor) and isinstance(c, models.UniqueConstraint) and c.condition is not None):
            return super().database_forwards(app_label, schema_editor, from_state, to_state)
        create_index_concurrently(schema_editor, c.name, str(c.create_sql(model, schema_editor)))

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        if _postgres(schema_editor) and self.constraint.condition is not None:
            return drop_index_concurrently(schema_editor, self.constraint.name)
        super().database_backwards(app_label, schema_editor, from_state, to_state)


class AddRawIndexConcurrently(migrations.RunSQL):
    """An index on a table this project doesn't model (Django's auth_user). Postgres only; no state change."""

    def __init__(self, name, create_sql):
        self.index_name = name
        super().__init__(create_sql, f"DROP INDEX CONCURRENTLY IF EXISTS {name};")

    def deconstruct(self):
        return self.__class__.__name__, [self.index_name, self.sql], {}

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        if _postgres(schema_editor):
            create_index_concurrently(schema_editor, self.index_name, self.sql)

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        if _postgres(schema_editor):
            drop_index_concurrently(schema_editor, self.index_name)
