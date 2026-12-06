from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0009_act_diagnostic"),
    ]

    operations = [
        migrations.AddField(
            model_name="attempt",
            name="current_module",
            field=models.CharField(blank=True, max_length=8),
        ),
        migrations.AddField(
            model_name="attempt",
            name="module_started_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
