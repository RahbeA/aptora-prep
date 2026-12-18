"""T1: ACT full-length and section tests on the forms (learning/act_runner.py)."""
import threading
from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.db.models.signals import post_save, pre_save
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from learning import act_runner
from learning.models import Answer, Attempt, AttemptSection, PracticeForm, Question, ScoreTable, StudyProfile
from learning.tests import load_content, make_user

BASE = "/api/learning/act-tests/"


class Sitting:
    """Drives one sitting through the API like the browser does."""

    def __init__(self, test, client, pk):
        self.t, self.c, self.pk = test, client, pk

    def state(self):
        r = self.c.get(f"{BASE}{self.pk}/")
        self.t.assertEqual(r.status_code, 200, r.content)
        return r.json()

    def begin(self):
        return self.c.post(f"{BASE}{self.pk}/begin/").json()

    def answer(self, qid, choice, current=None, flagged=False):
        body = {"question": qid, "choice": choice, "flagged": flagged, "time_ms": 4000}
        if current is not None:
            body["current"] = current
        return self.c.put(f"{BASE}{self.pk}/answer/", body, content_type="application/json")

    def submit(self, section=None):
        section = section or self.state()["section"]["slug"]
        r = self.c.post(f"{BASE}{self.pk}/submit-section/", {"section": section}, content_type="application/json")
        self.t.assertEqual(r.status_code, 200, r.content)
        return r.json()


class ActRunnerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)

    def setUp(self):
        self.user = make_user("t1@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def start(self, section=None):
        body = {"form": "A01", **({"section": section} if section else {})}
        r = self.client.post(f"{BASE}start/", body, content_type="application/json")
        self.assertIn(r.status_code, (200, 201), r.content)
        return Sitting(self, self.client, r.json()["id"]), r.json()

    def key(self, qid):
        return Question.all_objects.get(pk=qid).answer

    def test_new_views_need_a_signed_in_student(self):
        self.client.logout()
        self.assertEqual(self.client.get(BASE).status_code, 403)
        self.assertEqual(self.client.post(f"{BASE}start/", {"form": "A01"}).status_code, 403)
        parent = make_user("p1@example.com", role="parent")
        self.client.force_login(parent)
        self.assertEqual(self.client.get(BASE).status_code, 403)

    def test_catalog_lists_the_form(self):
        forms = self.client.get(BASE).json()["forms"]
        a01 = next(f for f in forms if f["code"] == "A01")
        self.assertEqual([(s["key"], s["minutes"], s["questions"]) for s in a01["sections"]],
                         [("english", 35, 50), ("math", 50, 45), ("reading", 40, 36)])

    def test_a01_end_to_end_with_a_hand_checked_composite(self):
        s, first = self.start()
        self.assertFalse(first["resumed"])
        attempt = Attempt.objects.get(pk=s.pk)
        self.assertEqual((attempt.kind, attempt.exam, attempt.practice_form.code), ("full_length", "act", "A01"))
        self.assertEqual(attempt.attempt_sections.count(), 3)
        # Right answers to the first N questions of each section, the rest wrong or blank.
        plan = {"english": 40, "math": 27, "reading": 30}
        expected = {}
        for key in ("english", "math", "reading"):
            st = s.state()
            self.assertEqual(st["section"]["key"], key)
            self.assertFalse(st["started"])
            st = s.begin()
            self.assertTrue(st["started"])
            qs = st["questions"]
            for i, q in enumerate(qs):
                right = self.key(q["id"])
                if i < plan[key]:
                    s.answer(q["id"], right, current=i)
                elif i % 2:
                    s.answer(q["id"], (right + 1) % len(q["choices"]), current=i)
            table = ScoreTable.objects.get(form_section__form__code="A01", form_section__section__slug=f"act-{key}", is_active=True)
            expected[key] = table.raw_to_scale[plan[key]]
            s.submit()
        self.assertEqual(s.state()["phase"], "done")
        res = self.client.get(f"{BASE}{s.pk}/results/").json()
        got = {r["key"]: (r["raw"], r["scale"]) for r in res["sections"]}
        self.assertEqual(got, {k: (plan[k], expected[k]) for k in plan})
        # Hand calculation: e.g. 32, 23, 27 -> 82 / 3 = 27.33 -> 27
        avg = sum(expected.values()) / 3
        hand = int(avg) + (1 if avg - int(avg) >= 0.5 else 0)
        self.assertEqual(res["composite"], hand)
        self.assertEqual(res["correct"], sum(plan.values()))
        attempt.refresh_from_db()
        self.assertEqual(attempt.status, "submitted")
        self.assertEqual(Answer.objects.filter(attempt=attempt, correct=True).count(), sum(plan.values()))
        self.assertTrue(set(Answer.objects.filter(attempt=attempt).values_list("source", flat=True)) == {"full_length"})
        # Assessments shows it as done, with the composite.
        rows = self.client.get("/api/learning/assessments/").json()["rows"]
        done = next(r for r in rows if r["key"] == f"act-{s.pk}")
        self.assertEqual((done["status"], done["result"].split("|")[1]), ("done", str(hand)))

    def test_composite_rounds_halves_up(self):
        self.assertEqual(act_runner.composite([30, 30, 31]), 30)  # 30.33
        self.assertEqual(act_runner.composite([30, 31, 31]), 31)  # 30.67
        self.assertEqual(act_runner.composite([25, 26]), 26)      # 25.5 rounds up, not to even
        self.assertEqual(act_runner.composite([36, 36, 36]), 36)

    def test_resume_keeps_question_and_time(self):
        s, _ = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0]["id"], 1, current=0)
        s.answer(qs[6]["id"], 2, current=6, flagged=True)
        asec = AttemptSection.objects.get(attempt_id=s.pk, submitted_at__isnull=True, form_section__order=1)
        # Ten minutes pass with the tab closed.
        AttemptSection.objects.filter(pk=asec.pk).update(started_at=timezone.now() - timedelta(minutes=10))
        again, body = self.start()
        self.assertTrue(body["resumed"])
        self.assertEqual(again.pk, s.pk)
        st = again.state()
        self.assertEqual(st["current"], 6)
        self.assertTrue(st["started"])
        self.assertTrue(35 * 60 - 10 * 60 - 2 <= st["remaining_seconds"] <= 35 * 60 - 10 * 60)
        by_id = {q["id"]: q for q in st["questions"]}
        self.assertEqual((by_id[qs[0]["id"]]["choice"], by_id[qs[6]["id"]]["choice"], by_id[qs[6]["id"]]["flagged"]), (1, 2, True))
        # Begin again (the intro screen is skipped on resume) never restarts the clock.
        self.assertLessEqual(again.begin()["remaining_seconds"], st["remaining_seconds"])
        r = self.client.put(f"{BASE}{s.pk}/position/", {"current": 9}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(again.state()["current"], 9)

    def test_section_times_out_on_the_server(self):
        s, _ = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0]["id"], self.key(qs[0]["id"]))
        act_runner.expire_open_section(Attempt.objects.get(pk=s.pk))
        r = s.answer(qs[1]["id"], 0)
        self.assertEqual(r.status_code, 400)
        st = s.state()
        self.assertEqual(st["section"]["key"], "math")
        self.assertFalse(st["started"])
        eng = AttemptSection.objects.get(attempt_id=s.pk, form_section__section__slug="act-english")
        self.assertEqual(eng.raw_score, 1)
        self.assertEqual(Attempt.objects.get(pk=s.pk).results["timed_out"], ["act-english"])

    def test_all_sections_expire_while_away(self):
        s, _ = self.start()
        s.begin()
        a = Attempt.objects.get(pk=s.pk)
        for _ in range(3):
            act_runner.expire_open_section(a)
            act_runner.maybe_autosubmit(a)
            a.refresh_from_db()
            if a.status == "in_progress":
                act_runner.begin(a)
        self.assertEqual(a.status, "submitted")
        res = self.client.get(f"{BASE}{s.pk}/results/").json()
        self.assertEqual([r["raw"] for r in res["sections"]], [0, 0, 0])
        self.assertIsNotNone(res["composite"])

    def test_answers_are_validated(self):
        s, _ = self.start()
        self.assertEqual(s.answer(Question.all_objects.filter(form_section__isnull=False).last().id, 0).status_code, 400)  # not started
        qs = s.begin()["questions"]
        self.assertEqual(s.answer(qs[0]["id"], 9).status_code, 400)
        math_q = Question.all_objects.get(form_section__form__code="A01", form_section__section__slug="act-math", num=1)
        self.assertEqual(s.answer(math_q.id, 0).status_code, 400)
        other = make_user("t1b@example.com")
        self.client.force_login(other)
        self.assertEqual(self.client.get(f"{BASE}{s.pk}/").status_code, 404)

    def test_section_test_scores_one_section_without_composite(self):
        s, body = self.start(section="math")
        a = Attempt.objects.get(pk=s.pk)
        self.assertEqual((a.kind, a.attempt_sections.count()), ("section", 1))
        qs = s.begin()["questions"]
        for q in qs[:20]:
            s.answer(q["id"], self.key(q["id"]))
        s.submit()
        res = self.client.get(f"{BASE}{s.pk}/results/").json()
        table = ScoreTable.objects.get(form_section__form__code="A01", form_section__section__slug="act-math", is_active=True)
        self.assertEqual((res["sections"][0]["raw"], res["sections"][0]["scale"], res["composite"]), (20, table.raw_to_scale[20], None))
        self.assertEqual(set(Answer.objects.filter(attempt=a).values_list("source", flat=True)), {"section"})
        # A full-length sitting on the same form is separate.
        full, body = self.start()
        self.assertNotEqual(full.pk, s.pk)

    def test_score_table_is_pinned_at_start(self):
        s, _ = self.start(section="english")
        fs = PracticeForm.objects.get(code="A01").form_sections.get(section__slug="act-english")
        old = ScoreTable.objects.get(form_section=fs, is_active=True)
        ScoreTable.objects.filter(pk=old.pk).update(is_active=False)
        ScoreTable.objects.create(form_section=fs, version=old.version + 1, is_active=True, raw_to_scale=[1] * 51)
        s.begin()
        s.submit()
        res = self.client.get(f"{BASE}{s.pk}/results/").json()
        self.assertEqual((res["sections"][0]["score_table_version"], res["sections"][0]["scale"]), (old.version, old.raw_to_scale[0]))

    def test_grading_never_fires_answer_save_signals(self):
        s, _ = self.start(section="reading")
        qs = s.begin()["questions"]
        for q in qs[:5]:
            s.answer(q["id"], self.key(q["id"]))
        seen = []

        def note(sender, **kw):
            seen.append(kw["instance"].pk)

        pre_save.connect(note, sender=Answer)
        post_save.connect(note, sender=Answer)
        try:
            s.submit()
        finally:
            pre_save.disconnect(note, sender=Answer)
            post_save.disconnect(note, sender=Answer)
        self.assertEqual(seen, [])

    def test_assessments_rows_replace_coming_soon(self):
        rows = self.client.get("/api/learning/assessments/").json()["rows"]
        self.assertFalse(any(r["status"] == "soon" for r in rows))
        new = next(r for r in rows if r["key"] == "act-full-new")
        self.assertEqual((new["status"], new["to"], new["length"]), ("new", "/app/act-tests", "2 hr 5 min"))
        s, _ = self.start()
        row = next(r for r in self.client.get("/api/learning/assessments/").json()["rows"] if r["key"] == f"act-{s.pk}")
        self.assertEqual((row["status"], row["to"]), ("progress", f"/app/act-test/{s.pk}"))

    def test_questions_are_hidden_until_the_clock_starts(self):
        s, _ = self.start()
        st = s.state()
        self.assertFalse(st["started"])
        self.assertEqual((st["questions"], st["passages"], st["question_count"]), ([], [], 50))
        st = s.begin()
        self.assertEqual(len(st["questions"]), 50)
        self.assertTrue(st["passages"])
        s.submit()
        st = s.state()  # Math, not started: nothing to read yet
        self.assertEqual((st["section"]["key"], st["questions"], st["question_count"]), ("math", [], 45))

    def test_double_submit_does_not_skip_a_section(self):
        s, _ = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0]["id"], self.key(qs[0]["id"]))
        first = s.submit("act-english")
        second = s.submit("act-english")  # a double click
        self.assertEqual((first["section"]["key"], second["section"]["key"]), ("math", "math"))
        self.assertFalse(second["started"])
        secs = {a.form_section.section.slug: a for a in AttemptSection.objects.filter(attempt_id=s.pk).select_related("form_section__section")}
        self.assertEqual(secs["act-english"].raw_score, 1)
        self.assertIsNone(secs["act-math"].submitted_at)
        self.assertEqual(self.client.post(f"{BASE}{s.pk}/submit-section/", {}, content_type="application/json").status_code, 400)

    def test_late_timer_submit_after_the_server_autosubmitted(self):
        s, _ = self.start()
        s.begin()
        act_runner.expire_open_section(Attempt.objects.get(pk=s.pk))
        self.assertEqual(s.state()["section"]["key"], "math")  # the server autosubmitted English on this read
        late = s.submit("english")  # the sleeping tab's zero-timer submit arrives now
        self.assertEqual((late["section"]["key"], late["started"]), ("math", False))
        self.assertIsNone(AttemptSection.objects.get(attempt_id=s.pk, form_section__section__slug="act-math").submitted_at)

    def test_late_timer_submit_before_any_read(self):
        s, _ = self.start()
        s.begin()
        act_runner.expire_open_section(Attempt.objects.get(pk=s.pk))
        st = s.submit("english")  # nothing read the state in between: this submit grades English, as timed out
        self.assertEqual((st["section"]["key"], st["started"]), ("math", False))
        self.assertEqual(Attempt.objects.get(pk=s.pk).results["timed_out"], ["act-english"])
        self.assertIsNone(AttemptSection.objects.get(attempt_id=s.pk, form_section__section__slug="act-math").submitted_at)

    def test_no_answers_after_a_section_is_graded(self):
        s, _ = self.start()
        qs = s.begin()["questions"]
        s.answer(qs[0]["id"], self.key(qs[0]["id"]))
        s.submit()
        r = s.answer(qs[1]["id"], self.key(qs[1]["id"]))
        self.assertEqual(r.status_code, 400)
        self.assertIn("Time is up", r.json()[0] if isinstance(r.json(), list) else str(r.json()))
        self.assertFalse(Answer.objects.filter(attempt_id=s.pk, question_id=qs[1]["id"]).exists())
        self.assertTrue(Answer.objects.get(attempt_id=s.pk, question_id=qs[0]["id"]).correct)

    def test_generic_attempt_endpoints_refuse_practice_tests(self):
        s, _ = self.start()
        s.begin()
        for method, url in (("get", f"/api/learning/attempts/{s.pk}/"), ("post", f"/api/learning/attempts/{s.pk}/save/"),
                            ("post", f"/api/learning/attempts/{s.pk}/submit/"), ("get", f"/api/learning/attempts/{s.pk}/results/")):
            r = getattr(self.client, method)(url, {}, content_type="application/json") if method == "post" else self.client.get(url)
            self.assertEqual(r.status_code, 404, url)
        a = Attempt.objects.get(pk=s.pk)
        self.assertEqual(a.status, "in_progress")
        self.assertFalse(Answer.objects.filter(attempt=a, source="diagnostic").exists())
        from learning import services

        with self.assertRaises(ValueError):
            services.grade(a)


