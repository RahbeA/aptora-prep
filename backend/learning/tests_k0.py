"""K0: the content contract in the database (course-map skills and units, crosswalk, video manifest)."""
import csv
import shutil
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from learning.blocks import Context, validate_steps
from learning.management.commands._content_csv import COURSE_MAP_DIR
from learning.management.commands.apply_skill_crosswalk import apply_crosswalk
from learning.management.commands.import_course_map import import_course_map
from learning.management.commands.import_video_manifest import COLUMNS as MANIFEST_COLUMNS
from learning.management.commands.import_video_manifest import import_manifest
from learning.management.commands.load_content import load_content
from learning.models import (
    Answer, Chapter, Domain, Lesson, Question, Skill, SkillPrerequisite, UnitPlacement, Video,
)
from learning.tests import make_user


def run(command, *args):
    out = StringIO()
    call_command(command, *args, stdout=out, stderr=StringIO())
    return out.getvalue()


def snapshot():
    """Everything the importers might touch, to prove a second run changes nothing."""
    return {
        "domains": list(Domain.objects.order_by("id").values()),
        "skills": list(Skill.objects.order_by("id").values()),
        "placements": list(UnitPlacement.objects.order_by("id").values()),
        "prereqs": list(SkillPrerequisite.objects.order_by("id").values()),
        "questions": list(Question.all_objects.order_by("id").values("id", "skill_id", "map_skill_id", "test_format")),
        "secondary": list(Question.secondary_skills.through.objects.order_by("id").values()),
        "videos": list(Video.objects.order_by("id").values()),
        "video_skills": list(Video.skills.through.objects.order_by("id").values()),
    }


class CourseMapImportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        cls.legacy_skills = dict(Skill.objects.values_list("id", "domain_id"))
        cls.legacy_edges = set(SkillPrerequisite.objects.values_list("skill_id", "prerequisite_id", "strength"))
        import_course_map()

    def test_counts_and_codes(self):
        self.assertEqual(Domain.objects.filter(code__isnull=False).count(), 51)
        self.assertEqual(Skill.objects.filter(code__isnull=False).count(), 271)
        self.assertEqual(SkillPrerequisite.objects.filter(skill__code__isnull=False).count(), 214)
        s = Skill.objects.get(code="BOTH-MATH-U02-S01")
        self.assertEqual((s.test, s.section_code, s.domain.code, s.slug), ("BOTH", "MATH", "BOTH-MATH-U02", "both-math-u02-s01"))
        self.assertTrue(s.lesson_slug)
        self.assertIsNotNone(s.priority)
        self.assertIsNone(s.domain.section)  # course-map units live on courses through UnitPlacement

    def test_codes_match_the_course_map_exactly(self):
        rows = list(csv.DictReader((COURSE_MAP_DIR / "course-map.csv").open()))
        self.assertEqual(set(Skill.objects.filter(code__isnull=False).values_list("code", flat=True)), {r["skill_id"] for r in rows})
        got = {s.code: (s.test, s.section_code, s.domain.code, s.name) for s in Skill.objects.filter(code__isnull=False).select_related("domain")}
        for r in rows:
            self.assertEqual(got[r["skill_id"]], (r["test"], r["section"], r["unit_id"], r["skill_title"]))
        edges = {(r["skill_id"], r["prerequisite_skill_id"], r["strength"]) for r in csv.DictReader((COURSE_MAP_DIR / "prerequisites.csv").open())}
        self.assertEqual(set(SkillPrerequisite.objects.filter(skill__code__isnull=False).values_list(
            "skill__code", "prerequisite__code", "strength")), edges)

    def test_legacy_skills_and_their_prerequisites_are_untouched(self):
        self.assertEqual(dict(Skill.objects.filter(code__isnull=True).values_list("id", "domain_id")), self.legacy_skills)
        legacy = {e for e in SkillPrerequisite.objects.values_list("skill_id", "prerequisite_id", "strength") if e[0] in self.legacy_skills}
        self.assertEqual(legacy, self.legacy_edges)
        self.assertEqual({e[2] for e in legacy}, {"hard"})  # edges from before strengths existed read as hard

    def test_both_skills_are_one_row_on_both_courses(self):
        unit = Domain.objects.get(code="BOTH-ENG-U02")
        self.assertEqual(Skill.objects.filter(code__startswith="BOTH-ENG-U02-").count(), 7)
        placed = {p.test: p.section.slug for p in unit.placements.select_related("section")}
        self.assertEqual(placed, {"ACT": "act-english", "SAT": "sat-rw"})  # SAT: BOTH English sits in Reading and Writing
        reading = {p.test: p.section.slug for p in Domain.objects.get(code="BOTH-READ-U01").placements.select_related("section")}
        self.assertEqual(reading, {"ACT": "act-reading", "SAT": "sat-rw"})
        self.assertFalse(UnitPlacement.objects.filter(test="SAT", unit__test="ACT").exists())
        self.assertFalse(UnitPlacement.objects.filter(test="ACT", unit__test="SAT").exists())

    def test_whole_test_units_go_first_and_last_and_are_flagged(self):
        for test, first, last in (("ACT", "ACT-ENG-U90", "ACT-ENG-U99"), ("SAT", "SAT-RW-U90", "SAT-RW-U99")):
            codes = list(UnitPlacement.objects.filter(test=test).order_by("order").values_list("unit__code", flat=True))
            self.assertEqual((codes[0], codes[-1]), (first, last))
            self.assertEqual(codes[1], f"{test}-{'ENG' if test == 'ACT' else 'RW'}-U00")
        self.assertEqual(set(Domain.objects.filter(is_whole_test=True).values_list("code", flat=True)),
                         {"ACT-ENG-U90", "ACT-ENG-U99", "SAT-RW-U90", "SAT-RW-U99"})
        whole = Skill.objects.filter(is_whole_test=True)
        self.assertEqual(whole.count(), 9 + 6 + 6 + 6)
        self.assertTrue(all(s.domain.code[-3:] in ("U90", "U99") for s in whole))
        self.assertTrue(Domain.objects.get(code="BOTH-MATH-U00").is_strategy)
        self.assertFalse(Domain.objects.get(code="BOTH-MATH-U01").is_strategy)

    def test_course_order_puts_hard_prerequisites_first(self):
        for test in ("ACT", "SAT"):
            order = dict(UnitPlacement.objects.filter(test=test).values_list("unit_id", "order"))
            for e in SkillPrerequisite.objects.filter(strength="hard", skill__code__isnull=False).select_related("skill", "prerequisite"):
                a, b = order.get(e.skill.domain_id), order.get(e.prerequisite.domain_id)
                if a is not None and b is not None:
                    self.assertLessEqual(b, a, f"{e} on {test}")

    def test_prerequisite_strengths(self):
        e = SkillPrerequisite.objects.get(skill__code="BOTH-MATH-U01-S02", prerequisite__code="BOTH-MATH-U01-S01")
        self.assertEqual(e.strength, "hard")
        self.assertEqual(SkillPrerequisite.objects.get(skill__code="BOTH-MATH-U01-S04", prerequisite__code="BOTH-MATH-U01-S01").strength, "soft")
        self.assertIn(e.prerequisite, e.skill.prerequisites.all())

    def test_second_run_and_dry_run_change_nothing(self):
        before = snapshot()
        tally, _ = import_course_map()
        self.assertEqual(tally.changes(), 0)
        self.assertEqual(snapshot(), before)
        Skill.objects.filter(code="ACT-MATH-U01-S01").update(name="Changed")
        out = run("import_course_map", "--dry-run")
        self.assertIn("Would make 1 change", out)
        self.assertEqual(Skill.objects.get(code="ACT-MATH-U01-S01").name, "Changed")

    def test_prerequisite_edges_follow_the_csv(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(COURSE_MAP_DIR / "course-map.csv", root)
            rows = list(csv.reader((COURSE_MAP_DIR / "prerequisites.csv").open()))
            header, first, rest = rows[0], rows[1], rows[2:]
            flipped = [first[0], first[1], "hard" if first[2] == "soft" else "soft"]
            with (root / "prerequisites.csv").open("w", newline="") as f:
                csv.writer(f).writerows([header, flipped, *rest[1:]])
            tally, _ = import_course_map(root)
        self.assertEqual(tally.counts["prerequisites"]["updated"], 1)
        self.assertEqual(tally.counts["prerequisites"]["deleted"], 1)
        self.assertFalse(SkillPrerequisite.objects.filter(skill__code=rest[0][0], prerequisite__code=rest[0][1]).exists())

    def test_bad_map_writes_nothing(self):
        before = snapshot()
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(COURSE_MAP_DIR / "prerequisites.csv", root)
            text = (COURSE_MAP_DIR / "course-map.csv").read_text().replace("ACT-MATH-U01-S01,ACT,MATH", "ACT-MATH-U01-S01,SAT,MATH", 1)
            (root / "course-map.csv").write_text(text + "NOT-AN-ID,ACT,MATH,X,Y,Z,,,0,false,z,999\n")
            with self.assertRaises(CommandError) as e:
                import_course_map(root)
        self.assertIn("don't match the skill_id", str(e.exception))
        self.assertIn("NOT-AN-ID", str(e.exception))
        self.assertEqual(snapshot(), before)

    def test_app_screens_ignore_course_map_units(self):
        user = make_user("k0-screens@example.com")
        self.client.force_login(user)
        course = self.client.get("/api/learning/courses/act-math/")
        self.assertEqual(course.status_code, 200)
        self.assertNotIn("BOTH-MATH-U02", course.content.decode().upper().replace("BOTH-MATH-U02-S", ""))
        self.assertEqual(self.client.get("/api/learning/units/both-math-u02/").status_code, 404)
        self.assertEqual(self.client.get("/api/learning/skills/both-math-u02-s01/").status_code, 404)
        self.assertEqual(self.client.get("/api/learning/search/?q=quadratic").status_code, 200)
        self.assertEqual(self.client.get("/api/learning/summary/").status_code, 200)
        self.assertEqual(self.client.get("/api/learning/progress/").status_code, 200)


class CrosswalkTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()
        cls.user = make_user("k0-crosswalk@example.com")
        cls.qs = list(Question.all_objects.order_by("id")[:5])
        for q in cls.qs:
            Answer.objects.create(user=cls.user, question=q, choice=0, correct=False, source=Answer.Source.PRACTICE)
        cls.legacy_skill = dict(Question.all_objects.values_list("id", "skill_id"))

    def test_needs_the_course_map(self):
        Question.all_objects.update(map_skill=None)
        Skill.objects.filter(code__isnull=False).delete()
        with self.assertRaises(CommandError):
            apply_crosswalk()

    def test_every_question_and_answer_gets_a_course_map_skill_and_keeps_its_skill(self):
        report = apply_crosswalk()
        self.assertEqual(report["unmapped"], [])
        self.assertEqual(report["questions_tagged"], Question.all_objects.count())
        self.assertFalse(Question.all_objects.filter(map_skill__isnull=True).exists())
        self.assertFalse(Question.all_objects.exclude(map_skill__code__isnull=False).exists())
        self.assertEqual(dict(Question.all_objects.values_list("id", "skill_id")), self.legacy_skill)
        self.assertEqual(report["answers_tagged"], Answer.objects.count())
        for a in Answer.objects.select_related("question__skill", "question__map_skill"):
            self.assertEqual(a.question.skill_id, self.legacy_skill[a.question_id])
            self.assertTrue(a.question.map_skill.code)
        self.assertEqual(set(Question.all_objects.values_list("test_format", flat=True)) - {"ACT", "SAT"}, set())

    def test_question_skill_map_wins_and_sets_secondary_skills(self):
        rows = {r["question_slug"]: r for r in csv.DictReader((COURSE_MAP_DIR / "question-skill-map.csv").open())}
        apply_crosswalk()
        checked = 0
        for q in Question.all_objects.filter(slug__in=rows).prefetch_related("secondary_skills").select_related("map_skill"):
            r = rows[q.slug]
            self.assertEqual(q.map_skill.code, r["skill_id"])
            self.assertEqual(sorted(s.code for s in q.secondary_skills.all()), sorted(x for x in r["secondary_skill_ids"].split(";") if x))
            checked += 1
        self.assertGreater(checked, 50)
        legacy = Skill.objects.get(slug="sat-central-ideas")
        self.assertEqual(legacy.map_skill.code, "BOTH-READ-U01-S01")

    def test_fallbacks_example_rows_and_recomputing(self):
        bank = list(Question.all_objects.filter(form_section__isnull=True, diagnostic_module__isnull=True).order_by("id"))
        q_sub, q_old = bank[0], next(q for q in bank[1:] if q.skill_id != bank[0].skill_id)
        q_ex = next(q for q in bank if q.skill_id not in (q_sub.skill_id, q_old.skill_id))
        Question.all_objects.filter(pk=q_sub.pk).update(subskill_code="test.sub")

        def crosswalk(sub_target):
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                with (root / "question-skill-map.csv").open("w", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["question_slug", "source", "subskill_code", "old_skill_slug", "skill_id", "secondary_skill_ids", "rule"])
                    w.writerow([q_ex.slug, "example", "", "", "ACT-SCI-U01-S01", "", "x"])  # used: the question exists
                    w.writerow(["ex-missing", "example", "", "", "ACT-SCI-U01-S02", "", "x"])  # skipped quietly
                (root / "subskill-crosswalk.csv").write_text(f"subskill_code,new_skill_id,notes\ntest.sub,{sub_target},\n")
                (root / "skill-crosswalk.csv").write_text(f"old_skill_slug,new_skill_id,notes\n{q_old.skill.slug},BOTH-MATH-U02-S01,\n")
                return apply_crosswalk(root)

        report = crosswalk("ACT-MATH-U01-S02")
        code = lambda q: Question.all_objects.get(pk=q.pk).map_skill.code  # noqa: E731
        self.assertEqual((code(q_sub), code(q_old), code(q_ex)), ("ACT-MATH-U01-S02", "BOTH-MATH-U02-S01", "ACT-SCI-U01-S01"))
        self.assertEqual(report["rules"]["subskill-crosswalk.csv"], 1)
        self.assertNotIn("question ex-missing", report["not_in_db"])
        self.assertTrue(report["unmapped"])  # nothing names the other legacy skills in this fixture
        crosswalk("ACT-MATH-U01-S03")  # a later crosswalk fix reaches fallback-tagged questions
        self.assertEqual(code(q_sub), "ACT-MATH-U01-S03")

    def test_loaded_lessons_list_course_map_skills(self):
        apply_crosswalk()
        lessons = list(Lesson.all_objects.prefetch_related("skills"))
        self.assertTrue(lessons)
        for lesson in lessons:
            want = sorted({s.map_skill.code for s in Skill.objects.filter(lessons=lesson).select_related("map_skill") if s.map_skill_id})
            self.assertTrue(want, lesson.slug)
            self.assertEqual(lesson.skill_ids, want)

    def test_never_saves_answers(self):
        """Lane 6 updates knowledge from post_save on Answer; the crosswalk must not fire it."""
        from django.db.models.signals import post_save, pre_save

        fired = []
        receiver = lambda sender, **kw: fired.append(kw["instance"])  # noqa: E731
        for sig in (pre_save, post_save):
            sig.connect(receiver, sender=Answer, weak=False)
        try:
            apply_crosswalk()
            apply_crosswalk()
        finally:
            for sig in (pre_save, post_save):
                sig.disconnect(receiver, sender=Answer)
        self.assertEqual(fired, [])

    def test_dry_run_writes_nothing_and_second_run_changes_nothing(self):
        before = snapshot()
        out = run("apply_skill_crosswalk", "--dry-run")
        self.assertIn("Dry run", out)
        self.assertEqual(snapshot(), before)
        apply_crosswalk()
        after = snapshot()
        report = apply_crosswalk()
        self.assertEqual(report["tally"].changes(), 0)
        self.assertEqual(snapshot(), after)
        import_course_map()
        self.assertEqual(snapshot(), after)


def write_manifest(path, rows):
    with Path(path).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in MANIFEST_COLUMNS})


