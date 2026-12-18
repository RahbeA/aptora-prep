"""Publish queue (ops/publish_queue.py) and the prerequisite lock fix (learning/mastery.py, learning/courses.py).

Drafts and solver files are written to temporary folders here; Lane 5's real files are never read."""
import json
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from django.core.cache import cache
from django.test import TestCase

from learning.course_drafts import load_drafts
from learning.management.commands.import_course_map import import_course_map
from learning.models import Domain, FlashDeck, Lesson, Question, Skill, StudyProfile
from learning.publishing import set_lesson_status
from learning.tests import load_content, make_user

from . import publish_queue as pq
from . import totp
from .models import AuditEvent
from .tests import PW, make_admin

U90, U99, DESMOS, ENG1, MATH2, SCI = ("ACT-ENG-U90-S01", "ACT-ENG-U99-S01", "BOTH-MATH-U00-S01", "ACT-ENG-U01-S01",
                                      "ACT-MATH-U02-S01", "ACT-SCI-U01-S01")
PREREQ = "BOTH-MATH-U06-S01"  # a hard prerequisite of ACT-MATH-U02-S01, in another unit


def unit_of(code):
    return code.rsplit("-", 1)[0]


def q(slug, skill, diff=3):
    return {"slug": slug, "kind": "mcq", "skill_id": skill, "difficulty": diff, "test_format": "ACT", "desmos_able": False,
            "est_seconds": 40, "prompt": f"Prompt {slug}?", "choices": ["a", "b", "c", "d"], "answer": 1,
            "explanation": "Because.", "trap_codes": {}}


def lesson(skill, n=10):
    slug = Skill.objects.get(code=skill).lesson_slug
    qs = [q(f"{slug[:40]}-q{i}", skill) for i in range(1, n + 1)]
    return {
        "slug": slug, "title": f"Lesson {skill}", "minutes": 12, "status": "draft", "unit_id": unit_of(skill),
        "skill_ids": [skill], "behaviors": [], "interactives": [], "videos": [],
        "steps": [
            {"kind": "idea", "label": "Trap spotlight", "title": "The trap", "body": ["Watch out.", "Really."]},
            {"kind": "check", "question": qs[0]["slug"]},
            {"kind": "mastery", "label": "Mastery", "title": "Mastery", "skills": [skill], "count": 5, "pass_pct": 80},
            {"kind": "cheatsheet", "title": "Cheat sheet", "sections": [{"title": "Rules", "items": ["One."]}]},
        ],
        "questions": qs,
        "flashcards": [{"front": f"F{i}", "back": f"B{i}"} for i in range(1, 4)],
    }


def solved(entry_slug, key="B", a="B", b="B", agree=True, work="Worked it out."):
    return {"slug": entry_slug, "key": key, "solver_a": {"answer": a, "work": work}, "solver_b": {"answer": b, "work": work},
            "agree": agree, "notes": ""}


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()
        cls.drafts = tempfile.TemporaryDirectory()
        root = Path(cls.drafts.name)
        cls.lessons = {}
        for skill in (MATH2, ENG1, DESMOS, U99, U90, SCI, PREREQ):
            data = lesson(skill)
            cls.lessons[skill] = data
            d = root / unit_of(skill)
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{skill}.json").write_text(json.dumps(data), encoding="utf-8")
        _n, _nq, problems = load_drafts(root)
        assert not problems, problems

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.drafts.cleanup()

    def setUp(self):
        cache.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.patch = mock.patch.object(pq, "SOLUTIONS_ROOT", Path(self.tmp.name))
        self.patch.start()
        self.owner = make_admin()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def solve(self, skill, change=None):
        data = self.lessons[skill]
        entries = [solved(x["slug"]) for x in data["questions"]]
        if change:
            change(entries)
        d = Path(self.tmp.name) / unit_of(skill) / "solutions"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{skill}.json").write_text(json.dumps({"unit_id": unit_of(skill), "skill_id": skill, "lesson_slug": data["slug"],
                                                     "questions": entries}), encoding="utf-8")

    def sign_in(self, admin=None):
        admin = admin or self.owner
        admin.totp_secret, admin.totp_enabled = totp.new_secret(), True
        admin.save()
        self.client.logout()
        r = self.client.post("/api/ops/auth/login/", {"email": admin.user.email, "password": PW, "code": totp.now_code(admin.totp_secret)},
                             content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)

    def act(self, unit, action="publish", **body):
        page = self.client.get(f"/api/ops/publish-queue/{unit}/").json()
        data = {"confirm": unit, "reason": "Spot-checked", "lessons": page["counts"]["lessons"], "questions": page["counts"]["questions"],
                "content_hash": page["content_hash"], **body}
        return self.client.post(f"/api/ops/publish-queue/{unit}/{action}/", data, content_type="application/json")


