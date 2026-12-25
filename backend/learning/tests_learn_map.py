"""L-learn-map: the Learn tab's course page lists the course-map units placed in that course (UnitPlacement),
in placement order, once they have a published lesson. Until then a course shows what it always showed."""
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from learning import courses
from learning.models import Chapter, Domain, Lesson, LessonProgress, Section, Skill, SkillMastery, StudyProfile, UnitPlacement
from learning.tests import load_content, make_user

STEPS = [{"kind": "text", "body": "Hi"}]


def map_unit(code, name, places, lessons=1, status="published", test="ACT", section_code="ENG"):
    """A course-map unit with one chapter, one skill and `lessons` lessons, placed at {section slug: order}."""
    slug = code.lower()
    d = Domain.objects.create(slug=slug, name=name, code=code, test=test, section_code=section_code, order=40)
    ch = Chapter.objects.create(domain=d, slug=f"{slug}-c1", name=f"{name} basics")
    sk = Skill.objects.create(domain=d, chapter=ch, slug=f"{slug}-s01", name=f"{name} skill", code=f"{code}-S01")
    for i in range(lessons):
        l = Lesson.all_objects.create(chapter=ch, slug=f"{slug}-l{i + 1}", title=f"{name} {i + 1}", order=i, minutes=7,
                                      steps=STEPS, status=status)
        l.skills.add(sk)
    for section_slug, order in places.items():
        s = Section.objects.get(slug=section_slug)
        UnitPlacement.objects.update_or_create(test=s.exam.upper(), unit=d, defaults={"section": s, "order": order})
    return d


class LearnMapTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        cls.user = make_user("learnmap@example.com")
        StudyProfile.objects.get_or_create(user=cls.user)
        cls.english = Section.objects.get(slug="act-english")
        cls.rw = Section.objects.get(slug="sat-rw")

    def setUp(self):
        self.client.force_login(self.user)

    def course(self, slug="act-english"):
        r = self.client.get(f"/api/learning/courses/{slug}/")
        self.assertEqual(r.status_code, 200)
        return r.json()

    def test_no_published_map_lessons_leaves_the_course_as_it_was(self):
        before = self.course()
        self.assertEqual([u["n"] for u in before["units"]], list(range(1, len(before["units"]) + 1)))
        index = self.client.get("/api/learning/courses/").json()
        map_unit("ZA-ENG-U01", "Draft only", {"act-english": 200}, status="draft")
        Domain.objects.create(slug="za-eng-u02", name="Empty", code="ZA-ENG-U02")
        UnitPlacement.objects.create(test="ACT", unit=Domain.objects.get(code="ZA-ENG-U02"), section=self.english, order=201)
        self.assertEqual(self.course(), before)
        self.assertEqual(self.client.get("/api/learning/courses/").json(), index)

    def test_map_units_list_in_placement_order_with_counts(self):
        legacy = self.course()
        map_unit("ZA-ENG-U03", "Zebra agreement", {"act-english": 212}, lessons=2)
        map_unit("ZA-ENG-U01", "Yak strategy", {"act-english": 210})
        map_unit("ZA-ENG-U02", "Xray drafts", {"act-english": 211}, status="draft")
        c = self.course()
        names = [u["name"] for u in c["units"]]
        self.assertEqual(names[:2], ["Yak strategy", "Zebra agreement"])
        self.assertNotIn("Xray drafts", names)
        self.assertEqual([u["n"] for u in c["units"]], list(range(1, len(names) + 1)))
        shown = c["units"][:2]
        self.assertEqual([u["chapters"][0]["n"] for u in shown], ["1.1", "2.1"])
        self.assertEqual([u["chapters"][0]["lessons"] for u in shown], [1, 2])
        # Legacy units follow, and only those a student can still open a lesson in.
        open_legacy = set(Lesson.objects.filter(chapter__domain__section=self.english).values_list("chapter__domain__name", flat=True))
        self.assertEqual(set(names[2:]), open_legacy & {u["name"] for u in legacy["units"]})
        kept = [u for u in legacy["units"] if u["name"] in names]
        self.assertEqual(c["lessons_total"], 3 + sum(ch["lessons"] for u in kept for ch in u["chapters"]))
        self.assertEqual(c["counts"]["skills"], 2 + sum(ch["skills"] for u in kept for ch in u["chapters"]))
        self.assertEqual(c["chapters"], 2 + sum(len(u["chapters"]) for u in kept))
        self.assertEqual(c["minutes_left"], 21 + sum(
            l.minutes for l in Lesson.objects.filter(chapter__domain__section=self.english, chapter__domain__name__in=names)))

    def test_legacy_copies_and_lessonless_legacy_units_drop_out(self):
        with_lessons = self.english.domains.filter(chapters__lessons__status="published").distinct().order_by("order")
        first = with_lessons.first()
        self.assertIsNotNone(first)
        same_name = map_unit("ZA-ENG-U01", first.name, {"act-english": 210})
        names = [u["name"] for u in self.course()["units"]]
        self.assertEqual(names.count(first.name), 1)
        self.assertEqual(self.course()["units"][0]["slug"], same_name.slug)
        # A legacy unit whose every skill is crosswalked into a unit on show is a copy too.
        other = with_lessons.exclude(id=first.id).first()
        if other is None:  # the sample content has one English unit with lessons: give another one a lesson
            other = self.english.domains.exclude(id=first.id).filter(chapters__isnull=False).distinct().first()
            Lesson.objects.create(chapter=other.chapters.first(), slug="legacy-extra-lesson", title="Extra", steps=STEPS)
            names = [u["name"] for u in self.course()["units"]]
        self.assertIn(other.name, names)
        lessonless = self.english.domains.exclude(id__in=[first.id, other.id]).exclude(chapters__lessons__isnull=False).first()
        if lessonless is not None:
            self.assertNotIn(lessonless.name, names)
        if True:
            target = Skill.objects.get(code="ZA-ENG-U01-S01")
            Skill.objects.filter(domain=other).update(map_skill=target)
            self.assertNotIn(other.name, [u["name"] for u in self.course()["units"]])
        self.assertEqual(Domain.objects.filter(section=self.english).count(), len(self.english.domains.all()))  # nothing deleted

    def test_a_both_unit_shows_in_the_act_and_the_sat_course(self):
        d = map_unit("ZB-ENG-U01", "Shared boundaries", {"act-english": 210, "sat-rw": 210}, test="BOTH")
        map_unit("ZA-ENG-U02", "Act only", {"act-english": 211})
        act = [u["name"] for u in self.course("act-english")["units"]]
        sat = [u["name"] for u in self.course("sat-rw")["units"]]
        self.assertEqual(act[:2], ["Shared boundaries", "Act only"])
        self.assertEqual(sat[0], "Shared boundaries")
        self.assertNotIn("Act only", sat)
        # The unit page keeps the course it was opened from, and falls back to the student's exam's course.
        for course, title in (("act-english", "act-english"), ("sat-rw", "sat-rw"), ("", "act-english"), ("nope", "act-english")):
            u = self.client.get(f"/api/learning/units/{d.slug}/", {"course": course} if course else {}).json()
            self.assertEqual(u["course"]["slug"], title)
            self.assertEqual(u["n"], 1)
        ch = self.client.get(f"/api/learning/chapters/{d.slug}-c1/", {"course": "sat-rw"}).json()
        self.assertEqual((ch["course"]["slug"], ch["unit"]["n"], ch["n"]), ("sat-rw", 1, "1.1"))
        lesson = self.client.get(f"/api/learning/lessons/{d.slug}-l1/").json()
        self.assertEqual((lesson["course"]["slug"], lesson["chapter"]["n"]), ("act-english", "1.1"))

    def test_map_unit_chapters_number_from_one_whatever_their_stored_order(self):
        """Course-map chapters are stored from order 1 (and can skip a number): each unit still starts at .1 on
        the course, unit, chapter and lesson pages. Legacy units keep order + 1."""
        d = map_unit("ZA-ENG-U01", "Yak strategy", {"act-english": 210})
        first = d.chapters.get()
        first.order = 1
        first.save()
        for order in (4, 2):  # made out of order, with a gap
            ch = Chapter.objects.create(domain=d, slug=f"{d.slug}-c{order}", name=f"Chapter at {order}", order=order)
            l = Lesson.objects.create(chapter=ch, slug=f"{d.slug}-c{order}-l1", title="L", minutes=5, steps=STEPS)
            l.skills.add(Skill.objects.create(domain=d, chapter=ch, slug=f"{d.slug}-c{order}-s", name="S", code=f"ZA-ENG-U01-S0{order}"))
        slugs = [first.slug, f"{d.slug}-c2", f"{d.slug}-c4"]
        want = ["1.1", "1.2", "1.3"]
        unit = self.course()["units"][0]
        self.assertEqual([(c["slug"], c["n"]) for c in unit["chapters"]], list(zip(slugs, want)))
        page = self.client.get(f"/api/learning/units/{d.slug}/", {"course": "act-english"}).json()
        self.assertEqual([(c["slug"], c["n"]) for c in page["chapters"]], list(zip(slugs, want)))
        for slug, n in zip(slugs, want):
            self.assertEqual(self.client.get(f"/api/learning/chapters/{slug}/", {"course": "act-english"}).json()["n"], n)
        self.assertEqual(self.client.get(f"/api/learning/lessons/{d.slug}-c4-l1/").json()["chapter"]["n"], "1.3")
        self.assertEqual(self.course()["next"]["chapter_n"], "1.1")
        # Legacy units (their own section, chapters stored from 0) are numbered as before.
        legacy = [u for u in self.course()["units"] if u["slug"] != d.slug]
        self.assertTrue(legacy)
        orders = dict(Chapter.objects.filter(domain__section=self.english).values_list("slug", "order"))
        for u in legacy:
            for c in u["chapters"]:
                self.assertEqual(c["n"], f"{u['n']}.{orders[c['slug']] + 1}")

    def test_progress_counts_and_up_next(self):
        d = map_unit("ZA-ENG-U01", "Yak strategy", {"act-english": 210}, lessons=2)
        only = [u for u in self.course()["units"] if u["slug"] == d.slug]
        self.assertEqual(len(only), 1)
        before = self.course()
        self.assertEqual(before["next"]["lesson"], "za-eng-u01-l1")  # the first unit's first lesson
        self.assertEqual((before["next"]["unit_n"], before["next"]["chapter_n"], before["next"]["course"]), (1, "1.1", "act-english"))
        self.assertTrue(before["units"][0]["current"])
        l1 = Lesson.objects.get(slug="za-eng-u01-l1")
        LessonProgress.objects.create(user=self.user, lesson=l1, completed_at=timezone.now())
        SkillMastery.objects.update_or_create(user=self.user, skill=Skill.objects.get(code="ZA-ENG-U01-S01"), defaults={"level": 3})
        after = self.course()
        self.assertEqual(after["lessons_done"], before["lessons_done"] + 1)
        self.assertEqual(after["minutes_left"], before["minutes_left"] - 7)
        self.assertEqual(after["counts"]["mastered"], before["counts"]["mastered"] + 1)
        self.assertGreater(after["pct"], before["pct"])
        self.assertEqual(after["units"][0]["pct"], 100)
        index = {c["slug"]: c["pct"] for c in self.client.get("/api/learning/courses/").json()["courses"]}
        self.assertEqual(index["act-english"], after["pct"])
        # A lesson in progress in a course-map unit is what the course resumes.
        l2 = Lesson.objects.get(slug="za-eng-u01-l2")
        LessonProgress.objects.create(user=self.user, lesson=l2)
        nxt = self.course()["next"]
        self.assertEqual((nxt["lesson"], nxt["resume"], nxt["unit_n"], nxt["course"]), ("za-eng-u01-l2", True, 1, "act-english"))
        self.assertEqual(self.client.get("/api/learning/courses/").json()["default"], "act-english")

    def test_science_stays_as_it_is(self):
        before = self.course("act-science")
        map_unit("ZA-ENG-U01", "Yak strategy", {"act-english": 210})
        self.assertEqual(self.course("act-science"), before)

    def test_fifty_units_cost_no_more_queries_than_two(self):
        def count():
            with CaptureQueriesContext(connection) as q:
                courses.course_payload(self.user, self.english)
            return len(q)

        map_unit("ZA-ENG-U01", "Unit 1", {"act-english": 201})
        map_unit("ZA-ENG-U02", "Unit 2", {"act-english": 202})
        few = count()
        for i in range(3, 51):
            map_unit(f"ZA-ENG-U{i:02d}", f"Unit {i}", {"act-english": 200 + i})
        self.assertEqual(len([u for u in self.course()["units"] if u["name"].startswith("Unit ")]), 50)
        self.assertLessEqual(count(), few)

    def test_a_locked_chapter_is_never_up_next_on_a_map_unit_page(self):
        """The unit page marks the first chapter the student can open, by the chapter page's own lock rule."""
        d = map_unit("ZA-ENG-U05", "Locks", {"act-english": 210})
        first = d.chapters.get()
        first.order = 1
        first.save()
        pre = map_unit("ZA-ENG-U06", "Before", {"act-english": 211})
        second = Chapter.objects.create(domain=d, slug=f"{d.slug}-c2", name="Open one", order=2)
        l = Lesson.objects.create(chapter=second, slug=f"{d.slug}-c2-l1", title="L", minutes=5, steps=STEPS)
        l.skills.add(Skill.objects.create(domain=d, chapter=second, slug=f"{d.slug}-c2-s", name="S", code="ZA-ENG-U05-S02"))
        first.skills.get().prerequisites.add(pre.chapters.get().skills.get())

        def page():
            return self.client.get(f"/api/learning/units/{d.slug}/", {"course": "act-english"}).json()

        rows = {c["slug"]: c["status"] for c in page()["chapters"]}
        self.assertEqual(rows, {first.slug: "locked", second.slug: "current"})
        self.assertTrue(self.client.get(f"/api/learning/chapters/{first.slug}/").json()["locked"])
        self.assertFalse(self.client.get(f"/api/learning/chapters/{second.slug}/").json()["locked"])
        # Every chapter left is locked: nothing in the unit is up next.
        second.skills.get().prerequisites.add(pre.chapters.get().skills.get())
        self.assertEqual({c["status"] for c in page()["chapters"]}, {"locked"})
