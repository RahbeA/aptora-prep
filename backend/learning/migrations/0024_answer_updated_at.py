from django.db import migrations, models


class Migration(migrations.Migration):
    """Additive: Answer.updated_at (auto_now, nullable). Existing rows stay blank; readers fall back to created_at.

    Numbered 0024 because #114 owns 0023. If #114 lands first, point this at 0023_studyprofile_exam_default_act.
    """

    dependencies = [("learning", "0022_attempt_tools")]

    operations = [
        migrations.AddField(model_name="answer", name="updated_at", field=models.DateTimeField(auto_now=True, blank=True, null=True)),
    ]