class OrderTests(Base):
    def test_strategy_and_test_week_first_then_u00_then_cold_start(self):
        self.sign_in()
        r = self.client.get("/api/ops/publish-queue/")
        self.assertEqual(r.status_code, 200, r.content)
        order = [r.json()["current"]["code"]] + [u["code"] for u in r.json()["upcoming"]]
        self.assertEqual(order[:3], ["ACT-ENG-U90", "ACT-ENG-U99", "BOTH-MATH-U00"])
        self.assertNotIn("ACT-SCI-U01", order)  # Science is never in the queue (and never loads)
        self.assertEqual(set(order[3:]), {"ACT-ENG-U01", "ACT-MATH-U02", "BOTH-MATH-U06"})
        # No reference form here: a tie on points, so prerequisite depth decides (BOTH-MATH-U06 unlocks ACT-MATH-U02).
        self.assertLess(order.index("BOTH-MATH-U06"), order.index("ACT-MATH-U02"))

    def test_cold_start_points_order_content_units(self):
        from knowledge import predictor

        gains = {"skills": {ENG1: 2.0, MATH2: 0.5, PREREQ: 0.1}, "pace": {}}
        with mock.patch.object(predictor, "gains", return_value=gains):
            rows, basis = pq.ordered_units()
        self.assertEqual(basis, "predicted_points")
        codes = [u.code for u, _ in rows]
        self.assertEqual(codes[:3], ["ACT-ENG-U90", "ACT-ENG-U99", "BOTH-MATH-U00"])
        # ACT-ENG-U01 is worth most. BOTH-MATH-U06 is the hard prerequisite of ACT-MATH-U02, so at cold start the
        # recommender sends students there first and it carries U02's value: it ties U02 and wins on depth.
        self.assertEqual(codes[3:], ["ACT-ENG-U01", "BOTH-MATH-U06", "ACT-MATH-U02"])

    def test_published_units_leave_the_queue(self):
        for l in Lesson.all_objects.filter(chapter__domain__code="ACT-ENG-U90"):
            set_lesson_status(l, "published")
        codes = [u.code for u, _ in pq.ordered_units()[0]]
        self.assertNotIn("ACT-ENG-U90", codes)
        self.assertEqual(codes[0], "ACT-ENG-U99")


class SampleTests(Base):
    def test_sample_is_stable_and_differs_between_units(self):
        self.sign_in()
        a = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()["sample"]
        self.assertEqual(a, self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()["sample"])
        self.assertEqual(len(a["questions"]), 1)  # 10% of 10
        self.assertEqual(a["lesson"], self.lessons[ENG1]["slug"])
        slugs = [f"q{i}" for i in range(40)]
        x, y = pq.sample_for("ACT-ENG-U01", slugs, ["l1", "l2"]), pq.sample_for("ACT-MATH-U02", slugs, ["l1", "l2"])
        self.assertEqual(len(x["questions"]), 4)
        self.assertEqual(x, pq.sample_for("ACT-ENG-U01", list(reversed(slugs)), ["l2", "l1"]))
        self.assertNotEqual(x["questions"], y["questions"])
        self.assertEqual(len(pq.sample_for("U", ["a"], ["l"])["questions"]), 1)  # at least one


