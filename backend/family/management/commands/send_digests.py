"""Scheduled emails. Run once a day (for example at 6 PM Eastern on a Railway cron service):

    python manage.py send_digests

- Sundays: weekly reports to parents who want them, and the weekly email to students who turned it on.
  Monday catches up any of last week's that did not go out on Sunday.
- The 1st of each month: last month's report to parents who want it. Days 2 and 3 catch up.
- Every day: "hasn't studied in 2 days" alerts for parents who turned them on (sent at a 3-day gap,
  caught up at a 4-day gap).
Each email is logged in DigestLog, so running the command twice in a day, or again during a catch-up
window, sends nothing new. An email that doesn't go out releases its DigestLog row, so a later run in the
window tries again, and the run is marked failed (JobRun ok=False, non-zero exit) so /ops shows it.
A report that can't be built (an error in plain_report) releases its claim the same way and also fails the run.
With email switched off in the ops console, the run claims nothing and says so. If it is switched off partway
through a run, the emails that didn't go out release their claims and the run records "Email is off" instead
of failing.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from django.utils import timezone

from accounts import prefs
from accounts.models import Notification
from accounts.notify import notify
from family import data
from family.emails import parent_name, send_report, send_streak_broken, send_student_weekly
from family.models import DigestLog, ParentLink
from learning.models import DailyActivity, StudyProfile
from ops.models import config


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

        dry = bool(opts.get("dry_run"))
        run = JobRun.objects.create(job="send_digests", dry_run=dry, triggered_by=opts.get("triggered_by") or "schedule")
        if not dry and not config().email_enabled:
            # Claiming now would mark these emails as sent and lose them for good. Leave them for a later run.
            run.sent, run.finished_at, run.output = 0, timezone.now(), "Email is off (ops console), so nothing was sent or claimed."
            run.save()
            self.stdout.write("Email is off: sent 0 email(s), claimed nothing.")
            return
        lines, failed, off = [], [], []
        try:
            sent = self.run(opts, dry, lines, failed, off)
        except Exception as e:
            run.ok, run.finished_at, run.output = False, timezone.now(), f"{type(e).__name__}: {e}"
            run.save()
            raise
        run.sent, run.finished_at, run.ok = sent, timezone.now(), not failed
        run.output = "\n".join(lines) or "Nothing was due."
        if off:
            run.output += (f"\nEmail is off (ops console) since partway through this run: {len(off)} email(s) not sent "
                           "or claimed; a run inside the catch-up window sends them once email is back on.")
            self.stdout.write(f"Email is off: {len(off)} email(s) left for a later run.")
        if failed:
            run.output += f"\n{len(failed)} email(s) not sent; a later run in the catch-up window retries them."
        run.save()
        record(None, "system.digest_run", "job", run.id, "send_digests", actor_type="system", actor_label="system",
               after={"sent": sent, "failed": len(failed), "email_off": len(off), "dry_run": dry, "by": run.triggered_by})
        self.stdout.write(f"{'Would send' if dry else 'Sent'} {sent} email(s).")
        if failed:
            raise CommandError(f"{len(failed)} email(s) not sent: " + "; ".join(failed[:5]))

    def run(self, opts, dry, lines, failed, off):
        today = date.fromisoformat(opts["date"]) if opts.get("date") else timezone.localdate()
        sent = 0

        def claim(user, kind, period):  # noqa: F811
            if dry:
                return not DigestLog.objects.filter(user=user, kind=kind, period=period).exists()
            return claim_once(user, kind, period)

        def release(claimed):  # not sent: release the claim so a later run in the window retries it
            if claimed and not dry:
                DigestLog.objects.filter(user=claimed[0], kind=claimed[1], period=claimed[2]).delete()

        def build(make, what, claimed):
            """The email's text, or None after releasing the claim if building it raised."""
            try:
                return make()
            except Exception as e:
                release(claimed)
                failed.append(f"{what} ({type(e).__name__})")
                lines.append(f"{what} (could not build it: {type(e).__name__}: {e}; will retry)")
                return None

        def deliver(fn, *args, what="", claimed=None):
            lines.append(what)
            if dry:
                return True
            ok = fn(*args)
            if not ok:
                release(claimed)
                if not config().email_enabled:  # switched off mid-run: not a failure, nothing lost
                    off.append(what)
                    lines[-1] += " (email is off, will retry)"
                else:
                    failed.append(what)
                    lines[-1] += " (not sent, will retry)"
            return ok

        # Active accounts only, on both sides: an inactive (suspended or closed under-13) account is never
        # emailed, and a parent gets no report about a student whose account is inactive.
        links = list(ParentLink.objects.filter(status=ParentLink.Status.ACTIVE, parent__is_active=True,
                                               student__is_active=True).select_related("parent", "student"))

        # Sunday sends the week that ends today; Monday catches up whatever of that week is still unclaimed.
        week_end = today if today.weekday() == 6 else today - timedelta(days=1) if today.weekday() == 0 else None
        if week_end:
            week = data.monday(week_end).isoformat()
            for link in links:
                if prefs.get(link.parent, "n_weekly") and claim(link.parent, f"weekly:{link.id}", week):
                    what, claimed = f"weekly report → {link.parent.email}", (link.parent, f"weekly:{link.id}", week)
                    text = build(lambda: data.plain_report(link, "weekly", week, week_end), what, claimed)
                    if text and deliver(send_report, link.parent, link.student, "weekly", text, what=what, claimed=claimed):
                        sent += 1
                        if not dry:
                                notify(link.student, f"summary:{link.id}:{week}", Notification.Category.ACCOUNT,
                                   f"Weekly summary sent to {parent_name(link.parent)}",
                                   "They see only what you share. You control this in Settings.", "/app/settings#parent", "users")
            for sp in StudyProfile.objects.filter(onboarded=True, user__is_active=True).select_related("user"):
                user = sp.user
                if prefs.get(user, "n_weekly") and claim(user, "student-weekly", week):
                    what, claimed = f"student weekly → {user.email}", (user, "student-weekly", week)

                    def student_text(user=user):
                        s = data.period_stats(user, data.monday(week_end), week_end)
                        return (f"This week: {data.hm(s['seconds'])} of study on {data.plural(s['days'], 'day')}, "
                                f"{data.plural(s['lessons'], 'lesson')} finished and {data.plural(s['questions'], 'question')} answered"
                                + (f" ({s['correct_pct']}% correct)." if s["questions"] else "."))
                    text = build(student_text, what, claimed)
                    if text:
                        sent += bool(deliver(send_student_weekly, user, text, what=what, claimed=claimed))

        if today.day <= 3:  # last month's report on the 1st; the 2nd and 3rd catch up
            first = today.replace(day=1)
            start = (first - timedelta(days=1)).replace(day=1)
            for link in links:
                if prefs.get(link.parent, "n_monthly") and claim(link.parent, f"monthly:{link.id}", start.isoformat()):
                    what, claimed = f"monthly report → {link.parent.email}", (link.parent, f"monthly:{link.id}", start.isoformat())
                    text = build(lambda: data.plain_report(link, "monthly", start.isoformat(), first), what, claimed)
                    if text and deliver(send_report, link.parent, link.student, "monthly", text, what=what, claimed=claimed):
                        sent += 1

        # Streak alerts: studied before, then nothing for 2 full days. Sent once per gap, at a 3-day gap,
        # or at 4 days if the first try did not go out.
        for link in links:
            if not (prefs.get(link.parent, "n_streak_broken") and link.shares("time")):
                continue
            last = (DailyActivity.objects.filter(user=link.student, seconds__gte=60, date__lt=today)
                    .order_by("-date").values_list("date", flat=True).first())
            if last and (today - last).days in (3, 4) and claim(link.parent, f"streak:{link.id}", last.isoformat()):
                sent += bool(deliver(send_streak_broken, link.parent, link.student, what=f"streak alert → {link.parent.email}",
                                     claimed=(link.parent, f"streak:{link.id}", last.isoformat())))
        return sent
