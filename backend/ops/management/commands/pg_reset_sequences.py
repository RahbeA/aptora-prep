"""Set Postgres sequences to MAX(id) so the next insert does not collide."""
from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.core.management.color import no_style
from django.db import connection


class Command(BaseCommand):
    help = "Reset Postgres identity sequences after loaddata."

    def handle(self, *args, **opts):
        if connection.vendor != "postgresql":
            raise CommandError(f"pg_reset_sequences is for Postgres (got {connection.vendor}).")
        sql_list = connection.ops.sequence_reset_sql(no_style(), list(apps.get_models()))
        with connection.cursor() as cursor:
            for sql in sql_list:
                cursor.execute(sql)
        self.stdout.write(f"Reset {len(sql_list)} sequence(s).")