class SolverTests(Base):
    def test_missing_file_blocks_and_is_flagged(self):
        self.sign_in()
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        self.assertFalse(p["can_publish"])
        self.assertEqual(p["lessons"][0]["solutions_file"], {"path": f"ACT-ENG-U01/solutions/{ENG1}.json", "state": "missing"})
        self.assertIn("Solutions file is missing.", p["lessons"][0]["questions"][0]["solver"]["problems"])
        r = self.act("ACT-ENG-U01")
        self.assertEqual(r.status_code, 400, r.content)
        self.assertEqual(Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).status, "draft")

    def test_missing_entry_missing_work_disagreement_and_changed_key(self):
        def change(e):
            e.pop()  # q10: no entry
            e[0]["agree"] = False
            e[1]["solver_b"]["work"] = ""
            e[2]["key"] = "C"
            e[3]["key"] = 1  # index form of B: fine
            e[4]["key"] = "b"  # choice text: fine

        self.solve(ENG1, change)
        self.sign_in()
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        states = [x["solver"]["state"] for x in p["lessons"][0]["questions"]]
        self.assertEqual(states, ["disagree", "missing", "key_changed", "ok", "ok", "ok", "ok", "ok", "ok", "missing"])
        self.assertFalse(p["can_publish"])
        self.assertEqual(len(p["blockers"]), 4)
        self.assertEqual(self.act("ACT-ENG-U01").status_code, 400)

    def test_a_resolved_disagreement_is_publishable(self):
        def change(e):
            e[0].update(agree=False, solver_b={"answer": "C", "work": "Picked C."},
                        resolved={"by": "Reviewer", "note": "B is right: C misreads the question."})
            e[1].update(agree=False, key="C", resolved={"by": "Reviewer", "note": "Checked."})  # key changed: still blocks
            e[2].update(agree=False, resolved={"by": "Reviewer", "note": " "})  # no note: not a resolution

        self.solve(ENG1, change)
        self.sign_in()
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        qs = p["lessons"][0]["questions"]
        self.assertEqual([x["solver"]["state"] for x in qs[:4]], ["resolved", "key_changed", "disagree", "ok"])
        self.assertEqual(qs[0]["solver"]["resolved"], {"by": "Reviewer", "note": "B is right: C misreads the question."})
        self.assertEqual(qs[0]["solver"]["b"]["work"], "Picked C.")
        self.assertEqual(qs[0]["solver"]["problems"], [])
        self.assertEqual(len(p["blockers"]), 2)

        def only_resolved(e):
            e[0].update(agree=False, resolved={"by": "Reviewer", "note": "Key confirmed."})

        self.solve(ENG1, only_resolved)
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        self.assertTrue(p["can_publish"], p["blockers"])
        summary = pq._summary(Domain.objects.get(code="ACT-ENG-U01"), {})
        self.assertEqual((summary["solver"]["resolved"], summary["solver"]["ok"], summary["ready"]), (1, 9, True))
        self.assertEqual(self.act("ACT-ENG-U01").status_code, 200)
        self.assertEqual(Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).status, "published")

    def test_key_matching(self):
        x = Question.all_objects.get(slug=self.lessons[ENG1]["questions"][0]["slug"])
        self.assertEqual([pq.key_matches(x, v) for v in ("B", "b", 1, "1", "A", "zzz", None)], [True, True, True, True, False, None, None])
        spr = Question(kind="spr", spr_answers=["3", "3.0"], choices=[], answer=0)
        self.assertEqual([pq.key_matches(spr, v) for v in ("3", ["3", "3.0"], ["3"], "4")], [True, True, False, False])


