"""Turn the console's maintenance mode on or off from a shell (the same switch as /ops > Control).

    python manage.py maintenance status
    python manage.py maintenance on --until "7:00 AM ET" --message "Moving to a new database."
    python manage.py maintenance off

Takes effect within 10 seconds (the cached site config), with no redeploy. The MAINTENANCE_MODE
environment variable, when set to 1, keeps the site in maintenance whatever this switch says.
"""
from django.conf import settings
from django.core.cache import cache
from django.core.management.base import BaseCommand

from ops.audit import record
from ops.models import SiteConfig


class Command(BaseCommand):
    help = "Show or set the console maintenance switch."

    def add_arguments(self, parser):
        parser.add_argument("state", choices=["on", "off", "status"])
        parser.add_argument("--until", help='Free text shown to visitors, e.g. "7:00 AM ET".')
        parser.add_argument("--message", help="Message shown on the maintenance page.")

    def handle(self, *args, **opts):
        c, _ = SiteConfig.objects.get_or_create(pk=1)
        if opts["state"] != "status":
            before = {"maintenance": c.maintenance, "maintenance_until": c.maintenance_until, "maintenance_message": c.maintenance_message}
            c.maintenance = opts["state"] == "on"
            if opts["until"] is not None:
                c.maintenance_until = opts["until"][:80]
            if opts["message"] is not None:
                c.maintenance_message = opts["message"][:300]
            c.save()
            cache.delete("ops:config")
            after = {"maintenance": c.maintenance, "maintenance_until": c.maintenance_until, "maintenance_message": c.maintenance_message}
            record(None, "control.maintenance", "config", "site", "maintenance", "manage.py maintenance",
                   before=before, after=after, actor_label="manage.py maintenance")
        env = " (MAINTENANCE_MODE=1 is also set, so the site stays down until that variable is removed)" if settings.MAINTENANCE_MODE else ""
        self.stdout.write(f"Console maintenance is {'ON' if c.maintenance else 'OFF'}{env}.")
        if c.maintenance and (c.maintenance_until or c.maintenance_message):
            self.stdout.write(f"  until: {c.maintenance_until or '-'}  message: {c.maintenance_message or '-'}")
