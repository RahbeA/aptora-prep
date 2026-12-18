from django.db import migrations


def backfill(apps, schema_editor):
    """Profiles saved before presets have a test_date but no preset. Mark them national so the date is rechecked
    against the national calendar when the exam or lead changes, like any newly saved national date.
    Only dates on a national calendar are marked; any other saved date is left with a blank preset."""
    StudyProfile = apps.get_model("learning", "StudyProfile")
    from learning.content.test_dates import TEST_DATES

    national = {d for days in TEST_DATES.values() for d in days}
    StudyProfile.objects.filter(test_preset="", test_date__in=national).update(test_preset="national")


class Migration(migrations.Migration):
    dependencies = [
        ("learning", "0020_studyprofile_presets"),
    ]

    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