class PublishTests(Base):
    def test_owner_publishes_one_unit_in_one_go_with_an_audit_record(self):
        self.solve(ENG1)
        self.sign_in()
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        self.assertTrue(p["can_publish"], p["blockers"])
        self.assertEqual(p["counts"], {"lessons": 1, "questions": 10, "published_lessons": 0})
        self.assertEqual(self.act("ACT-ENG-U01", confirm="ACT-ENG-U02").status_code, 400)  # wrong typed unit
        self.assertEqual(self.act("ACT-ENG-U01", reason="").status_code, 400)
        self.assertEqual(self.act("ACT-ENG-U01", questions=9).status_code, 409)  # stale page
        r = self.act("ACT-ENG-U01")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["changed"], {"lessons": 1, "questions": 10, "decks": 1})
        slug = self.lessons[ENG1]["slug"]
        self.assertEqual(Lesson.all_objects.get(slug=slug).status, "published")
        self.assertEqual(set(Question.all_objects.filter(skill__code=ENG1).values_list("status", flat=True)), {"published"})
        self.assertEqual(FlashDeck.all_objects.get(slug=ENG1.lower()).status, "published")
        self.assertFalse(Lesson.all_objects.get(slug=slug).console_edited)  # status only; load_content keeps syncing it
        # Other units untouched
        self.assertEqual(set(Lesson.all_objects.exclude(chapter__domain__code="ACT-ENG-U01").filter(
            chapter__domain__code__isnull=False).values_list("status", flat=True)), {"draft"})
        self.assertEqual(set(Question.all_objects.filter(skill__code=MATH2).values_list("status", flat=True)), {"draft"})
        ev = AuditEvent.objects.get(action="content.unit_published")
        self.assertEqual((ev.target_id, ev.actor_id, ev.reason, ev.after["questions"], ev.after["lessons"]),
                         ("ACT-ENG-U01", self.owner.user_id, "Spot-checked", 10, [slug]))
        # Idempotent: again changes nothing and writes no second record
        r = self.client.post("/api/ops/publish-queue/ACT-ENG-U01/publish/", {"confirm": "ACT-ENG-U01", "reason": "Again please"},
                             content_type="application/json")
        self.assertEqual(r.json()["changed"], {"lessons": 0, "questions": 0, "decks": 0})
        self.assertEqual(AuditEvent.objects.filter(action="content.unit_published").count(), 1)

    def test_a_publish_confirmed_on_an_out_of_date_page_is_refused(self):
        self.solve(ENG1)
        self.sign_in()
        page = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        self.assertEqual(page["content_hash"], self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()["content_hash"])
        body = {"confirm": "ACT-ENG-U01", "reason": "Spot-checked", "lessons": page["counts"]["lessons"],
                "questions": page["counts"]["questions"], "content_hash": page["content_hash"]}
        slug = self.lessons[ENG1]["questions"][3]["slug"]
        for change in ({"prompt": "A new prompt nobody reviewed?"}, {"choices": ["a", "b", "c", "e"]}):
            before = Question.all_objects.filter(slug=slug).values(*change).first()
            Question.all_objects.filter(slug=slug).update(**change)
            r = self.client.post("/api/ops/publish-queue/ACT-ENG-U01/publish/", body, content_type="application/json")
            self.assertEqual(r.status_code, 409, change)
            Question.all_objects.filter(slug=slug).update(**before)
        self.assertEqual(self.client.post("/api/ops/publish-queue/ACT-ENG-U01/publish/", {**body, "content_hash": "x"},
                                          content_type="application/json").status_code, 409)
        self.assertEqual(Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).status, "draft")
        r = self.client.post("/api/ops/publish-queue/ACT-ENG-U01/publish/", body, content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)  # unchanged again: the page's hash is current

    def test_archived_draft_questions_stay_drafts(self):
        self.solve(ENG1)
        slug = self.lessons[ENG1]["questions"][4]["slug"]
        Question.all_objects.filter(slug=slug).update(archived=True)
        self.sign_in()
        r = self.act("ACT-ENG-U01")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["changed"]["questions"], 9)
        self.assertEqual(Question.all_objects.get(slug=slug).status, "draft")

    def test_a_skill_from_another_unit_shows_before_confirming(self):
        self.solve(ENG1)
        Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).skills.add(Skill.objects.get(code=MATH2))
        self.sign_in()
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        self.assertFalse(p["can_publish"])
        self.assertIn(f"Skill {MATH2} belongs to another unit (ACT-MATH-U02).", p["lessons"][0]["problems"])
        self.assertEqual(self.act("ACT-ENG-U01").status_code, 400)

    def test_publish_actions_are_throttled(self):
        from django.conf import settings
        from django.core.cache import cache
        from rest_framework.throttling import ScopedRateThrottle

        self.assertEqual(pq.UnitActionView.throttle_scope, "ops_publish")
        self.assertIn("ops_publish", settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"])
        self.sign_in()
        cache.clear()
        with mock.patch.dict(ScopedRateThrottle.THROTTLE_RATES, {"ops_publish": "2/hour"}):
            codes = [self.act("ACT-ENG-U01", confirm="wrong").status_code for _ in range(3)]
        cache.clear()
        self.assertEqual(codes[:2], [400, 400])  # refused on the confirm, but each one counts
        self.assertEqual(codes[2], 429)

    def test_console_edited_rows_are_left_alone(self):
        self.solve(ENG1)
        x = Question.all_objects.get(slug=self.lessons[ENG1]["questions"][2]["slug"])
        Question.all_objects.filter(pk=x.pk).update(console_edited=True, prompt="Edited in the console")
        self.sign_in()
        self.assertEqual(self.act("ACT-ENG-U01").status_code, 200)
        x.refresh_from_db()
        self.assertEqual((x.console_edited, x.prompt, x.status), (True, "Edited in the console", "published"))

    def test_only_owners(self):
        self.solve(ENG1)
        admin = make_admin("helper@aptora.test", role="admin")
        self.sign_in(admin)
        self.assertEqual(self.client.get("/api/ops/publish-queue/").status_code, 200)  # admins can look
        self.assertEqual(self.act("ACT-ENG-U01").status_code, 403)
        self.client.logout()
        self.client.force_login(make_user("pqstudent@example.com"))
        self.assertEqual(self.client.get("/api/ops/publish-queue/").status_code, 403)
        self.assertEqual(Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).status, "draft")

    def test_failure_rolls_back_the_whole_unit(self):
        self.solve(ENG1)
        self.sign_in()
        with mock.patch.object(pq, "set_lesson_status", side_effect=[ValueError("boom")]):
            self.assertEqual(self.act("ACT-ENG-U01").status_code, 400)
        self.assertEqual(Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).status, "draft")
        self.assertFalse(AuditEvent.objects.filter(action="content.unit_published").exists())

    def test_unpublish_unit(self):
        self.solve(ENG1)
        self.sign_in()
        self.act("ACT-ENG-U01")
        r = self.act("ACT-ENG-U01", action="unpublish")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(Lesson.all_objects.get(slug=self.lessons[ENG1]["slug"]).status, "draft")
        self.assertEqual(set(Question.all_objects.filter(skill__code=ENG1).values_list("status", flat=True)), {"draft"})
        self.assertTrue(AuditEvent.objects.filter(action="content.unit_unpublished", target_id="ACT-ENG-U01").exists())

    def test_unit_page_shows_lessons_steps_cards_and_questions(self):
        self.sign_in()
        p = self.client.get("/api/ops/publish-queue/ACT-ENG-U01/").json()
        les = p["lessons"][0]
        self.assertEqual(les["steps"][0]["fields"], [{"name": "body", "lines": ["Watch out.", "Really."]}])
        self.assertEqual([c["front"] for c in les["flashcards"]], ["F1", "F2", "F3"])
        first = les["questions"][0]
        self.assertEqual((first["key_text"], first["choices"], first["explanation"]), ("B. b", ["a", "b", "c", "d"], "Because."))
        self.assertEqual(self.client.get("/api/ops/publish-queue/ACT-SCI-U01/").status_code, 404)


