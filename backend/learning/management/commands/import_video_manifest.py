"""Sync content/videos/manifest.csv (CONTENT_PLAN section 5) into the Video table.

    python manage.py import_video_manifest [--file content/videos/manifest.csv] [--dry-run]

Only ever writes the Video table (and which course-map skills each video teaches). Every column comes from the
manifest, including the generation fields status, mux_playback_id and updated_at. A video that left the
manifest is kept (IDs are never deleted; retired videos have status=retired). Any bad row stops the import
with nothing written. Run import_course_map first. Running it twice changes nothing.
"""
import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from learning.models import CourseTest, Domain, MapSection, Skill, Video

from ._content_csv import VIDEO_MANIFEST, DryRun, Tally, assign, read_csv, split_ids

COLUMNS = [
    "video_id", "title", "type", "test", "section", "unit_id", "skill_ids", "lesson_slugs", "target_minutes",
    "priority", "depends_on", "status", "spec_path", "mux_playback_id", "updated_at",
]


def parse_manifest(path):
    rows = read_csv(path, COLUMNS, exact_order=True)
    codes = {s.code: s for s in Skill.objects.filter(code__isnull=False)}
    units = {d.code: d for d in Domain.objects.filter(code__isnull=False)}
    ids = {r["video_id"] for r in rows}
    errors, parsed, seen = [], {}, set()
    for i, r in enumerate(rows, 2):
        vid = r["video_id"]
        where = f"line {i} ({vid or 'no video_id'})"
        bad = []
        if not Video.is_manifest_id(vid):
            bad.append("video_id doesn't follow <skill_id or unit_id>-<TYPE>-<nn>")
        if vid in seen:
            bad.append("duplicate video_id")
        seen.add(vid)
        if not r["title"] or len(r["title"]) > 120:
            bad.append("title must be 1 to 120 characters")
        if r["type"] not in Video.Type.values:
            bad.append(f"type must be one of {', '.join(Video.Type.values)}")
        elif Video.is_manifest_id(vid) and vid.rsplit("-", 2)[1] != r["type"]:
            bad.append(f"type {r['type']} doesn't match the video_id")
        if r["test"] not in CourseTest.values:
            bad.append("test must be ACT, SAT or BOTH")
        if r["section"] not in MapSection.values:
            bad.append(f"section must be one of {', '.join(MapSection.values)}")
        if r["unit_id"] and r["unit_id"] not in units:
            bad.append(f"unit_id {r['unit_id']} isn't a course-map unit")
        skill_ids = split_ids(r["skill_ids"])
        missing = [s for s in skill_ids if s not in codes]
        if missing:
            bad.append(f"skill_ids not in the course map: {', '.join(missing)}")
        depends = split_ids(r["depends_on"])
        if [d for d in depends if d not in ids]:
            bad.append(f"depends_on names videos not in the manifest: {', '.join(d for d in depends if d not in ids)}")
        try:
            minutes = float(r["target_minutes"]) if r["target_minutes"] else None
        except ValueError:
            minutes = None
            bad.append("target_minutes must be a number")
        if r["priority"] not in ("", "1", "2", "3", "4"):
            bad.append("priority must be 1 to 4")
        if r["status"] not in Video.Status.values:
            bad.append(f"status must be one of {', '.join(Video.Status.values)}")
        try:
            updated = datetime.date.fromisoformat(r["updated_at"][:10]) if r["updated_at"] else None
        except ValueError:
            updated = None
            bad.append("updated_at must be an ISO date")
        if len(r["mux_playback_id"]) > 100 or len(r["spec_path"]) > 200:
            bad.append("mux_playback_id or spec_path is too long")
        if bad:
            errors.append(f"{where}: " + "; ".join(bad) + ".")
            continue
        parsed[vid] = {
            "values": {
                "title": r["title"], "type": r["type"], "test": r["test"], "section_code": r["section"],
                "unit": units.get(r["unit_id"]), "lesson_slugs": split_ids(r["lesson_slugs"]), "target_minutes": minutes,
                "priority": int(r["priority"]) if r["priority"] else None, "depends_on": depends, "status": r["status"],
                "spec_path": r["spec_path"], "mux_playback_id": r["mux_playback_id"], "updated_at": updated,
            },
            "skills": {codes[s].id for s in skill_ids},
        }
    if errors:
        raise CommandError(f"{Path(path).name} has problems; nothing was imported:\n" + "\n".join(errors))
    return parsed


def import_manifest(path=VIDEO_MANIFEST, dry_run=False):
    """Returns (tally, notes). Raises CommandError on bad input (nothing written)."""
    tally, notes = Tally(), []
    try:
        with transaction.atomic():
            parsed = parse_manifest(path)
            videos = {v.video_id: v for v in Video.objects.select_related("unit").prefetch_related("skills")}
            for vid, row in parsed.items():
                v = videos.get(vid)
                if v is None:
                    v = Video.objects.create(video_id=vid, **row["values"])
                    v.skills.set(row["skills"])
                    tally.add("videos", "created")
                    continue
                changed = assign(v, row["values"])
                if changed:
                    v.save()
                if {s.id for s in v.skills.all()} != row["skills"]:
                    v.skills.set(row["skills"])
                    changed = True
                tally.add("videos", "updated" if changed else "unchanged")
            gone = sorted(set(videos) - set(parsed))
            if gone:
                notes.append(f"In the database but not in the manifest (left in place): {', '.join(gone)}.")
            playable = sum(1 for r in parsed.values() if r["values"]["mux_playback_id"] and r["values"]["status"] == "published")
            notes.append(f"{len(parsed)} videos in the manifest, {playable} published with a Mux ID (playable in lessons).")
            if dry_run:
                raise DryRun
    except DryRun:
        pass
    return tally, notes


class Command(BaseCommand):
    help = "Sync content/videos/manifest.csv into the Video table."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(VIDEO_MANIFEST), help="The manifest CSV.")
        parser.add_argument("--dry-run", action="store_true", help="Report what would change and write nothing.")

    def handle(self, *args, **options):
        tally, notes = import_manifest(Path(options["file"]), dry_run=options["dry_run"])
        head = "Dry run: nothing written. Would make" if options["dry_run"] else "Video manifest imported."
        self.stdout.write(f"{head} {tally.changes()} change(s):")
        for line in tally.lines() + notes:
            self.stdout.write(line)