def video_row(video_id="BOTH-MATH-U02-S01-EXP-01", **kw):
    return {"video_id": video_id, "title": "Slope from two points", "type": video_id.split("-")[-2], "test": video_id.split("-")[0],
            "section": video_id.split("-")[1], "unit_id": "-".join(video_id.split("-")[:3]), "skill_ids": "BOTH-MATH-U02-S01",
            "lesson_slugs": "both-math-slope", "target_minutes": "4", "priority": "1", "status": "spec_ready",
            "spec_path": f"content/videos/specs/{video_id}.md", **kw}


class VideoManifestTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.path = Path(self.tmp.name) / "manifest.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def test_import_is_idempotent_and_only_writes_videos(self):
        write_manifest(self.path, [
            video_row(),
            video_row("ACT-ENG-U00-STRAT-01", skill_ids="ACT-ENG-U00-S01;ACT-ENG-U00-S02", target_minutes="12.5",
                      depends_on="BOTH-MATH-U02-S01-EXP-01", status="published", mux_playback_id="abcDEF123", updated_at="2026-12-20"),
        ])
        before = {k: v for k, v in snapshot().items() if not k.startswith("video")}
        tally, _ = import_manifest(self.path)
        self.assertEqual(tally.counts["videos"]["created"], 2)
        v = Video.objects.get(video_id="ACT-ENG-U00-STRAT-01")
        self.assertEqual(v.skill_ids, ["ACT-ENG-U00-S01", "ACT-ENG-U00-S02"])
        self.assertEqual((v.unit.code, v.target_minutes, v.depends_on, str(v.updated_at)), ("ACT-ENG-U00", 12.5, ["BOTH-MATH-U02-S01-EXP-01"], "2026-12-20"))
        self.assertTrue(v.playable)
        self.assertFalse(Video.objects.get(video_id="BOTH-MATH-U02-S01-EXP-01").playable)
        self.assertEqual({k: v for k, v in snapshot().items() if not k.startswith("video")}, before)
        after = snapshot()
        tally, _ = import_manifest(self.path)
        self.assertEqual(tally.changes(), 0)
        self.assertEqual(snapshot(), after)

    def test_planned_is_valid_and_never_plays_and_empty_status_is_rejected(self):
        write_manifest(self.path, [video_row(status="planned", spec_path="", mux_playback_id="Mux01")])
        import_manifest(self.path)
        v = Video.objects.get()
        self.assertEqual(v.status, "planned")
        self.assertFalse(v.playable)
        write_manifest(self.path, [video_row(status="")])
        with self.assertRaises(CommandError):
            import_manifest(self.path)

    def test_generation_fields_come_from_the_manifest_and_rows_are_never_deleted(self):
        write_manifest(self.path, [video_row(), video_row("BOTH-MATH-U02-S01-WALK-01")])
        import_manifest(self.path)
        write_manifest(self.path, [video_row(status="uploaded", mux_playback_id="Mux01", updated_at="2026-12-28")])
        tally, notes = import_manifest(self.path)
        self.assertEqual(tally.counts["videos"]["updated"], 1)
        v = Video.objects.get(video_id="BOTH-MATH-U02-S01-EXP-01")
        self.assertEqual((v.status, v.mux_playback_id, str(v.updated_at)), ("uploaded", "Mux01", "2026-12-28"))
        self.assertTrue(Video.objects.filter(video_id="BOTH-MATH-U02-S01-WALK-01").exists())
        self.assertIn("left in place", " ".join(notes))

    def test_dry_run_writes_nothing(self):
        write_manifest(self.path, [video_row()])
        out = run("import_video_manifest", "--file", str(self.path), "--dry-run")
        self.assertIn("Would make 1 change", out)
        self.assertFalse(Video.objects.exists())

    def test_bad_rows_stop_the_import(self):
        write_manifest(self.path, [video_row(), video_row("BOTH-MATH-U02-S01-EXP-02", skill_ids="NOPE-1", status="done", type="WALK")])
        with self.assertRaises(CommandError) as e:
            import_manifest(self.path)
        msg = str(e.exception)
        for part in ("NOPE-1", "status must be", "doesn't match the video_id"):
            self.assertIn(part, msg)
        self.assertFalse(Video.objects.exists())

    def test_header_must_be_exactly_the_contract(self):
        self.path.write_text("video_id,title\nBOTH-MATH-U02-S01-EXP-01,x\n")
        with self.assertRaises(CommandError):
            import_manifest(self.path)
        with self.assertRaises(CommandError):
            import_manifest(Path(self.tmp.name) / "missing.csv")