class PrerequisiteLockTests(Base):
    """A published lesson whose prerequisite's lesson is still a draft must not lock or link to a missing page."""

    def setUp(self):
        super().setUp()
        self.lesson = Lesson.all_objects.get(slug=self.lessons[MATH2]["slug"])
        set_lesson_status(self.lesson, "published")
        self.student = make_user("prereqstudent@example.com")
        StudyProfile.objects.get_or_create(user=self.student)
        self.client.force_login(self.student)
        self.pre = Skill.objects.get(code=PREREQ)

    def test_draft_prerequisite_does_not_lock_or_link(self):
        self.assertIn(self.pre, Skill.objects.get(code=MATH2).prerequisites.all())
        r = self.client.get(f"/api/learning/lessons/{self.lesson.slug}/").json()
        self.assertEqual((r["locked"], r["blocking"]), (False, []))
        ch = self.client.get(f"/api/learning/chapters/{self.lesson.chapter.slug}/")
        if ch.status_code == 200:
            self.assertFalse(ch.json()["locked"])
            self.assertNotIn(self.pre.slug, [p["slug"] for p in ch.json()["prerequisites"]])
        skill = self.client.get(f"/api/learning/skills/{Skill.objects.get(code=MATH2).slug}/").json()
        self.assertNotIn(self.pre.slug, [p["slug"] for p in skill["prerequisites"]])
        self.assertEqual(self.client.get(f"/api/learning/skills/{self.pre.slug}/").status_code, 404)

    def test_once_the_prerequisite_is_published_it_locks_and_links(self):
        set_lesson_status(Lesson.all_objects.get(slug=self.lessons[PREREQ]["slug"]), "published")
        r = self.client.get(f"/api/learning/lessons/{self.lesson.slug}/").json()
        self.assertTrue(r["locked"])
        self.assertEqual([b["slug"] for b in r["blocking"]], [self.pre.slug])
        self.assertEqual(self.client.get(f"/api/learning/skills/{self.pre.slug}/").status_code, 200)


