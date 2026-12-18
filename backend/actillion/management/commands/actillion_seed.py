"""Local dev and e2e only: schedule the sample puzzle (docs/actillion/sample-puzzle.json) on real dates.

    python manage.py actillion_seed            # today (ET), if nothing is scheduled
    python manage.py actillion_seed --days 3   # today and the next 2 days

It reuses the sample prompts if they already exist. Production content comes from actillion_generate.
"""
import datetime as dt
import json

from django.core.management.base import BaseCommand
from django.db import transaction

from actillion import daily
from actillion.loader import FIXTURE, create_prompt, schedule
from actillion.models import Prompt, Puzzle


class Command(BaseCommand):
    help = "Schedule the sample Actillion puzzle on today's date (local dev and e2e tests)."

    def add_arguments(self, parser):
        parser.add_argument("--date", help="first ET date, YYYY-MM-DD (default: today)")
        parser.add_argument("--days", type=int, default=1)

    @transaction.atomic
    def handle(self, *args, **opts):
        data = json.loads(FIXTURE.read_text())
        rows = sorted(data["prompts"], key=lambda p: p["order"])
        prompts = []
        for p in rows:
            found = Prompt.objects.filter(text=p["text"], section=p["section"]).first()
            prompts.append(found or create_prompt(p, created_by="actillion_seed"))
        start = dt.date.fromisoformat(opts["date"]) if opts["date"] else daily.et_date()
        for i in range(opts["days"]):
            day = start + dt.timedelta(days=i)
            if Puzzle.objects.filter(date=day).exists():
                self.stdout.write(f"{day}: already scheduled, skipped")
                continue
            puzzle = schedule(prompts, day, daily.number_for(day))
            self.stdout.write(self.style.SUCCESS(f"{day}: scheduled Actillion #{puzzle.number} from the sample puzzle"))
