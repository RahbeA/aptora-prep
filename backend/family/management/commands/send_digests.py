"""Scheduled emails. Run once a day (for example at 6 PM Eastern on a Railway cron service):

    python manage.py send_digests

- Sundays: weekly reports to parents who want them, and the weekly email to students who turned it on.
- The 1st of each month: last month's report to parents who want it.
- Every day: "hasn't studied in 2 days" alerts for parents who turned them on.
Each email is logged in DigestLog, so running the command twice in a day sends nothing new. An email that
doesn't go out releases its DigestLog row, so the next run tries again. With email switched off in the ops
console, the run claims nothing and says so.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import IntegrityError, transaction
from django.utils import timezone

from accounts import prefs
from accounts.models import Notification
from accounts.notify import notify
from family import data
from family.emails import parent_name, send_report, send_streak_broken, send_student_weekly
from family.models import DigestLog, ParentLink
from learning.models import DailyActivity, StudyProfile


def claim_once(user, kind, period):
    """True the first time (user, kind, period) is claimed."""
    try:
        with transaction.atomic():
            DigestLog.objects.create(user=user, kind=kind, period=period)
        return True
    except IntegrityError:
        return False


class Command(BaseCommand):
    help = "Send weekly and monthly parent reports, student weekly emails and streak alerts that are due today."

    def add_arguments(self, parser):
        parser.add_argument("--date", help="Pretend today is YYYY-MM-DD (for testing).")
        parser.add_argument("--dry-run", action="store_true", help="Count what would be sent without sending or logging it.")
        parser.add_argument("--triggered-by", default="schedule", help="Who started the run (shown in the admin console).")

    def handle(self, *args, **opts):
        from ops.audit import record
        from ops.models import JobRun

        from ops.models import config

        dry = bool(opts.get("dry_run"))
        run = JobRun.objects.create(job="send_digests", dry_run=dry, triggered_by=opts.get("triggered_by") or "schedule")
        if not dry and not config().email_enabled:
            # Claiming now would mark these emails as sent and lose them for good. Leave them for a later run.
            run.sent, run.finished_at, run.output = 0, timezone.now(), "Email is off (ops console), so nothing was sent or claimed."
            run.save()
            self.stdout.write("Email is off: sent 0 email(s), claimed nothing.")
            return
        lines = []
        try:
            sent = self.run(opts, dry, lines)
        except Exception as e:
            run.ok, run.finished_at, run.output = False, timezone.now(), f"{type(e).__name__}: {e}"
            run.save()
            raise
        run.sent, run.finished_at = sent, timezone.now()
        run.output = "\n".join(lines) or "Nothing was due."
        run.save()
        record(None, "system.digest_run", "job", run.id, "send_digests", actor_type="system", actor_label="system",
               after={"sent": sent, "dry_run": dry, "by": run.triggered_by})
        self.stdout.write(f"{'Would send' if dry else 'Sent'} {sent} email(s).")

    def run(self, opts, dry, lines):
        today = date.fromisoformat(opts["date"]) if opts.get("date") else timezone.localdate()
        sent = 0

        def claim(user, kind, period):  # noqa: F811
            if dry:
                return not DigestLog.objects.filter(user=user, kind=kind, period=period).exists()
            return claim_once(user, kind, period)

        def deliver(fn, *args, what="", claimed=None):
            lines.append(what)
            if dry:
                return True
            ok = fn(*args)
            if not ok and claimed:  # not sent: release the claim so the next run retries it
                DigestLog.objects.filter(user=claimed[0], kind=claimed[1], period=claimed[2]).delete()
                lines[-1] += " (not sent, will retry)"
            return ok

        links = list(ParentLink.objects.filter(status=ParentLink.Status.ACTIVE).select_related("parent", "student"))

        if today.weekday() == 6:  # Sunday: the week that ends today
            week = data.monday(today).isoformat()
            for link in links:
                if prefs.get(link.parent, "n_weekly") and claim(link.parent, f"weekly:{link.id}", week):
                    text = data.plain_report(link, "weekly", week, today)
                    if text and deliver(send_report, link.parent, link.student, "weekly", text, what=f"weekly report → {link.parent.email}",
                                        claimed=(link.parent, f"weekly:{link.id}", week)):
                        sent += 1
                        if not dry:
                                notify(link.student, f"summary:{link.id}:{week}", Notification.Category.ACCOUNT,
                                   f"Weekly summary sent to {parent_name(link.parent)}",
                                   "They see only what you share. You control this in Settings.", "/app/settings#parent", "users")
            for sp in StudyProfile.objects.filter(onboarded=True).select_related("user"):
                user = sp.user
                if prefs.get(user, "n_weekly") and claim(user, "student-weekly", week):
                    s = data.period_stats(user, data.monday(today), today)
                    text = (f"This week: {data.hm(s['seconds'])} of study on {data.plural(s['days'], 'day')}, "
                            f"{data.plural(s['lessons'], 'lesson')} finished and {data.plural(s['questions'], 'question')} answered"
                            + (f" ({s['correct_pct']}% correct)." if s["questions"] else "."))
                    sent += bool(deliver(send_student_weekly, user, text, what=f"student weekly → {user.email}",
                                         claimed=(user, "student-weekly", week)))

        if today.day == 1:  # last month's report
            start = (today - timedelta(days=1)).replace(day=1)
            for link in links:
                if prefs.get(link.parent, "n_monthly") and claim(link.parent, f"monthly:{link.id}", start.isoformat()):
                    text = data.plain_report(link, "monthly", start.isoformat(), today)
                    if text and deliver(send_report, link.parent, link.student, "monthly", text, what=f"monthly report → {link.parent.email}",
                                        claimed=(link.parent, f"monthly:{link.id}", start.isoformat())):
                        sent += 1

        # Streak alerts: studied before, then nothing yesterday or the day before. Sent once per gap.
        for link in links:
            if not (prefs.get(link.parent, "n_streak_broken") and link.shares("time")):
                continue
            last = (DailyActivity.objects.filter(user=link.student, seconds__gte=60, date__lt=today)
                    .order_by("-date").values_list("date", flat=True).first())
            if last and (today - last).days == 3 and claim(link.parent, f"streak:{link.id}", last.isoformat()):
                sent += bool(deliver(send_streak_broken, link.parent, link.student, what=f"streak alert → {link.parent.email}",
                                     claimed=(link.parent, f"streak:{link.id}", last.isoformat())))
        return sent
