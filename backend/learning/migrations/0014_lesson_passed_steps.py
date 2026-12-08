from django.db import migrations, models


def carry_over(apps, schema_editor):
    """The old flag meant "passed the check". Carry it over as every gating step in the lesson being passed."""
    LessonProgress = apps.get_model("learning", "LessonProgress")
    for p in LessonProgress.objects.filter(check_passed=True).select_related("lesson"):
        p.passed_steps = [i for i, s in enumerate(p.lesson.steps or []) if isinstance(s, dict) and s.get("kind") == "check"]
        p.save(update_fields=["passed_steps"])


class Migration(migrations.Migration):
    dependencies = [("learning", "0013_question_kinds_answer_response")]

    operations = [
        migrations.AddField(model_name="lessonprogress", name="passed_steps", field=models.JSONField(blank=True, default=list)),
        migrations.RunPython(carry_over, migrations.RunPython.noop),
        migrations.RemoveField(model_name="lessonprogress", name="check_passed"),
    ]
