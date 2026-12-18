"""Delete analytics events older than N days. Idempotent: safe to run from a daily cron.

    python manage.py purge_events --days 180
"""
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from analytics.models import Event

BATCH = 5000


class Command(BaseCommand):
    help = "Delete analytics events older than --days (default 180), in batches."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=180)
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        days = opts["days"]
        if days < 30:
            raise CommandError("--days must be at least 30.")
        cutoff = timezone.now() - timedelta(days=days)
        old = Event.objects.filter(created_at__lt=cutoff)
        if opts["dry_run"]:
            self.stdout.write(f"Would delete {old.count()} event(s) older than {cutoff:%Y-%m-%d}.")
            return
        total = 0
        while True:  # batches keep each delete (and its lock) short on a big table
            ids = list(old.order_by("id").values_list("id", flat=True)[:BATCH])
            if not ids:
                break
            total += Event.objects.filter(id__in=ids).delete()[0]
        self.stdout.write(f"Deleted {total} event(s) older than {cutoff:%Y-%m-%d}.")
