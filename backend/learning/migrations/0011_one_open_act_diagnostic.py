from django.db import migrations, models


def drop_extra_open_act_diagnostics(apps, schema_editor):
    Attempt = apps.get_model("learning", "Attempt")
    extras = []
    seen = set()
    qs = Attempt.objects.filter(kind="diagnostic", exam="act", status="in_progress")
    ranked = sorted(qs, key=lambda a: (a.user_id, -len(a.served_modules or []), -a.id))
    for row in ranked:
        if row.user_id in seen:
            extras.append(row.pk)
        else:
            seen.add(row.user_id)
    if extras:
        Attempt.objects.filter(pk__in=extras).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0010_attempt_module_clock"),
    ]

    operations = [
        migrations.RunPython(drop_extra_open_act_diagnostics, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="attempt",
            constraint=models.UniqueConstraint(
                condition=models.Q(("exam", "act"), ("kind", "diagnostic"), ("status", "in_progress")),
                fields=("user",),
                name="one_open_act_diagnostic_per_user",
            ),
        ),
    ]
