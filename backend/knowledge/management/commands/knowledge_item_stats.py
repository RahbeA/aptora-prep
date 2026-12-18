"""Weekly content feedback: item and lesson stats with review flags (knowledge/feedback.py).

    python manage.py knowledge_item_stats [--days 7] [--out DIR]

Stores a ContentReport (read by the ops console; the newest 12 are kept) and records a JobRun
("knowledge_item_stats") like the other scheduled jobs. CSVs (item-stats.csv, lesson-stats.csv) are written
only when --out is given, so the scheduled run on Railway writes nothing to disk.
"""
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from knowledge import feedback


class Command(BaseCommand):
    help = ("Compute the week's item and lesson stats and flag questions and lessons for review. Stores a "
            "ContentReport; writes CSVs only with --out.")

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=feedback.WINDOW_DAYS)
        parser.add_argument("--out", default=None, help="Folder to write item-stats.csv and lesson-stats.csv into (off by default)")
        parser.add_argument("--triggered-by", default="schedule")

    def handle(self, *args, **opts):
        from ops.models import JobRun

        out = Path(opts["out"]) if opts["out"] else None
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
