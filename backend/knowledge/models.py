"""Knowledge state per student and course-map skill.

Skills are keyed by the course-map `skill_id` string (for example BOTH-MATH-U05-S02), not by a foreign key
to learning.Skill. Course-map IDs never change once committed; learning.Skill rows are being re-imported and
crosswalked by K0. See docs/knowledge-model.md, "Keying".
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from . import bkt

SKILL_CODE_LENGTH = 32


class SkillParams(models.Model):
    """Per-skill BKT parameters. A skill with no row uses the v1 defaults. Fitted values (pyBKT) go here later."""

    skill = models.CharField(max_length=SKILL_CODE_LENGTH, unique=True)
    p_init = models.FloatField(default=bkt.P_INIT)
    p_learn = models.FloatField(default=bkt.P_LEARN)
    p_slip = models.FloatField(default=bkt.P_SLIP)
    p_guess = models.FloatField(null=True, blank=True)  # null: 1 / choices per item, or 0.05 for typed answers
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Same bounds as bkt.Params, which raises instead of clamping.
        constraints = [
            models.CheckConstraint(condition=models.Q(p_init__gte=bkt.P_RANGE[0], p_init__lte=bkt.P_RANGE[1]),
                                   name="skillparams_p_init_range"),
            models.CheckConstraint(condition=models.Q(p_learn__gte=0, p_learn__lte=1), name="skillparams_p_learn_range"),
            models.CheckConstraint(condition=models.Q(p_slip__gte=bkt.SLIP_RANGE[0], p_slip__lte=bkt.SLIP_RANGE[1]),
                                   name="skillparams_p_slip_range"),
            models.CheckConstraint(
                condition=models.Q(p_guess__isnull=True) | models.Q(p_guess__gte=bkt.GUESS_RANGE[0], p_guess__lte=bkt.GUESS_RANGE[1]),
                name="skillparams_p_guess_range"),
        ]

    def as_params(self):
        return bkt.Params(self.p_init, self.p_learn, self.p_slip, self.p_guess)

    def __str__(self):
        return self.skill


class SkillKnowledge(models.Model):
    """P(the student knows this skill). One row per student and skill, shared by ACT and SAT for BOTH skills."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="skill_knowledge")
    skill = models.CharField(max_length=SKILL_CODE_LENGTH)
    p_known = models.FloatField()
    n_obs = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "skill"], name="one_knowledge_row_per_skill")]

    def __str__(self):
        return f"{self.user_id} {self.skill} {self.p_known:.2f}"


class EventRound(models.Model):
    """One game round posted to /api/knowledge/events/. `round_id` comes from the client, so a retried or
    replayed post can't count twice."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="knowledge_rounds")
    game = models.SlugField(max_length=40)
    round_id = models.UUIDField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "round_id"], name="one_event_round_per_id")]


class SkillEvent(models.Model):
    """Evidence about a skill that isn't a learning.Answer: game results today, simulators later.
    Answers stay in learning.Answer; the knowledge model reads both."""

    class Source(models.TextChoices):
        GAME = "game", "Game"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="skill_events")
    skill = models.CharField(max_length=SKILL_CODE_LENGTH)
    correct = models.BooleanField()
    source = models.CharField(max_length=12, choices=Source.choices)
    seconds = models.PositiveIntegerField(null=True, blank=True)
    choices = models.PositiveSmallIntegerField(null=True, blank=True)  # as decided by game_choices (0 typed); null on older rows: the backfill asks game_choices(game, None)
    round = models.ForeignKey(EventRound, null=True, blank=True, on_delete=models.CASCADE, related_name="events")
    applied = models.BooleanField(default=True)  # False: over a per-skill cap (per round or per day), logged only
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["created_at", "id"]
        indexes = [models.Index(fields=["user", "skill"], name="skillevent_user_skill")]


class AppliedAnswer(models.Model):
    """Ledger: this learning.Answer has been applied to knowledge. Makes every apply path idempotent (re-saves,
    a re-graded attempt, a retried hook) and lets the backfill reconcile which answers were counted."""

    answer = models.OneToOneField("learning.Answer", on_delete=models.CASCADE, related_name="+")
    applied_at = models.DateTimeField(default=timezone.now)


class DailyGoalHit(models.Model):
    """The student reached their daily goal on `date` (local day). One row per day, so `daily_goal_hit` is
    tracked once however many requests notice it."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    date = models.DateField()
    goal_minutes = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "date"], name="one_goal_hit_per_day")]


class ContentReport(models.Model):
    """One run of the weekly content-feedback job (knowledge/feedback.py): per-question and per-lesson stats
    with review flags. Only the newest feedback.KEEP_REPORTS runs are kept. The ops console reads the latest
    and serves it as CSV; `knowledge_item_stats --out DIR` also writes CSV files, but only when asked."""

    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    window_start = models.DateTimeField()
    window_end = models.DateTimeField()
    items = models.JSONField(default=list)
    lessons = models.JSONField(default=list)
    flagged_items = models.PositiveIntegerField(default=0)
    flagged_lessons = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
