"""Loading Lane 5's course-map drafts (learning/course_drafts.py)."""
import json
import tempfile
from pathlib import Path

from django.test import TestCase

from learning.blocks import Context, validate_steps
from learning.course_drafts import difficulty, load_drafts
from learning.management.commands.import_course_map import import_course_map
from learning.models import FlashCard, FlashDeck, Lesson, Question, Skill, StudyProfile
from learning.tests import load_content, make_user

SKILL = "ACT-ENG-U90-S01"


def q(slug, diff, skill=SKILL, **extra):
    return {"slug": slug, "kind": "mcq", "skill_id": skill, "difficulty": diff, "test_format": "ACT", "desmos_able": False,
            "est_seconds": 40, "prompt": f"Prompt {slug}?", "choices": ["a", "b", "c", "d"], "answer": 1,
            "explanation": "Because.", "trap_codes": {"0": "SIGN_FLIP"}, **extra}


def lesson(slug, unit="ACT-ENG-U90", skill=SKILL, questions=None, **extra):
    qs = questions if questions is not None else [q(f"{slug}-q{i}", d) for i, d in enumerate((1, 2, 3, 4, 5, 3), 1)]
    return {
        "slug": slug, "title": "Whole-test pacing", "minutes": 20, "status": "draft", "unit_id": unit,
        "skill_ids": [skill], "behaviors": ["pacing_too_slow"], "interactives": [], "videos": [],
        "steps": [
            {"kind": "idea", "label": "Trap spotlight", "title": "The trap", "body": ["Watch out."]},
            {"kind": "desmos", "label": "Desmos", "title": "Find it", "prompt": "Where do they cross?",
             "expressions": [{"latex": "y=2x+1"}, {"latex": "y=-x+7"}],
             "viewport": {"xmin": -10, "xmax": 10, "ymin": -10, "ymax": 10},
             "steps": ["Type both lines.", "Click the intersection."], "check": {"type": "point", "answer": [2, 5]},
             "when_faster": "When the lines are messy."},
            {"kind": "check", "question": qs[0]["slug"]} if qs else {"kind": "idea", "title": "x", "body": ["y"]},
            {"kind": "mastery", "label": "Mastery", "title": "Mastery", "skills": [skill], "count": 5, "pass_pct": 80},
            {"kind": "cheatsheet", "title": "Cheat sheet", "sections": [{"title": "Rules", "items": ["One."]}]},
        ],
        "questions": qs,
        "flashcards": [{"front": "Front 1", "back": "Back 1"}, {"front": "Front 2", "back": "Back 2", "example": "Ex"},
                       {"front": "Front 3", "back": "Back 3"}],
        **extra,
    }


class CourseDraftTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        import_course_map()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.slug = Skill.objects.get(code=SKILL).lesson_slug

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, data, unit=None, name=None):
        d = self.root / (unit or data["unit_id"])
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{name or data['skill_ids'][0]}.json").write_text(json.dumps(data), encoding="utf-8")

    def test_difficulty_map(self):
        self.assertEqual([difficulty(n) for n in (1, 2, 3, 4, 5)], ["easy", "easy", "medium", "hard", "hard"])
        with self.assertRaises(ValueError):
            difficulty(6)

    def test_a_draft_loads_as_a_hidden_draft_with_its_questions_and_deck(self):
        self.write(lesson(self.slug))
        n, nq, problems = load_drafts(self.root)
        self.assertEqual((n, nq, problems), (1, 6, {}))
        obj = Lesson.all_objects.get(slug=self.slug)
        self.assertEqual(obj.status, Lesson.Status.DRAFT)
        self.assertFalse(Lesson.objects.filter(slug=self.slug).exists())
        self.assertEqual(obj.chapter.slug, SKILL.lower())
        self.assertEqual(obj.chapter.domain.code, "ACT-ENG-U90")
        self.assertEqual(list(obj.skills.values_list("code", flat=True)), [SKILL])
        self.assertEqual(obj.behaviors, ["pacing_too_slow"])
        kinds = [s["kind"] for s in obj.steps]
        self.assertEqual(kinds, ["idea", "desmos", "check", "mastery", "cards", "cheatsheet"])
        self.assertEqual(obj.steps[3]["skills"], [SKILL.lower()])  # course-map ID -> skill slug
        self.assertEqual(obj.steps[4]["deck"], SKILL.lower())
        self.assertEqual(validate_steps(obj.steps, Context(lambda s: Question.all_objects.filter(slug=s).exists(),
                         deck_exists=lambda d: FlashDeck.all_objects.filter(slug=d).exists(),
                         skill_exists=lambda k: Skill.objects.filter(slug=k).exists())), [])
        qs = {x.slug: x for x in Question.all_objects.filter(slug__startswith=self.slug)}
        self.assertEqual([qs[f"{self.slug}-q{i}"].difficulty for i in range(1, 7)], ["easy", "easy", "medium", "hard", "hard", "medium"])
        one = qs[f"{self.slug}-q1"]
        self.assertEqual((one.skill.code, one.map_skill.code, one.test_format, one.desmos_able, one.est_seconds, one.distractors),
                         (SKILL, SKILL, "ACT", False, 40, {"0": "SIGN_FLIP"}))
        deck = FlashDeck.all_objects.get(slug=SKILL.lower())
        self.assertEqual(deck.status, "draft")
        self.assertEqual(list(FlashCard.objects.filter(deck=deck).values_list("front", flat=True)), ["Front 1", "Front 2", "Front 3"])

    def test_students_never_see_it(self):
        self.write(lesson(self.slug))
        load_drafts(self.root)
        user = make_user("draftstudent@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        self.assertEqual(self.client.get(f"/api/learning/lessons/{self.slug}/").status_code, 404)
        self.assertNotIn(SKILL.lower(), [d["slug"] for d in self.client.get("/api/learning/flashcards/").json()["decks"]])
        self.assertEqual(self.client.get("/api/learning/search/", {"q": "Front 2"}).json()["groups"], [])

    def test_draft_questions_stay_out_of_practice_until_published(self):
        from learning.practice import in_practice_pool
        from learning.publishing import set_lesson_status

        data = lesson(self.slug)
        data["steps"] = [s for s in data["steps"] if s["kind"] != "desmos"]
        self.write(data)
        load_drafts(self.root)
        qs = Question.all_objects.filter(slug__startswith=f"{self.slug}-q")
        self.assertEqual(set(qs.values_list("status", flat=True)), {"draft"})
        self.assertFalse(Question.objects.filter(in_practice_pool(), slug__startswith=f"{self.slug}-q").exists())
        set_lesson_status(Lesson.all_objects.get(slug=self.slug), "published")
        self.assertEqual(set(qs.values_list("status", flat=True)), {"published"})
        self.assertEqual(FlashDeck.objects.get(slug=SKILL.lower()).status, "published")
        # A question added to the file later joins at the lesson's status; reloading never flips existing ones.
        data["questions"].append(q(f"{self.slug}-q9", 3))
        self.write(data)
        load_drafts(self.root)
        self.assertEqual(Question.all_objects.get(slug=f"{self.slug}-q9").status, "published")
        self.assertEqual(set(qs.values_list("status", flat=True)), {"published"})

    def test_a_lesson_with_a_desmos_step_publishes_and_sends_the_step(self):
        from learning.blocks import BLOCKS
        from learning.publishing import set_lesson_status, unpublishable

        self.assertEqual([k for k, b in BLOCKS.items() if not b.rendered], [])  # the app shows every kind
        self.write(lesson(self.slug))
        load_drafts(self.root)
        obj = Lesson.all_objects.get(slug=self.slug)
        self.assertEqual(unpublishable(obj), [])
        set_lesson_status(obj, "published")
        user = make_user("desmos@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        step = next(s for s in self.client.get(f"/api/learning/lessons/{self.slug}/").json()["steps"] if s["kind"] == "desmos")
        self.assertEqual(step["check"], {"type": "point", "answer": [2, 5]})  # practice only: the answer is sent
        self.assertEqual(step["expressions"], [{"latex": "y=2x+1"}, {"latex": "y=-x+7"}])
        self.assertEqual(step["steps"], ["Type both lines.", "Click the intersection."])

    def test_once_published_a_course_map_lesson_renders(self):
        """Course-map units have no legacy section; the lesson page, its chapter and its questions still render."""
        from learning.publishing import set_lesson_status

        data = lesson(self.slug)
        data["steps"] = [s for s in data["steps"] if s["kind"] != "desmos"]
        self.write(data)
        load_drafts(self.root)
        set_lesson_status(Lesson.all_objects.get(slug=self.slug), "published")
        user = make_user("published@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        r = self.client.get(f"/api/learning/lessons/{self.slug}/")
        self.assertEqual(r.status_code, 200, r.content[:300])
        body = r.json()
        self.assertEqual(body["course"]["slug"], "act-english")  # the course its unit is placed in (L-learn-map)
        self.assertEqual(body["unit"]["slug"], "act-eng-u90")
        check = next(s for s in body["steps"] if s["kind"] == "check")
        self.assertFalse(check["question"]["math"])
        self.assertTrue(check["question"]["tag"].startswith("ACT"))
        ch = self.client.get(f"/api/learning/chapters/{body['chapter']['slug']}/")
        self.assertEqual(ch.status_code, 200, ch.content[:300])
        self.assertEqual(ch.json()["course"]["slug"], "act-english")
        self.assertIn(self.slug, [l["slug"] for l in ch.json()["lessons"]])
        unit = self.client.get("/api/learning/units/act-eng-u90/")
        self.assertEqual(unit.status_code, 200, unit.content[:300])
        self.assertEqual(unit.json()["code"], "ACT-ENG-U90")  # Boss Level's unit review link is keyed by it
        self.assertEqual(unit.json()["course"]["slug"], "act-english")
        cards = next(s for s in body["steps"] if s["kind"] == "cards")
        self.assertEqual(cards["count"], 3)  # the deck was published with the lesson

    def test_a_missed_course_map_question_renders_everywhere(self):
        """Course-map units have no legacy section. Missing one of their questions must not 500 review, the tutor,
        search, the unit and skill pages, skill practice or the services that score and show sittings."""
        from learning import services
        from learning.models import Attempt
        from learning.publishing import set_lesson_status

        data = lesson(self.slug)
        data["steps"] = [s for s in data["steps"] if s["kind"] != "desmos"]
        self.write(data)
        stats = {}
        load_drafts(self.root, stats=stats)
        self.assertEqual(stats, {"new_lessons": 1, "new_questions": 6})
        load_drafts(self.root, stats=stats)
        self.assertEqual(stats, {"new_lessons": 0, "new_questions": 0})
        set_lesson_status(Lesson.all_objects.get(slug=self.slug), "published")
        user = make_user("missed@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        post = lambda url, **body: self.client.post(url, body, content_type="application/json")
        q = Question.objects.get(slug=f"{self.slug}-q1")

        sid = post("/api/learning/practice/sessions/", mode="question", question=q.id).json()["id"]
        r = post(f"/api/learning/practice/sessions/{sid}/answer/", question=q.id, choice=(q.answer + 1) % 4)
        self.assertEqual(r.status_code, 200, r.content[:300])
        self.assertFalse(r.json()["correct"])

        r = self.client.get("/api/learning/review/")
        self.assertEqual(r.status_code, 200, r.content[:300])
        row = next(i for i in r.json()["items"] if i["question"] == q.id)
        self.assertEqual(row["exam"], "ACT")
        with self.settings(FEATURE_TUTOR=True):  # Ask Ace is off by default
            r = post("/api/learning/tutor/conversations/", kind="mistake", question=q.id)
            self.assertIn(r.status_code, (200, 201), r.content[:300])
            convo = self.client.get(f"/api/learning/tutor/conversations/{r.json()['id']}/")
        self.assertEqual(convo.status_code, 200, convo.content[:300])
        self.assertTrue(convo.json()["context"]["tag"].startswith("ACT"))
        from learning.models import TutorConversation
        from learning.tutor import system_prompt

        self.assertIn("ACT", system_prompt(TutorConversation.objects.get(pk=r.json()["id"])))
        r = self.client.get("/api/learning/search/", {"q": "pacing"})
        self.assertEqual(r.status_code, 200, r.content[:300])
        r = self.client.get("/api/learning/units/act-eng-u90/")
        self.assertEqual(r.status_code, 200, r.content[:300])
        self.assertEqual(r.json()["course"]["slug"], "act-english")  # its placement's course (L-learn-map)
        skill = Skill.objects.get(code=SKILL)
        r = self.client.get(f"/api/learning/skills/{skill.slug}/")
        self.assertEqual(r.status_code, 200, r.content[:300])
        r = post("/api/learning/practice/sessions/", mode="skill", skill=skill.slug)
        self.assertEqual(r.status_code, 201, r.content[:300])  # a session with no questions is refused with a 400

        step = next(i for i, s in enumerate(Lesson.objects.get(slug=self.slug).steps) if s["kind"] == "mastery")
        r = post("/api/learning/practice/sessions/", mode="mastery", lesson=self.slug, step=step)
        self.assertEqual(r.status_code, 201, r.content[:300])  # the mastery check starts with course-map questions
        session = self.client.get(f"/api/learning/practice/sessions/{r.json()['id']}/").json()
        self.assertTrue(session["questions"])
        r = self.client.get("/api/learning/search/", {"q": skill.name[:12]})
        self.assertIn(f"/app/skills/{skill.slug}", r.content.decode())

        a = Attempt.objects.create(user=user, exam="ACT", question_ids=[q.id], answers={str(q.id): q.answer},
                                   time_limit=60, time_left=60)
        self.assertEqual(services.runner_payload(a)["questions"][0]["math"], False)
        self.assertEqual(services.grade(a)["sections"][0]["name"], "English")

    def test_reloading_keeps_status_and_updates_content(self):
        self.write(lesson(self.slug))
        load_drafts(self.root)
        Lesson.all_objects.filter(slug=self.slug).update(status="published")  # as if Rahbe published it
        self.write(lesson(self.slug, title="Renamed"))
        self.assertEqual(load_drafts(self.root)[0], 1)
        obj = Lesson.all_objects.get(slug=self.slug)
        self.assertEqual((obj.status, obj.title), ("published", "Renamed"))
        self.assertEqual(Lesson.all_objects.filter(slug=self.slug).count(), 1)

    def test_science_is_excluded(self):
        sci = Skill.objects.filter(code__startswith="ACT-SCI-U00").order_by("code").first()
        self.assertIsNotNone(sci)
        data = lesson(sci.lesson_slug, unit="ACT-SCI-U00", skill=sci.code,
                      questions=[q(f"sci-q{i}", 3, skill=sci.code) for i in range(6)])
        self.write(data)
        self.assertEqual(load_drafts(self.root), (0, 0, {}))
        self.assertFalse(Lesson.all_objects.filter(slug=sci.lesson_slug).exists())

    def test_a_bad_draft_is_skipped_and_reported_not_fatal(self):
        bad = lesson(self.slug)
        bad["steps"][1]["check"] = {"type": "point", "answer": [1]}
        self.write(bad)
        other = Skill.objects.get(code="ACT-ENG-U90-S02")
        self.write(lesson(other.lesson_slug, skill=other.code, questions=[q(f"{other.code.lower()}-q{i}", 3, skill=other.code) for i in range(6)]))
        n, _, problems = load_drafts(self.root)
        self.assertEqual(n, 1)
        self.assertEqual(list(problems), [f"ACT-ENG-U90/{SKILL}.json"])
        self.assertIn("point check", " ".join(problems[f"ACT-ENG-U90/{SKILL}.json"]))
        self.assertFalse(Lesson.all_objects.filter(slug=self.slug).exists())

    def test_a_question_its_grader_refuses_is_reported(self):
        data = lesson(self.slug)
        data["questions"].append({**q("short-order", 3), "kind": "order", "choices": [],
                                  "data": {"items": ["a", "b"]}, "key": {"order": [0, 1]}})
        self.write(data)
        n, _, problems = load_drafts(self.root)
        self.assertEqual(n, 0)
        self.assertIn("'short-order': data.items needs at least three items.", " ".join(problems[f"ACT-ENG-U90/{SKILL}.json"]))
        self.assertFalse(Question.all_objects.filter(slug="short-order").exists())

    def test_unknown_skills_are_reported(self):
        self.write(lesson("x-lesson", skill="ACT-ENG-U90-S77"), name="ACT-ENG-U90-S77")
        n, _, problems = load_drafts(self.root)
        self.assertEqual(n, 0)
        self.assertIn("ACT-ENG-U90-S77", " ".join(next(iter(problems.values()))))

    def test_without_the_course_map_nothing_loads(self):
        Skill.objects.filter(code__isnull=False).update(code=None)
        self.write(lesson(self.slug))
        n, nq, problems = load_drafts(self.root)
        self.assertEqual((n, nq), (0, 0))
        self.assertIn("import_course_map", " ".join(problems["course map"]))

    def test_the_draft_loader_never_points_a_published_lesson_at_an_archived_question(self):
        """Round-3 probe."""
        data = lesson(self.slug)
        data["steps"] = [s for s in data["steps"] if s["kind"] != "desmos"]
        self.write(data)
        load_drafts(self.root)
        from learning.publishing import set_lesson_status

        set_lesson_status(Lesson.all_objects.get(slug=self.slug), "published")
        q6 = f"{self.slug}-q6"
        Question.all_objects.filter(slug=q6).update(archived=True, console_edited=True)
        data["steps"] = [dict(s, question=q6) if s["kind"] == "check" else s for s in data["steps"]]
        self.write(data)
        _n, _nq, problems = load_drafts(self.root)
        self.assertTrue([p for ps in problems.values() for p in ps if f"question {q6} is archived" in p], problems)
        from learning.publishing import archived_refs

        les = Lesson.objects.get(slug=self.slug)
        self.assertEqual(archived_refs(les), [])
        user = make_user("probe144r3@example.com")
        StudyProfile.objects.get_or_create(user=user)
        self.client.force_login(user)
        self.assertEqual(self.client.get(f"/api/learning/lessons/{self.slug}/").status_code, 200)
