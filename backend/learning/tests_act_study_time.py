"""Finding 5: ACT diagnostic modules and ACT practice-test sections count toward study time, once, when they close."""
from datetime import timedelta

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from learning import act_dx
from learning.models import Answer, Attempt, AttemptSection, DailyActivity, StudyProfile
from learning.tests import load_content, make_user
from learning.tests_t1 import BASE, Sitting


def studied(user):
    return sum(DailyActivity.objects.filter(user=user, date=timezone.localdate()).values_list("seconds", flat=True))


class ActStudyBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_content()
        call_command("load_act_forms", form="A01", verbosity=0)
        call_command("load_act_diagnostic", verbosity=0)

    def setUp(self):
        self.user = make_user("actstudy@example.com")
        StudyProfile.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    def assertAbout(self, seconds):
        self.assertAlmostEqual(studied(self.user), seconds, delta=3)


class ActDiagnosticStudyTimeTests(ActStudyBase):
    def open_module(self, minutes_ago):
        attempt, _ = act_dx.start(self.user)
        act_dx.begin_module(attempt)
        attempt.refresh_from_db()
        Attempt.objects.filter(pk=attempt.pk).update(module_started_at=timezone.now() - timedelta(minutes=minutes_ago))
        attempt.refresh_from_db()
        return attempt

    def questions(self, attempt):
        return act_dx._questions(act_dx._module(act_dx.active_dx(), attempt.current_module))

    def test_a_module_counts_its_time_once_despite_resubmits_and_a_repeated_submit(self):
        attempt = self.open_module(3)
        q = self.questions(attempt)[0]
        for choice in (0, 1, 1):  # the same question answered, changed, then resent
            act_dx.save_answer(attempt, q.id, choice, False, False, 4000)
        self.assertEqual(studied(self.user), 0)  # nothing until the module closes
        code = attempt.current_module
        act_dx.submit_module(attempt, expected=code)
        self.assertAbout(180)
        act_dx.submit_module(Attempt.objects.get(pk=attempt.pk), expected=code)  # repeated or racing submit
        self.assertAbout(180)

    def test_never_more_than_the_module_time_limit(self):
        attempt = self.open_module(1)
        limit = attempt.time_limit
        # Started almost at the limit ago, still inside the grace period: counts the limit, not the grace.
        Attempt.objects.filter(pk=attempt.pk).update(module_started_at=timezone.now() - timedelta(seconds=limit + 5))
        attempt.refresh_from_db()
        act_dx.submit_module(attempt, expected=attempt.current_module)
        self.assertAbout(limit)

    def test_a_module_left_open_past_its_time_counts_up_to_the_last_answer(self):
        attempt = self.open_module(1)
        q = self.questions(attempt)[0]
        act_dx.save_answer(attempt, q.id, 0, False, False, 4000)
        started = timezone.now() - timedelta(days=1)
        Attempt.objects.filter(pk=attempt.pk).update(module_started_at=started)
        Answer.objects.filter(attempt=attempt).update(created_at=started + timedelta(minutes=2))
        act_dx.submit_module(Attempt.objects.get(pk=attempt.pk), expected=attempt.current_module)
        self.assertAbout(120)

    def test_an_unstarted_module_counts_nothing(self):
        attempt, _ = act_dx.start(self.user)
        act_dx.submit_module(attempt, expected=attempt.current_module)
        self.assertEqual(studied(self.user), 0)


class ActPracticeTestStudyTimeTests(ActStudyBase):
    def sitting(self, minutes_ago):
        r = self.client.post(f"{BASE}start/", {"form": "A01", "section": "math"}, content_type="application/json")
        self.assertIn(r.status_code, (200, 201), r.content)
        s = Sitting(self, self.client, r.json()["id"])
        qs = s.begin()["questions"]
        AttemptSection.objects.filter(attempt_id=s.pk).update(started_at=timezone.now() - timedelta(minutes=minutes_ago))
        return s, qs

    def test_a_section_counts_once_across_resubmits_a_resume_and_a_repeated_submit(self):
        s, qs = self.sitting(15)
        for choice in (0, 2, 2):
            self.assertEqual(s.answer(qs[0]["id"], choice).status_code, 200)
        s.state()  # closing the tab and coming back
        self.assertEqual(studied(self.user), 0)
        s.submit("math")
        self.assertAbout(900)
        s.submit("math")
        self.assertAbout(900)

    def test_a_section_left_open_past_its_time_counts_up_to_the_last_answer(self):
        s, qs = self.sitting(1)
        s.answer(qs[0]["id"], 0)
        started = timezone.now() - timedelta(days=1)
        AttemptSection.objects.filter(attempt_id=s.pk).update(started_at=started)
        Answer.objects.filter(attempt_id=s.pk).update(created_at=started + timedelta(minutes=5))
        s.state()  # the expired section is graded when the student comes back
        self.assertEqual(Attempt.objects.get(pk=s.pk).status, Attempt.Status.SUBMITTED)
        self.assertAbout(300)


class ActDiagnosticSectionKeyTests(ActStudyBase):
    """Finding 4: the app shows the Desmos calculator when the open module's key is "math", and only then."""

    def test_each_module_names_its_section_key(self):
        attempt, _ = act_dx.start(self.user)
        self.assertEqual(act_dx.state_payload(attempt)["module"]["key"], "english")
        act_dx.submit_module(attempt, expected=attempt.current_module)
        attempt.refresh_from_db()
        self.assertEqual(act_dx.state_payload(attempt)["module"]["key"], "math")
