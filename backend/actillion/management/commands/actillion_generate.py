"""Fill the Actillion calendar. Run weekly: python manage.py actillion_generate --days 21"""

import datetime as dt

from django.core.management.base import BaseCommand, CommandError

from actillion import content, drafts
from actillion.daily import et_date


class Command(BaseCommand):
    help = "Schedule the next N days of puzzles and draft English/Science prompts when the approved pool is low."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=21)
        parser.add_argument("--start", help="first date (YYYY-MM-DD), default today in ET")
        parser.add_argument("--max-drafts", type=int, default=12, help="cap on Claude drafts per run")
        parser.add_argument("--no-drafts", action="store_true", help="don't call Claude, only schedule")

    def handle(self, *args, **opts):
        if opts["days"] < 1 or opts["days"] > 366:
            raise CommandError("--days has to be 1 to 366")
        start = dt.date.fromisoformat(opts["start"]) if opts["start"] else et_date()
        log = self.stdout.write

        self._draft(start, opts, log)

        log(f"Scheduling {opts['days']} day(s) from {start}:")
        made = content.fill_calendar(start, opts["days"], log=log)
        ahead = content.days_scheduled_ahead(et_date())
        log(self.style.SUCCESS(f"Scheduled {len(made)} new day(s). {ahead} day(s) ready from today."))
        if ahead < content.AHEAD_WARN_DAYS:
            log(self.style.WARNING(f"Fewer than {content.AHEAD_WARN_DAYS} days are scheduled from today."))

    def _draft(self, start, opts, log):
        need = content.set_pool_need(start, opts["days"])
        if not any(need.values()):
            log("English/Science pool is big enough. No drafts needed.")
            return
        log(f"Approved pool is short: English {need['English']}, Science {need['Science']}.")
        if opts["no_drafts"]:
            log("--no-drafts: skipping Claude.")
            return
        if not drafts.available():
            log(self.style.WARNING(
                "WARNING: ANTHROPIC_API_KEY is not set, so no English/Science drafts were made. "
                "Math templates will fill any slot without an approved prompt."
            ))
            return
        budget = opts["max_drafts"]
        client = drafts.make_client()
        for section in ("English", "Science"):
            count = min(need[section], budget, 6)
            if count <= 0:
                continue
            log(f"Drafting {count} {section} prompt(s) with Claude:")
            try:
                saved, rejected = drafts.draft_section(section, count, client=client, log=log)
            except Exception as e:  # an API outage must not stop the calendar from filling
                log(self.style.WARNING(f"  Claude drafting failed: {e}"))
                continue
            budget -= saved + rejected
            log(f"  {saved} saved as drafts for review, {rejected} rejected by the checks.")
        log("Drafts go live only after someone approves them in the admin (Actillion > Prompts).")