REAL_SOLUTIONS = Path(__file__).resolve().parent / "fixtures" / "publish_queue"  # copies of Lane 5's U99 files (PR #109)


class RealSolutionsTests(TestCase):
    """The real ACT-ENG-U99 drafts with Lane 5's solver files: every kind reads, no false "key changed"."""

    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()
        cls.tmp = tempfile.TemporaryDirectory()
        shutil.copytree(Path(pq.DRAFTS_DIR) / "ACT-ENG-U99", Path(cls.tmp.name) / "ACT-ENG-U99",
                        ignore=shutil.ignore_patterns("solutions"))
        _n, _nq, problems = load_drafts(Path(cls.tmp.name))
        assert not problems, problems

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.tmp.cleanup()

    def test_u99_matches_solutions_check(self):
        with mock.patch.object(pq, "SOLUTIONS_ROOT", REAL_SOLUTIONS):
            p = pq.unit_payload(Domain.objects.get(code="ACT-ENG-U99"))
        qs = [x for l in p["lessons"] for x in l["questions"]]
        kinds = {x["kind"] for x in qs}
        self.assertEqual(kinds, {"mcq", "spr", "order", "match", "highlight", "tap_fix", "spot_mistake"})
        states = {}
        for x in qs:
            states.setdefault(x["solver"]["state"], []).append(x["slug"])
        self.assertEqual(len(qs), 48)
        self.assertEqual(states.get("resolved"), ["act-eng-u99-s04-check-wake"])  # Lane 5's review (#127)
        self.assertNotIn("disagree", states)
        self.assertNotIn("key_changed", states)
        self.assertNotIn("missing", states)
        self.assertEqual(len(states["ok"]), 47)
        self.assertEqual([x["slug"] for x in qs if x["solver"]["warnings"] and x["solver"]["state"] == "ok"], [])
        self.assertTrue(p["can_publish"], p["blockers"])
        self.assertEqual(p["blockers"], [])

    def test_u99_blocks_again_without_the_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(REAL_SOLUTIONS / "ACT-ENG-U99", Path(tmp) / "ACT-ENG-U99")
            path = Path(tmp) / "ACT-ENG-U99" / "solutions" / "ACT-ENG-U99-S04.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            for e in data["questions"]:
                if e["slug"] == "act-eng-u99-s04-check-wake":
                    e.pop("resolved")
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(pq, "SOLUTIONS_ROOT", Path(tmp)):
                p = pq.unit_payload(Domain.objects.get(code="ACT-ENG-U99"))
        states = [x["solver"]["state"] for l in p["lessons"] for x in l["questions"]]
        self.assertEqual((states.count("ok"), states.count("disagree")), (47, 1))
        self.assertFalse(p["can_publish"])
