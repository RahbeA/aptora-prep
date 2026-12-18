"""F6: composite indexes on hot per-user tables and one diagnostic Answer per (user, attempt, question).

Non-atomic so Postgres can build the indexes CONCURRENTLY (no write lock). Every step can be re-run after a
failure: indexes are created IF NOT EXISTS, and an INVALID leftover from a failed build is dropped first.
The dedupe step runs first, in its own transaction, and keeps the newest row of each duplicate group.
"""
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models, transaction

from config.migration_ops import (
    AddIndexConcurrently,
    AddUniqueConstraintConcurrently,
    create_index_concurrently,
    drop_index_concurrently,
)


def dedupe_diagnostic_answers(apps, schema_editor):
    """Keep the latest diagnostic Answer (newest created_at, then highest id) per (user, attempt, question).

    If a removed duplicate was already applied to the knowledge model (knowledge.AppliedAnswer) and the kept row
    wasn't, the ledger row moves to the kept answer, so that evidence isn't counted again later."""
    Answer = apps.get_model("learning", "Answer")
    try:
        Applied = apps.get_model("knowledge", "AppliedAnswer")
    except LookupError:
        Applied = None
    db = schema_editor.connection.alias if schema_editor else "default"
    rows = Answer.objects.using(db).filter(source="diagnostic", attempt__isnull=False)
    with transaction.atomic(using=db):
        dupes = rows.values("user_id", "attempt_id", "question_id").annotate(n=models.Count("id")).filter(n__gt=1)
        doomed = []
        for g in dupes.iterator():
            ids = list(
                rows.filter(user_id=g["user_id"], attempt_id=g["attempt_id"], question_id=g["question_id"])
                .order_by("-created_at", "-id")
                .values_list("id", flat=True)
            )
            keep, drop = ids[0], ids[1:]
            if Applied is not None and not Applied.objects.using(db).filter(answer_id=keep).exists():
                moved = Applied.objects.using(db).filter(answer_id__in=drop).order_by("applied_at", "id").first()
                if moved:
                    Applied.objects.using(db).filter(pk=moved.pk).update(answer_id=keep)
            doomed.extend(drop)
        for i in range(0, len(doomed), 1000):
            Answer.objects.using(db).filter(id__in=doomed[i : i + 1000]).delete()


def _user_fk_index(apps, schema_editor):
    Answer = apps.get_model("learning", "Answer")
    return schema_editor._create_index_name(Answer._meta.db_table, ["user_id"], suffix="")


def drop_answer_user_fk_index(apps, schema_editor):
    """The single-column user_id index is redundant on Postgres: both composite indexes above start with user_id.
    SQLite (local dev only) keeps it: harmless, and SQLite rebuilds the table on any later change to the field."""
    if schema_editor.connection.vendor == "postgresql":
        drop_index_concurrently(schema_editor, _user_fk_index(apps, schema_editor))


def restore_answer_user_fk_index(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        name = _user_fk_index(apps, schema_editor)
        create_index_concurrently(schema_editor, name, f'CREATE INDEX "{name}" ON "learning_answer" ("user_id")')


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ("learning", "0017_course_map_contract"),
        ("knowledge", "0002_applied_answer_and_param_checks"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(dedupe_diagnostic_answers, migrations.RunPython.noop),
        AddUniqueConstraintConcurrently(
            model_name="answer",
            constraint=models.UniqueConstraint(
                fields=("user", "attempt", "question"),
                condition=models.Q(source="diagnostic", attempt__isnull=False),
                name="one_dx_answer_per_question",
            ),
        ),
        AddIndexConcurrently(
            model_name="answer",
            index=models.Index(fields=["user", "created_at"], name="answer_user_created_idx"),
        ),
        AddIndexConcurrently(
            model_name="answer",
            index=models.Index(fields=["user", "question"], name="answer_user_question_idx"),
        ),
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AlterField(
                    model_name="answer",
                    name="user",
                    field=models.ForeignKey(
                        db_index=False,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="answer_log",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            database_operations=[migrations.RunPython(drop_answer_user_fk_index, restore_answer_user_fk_index)],
        ),
        AddIndexConcurrently(
            model_name="gameround",
            index=models.Index(fields=["user", "game"], name="gameround_user_game_idx"),
        ),
        AddIndexConcurrently(
            model_name="gameround",
            index=models.Index(fields=["user", "created_at"], name="gameround_user_created_idx"),
        ),
        AddIndexConcurrently(
            model_name="practicesession",
            index=models.Index(fields=["user", "mode", "started_at"], name="practice_user_mode_start_idx"),
        ),
        AddIndexConcurrently(
            model_name="attempt",
            index=models.Index(fields=["user", "kind", "status"], name="attempt_user_kind_status_idx"),
        ),
    ]
