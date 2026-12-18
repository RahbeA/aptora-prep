from django.db import migrations, models


class Migration(migrations.Migration):
    """Additive: two defaulted columns on Attempt. Existing sittings keep standard time and no tools."""

    dependencies = [("learning", "0017_course_map_contract")]

    operations = [
        migrations.AddField(model_name="attempt", name="extended_time", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="attempt", name="tools", field=models.JSONField(blank=True, default=dict)),
    ]
