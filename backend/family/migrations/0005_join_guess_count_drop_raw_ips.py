from django.db import migrations


def drop_raw_ips(apps, schema_editor):
    # Guess counts keyed by a raw IP ("ip:<address>"). New rows use a keyed hash; these are only counters, so
    # dropping them just restarts those windows.
    apps.get_model("family", "JoinGuessCount").objects.filter(key__startswith="ip:").delete()


class Migration(migrations.Migration):
    dependencies = [("family", "0004_parentlink_one_active_per_pair")]

    operations = [migrations.RunPython(drop_raw_ips, migrations.RunPython.noop)]
