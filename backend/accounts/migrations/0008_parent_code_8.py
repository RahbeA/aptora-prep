from django.db import migrations, models


def clear_short_codes(apps, schema_editor):
    """Codes are now 8 characters. Old 6-character codes are cleared; each parent gets a new code the next
    time they open settings. Old invite links stop working, which is the same as making a new code."""
    apps.get_model("accounts", "Profile").objects.exclude(parent_code=None).update(parent_code=None)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0007_parent_code")]

    operations = [
        migrations.AlterField(
            model_name="profile",
            name="parent_code",
            field=models.CharField(blank=True, max_length=8, null=True, unique=True),
        ),
        migrations.RunPython(clear_short_codes, migrations.RunPython.noop),
    ]
