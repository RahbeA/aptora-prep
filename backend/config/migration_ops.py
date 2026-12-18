"""Migration operations that build indexes without locking writes on Postgres.

Use them only in migrations with `atomic = False`: CREATE INDEX CONCURRENTLY can't run in a transaction.
On SQLite (local dev, the cutover's migrated copy) they fall back to the plain operation.
"""
from django.contrib.postgres.operations import AddIndexConcurrently as _PgAddIndexConcurrently
from django.db import migrations, models


def _postgres(schema_editor):
    return schema_editor.connection.vendor == "postgresql"


class AddIndexConcurrently(_PgAddIndexConcurrently):
    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        if _postgres(schema_editor):
            return super().database_forwards(app_label, schema_editor, from_state, to_state)
        return migrations.AddIndex.database_forwards(self, app_label, schema_editor, from_state, to_state)

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        if _postgres(schema_editor):
            return super().database_backwards(app_label, schema_editor, from_state, to_state)
        return migrations.AddIndex.database_backwards(self, app_label, schema_editor, from_state, to_state)


class AddUniqueConstraintConcurrently(migrations.AddConstraint):
    """A conditional UniqueConstraint (Postgres builds it as a partial unique index), created CONCURRENTLY."""

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        if not self.allow_migrate_model(schema_editor.connection.alias, model):
            return
        c = self.constraint
        if not (_postgres(schema_editor) and isinstance(c, models.UniqueConstraint) and c.condition is not None):
            return super().database_forwards(app_label, schema_editor, from_state, to_state)
        sql = str(c.create_sql(model, schema_editor))
        assert sql.startswith("CREATE UNIQUE INDEX "), sql
        schema_editor.execute(sql.replace("CREATE UNIQUE INDEX ", "CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS ", 1))

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.model_name)
        if _postgres(schema_editor) and self.constraint.condition is not None:
            schema_editor.execute(f"DROP INDEX CONCURRENTLY IF EXISTS {schema_editor.quote_name(self.constraint.name)}")
            return
        super().database_backwards(app_label, schema_editor, from_state, to_state)


class RunSQLOnPostgres(migrations.RunSQL):
    """Raw SQL that only runs on Postgres (no state change), e.g. indexes on Django's own auth_user table."""

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        if _postgres(schema_editor):
            super().database_forwards(app_label, schema_editor, from_state, to_state)

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        if _postgres(schema_editor):
            super().database_backwards(app_label, schema_editor, from_state, to_state)
