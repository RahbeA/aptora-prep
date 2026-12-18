"""Load the course-map lesson drafts (learning/course_drafts.py) on their own.

They're keyed by course-map IDs, so this runs after import_course_map. `load_content` also loads them
(unless --skip-drafts); deploy/start.sh uses this command so one boot on a fresh database loads everything:
load_content --skip-drafts, the other loaders, import_course_map, then this.
"""
from django.core.management.base import BaseCommand

from .load_content import report_drafts


class Command(BaseCommand):
    help = "Create or update the course-map lesson drafts (run import_course_map first)."

    def handle(self, *args, **options):
        if "course map" in report_drafts(self):
            # On a fresh database this means import_course_map failed or was skipped (SKIP_CONTENT_IMPORT=1):
            # say so in the form deploy/start.sh uses, so it's found in the boot log.
            self.stderr.write("STARTUP WARNING: no course map in the database, so no course drafts were loaded. "
                              "Run manage.py import_course_map, then manage.py load_course_drafts.")