class GradedHookTests(TransactionTestCase):
    """knowledge.apply_attempt and analytics events run after commit, and their failures never break grading."""

    def setUp(self):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        self.user = make_user("t1h@example.com")
        StudyProfile.objects.get_or_create(user=self.user)

    def test_finish_calls_hooks_and_survives_their_failure(self):
        attempt, _ = act_runner.start(self.user, "A01", "english")
        calls = []
        with patch("learning.hooks.apps.is_installed", return_value=True), \
                patch("learning.hooks._apply_knowledge", side_effect=lambda a: calls.append(("k", a.pk))), \
                patch("learning.hooks.track", side_effect=lambda n, u, p=None: calls.append((n, p["composite"]))):
            act_runner.begin(attempt)
            act_runner.submit_section(attempt, "english")
        self.assertEqual(calls, [("k", attempt.pk), ("test_complete", None)])
        attempt2, _ = act_runner.start(self.user, "A01", "math")
        # Both apps fail (whether or not they're installed on this branch): logged, never raised.
        with patch("learning.hooks.apps.is_installed", return_value=True), \
                patch.dict("sys.modules", {"knowledge.services": None, "analytics": None}), \
                self.assertLogs("learning.hooks", "WARNING") as logs:
            act_runner.begin(attempt2)
            act_runner.submit_section(attempt2, "math")
        self.assertEqual(Attempt.objects.get(pk=attempt2.pk).status, "submitted")
        self.assertTrue(all("Error" in line for line in logs.output))


