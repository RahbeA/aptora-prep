"""Corruption tests for validate_manifest.py. Each test breaks one thing in a scratch copy of content/ and
checks the validator catches it. The real files are never touched.

Usage: python3 -I -m unittest discover -s content/videos -p "test_*.py" -v
   or: python3 -I content/videos/test_validate_manifest.py
"""

import csv
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import validate_manifest as vm  # noqa: E402

SPEC = """---
video_id: {video_id}
title: {title}
type: {type}
test: {test}
section: {section}
unit_id: {unit_id}
skill_ids: [{skills}]
target_minutes: {target_minutes}
priority: {priority}
visual_style: clean-white
---

## Goal
g

## Concepts
c

## Prerequisites
p

## Outline
- 0:00 Hook

## Script notes
s

## Worked examples
w

## Traps to call out
`wrong_quantity` at 0:30

## Visuals
v

## Desmos segment
None

## Practice prompt
p

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
"""


class ManifestCorruption(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="manifest-test-")
        self.root = os.path.join(self.tmp, "content")
        os.makedirs(self.root)
        shutil.copytree(os.path.join(CONTENT, "course-map"), os.path.join(self.root, "course-map"))
        shutil.copytree(os.path.join(CONTENT, "videos"), os.path.join(self.root, "videos"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        self.path = os.path.join(self.root, "videos", "manifest.csv")
        with open(self.path, newline="", encoding="utf-8") as f:
            self.rows = list(csv.DictReader(f))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    # ---- helpers ----
    def save(self, rows=None, header=None):
        header = header or vm.COLUMNS
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header)
        for r in rows if rows is not None else self.rows:
            w.writerow([r[c] for c in header])
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            f.write(buf.getvalue())

    def row(self, video_id):
        return next(r for r in self.rows if r["video_id"] == video_id)

    def errors(self):
        return vm.validate(self.root)

    def assertCaught(self, *needles):
        errs = self.errors()
        joined = "\n".join(errs)
        for n in needles:
            self.assertIn(n, joined, f"expected an error containing {n!r}; got:\n{joined or '(no errors)'}")

    def spec_ready(self, r, date="2026-12-20"):
        r["status"], r["spec_path"], r["updated_at"] = "spec_ready", f"content/videos/specs/{r['video_id']}.md", date

    def write_spec(self, r, text=None):
        os.makedirs(os.path.join(self.root, "videos", "specs"), exist_ok=True)
        text = text or SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **r)
        with open(os.path.join(self.root, "videos", "specs", f"{r['video_id']}.md"), "w", encoding="utf-8") as f:
            f.write(text)

    # ---- the real files pass, including the whole-test units ----
    def test_baseline_passes(self):
        self.assertEqual(self.errors(), [])

    def test_whole_test_units_accepted(self):
        units = {r["unit_id"] for r in self.rows}
        for u in ("ACT-ENG-U90", "ACT-ENG-U99", "SAT-RW-U90", "SAT-RW-U99"):
            self.assertIn(u, units)
            self.assertIn(f"{u}-STRAT-01", {r["video_id"] for r in self.rows})
        self.assertEqual(self.row("ACT-ENG-U90-STRAT-01")["unit_id"], "ACT-ENG-U90")
        self.assertEqual(self.errors(), [])

    # ---- columns and IDs ----
    def test_column_order(self):
        h = list(vm.COLUMNS)
        h[1], h[2] = h[2], h[1]
        self.save(header=h)
        self.assertCaught("columns are")

    def test_missing_column(self):
        self.save(header=[c for c in vm.COLUMNS if c != "updated_at"])
        self.assertCaught("columns are")

    def test_duplicate_video_id(self):
        self.rows.insert(1, dict(self.rows[0]))
        self.save()
        self.assertCaught("duplicate video_id")

    def test_bad_video_id_pattern(self):
        self.row("ACT-ENG-U00-STRAT-01")["video_id"] = "ACT-ENG-U00-STRAT-1"
        self.save()
        self.assertCaught("doesn't match <skill_id or unit_id>-<TYPE>-<2 digits>")

    def test_type_in_id_differs(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["type"] = "WALK"
        self.save()
        self.assertCaught("video_id says EXP but type is WALK")

    # ---- units ----
    def test_unit_not_in_course_map(self):
        r = self.row("ACT-ENG-U00-STRAT-01")
        r["video_id"], r["unit_id"] = "ACT-ENG-U42-STRAT-01", "ACT-ENG-U42"
        self.save()
        self.assertCaught("unit_id 'ACT-ENG-U42' is not a unit in course-map.csv",
                          "video_id unit ACT-ENG-U42 is not a unit in course-map.csv")

    def test_u90_video_with_wrong_unit(self):
        self.row("ACT-ENG-U90-STRAT-01")["unit_id"] = "ACT-ENG-U00"
        self.save()
        self.assertCaught("video_id unit ACT-ENG-U90 doesn't match unit_id ACT-ENG-U00")

    def test_u99_video_with_wrong_unit(self):
        self.row("SAT-RW-U99-S01-EXP-01")["unit_id"] = "SAT-RW-U00"
        self.save()
        self.assertCaught("video_id unit SAT-RW-U99 doesn't match unit_id SAT-RW-U00",
                          "skill SAT-RW-U99-S01 belongs to unit SAT-RW-U99, not SAT-RW-U00")

    def test_skill_prefix_not_in_course_map(self):
        r = self.row("ACT-ENG-U01-S01-EXP-01")
        r["video_id"] = "ACT-ENG-U01-S77-EXP-01"
        self.save()
        self.assertCaught("video_id skill ACT-ENG-U01-S77 is not in course-map.csv")

    def test_strat_prefix_must_be_unit(self):
        r = self.row("ACT-ENG-U00-STRAT-01")
        r["video_id"] = "ACT-ENG-U00-S01-STRAT-01"
        self.save()
        self.assertCaught("a STRAT video_id starts with the unit_id itself")

    def test_strat_outside_strategy_unit(self):
        r = dict(self.row("ACT-ENG-U01-UNIT-01"))
        r["video_id"], r["type"], r["target_minutes"] = "ACT-ENG-U01-STRAT-01", "STRAT", "10"
        self.rows.append(r)
        self.rows.sort(key=lambda x: (x["priority"], x["test"], x["section"], x["unit_id"], x["video_id"]))
        self.save()
        self.assertCaught("STRAT videos belong to strategy units")

    # ---- course-map consistency ----
    def test_skill_outside_unit(self):
        self.row("ACT-ENG-U01-S01-EXP-01")["skill_ids"] = "ACT-ENG-U01-S01;ACT-ENG-U02-S01"
        self.save()
        self.assertCaught("a EXP video only lists skills from its own unit")

    def test_trap_may_span_units(self):
        r = next(x for x in self.rows if x["type"] == "TRAP" and len({s[:-4] for s in x["skill_ids"].split(";")}) > 1)
        self.assertEqual(self.errors(), [], r["video_id"])

    def test_unknown_skill(self):
        self.row("ACT-ENG-U00-STRAT-01")["skill_ids"] += ";ACT-ENG-U00-S99"
        self.save()
        self.assertCaught("skill ACT-ENG-U00-S99 is not in course-map.csv")

    def test_unit_video_missing_a_skill(self):
        r = self.row("ACT-ENG-U01-UNIT-01")
        r["skill_ids"] = ";".join(r["skill_ids"].split(";")[1:])
        r["lesson_slugs"] = ";".join(r["lesson_slugs"].split(";")[1:])
        self.save()
        self.assertCaught("a UNIT video lists every skill in ACT-ENG-U01")

    def test_test_mismatch(self):
        self.row("ACT-ENG-U00-STRAT-01")["test"] = "SAT"
        self.save()
        self.assertCaught("test SAT doesn't match the course map's ACT")

    def test_section_mismatch(self):
        self.row("ACT-ENG-U00-STRAT-01")["section"] = "READ"
        self.save()
        self.assertCaught("section READ doesn't match the course map's ENG")

    def test_unknown_lesson_slug(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["lesson_slugs"] = "act-eng-no-such-lesson"
        self.save()
        self.assertCaught("lesson_slug act-eng-no-such-lesson is not in course-map.csv")

    def test_lesson_slug_of_another_skill(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["lesson_slugs"] = self.row("ACT-ENG-U00-S02-EXP-01")["lesson_slugs"]
        self.save()
        self.assertCaught("which isn't in skill_ids")

    # ---- enums and fields ----
    def test_bad_type(self):
        r = self.row("ACT-ENG-U00-S01-EXP-01")
        r["video_id"], r["type"] = "ACT-ENG-U00-S01-SHORT-01", "SHORT"
        self.save()
        self.assertCaught("type 'SHORT' must be one of")

    def test_bad_status(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["status"] = "drafted"
        self.save()
        self.assertCaught("status 'drafted' must be one of")

    def test_empty_status_rejected(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["status"] = ""
        self.save()
        self.assertCaught("status is empty; a row with no spec yet is status=planned")

    def test_planned_with_spec_path(self):
        self.row("SAT-RW-U00-S01-EXP-01")["spec_path"] = "content/videos/specs/SAT-RW-U00-S01-EXP-01.md"
        self.save()
        self.assertCaught("a planned row (no spec yet) has an empty spec_path")

    def test_spec_ready_needs_spec_path(self):
        r = self.row("SAT-RW-U00-S01-EXP-01")
        r["status"], r["updated_at"] = "spec_ready", "2026-12-20"
        self.save()
        self.assertCaught("status spec_ready needs a spec_path")

    def test_mux_before_upload(self):
        r = self.row("ACT-ENG-U00-S01-EXP-01")
        self.spec_ready(r)
        r["mux_playback_id"] = "abc123"
        self.write_spec(r)
        self.save()
        self.assertCaught("mux_playback_id stays empty until the video is uploaded")

    def test_bad_priority(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["priority"] = "5"
        self.save()
        self.assertCaught("priority must be 1, 2, 3 or 4")

    def test_target_minutes_out_of_range(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["target_minutes"] = "9"
        self.save()
        self.assertCaught("target_minutes 9 is outside the EXP range 3 to 6")

    def test_target_minutes_not_a_number(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["target_minutes"] = "five"
        self.save()
        self.assertCaught("is not a number")

    def test_title_em_dash(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["title"] = "Pacing — the basics"
        self.save()
        self.assertCaught("title has an em dash")

    def test_title_en_dash_and_double_hyphen(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["title"] = "Pacing \u2013 the basics"
        self.row("ACT-ENG-U00-S02-EXP-01")["title"] = "Pacing -- the basics"
        self.save()
        self.assertCaught("title has an en dash", "title has a double hyphen (--)")

    def test_retired_without_spec_passes(self):
        r = self.row("SAT-RW-U00-S01-EXP-01")
        r["status"], r["updated_at"] = "retired", "2026-12-20"
        self.save()
        # (coverage then reports the skill's missing EXP, as it should; the row itself is fine)
        self.assertEqual([e for e in self.errors() if "SAT-RW-U00-S01-EXP-01" in e], [])

    def test_title_too_long(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["title"] = "x" * 70
        self.save()
        self.assertCaught("it must be under 70")

    # ---- depends_on ----
    def test_unknown_dependency(self):
        self.row("ACT-ENG-U01-S01-WALK-01")["depends_on"] = "ACT-ENG-U01-S01-EXP-09"
        self.save()
        self.assertCaught("depends_on ACT-ENG-U01-S01-EXP-09 is not a video in the manifest")

    def test_dependency_cycle(self):
        self.row("ACT-ENG-U01-S01-EXP-01")["depends_on"] = "ACT-ENG-U01-S01-WALK-01"
        self.save()
        self.assertCaught("depends_on cycle")

    def test_dependency_on_lower_priority(self):
        self.row("ACT-ENG-U00-S01-EXP-01")["depends_on"] = "SAT-RW-U90-STRAT-01"
        self.save()
        self.assertCaught("which has a lower priority (3) and would block it")

    # ---- sort order ----
    def test_sort_order(self):
        self.rows[0], self.rows[-1] = self.rows[-1], self.rows[0]
        self.save()
        self.assertCaught("out of order")

    # ---- specs ----
    def test_valid_spec_passes(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        self.write_spec(r)
        self.save()
        self.assertEqual(self.errors(), [])

    def test_spec_dashes(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        text = SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **r)
        self.write_spec(r, text.replace("## Goal\n", "## Goal\nPace \u2013 then check -- then &mdash; go.\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"))
        self.save()
        self.assertCaught("has an en dash", "has a double hyphen (--)", "has &mdash;")
        self.assertNotIn("table", " ".join(self.errors()))

    def test_key_letters_skewed(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        text = SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **r)
        self.write_spec(r, text.replace("## Practice prompt\n", "## Practice prompt\n" + "Answer: A\n" * 8))
        self.save()
        self.assertCaught("specs (RW): A is the key for 100% of 8 keyed answers", "specs (RW): B is the key for 0%")

    def test_key_letters_balanced_pass(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        text = SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **r)
        self.write_spec(r, text.replace("## Practice prompt\n", "## Practice prompt\n" + "- Answer: A (x)\nAnswer: B.\nAnswer (revealed in the lesson): C\nAnswer: D\n" * 2))
        self.save()
        self.assertEqual(self.errors(), [])

    def test_priority_compared_as_number(self):
        import validate_manifest as vm
        self.assertLess(vm._int("2"), vm._int("10"))
        self.assertEqual(vm._int("x"), 99)

    def test_spec_path_missing_file(self):
        self.spec_ready(self.row("SAT-RW-U90-STRAT-01"))
        self.save()
        self.assertCaught("spec_path content/videos/specs/SAT-RW-U90-STRAT-01.md doesn't exist")

    def test_spec_without_row(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.write_spec(r)  # the row still has no spec_path
        self.assertCaught("specs/SAT-RW-U90-STRAT-01.md: has 0 manifest rows pointing to it")

    def test_spec_headings_out_of_order(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        text = SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **r)
        text = text.replace("## Goal", "## TEMP").replace("## Concepts", "## Goal").replace("## TEMP", "## Concepts")
        self.write_spec(r, text)
        self.save()
        self.assertCaught("headings are")

    def test_spec_front_matter_mismatch(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        self.write_spec(r, SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **{**r, "priority": "2"}))
        self.save()
        self.assertCaught("priority is '2' but the manifest says '3'")

    def test_spec_unknown_trap_code(self):
        r = self.row("SAT-RW-U90-STRAT-01")
        self.spec_ready(r)
        self.write_spec(r, SPEC.format(skills=", ".join(r["skill_ids"].split(";")), **r).replace(
            "`wrong_quantity`", "`made_up_trap`"))
        self.save()
        self.assertCaught("trap code `made_up_trap` is not in traps.csv")

    # ---- coverage ----
    def test_missing_unit_video(self):
        self.rows = [r for r in self.rows if r["video_id"] != "ACT-ENG-U01-UNIT-01"]
        self.save()
        self.assertCaught("coverage: unit ACT-ENG-U01 has 0 UNIT videos")

    def test_missing_exp_video(self):
        self.rows = [r for r in self.rows if r["video_id"] != "SAT-RW-U01-S01-EXP-01"]
        for r in self.rows:
            r["depends_on"] = ";".join(d for d in r["depends_on"].split(";") if d and d != "SAT-RW-U01-S01-EXP-01")
        self.save()
        self.assertCaught("coverage: skill SAT-RW-U01-S01 has 0 EXP videos")

    def test_missing_strat_video(self):
        self.rows = [r for r in self.rows if r["video_id"] != "ACT-SCI-U00-STRAT-01"]
        for r in self.rows:
            r["depends_on"] = ";".join(d for d in r["depends_on"].split(";") if d and d != "ACT-SCI-U00-STRAT-01")
        self.save()
        self.assertCaught("coverage: strategy unit ACT-SCI-U00 has 0 STRAT videos")


if __name__ == "__main__":
    unittest.main(verbosity=2)
