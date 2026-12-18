from django.db import migrations


def backfill(apps, schema_editor):
    """Profiles saved before presets have a test_date but no preset. Mark them national so the date is rechecked
    against the national calendar when the exam or lead changes, like any newly saved national date."""
    StudyProfile = apps.get_model("learning", "StudyProfile")
    StudyProfile.objects.filter(test_preset="", test_date__isnull=False).update(test_preset="national")


class Migration(migrations.Migration):
    dependencies = [
        ("learning", "0020_studyprofile_presets"),
    ]

    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
