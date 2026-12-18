"""Copy the course-map CSVs the knowledge model reads into knowledge/fixtures/ (the Docker image has no content/)."""
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from knowledge.content import FIXTURE_FILES, FIXTURES, OPTIONAL_FIXTURE_FILES

COURSE_MAP = Path(settings.BASE_DIR).parent / "content" / "course-map"


class Command(BaseCommand):
    help = "Refresh knowledge/fixtures/ from content/course-map/. Optional files whose source is gone are deleted."

    def handle(self, *args, **options):
        if not COURSE_MAP.is_dir():
            raise CommandError(f"{COURSE_MAP} not found")
        for name in FIXTURE_FILES + OPTIONAL_FIXTURE_FILES:
            src, dst = COURSE_MAP / name, FIXTURES / name
            if src.is_file():
                shutil.copyfile(src, dst)
                self.stdout.write(f"copied {name}")
            elif name in FIXTURE_FILES:
                raise CommandError(f"{src} is missing")
            elif dst.exists():
                dst.unlink()
                self.stdout.write(f"deleted {name} (no source)")
