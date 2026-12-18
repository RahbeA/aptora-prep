"""Shared bits for the K0 importers (import_course_map, apply_skill_crosswalk, import_video_manifest).

The CSVs live in the repo's top-level `content/` folder (Lane 5 owns it); the importers only read them.
"""
import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import CommandError

CONTENT = Path(settings.BASE_DIR).parent / "content"
COURSE_MAP_DIR = CONTENT / "course-map"
VIDEO_MANIFEST = CONTENT / "videos" / "manifest.csv"


class DryRun(Exception):
    """Raised inside the transaction to roll a dry run back."""


def read_csv(path, columns, exact_order=False):
    """Rows of a CSV as dicts with stripped values. Fails if a needed column is missing (or, with
    exact_order, if the header isn't exactly `columns`)."""
    path = Path(path)
    if not path.is_file():
        raise CommandError(f"{path} not found.")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        if exact_order and header != list(columns):
            raise CommandError(f"{path.name}: the header must be exactly {','.join(columns)} (got {','.join(header)}).")
        missing = [c for c in columns if c not in header]
        if missing:
            raise CommandError(f"{path.name}: missing column(s) {', '.join(missing)}.")
        return [{k: (v or "").strip() for k, v in row.items() if k is not None} for row in reader]


def split_ids(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def assign(obj, values):
    """Set fields that differ. Returns the names that changed."""
    changed = [k for k, v in values.items() if getattr(obj, k) != v]
    for k in changed:
        setattr(obj, k, values[k])
    return changed


class Tally:
    """created / updated / unchanged counts per kind, for the report."""

    def __init__(self):
        self.counts = {}

    def add(self, kind, what, n=1):
        self.counts.setdefault(kind, {"created": 0, "updated": 0, "unchanged": 0, "deleted": 0})[what] += n

    def changes(self):
        return sum(c["created"] + c["updated"] + c["deleted"] for c in self.counts.values())

    def lines(self):
        return [f"  {kind}: " + ", ".join(f"{n} {what}" for what, n in c.items() if n or what != "deleted")
                for kind, c in self.counts.items()]
