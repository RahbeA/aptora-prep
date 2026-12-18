"""Rebuild knowledge from scratch: for each student, clear SkillKnowledge and the AppliedAnswer ledger and
replay every answer and applied game event in time order (knowledge.services.rebuild_user).

    python manage.py knowledge_backfill --dry-run          # counts only, writes nothing
    python manage.py knowledge_backfill --yes              # every student (profile role "student") with evidence
    python manage.py knowledge_backfill --yes --user 12 --user 40

Run after a BKT parameter or content-mapping change. Deterministic: running it twice gives the same result.
Each student is rebuilt in their own transaction, so other students' answers keep working while it runs. The
student's row is locked during their own rebuild, so that student's knowledge writes (answers, game rounds)
wait until it finishes, usually well under a second. Only accounts whose profile role is "student" are rebuilt.
Records a JobRun ("knowledge_backfill").
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from knowledge import services
from knowledge.models import SkillEvent, SkillKnowledge


class Command(BaseCommand):
    help = ("Clear and rebuild every student's knowledge (profile role \"student\" only) from their answers and game "
            "events, in time order. Each student's row is locked during their rebuild, which pauses that student's "
            "knowledge writes (answers, game rounds) until it finishes; other students are not affected.")

    def add_arguments(self, parser):
        parser.add_argument("--user", type=int, action="append", dest="users", help="Only this user id (repeatable)")
        parser.add_argument("--dry-run", action="store_true", help="Report what would be replayed; write nothing")
        parser.add_argument("--yes", action="store_true", help="Confirm: this replaces stored knowledge")
        parser.add_argument("--triggered-by", default="manual")

    def handle(self, *args, **opts):
        from learning.models import Answer
        from ops.models import JobRun

        if not opts["dry_run"] and not opts["yes"]:
            raise CommandError("This clears and rebuilds stored knowledge. Pass --yes to run it, or --dry-run to preview.")
        User = get_user_model()
        if opts["users"]:
            ids = sorted(set(opts["users"]))
            missing = set(ids) - set(User.objects.filter(pk__in=ids).values_list("pk", flat=True))
            if missing:
                raise CommandError(f"No such user: {', '.join(map(str, sorted(missing)))}")
            others = set(ids) - set(User.objects.filter(pk__in=ids, profile__role="student").values_list("pk", flat=True))
            if others:
                raise CommandError(f"Not a student account: {', '.join(map(str, sorted(others)))}")
        else:
            ids = sorted(set(Answer.objects.values_list("user_id", flat=True).distinct())
                         | set(SkillEvent.objects.values_list("user_id", flat=True).distinct())
                         | set(SkillKnowledge.objects.values_list("user_id", flat=True).distinct()))
            ids = sorted(set(User.objects.filter(pk__in=ids, profile__role="student").values_list("pk", flat=True)))
        run = None if opts["dry_run"] else JobRun.objects.create(job="knowledge_backfill", triggered_by=opts["triggered_by"])
        totals = {"answers": 0, "events": 0, "skills": 0}
        try:
            for user in User.objects.filter(pk__in=ids).order_by("pk").iterator():
                for k, v in services.rebuild_user(user, dry_run=opts["dry_run"]).items():
                    totals[k] += v
        except Exception as e:
            if run:
                JobRun.objects.filter(pk=run.pk).update(ok=False, finished_at=timezone.now(), output=str(e)[:2000])
            raise
        summary = (f"{'Would replay' if opts['dry_run'] else 'Replayed'} {totals['answers']} answers and "
                   f"{totals['events']} game events for {len(ids)} students ({totals['skills']} skill rows).")
        if run:
            JobRun.objects.filter(pk=run.pk).update(finished_at=timezone.now(), sent=len(ids), output=summary)
        self.stdout.write(summary)
