"""Write every waitlist signup to a CSV, exactly as the admin's "Export selected signups as CSV" does
(same columns, same formula guard), so the file re-imports with "Import signups from CSV".

    python manage.py export_waitlist_csv waitlist.csv

The cutover runs it against the SQLite snapshot and again against Postgres: the two files must be identical.
"""
from django.core.management.base import BaseCommand

from waitlist.admin import export_csv
from waitlist.models import WaitlistSignup


class Command(BaseCommand):
    help = "Export all waitlist signups with the admin's CSV format."

    def add_arguments(self, parser):
        parser.add_argument("outfile")

    def handle(self, *args, **opts):
        rows = WaitlistSignup.objects.order_by("created_at", "id")
        response = export_csv(None, None, rows)
        with open(opts["outfile"], "wb") as f:
            f.write(response.content)
        self.stdout.write(f"Wrote {rows.count()} signup(s) to {opts['outfile']}.")
