"""deploy/start.sh: what runs, in what order, and which failures stop the boot. Uses fake python/gunicorn."""
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase

START = Path(settings.BASE_DIR).parent / "deploy" / "start.sh"

FAKE_PYTHON = """#!/bin/sh
# Records "manage.py <args>"; fails for any command named in $FAIL; lists $COMMANDS for `help --commands`.
echo "$*" >> "$CALLS"
if [ "$2" = "help" ]; then printf '%s\\n' $COMMANDS; exit 0; fi
for f in $FAIL; do [ "$2" = "$f" ] && exit 1; done
exit 0
"""
FAKE_GUNICORN = """#!/bin/sh
echo "gunicorn $*" >> "$CALLS"
"""


class StartScriptTests(SimpleTestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        for name, body in (("python", FAKE_PYTHON), ("gunicorn", FAKE_GUNICORN)):
            p = bin_dir / name
            p.write_text(body)
            p.chmod(p.stat().st_mode | stat.S_IEXEC)
        (self.tmp / "backend").mkdir()
        self.calls = self.tmp / "calls.txt"
        self.env = {
            "PATH": f"{bin_dir}:/usr/bin:/bin", "CALLS": str(self.calls), "APP_BACKEND": str(self.tmp / "backend"),
            "COMMANDS": "migrate load_content", "FAIL": "",
        }

    def start(self, **env):
        r = subprocess.run(["sh", str(START)], env={**self.env, **env}, capture_output=True, text=True)
        calls = [line.split(" ", 1)[1] if line.startswith("manage.py") else line
                 for line in self.calls.read_text().splitlines()] if self.calls.exists() else []
        return r, calls

    def test_normal_boot_order(self):
        r, calls = self.start()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(calls[:6], ["migrate --noinput", "createcachetable", "load_content --skip-drafts", "load_act_forms",
                                     "load_act_diagnostic", "load_sat_diagnostic"])
        self.assertIn("load_course_drafts", calls)
        self.assertTrue(calls[-1].startswith("gunicorn config.wsgi"))
        self.assertFalse(any(c.startswith(("import_course_map", "apply_skill_crosswalk")) for c in calls))

    def test_a_failing_content_step_does_not_stop_the_boot(self):
        r, calls = self.start(FAIL="load_act_forms")
        self.assertEqual(r.returncode, 0)
        self.assertIn("STARTUP WARNING: 'manage.py load_act_forms' failed", r.stderr)
        self.assertIn("load_sat_diagnostic", calls)
        self.assertTrue(calls[-1].startswith("gunicorn"))

    def test_a_failing_migrate_stops_the_boot(self):
        r, calls = self.start(FAIL="migrate")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(any(c.startswith("gunicorn") for c in calls))

    def test_course_map_importers_run_when_present_and_never_block(self):
        content = self.tmp / "content" / "videos"
        content.mkdir(parents=True)
        (content / "manifest.csv").write_text("video_id\n")
        r, calls = self.start(COMMANDS="migrate import_course_map apply_skill_crosswalk import_video_manifest",
                              FAIL="apply_skill_crosswalk")
        self.assertEqual(r.returncode, 0)
        i = calls.index("import_course_map")
        self.assertEqual(calls[i:i + 4], ["import_course_map", "import_video_manifest", "load_course_drafts",
                                          "apply_skill_crosswalk"])
        self.assertGreater(i, calls.index("load_sat_diagnostic"))
        self.assertIn("STARTUP WARNING: 'manage.py apply_skill_crosswalk' failed", r.stderr)

    def test_crosswalk_runs_after_the_loaders_without_the_course_map_importer(self):
        r, calls = self.start(COMMANDS="migrate apply_skill_crosswalk")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("import_course_map", calls)
        self.assertGreater(calls.index("apply_skill_crosswalk"), calls.index("load_sat_diagnostic"))
        self.assertTrue(calls[-1].startswith("gunicorn"))

    def test_drafts_load_after_the_course_map_and_before_the_crosswalk(self):
        # On a fresh database the drafts need the imported course map, so one boot loads everything.
        r, calls = self.start(COMMANDS="migrate import_course_map apply_skill_crosswalk", FAIL="import_course_map")
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("load_content", calls)  # only --skip-drafts
        self.assertLess(calls.index("load_content --skip-drafts"), calls.index("import_course_map"))
        self.assertLess(calls.index("load_act_forms"), calls.index("load_act_diagnostic"))
        self.assertLess(calls.index("import_course_map"), calls.index("load_course_drafts"))
        self.assertLess(calls.index("load_course_drafts"), calls.index("apply_skill_crosswalk"))
        self.assertIn("STARTUP WARNING: 'manage.py import_course_map' failed", r.stderr)

    def test_video_manifest_needs_its_file(self):
        _, calls = self.start(COMMANDS="import_course_map apply_skill_crosswalk import_video_manifest")
        self.assertIn("import_course_map", calls)
        self.assertNotIn("import_video_manifest", calls)

    def test_skip_content_import(self):
        _, calls = self.start(COMMANDS="import_course_map apply_skill_crosswalk", SKIP_CONTENT_IMPORT="1")
        self.assertNotIn("import_course_map", calls)
        self.assertNotIn("apply_skill_crosswalk", calls)
        self.assertIn("load_course_drafts", calls)  # against the course map already in the database

    def test_cutover_hold_touches_nothing(self):
        r, calls = self.start(CUTOVER_HOLD="1")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0].startswith("gunicorn config.wsgi"))



class CourseDraftsWarningTests(TestCase):
    """With no course map (import_course_map failed or was skipped on a fresh database), the drafts step says so
    as a STARTUP WARNING, which the boot log and scripts/rehearse_cutover.sh look for."""

    def test_no_course_map_is_a_startup_warning(self):
        from io import StringIO

        from django.core.management import call_command

        err = StringIO()
        call_command("load_course_drafts", stdout=StringIO(), stderr=err)
        self.assertIn("STARTUP WARNING: no course map in the database", err.getvalue())
