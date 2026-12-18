from django.db import migrations, models


class Migration(migrations.Migration):
    """Additive: Answer.updated_at (auto_now, nullable). Existing rows stay blank; readers fall back to created_at.

    After 0023 (#114).
    """

    dependencies = [("learning", "0023_studyprofile_exam_default_act")]

    operations = [
        migrations.AddField(model_name="answer", name="updated_at", field=models.DateTimeField(auto_now=True, blank=True, null=True)),
    ]