def _threads(n, fn):
    """Run fn(i) in n threads at once, each with its own database connection. Returns the results."""
    from django.db import connection

    barrier = threading.Barrier(n)
    out = [None] * n

    def run(i):
        try:
            barrier.wait()
            out[i] = fn(i)
        except Exception as e:  # noqa: BLE001 - reported to the test
            out[i] = e
        finally:
            connection.close()

    ts = [threading.Thread(target=run, args=(i,)) for i in range(n)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return out


class RunnerRaceTests(TransactionTestCase):
    """Concurrent requests (two tabs, double clicks, retries) can't skip, double-grade or duplicate anything."""

    def setUp(self):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        self.user = make_user("t1race@example.com")
        StudyProfile.objects.get_or_create(user=self.user)

    def test_concurrent_starts_make_one_sitting(self):
        out = _threads(6, lambda i: act_runner.start(self.user, "A01")[0].pk)
        self.assertEqual(len(set(out)), 1, out)
        self.assertEqual(Attempt.objects.filter(user=self.user, kind="full_length", status="in_progress").count(), 1)

    def test_concurrent_submits_grade_one_section(self):
        a, _ = act_runner.start(self.user, "A01")
        act_runner.begin(a)
        q = Question.all_objects.get(form_section__form__code="A01", form_section__section__slug="act-english", num=1)
        act_runner.save_answer(a, q.id, q.answer, False, False, 1000)
        out = _threads(3, lambda i: act_runner.submit_section(Attempt.objects.get(pk=a.pk), "act-english").pk)
        self.assertTrue(all(x == a.pk for x in out), out)
        secs = {x.form_section.section.slug: x for x in AttemptSection.objects.filter(attempt=a).select_related("form_section__section")}
        self.assertEqual(secs["act-english"].raw_score, 1)
        self.assertIsNone(secs["act-math"].submitted_at)
        self.assertIsNone(secs["act-reading"].submitted_at)
        self.assertEqual(Attempt.objects.get(pk=a.pk).status, "in_progress")

    def test_answers_racing_a_submit_stay_consistent(self):
        a, _ = act_runner.start(self.user, "A01", "english")
        act_runner.begin(a)
        qs = list(Question.all_objects.filter(form_section__form__code="A01", form_section__section__slug="act-english").order_by("num"))

        def work(i):
            if i == 0:
                return act_runner.submit_section(Attempt.objects.get(pk=a.pk), "english")
            for q in qs[(i - 1) * 10:(i - 1) * 10 + 10]:
                try:
                    act_runner.save_answer(Attempt.objects.get(pk=a.pk), q.id, q.answer, False, False, 1000)
                except act_runner.TimeUp:
                    pass
            return None

        _threads(6, work)
        sec = AttemptSection.objects.get(attempt=a)
        rows = list(Answer.objects.filter(attempt=a).select_related("question"))
        really_right = sum(1 for r in rows if r.choice == r.question.answer)
        flagged_right = sum(1 for r in rows if r.correct)
        self.assertEqual((sec.raw_score, flagged_right), (really_right, really_right))


class DiagnosticRaceTests(TransactionTestCase):
    def setUp(self):
        load_content()
        self.user = make_user("dxrace@example.com")
        StudyProfile.objects.get_or_create(user=self.user)

    def test_concurrent_sat_module_submits_grade_once(self):
        from learning import sat_dx

        a = sat_dx.start(self.user)
        sat_dx.begin(a)
        module = Attempt.objects.get(pk=a.pk).current_module
        _threads(4, lambda i: sat_dx.submit_module(Attempt.objects.get(pk=a.pk), expected=module))
        a.refresh_from_db()
        self.assertEqual(a.served_modules, [module])
        self.assertNotEqual(a.current_module, module)
        self.assertEqual(a.status, "in_progress")

    def test_grading_twice_records_answers_once(self):
        from learning import sat_dx, services

        a = sat_dx.start(self.user)
        for _ in range(6):
            a.refresh_from_db()
            if a.status == "submitted":
                break
            sat_dx.submit_module(a, expected=a.current_module)
        a.refresh_from_db()
        n = Answer.objects.filter(attempt=a).count()
        services.grade(a)  # already graded: returns the stored results
        _threads(3, lambda i: services.grade(Attempt.objects.get(pk=a.pk)))
        self.assertEqual(Answer.objects.filter(attempt=a).count(), n)

    def test_concurrent_grades_record_one_answer_per_question(self):
        """F6 (#38) adds a unique (attempt, question) constraint on diagnostic answers. Simulated here: racing
        grade() calls on an open sitting must grade once, so no question ever gets a second Answer row."""
        from django.db.models import Count

        from learning import sat_dx, services

        a = sat_dx.start(self.user)
        for _ in range(6):  # close every module but the last, then race the final grading
            a.refresh_from_db()
            nxt = sat_dx.submit_module(a, expected=a.current_module)
            a.refresh_from_db()
            if a.status == "submitted":
                self.fail("graded before the race")
            if len(a.served_modules) >= 3:
                break
        last = a.current_module
        out = _threads(4, lambda i: services.grade(Attempt.objects.get(pk=a.pk)) if i % 2 else
                       sat_dx.submit_module(Attempt.objects.get(pk=a.pk), expected=last))
        self.assertFalse([x for x in out if isinstance(x, Exception)], out)
        a.refresh_from_db()
        self.assertEqual(a.status, "submitted")
        dupes = Answer.objects.filter(attempt=a).values("question").annotate(n=Count("id")).filter(n__gt=1)
        self.assertFalse(dupes.exists())
        self.assertEqual(Answer.objects.filter(attempt=a).count(), len(a.question_ids))

    def test_sat_saves_racing_the_final_submit_never_reopen_it(self):
        """One final submit plus 8 autosaves at once: the sitting ends graded once and stays submitted."""
        from django.test import Client

        from learning import sat_dx

        a = sat_dx.start(self.user)
        for _ in range(6):
            a.refresh_from_db()
            if len(a.served_modules) >= 3:
                break
            sat_dx.submit_module(a, expected=a.current_module)
        a.refresh_from_db()
        last = a.current_module
        ids = sat_dx.current_ids(a)

        def work(i):
            c = Client()
            c.force_login(self.user)
            if i == 0:
                return c.post(f"/api/learning/attempts/{a.pk}/submit/", {"module": last}, content_type="application/json").status_code
            body = {"answers": {str(q): 0 for q in ids}, "current": i, "time_left": 100}
            return c.post(f"/api/learning/attempts/{a.pk}/save/", body, content_type="application/json").status_code

        out = _threads(9, work)
        self.assertFalse([x for x in out if isinstance(x, Exception)], out)
        self.assertTrue(set(out) <= {200, 409}, out)
        a.refresh_from_db()
        self.assertEqual(a.status, "submitted")
        n = Answer.objects.filter(attempt=a).count()
        self.assertEqual(n, len(a.question_ids))
        c = Client()
        c.force_login(self.user)
        self.assertEqual(c.post(f"/api/learning/attempts/{a.pk}/submit/", {}, content_type="application/json").status_code, 200)
        self.assertEqual(Answer.objects.filter(attempt=a).count(), n)


class ActDxRaceTests(TransactionTestCase):
    def setUp(self):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)
        self.user = make_user("actdxrace@example.com")
        StudyProfile.objects.get_or_create(user=self.user)

    def test_late_m1_answers_cannot_reroute_after_m1_closes(self):
        from learning import act_dx

        a, _ = act_dx.start(self.user)
        act_dx.begin_module(a)
        act_dx.submit_module(Attempt.objects.get(pk=a.pk), expected="E")  # English done
        a.refresh_from_db()
        self.assertEqual(a.current_module, "M1")
        act_dx.begin_module(a)
        m1 = list(Question.objects.filter(diagnostic_module__code="M1", pk__in=a.question_ids))

        # A request that loaded the sitting before M1 closed, then saves after: refused, and nothing is written.
        stale = Attempt.objects.get(pk=a.pk)
        snapshot = Attempt.objects.get(pk=a.pk)
        act_dx.submit_module(snapshot, expected="M1")
        route_before = Attempt.objects.get(pk=a.pk).current_module
        from rest_framework.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            act_dx.save_answer(stale, m1[0].id, m1[0].answer, False, False, 1000)
        self.assertFalse(Answer.objects.filter(attempt=a, question=m1[0]).exists())
        self.assertEqual(Attempt.objects.get(pk=a.pk).current_module, route_before)
        # Finishing the routed module never serves the other M2.
        other = "M2H" if route_before == "M2E" else "M2E"
        act_dx.begin_module(Attempt.objects.get(pk=a.pk))
        act_dx.submit_module(Attempt.objects.get(pk=a.pk), expected=route_before)
        a.refresh_from_db()
        self.assertNotIn(other, a.served_modules)
