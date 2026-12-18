"""F6: ParentLink is looked up by `email__iexact` (invites for a new account, duplicate invites).
Postgres compiles iexact to UPPER(email), so the index is on UPPER(email). Built CONCURRENTLY on Postgres."""
import django.db.models.functions.text
from django.db import migrations, models

from config.migration_ops import AddIndexConcurrently


class Migration(migrations.Migration):
    atomic = False

    dependencies = [
        ("family", "0001_initial"),
    ]

    operations = [
        AddIndexConcurrently(
            model_name="parentlink",
            index=models.Index(django.db.models.functions.text.Upper("email"), name="parentlink_email_upper_idx"),
        ),
    ]
