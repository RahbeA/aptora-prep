"""K0 edge cases: re-imports after a change, bad CSV rows, and the crosswalk run twice."""
import csv
import unittest
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management.base import CommandError
from django.test import TestCase

from learning.management.commands._content_csv import COURSE_MAP_DIR, read_csv
from learning.management.commands.apply_skill_crosswalk import QMAP_COLUMNS, apply_crosswalk
from learning.management.commands.import_course_map import MAP_COLUMNS, import_course_map
from learning.management.commands.import_video_manifest import import_manifest
from learning.management.commands.load_content import load_content
from learning.models import Question, Skill, Video
from learning.tests_k0 import snapshot, video_row, write_manifest

SKILL = "ACT-MATH-U01-S01"


class MapDir:
    """A temporary copy of content/course-map/ whose CSVs a test can rewrite."""

    def __enter__(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for name in ("course-map.csv", "prerequisites.csv", "question-skill-map.csv", "subskill-crosswalk.csv",
                     "skill-crosswalk.csv"):
            shutil.copy(COURSE_MAP_DIR / name, self.root)
        return self

    def __exit__(self, *exc):
        self.tmp.cleanup()

    def rows(self, name):
        with (self.root / name).open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def write(self, name, rows, columns):
        with (self.root / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    def edit_map(self, fn):
        rows = self.rows("course-map.csv")
        self.write("course-map.csv", fn(rows), MAP_COLUMNS)


class CourseMapReimportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    def test_a_changed_title_updates_once_then_settles(self):
        with MapDir() as d:
            d.edit_map(lambda rows: [{**r, "skill_title": "Renamed skill"} if r["skill_id"] == SKILL else r for r in rows])
            first, _ = import_course_map(d.root)
            after_first = snapshot()
            second, _ = import_course_map(d.root)
        self.assertEqual(first.counts["skills"]["updated"], 1)
        self.assertEqual(first.changes(), 1)
        self.assertEqual(second.changes(), 0)
        self.assertEqual(snapshot(), after_first)
        self.assertEqual(Skill.objects.get(code=SKILL).name, "Renamed skill")

    def test_a_skill_that_left_the_map_is_kept_and_noted(self):
        skill = Skill.objects.get(code=SKILL)
        with MapDir() as d:
            d.edit_map(lambda rows: [r for r in rows if r["skill_id"] != SKILL])
            d.write("prerequisites.csv", [r for r in d.rows("prerequisites.csv") if SKILL not in (r["skill_id"], r["prerequisite_skill_id"])],
                    ["skill_id", "prerequisite_skill_id", "strength"])
            tally, notes = import_course_map(d.root)
            again, _ = import_course_map(d.root)
        self.assertTrue(Skill.objects.filter(pk=skill.pk, code=SKILL).exists())
        self.assertIn(SKILL, " ".join(notes))
        self.assertEqual(tally.counts["skills"]["created"], 0)
        self.assertEqual(again.changes(), 0)

    def test_utf8_bom_and_reordered_columns_import_the_same(self):
        before = snapshot()
        with MapDir() as d:
            rows = d.rows("course-map.csv")
            with (d.root / "course-map.csv").open("w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(reversed(MAP_COLUMNS)), extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
            tally, _ = import_course_map(d.root)
        self.assertEqual(tally.changes(), 0)
        self.assertEqual(snapshot(), before)


class CourseMapBadRowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    def assert_rejected(self, d, *parts):
        before = snapshot()
        with self.assertRaises(CommandError) as e:
            import_course_map(d.root)
        for part in parts:
            self.assertIn(part, str(e.exception))
        self.assertEqual(snapshot(), before)
        return str(e.exception)

    def test_every_bad_row_is_reported_and_nothing_is_written(self):
        def spoil(rows):
            by_id = {r["skill_id"]: r for r in rows}
            ids = list(by_id)
            by_id[ids[0]]["skill_title"] = ""
            by_id[ids[1]]["unit_title"] = "x" * 81
            by_id[ids[2]]["priority"] = "high"
            by_id[ids[3]]["unit_id"] = "ACT-MATH-U77"
            return rows + [dict(by_id[ids[4]])]  # a duplicate skill_id

        with MapDir() as d:
            d.edit_map(spoil)
            msg = self.assert_rejected(d, "skill_title must be", "unit_title must be", "priority must be a whole number",
                                       "doesn't match the skill_id", "duplicate skill_id")
        self.assertIn("nothing was imported", msg)

    def test_a_unit_with_two_titles_is_rejected(self):
        with MapDir() as d:
            def retitle(rows):
                unit = rows[0]["unit_id"]
                second = next(r for r in rows[1:] if r["unit_id"] == unit)
                second["unit_title"] = "Another title"
                return rows
            d.edit_map(retitle)
            self.assert_rejected(d, "has two titles")

    def test_short_and_long_rows(self):
        """A row with too few cells reads as empty strings; a row with extra cells keeps only the named columns."""
        with MapDir() as d:
            path = d.root / "course-map.csv"
            text = path.read_text(encoding="utf-8")
            path.write_text(text.rstrip("\n") + "\nACT-MATH-U01-S99,ACT\n", encoding="utf-8")
            self.assert_rejected(d, "ACT-MATH-U01-S99", "skill_title must be")
        with MapDir() as d:
            path = d.root / "course-map.csv"
            lines = path.read_text(encoding="utf-8").splitlines()
            lines[1] += ",surprise,extra"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            tally, _ = import_course_map(d.root)
        self.assertEqual(tally.changes(), 0)

    def test_bad_prerequisite_rows(self):
        with MapDir() as d:
            edge = d.rows("prerequisites.csv")[0]
            bad = [
                {"skill_id": SKILL, "prerequisite_skill_id": "ACT-MATH-U01-S77", "strength": "hard"},
                {"skill_id": SKILL, "prerequisite_skill_id": SKILL, "strength": "hard"},
                {**edge, "strength": "medium"},
                dict(edge),
            ]
            d.write("prerequisites.csv", d.rows("prerequisites.csv") + bad, ["skill_id", "prerequisite_skill_id", "strength"])
            self.assert_rejected(d, "names a skill not in course-map.csv", "can't be its own prerequisite",
                                 "strength must be hard or soft", "duplicate edge")

    def test_missing_column_and_missing_file(self):
        with MapDir() as d:
            d.write("course-map.csv", d.rows("course-map.csv"), [c for c in MAP_COLUMNS if c != "priority"])
            self.assert_rejected(d, "missing column(s) priority")
        with MapDir() as d:
            (d.root / "prerequisites.csv").unlink()
            self.assert_rejected(d, "prerequisites.csv not found")

    def test_values_are_stripped(self):
        with MapDir() as d:
            path = d.root / "course-map.csv"
            rows = d.rows("course-map.csv")
            with path.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=MAP_COLUMNS)
                w.writeheader()
                w.writerows({k: f"  {v} " if v else v for k, v in r.items()} for r in rows)
            self.assertEqual(read_csv(path, MAP_COLUMNS)[0]["skill_id"], rows[0]["skill_id"])
            tally, _ = import_course_map(d.root)
        self.assertEqual(tally.changes(), 0)


class CrosswalkTwiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    def qmap_dir(self, d, rows):
        d.write("question-skill-map.csv", rows, QMAP_COLUMNS)

    def test_twice_in_a_row_changes_nothing_the_second_time(self):
        first = apply_crosswalk()
        after = snapshot()
        second = apply_crosswalk()
        self.assertGreater(first["tally"].changes(), 0)
        self.assertEqual(second["tally"].changes(), 0)
        self.assertEqual(snapshot(), after)
        self.assertEqual(second["rules"], first["rules"])
        self.assertEqual(second["questions_tagged"], first["questions_tagged"])

    def test_secondary_skills_follow_the_csv_and_then_settle(self):
        q = Question.all_objects.order_by("id").first()
        row = {"question_slug": q.slug, "source": "bank", "subskill_code": "", "old_skill_slug": "", "skill_id": SKILL,
               "secondary_skill_ids": f"ACT-MATH-U01-S02;ACT-MATH-U01-S03;{SKILL}", "rule": "test"}
        with MapDir() as d:
            self.qmap_dir(d, [row])
            apply_crosswalk(d.root)
            again = apply_crosswalk(d.root)
            codes = sorted(q.secondary_skills.values_list("code", flat=True))
            self.assertEqual(codes, ["ACT-MATH-U01-S02", "ACT-MATH-U01-S03"])  # the primary is never its own secondary
            self.assertEqual(again["tally"].counts["secondary skill sets"]["unchanged"], 1)
            self.assertEqual(again["tally"].changes(), 0)

            self.qmap_dir(d, [{**row, "secondary_skill_ids": "ACT-MATH-U01-S03;ACT-MATH-U01-S04"}])
            changed = apply_crosswalk(d.root)
            self.assertEqual(sorted(q.secondary_skills.values_list("code", flat=True)), ["ACT-MATH-U01-S03", "ACT-MATH-U01-S04"])
            self.assertEqual(changed["tally"].counts["secondary skill sets"]["updated"], 1)

            self.qmap_dir(d, [{**row, "secondary_skill_ids": ""}])
            apply_crosswalk(d.root)
            self.assertFalse(q.secondary_skills.exists())
            self.assertEqual(apply_crosswalk(d.root)["tally"].changes(), 0)

    def test_an_unknown_skill_in_the_crosswalk_writes_nothing(self):
        apply_crosswalk()
        before = snapshot()
        q = Question.all_objects.order_by("id").first()
        with MapDir() as d:
            self.qmap_dir(d, [{"question_slug": q.slug, "source": "bank", "subskill_code": "", "old_skill_slug": "",
                               "skill_id": "ACT-MATH-U01-S77", "secondary_skill_ids": "", "rule": "test"}])
            with self.assertRaises(CommandError) as e:
                apply_crosswalk(d.root)
        self.assertIn("ACT-MATH-U01-S77", str(e.exception))
        self.assertEqual(snapshot(), before)

    def test_a_missing_crosswalk_file_writes_nothing(self):
        before = snapshot()
        with MapDir() as d:
            (d.root / "skill-crosswalk.csv").unlink()
            with self.assertRaises(CommandError):
                apply_crosswalk(d.root)
        self.assertEqual(snapshot(), before)

    def test_test_format_is_only_filled_when_empty(self):
        q = Question.all_objects.order_by("id").first()
        Question.all_objects.filter(pk=q.pk).update(test_format="SAT" if q.test_format == "ACT" else "ACT")
        kept = Question.all_objects.get(pk=q.pk).test_format
        apply_crosswalk()
        apply_crosswalk()
        self.assertEqual(Question.all_objects.get(pk=q.pk).test_format, kept)

    def test_import_course_map_after_the_crosswalk_keeps_the_tags(self):
        apply_crosswalk()
        tags = dict(Question.all_objects.values_list("id", "map_skill_id"))
        import_course_map()
        apply_crosswalk()
        self.assertEqual(dict(Question.all_objects.values_list("id", "map_skill_id")), tags)


class VideoManifestBadRowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.path = Path(self.tmp.name) / "manifest.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def test_each_bad_field_is_reported_and_nothing_is_written(self):
        bad = [
            video_row("BOTH-MATH-U02-S01-EXP-02", target_minutes="four"),
            video_row("BOTH-MATH-U02-S01-EXP-03", priority="5"),
            video_row("BOTH-MATH-U02-S01-EXP-04", updated_at="18/12/2026"),
            video_row("BOTH-MATH-U02-S01-EXP-05", mux_playback_id="m" * 101),
            video_row("BOTH-MATH-U02-S01-EXP-06", depends_on="BOTH-MATH-U02-S01-EXP-99"),
            video_row("BOTH-MATH-U02-S01-EXP-07", unit_id="BOTH-MATH-U77"),
            video_row("BOTH-MATH-U02-S01-EXP-08", section="ART"),
            video_row("BOTH-MATH-U02-S01-EXP-09", test="GRE"),
            video_row("BOTH-MATH-U02-S01-EXP-10", title=""),
            {**video_row("BOTH-MATH-U02-S01-EXP-11"), "video_id": "BOTH-MATH-SLOPE-EXP"},
            video_row(),
            video_row(),  # duplicate
        ]
        write_manifest(self.path, bad)
        with self.assertRaises(CommandError) as e:
            import_manifest(self.path)
        msg = str(e.exception)
        for part in ("target_minutes must be a number", "priority must be 1 to 4", "updated_at must be an ISO date",
                     "too long", "depends_on names videos not in the manifest", "isn't a course-map unit",
                     "section must be one of", "test must be ACT, SAT or BOTH", "title must be 1 to 120",
                     "video_id doesn't follow", "duplicate video_id"):
            self.assertIn(part, msg)
        self.assertFalse(Video.objects.exists())

    def test_reimport_after_an_edit_updates_once(self):
        write_manifest(self.path, [video_row()])
        import_manifest(self.path)
        write_manifest(self.path, [video_row(title="Slope, again", skill_ids="BOTH-MATH-U02-S01;BOTH-MATH-U02-S02")])
        first, _ = import_manifest(self.path)
        second, _ = import_manifest(self.path)
        self.assertEqual(first.counts["videos"]["updated"], 1)
        self.assertEqual(second.changes(), 0)
        v = Video.objects.get(video_id="BOTH-MATH-U02-S01-EXP-01")
        self.assertEqual(v.title, "Slope, again")
        self.assertEqual(sorted(v.skills.values_list("code", flat=True)), ["BOTH-MATH-U02-S01", "BOTH-MATH-U02-S02"])


class KnownBugTests(TestCase):
    """Real bugs found while writing these tests. Each is an expected failure until the owner fixes it; when the
    fix lands, the test passes and unittest reports an unexpected success, so drop the decorator then."""

    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    @unittest.expectedFailure
    def test_a_superscript_priority_is_a_clean_error(self):
        """BUG: `priority.isdigit()` accepts characters like '²' that `int()` can't read, so the import crashes with
        a ValueError (still rolled back) instead of the usual "priority must be a whole number" report."""
        before = snapshot()
        with MapDir() as d:
            d.edit_map(lambda rows: [{**r, "priority": "²"} if r["skill_id"] == SKILL else r for r in rows])
            with self.assertRaises(CommandError):
                import_course_map(d.root)
        self.assertEqual(snapshot(), before)
