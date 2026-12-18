"""Weekly content feedback: item and lesson stats with review flags (knowledge/feedback.py).

    python manage.py knowledge_item_stats [--days 7] [--out ../content/reports] [--no-csv]

Stores a ContentReport (read by the ops console) and, unless --no-csv, writes item-stats.csv and
lesson-stats.csv into --out (default: content/reports/ next to backend/, when content/ exists). Records a
JobRun ("knowledge_item_stats") like the other scheduled jobs.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from knowledge import feedback

DEFAULT_OUT = Path(settings.BASE_DIR).parent / "content" / "reports"


class Command(BaseCommand):
    help = "Compute the week's item and lesson stats and flag questions and lessons for review."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=feedback.WINDOW_DAYS)
        parser.add_argument("--out", default=None, help="Folder for the CSVs (default: content/reports/)")
        parser.add_argument("--no-csv", action="store_true")
        parser.add_argument("--triggered-by", default="schedule")

    def handle(self, *args, **opts):
        from ops.models import JobRun

        out = None
        if not opts["no_csv"]:
            out = Path(opts["out"]) if opts["out"] else (DEFAULT_OUT if DEFAULT_OUT.parent.is_dir() else None)
        run = JobRun.objects.create(job="knowledge_item_stats", triggered_by=opts["triggered_by"])
        try:
            report = feedback.run(days=opts["days"], out_dir=out)
        except Exception as e:
            JobRun.objects.filter(pk=run.pk).update(ok=False, finished_at=timezone.now(), output=str(e)[:2000])
            raise
        summary = (f"{len(report.items)} questions, {report.flagged_items} flagged; "
                   f"{len(report.lessons)} lessons, {report.flagged_lessons} flagged" + (f"; CSVs in {out}" if out else ""))
        JobRun.objects.filter(pk=run.pk).update(finished_at=timezone.now(), sent=report.flagged_items, output=summary)
        self.stdout.write(summary)
