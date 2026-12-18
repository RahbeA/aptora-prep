"""Flag the first 100 waitlist signups as Founding 100 (also runs on every signup and import)."""
from django.core.management.base import BaseCommand

from waitlist.founding import assign


class Command(BaseCommand):
    help = "Flag the earliest waitlist signups as Founding 100, up to 100 in total. Never removes a flag."

    def handle(self, *args, **options):
        self.stdout.write(f"Newly flagged: {assign()}")
