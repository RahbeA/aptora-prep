from django.db import migrations, models


class Migration(migrations.Migration):
    """Additive: two defaulted columns on Attempt. Existing sittings keep standard time and no tools."""

    dependencies = [("learning", "0019_lesson_and_deck_status")]  # after S1 (#41) lands: 0020_studyprofile_presets

    operations = [
        migrations.AddField(model_name="attempt", name="extended_time", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="attempt", name="tools", field=models.JSONField(blank=True, default=dict)),
    ]
