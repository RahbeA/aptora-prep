"""Turn plan v1 on for everyone: insert the `plan_v1` ops flag enabled at 100%, or enable an existing row and
roll it out to 100%. Nothing else is touched, and reversing leaves the row as it is (switch it off in the ops
console instead). This changes behaviour on deploy: the home hub's "Today's plan" comes from plan v1."""
from django.db import migrations

KEY = "plan_v1"
DESCRIPTION = "Plan v1: the home hub's Today's plan fills the daily goal from the knowledge recommender."


def enable(apps, schema_editor):
    FeatureFlag = apps.get_model("ops", "FeatureFlag")
    row, created = FeatureFlag.objects.get_or_create(
        key=KEY, defaults={"enabled": True, "rollout": 100, "description": DESCRIPTION})
    if not created and (not row.enabled or row.rollout < 100):
        row.enabled, row.rollout = True, 100
        row.save(update_fields=["enabled", "rollout", "updated_at"])


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0005_skill_event_choices"),
        ("ops", "0001_initial"),
    ]

    operations = [migrations.RunPython(enable, migrations.RunPython.noop)]
