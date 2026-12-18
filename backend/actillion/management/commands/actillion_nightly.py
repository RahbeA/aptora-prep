"""Freeze finished days and learn priors. Safe to run any time; also runs lazily at rollover."""

import datetime as dt

from django.core.management.base import BaseCommand

from actillion import content
from actillion.daily import et_date


class Command(BaseCommand):
    help = "Freeze DailySnapshots for past days, learn priors from them, warn if the calendar is short."

    def add_arguments(self, parser):
        parser.add_argument("--today", help="pretend today is this date (YYYY-MM-DD)")

    def handle(self, *args, **opts):
        today = dt.date.fromisoformat(opts["today"]) if opts["today"] else et_date()
        result = content.nightly(today, log=self.stdout.write)
        self.stdout.write(self.style.SUCCESS(
            f"Froze {result['frozen']} day(s). {result['ahead']} day(s) scheduled from {today}."
        ))
