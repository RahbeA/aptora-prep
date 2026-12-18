"""F6: composite indexes on hot per-user tables and one diagnostic Answer per (user, attempt, question).

Non-atomic so Postgres can build the indexes CONCURRENTLY (no write lock). The dedupe step runs first, in its
own transaction, and keeps the newest row of each duplicate group.
"""
from django.db import migrations, models, transaction

from config.migration_ops import AddIndexConcurrently, AddUniqueConstraintConcurrently


def dedupe_diagnostic_answers(apps, schema_editor):
    """Keep the latest diagnostic Answer (newest created_at, then highest id) per (user, attempt, question)."""
    Answer = apps.get_model("learning", "Answer")
    rows = Answer.objects.using(schema_editor.connection.alias if schema_editor else "default")
    rows = rows.filter(source="diagnostic", attempt__isnull=False)
    with transaction.atomic(using=rows.db):
        dupes = (
            rows.values("user_id", "attempt_id", "question_id")
            .annotate(n=models.Count("id"))
            .filter(n__gt=1)
        )
        doomed = []
        for g in dupes.iterator():
            ids = list(
                rows.filter(user_id=g["user_id"], attempt_id=g["attempt_id"], question_id=g["question_id"])
                .order_by("-created_at", "-id")
                .values_list("id", flat=True)
            )
            doomed.extend(ids[1:])
        for i in range(0, len(doomed), 1000):
            Answer.objects.using(rows.db).filter(id__in=doomed[i : i + 1000]).delete()


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ("learning", "0017_course_map_contract"),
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
        AddIndexConcurrently(
            model_name="gameround",
            index=models.Index(fields=["user", "game"], name="gameround_user_game_idx"),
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