class LessonVideoSlotTests(TestCase):
    VID = "BOTH-MATH-U02-S01-EXP-01"

    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()
        steps = [{"kind": "video", "title": "Slope", "provider": "mux", "video_id": cls.VID, "minutes": 4},
                 {"kind": "idea", "title": "Recap", "body": ["Rise over run."]}]
        cls.lesson = Lesson.objects.create(chapter=Chapter.objects.first(), slug="k0-video-lesson", title="Slope", steps=steps)
        cls.lesson.skills.set([Skill.objects.get(code="BOTH-MATH-U02-S01")])

    def setUp(self):
        self.client.force_login(make_user("k0-video@example.com"))
        self.tmp = TemporaryDirectory()
        self.path = Path(self.tmp.name) / "manifest.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def slot(self):
        return self.client.get(f"/api/learning/lessons/{self.lesson.slug}/").json()["steps"][0]

    def test_slot_plays_once_the_manifest_row_has_a_mux_id(self):
        s = self.slot()
        self.assertEqual((s["video"], s["provider"], s["video_id"]), (self.VID, "mux", ""))  # coming soon: no manifest row
        write_manifest(self.path, [video_row(self.VID)])
        import_manifest(self.path)
        self.assertEqual(self.slot()["video_id"], "")  # in the manifest, not uploaded yet
        write_manifest(self.path, [video_row(self.VID, status="uploaded", mux_playback_id="PlaybackXyz123")])
        import_manifest(self.path)
        self.assertEqual(self.slot()["video_id"], "")  # uploaded is not published yet
        write_manifest(self.path, [video_row(self.VID, status="published", mux_playback_id="PlaybackXyz123")])
        import_manifest(self.path)
        self.assertEqual(self.slot()["video_id"], "PlaybackXyz123")
        write_manifest(self.path, [video_row(self.VID, status="retired", mux_playback_id="PlaybackXyz123")])
        import_manifest(self.path)
        self.assertEqual(self.slot()["video_id"], "")

    def test_provider_ids_still_play_as_before(self):
        steps = [{**self.lesson.steps[0], "provider": "youtube", "video_id": "dQw4w9WgXcQ"}]
        Lesson.objects.filter(pk=self.lesson.pk).update(steps=steps)
        s = self.slot()
        self.assertEqual((s["provider"], s["video_id"]), ("youtube", "dQw4w9WgXcQ"))
        self.assertNotIn("video", s)

    def test_lesson_skill_ids_and_behaviors(self):
        self.assertEqual(self.lesson.skill_ids, ["BOTH-MATH-U02-S01"])
        self.lesson.behaviors = ["pacing_too_slow"]
        self.lesson.full_clean()
        self.lesson.behaviors = ["sleepy"]
        with self.assertRaises(Exception):
            self.lesson.full_clean()
        unit = Domain.objects.get(code="BOTH-MATH-U02")
        self.assertIn("BOTH-MATH-U02-S01", unit.skill_ids)

    def test_manifest_ids_need_the_mux_provider(self):
        bad = [{"kind": "video", "title": "Slope", "provider": "youtube", "video_id": self.VID, "minutes": 4}]
        ctx = Context(question_exists=lambda s: True)
        problems = validate_steps(bad, ctx)
        self.assertTrue(any("Mux" in p for p in problems), problems)
        self.assertEqual(validate_steps([{**bad[0], "provider": "mux"}], ctx), [])
