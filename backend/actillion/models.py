import uuid

from django.conf import settings
from django.db import models

from . import engine


class Section(models.TextChoices):
    MATH = "Math"
    ENGLISH = "English"
    SCIENCE = "Science"


class Kind(models.TextChoices):
    SET = "set"
    NUMBER = "number"
    POINT = "point"
    EXPR = "expr"


class Template(models.Model):
    id = models.SlugField(primary_key=True, max_length=40)
    section = models.CharField(max_length=10, choices=Section.choices, default=Section.MATH)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    params_schema = models.JSONField(default=dict, blank=True)
    enabled = models.BooleanField(default=True)

    def __str__(self):
        return self.id


class Prompt(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft"
        APPROVED = "approved"
        RETIRED = "retired"

    class Source(models.TextChoices):
        TEMPLATE = "template"
        CLAUDE = "claude"
        MANUAL = "manual"

    section = models.CharField(max_length=10, choices=Section.choices)
    text = models.CharField(max_length=200)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    rule = models.JSONField(null=True, blank=True)
    format = models.JSONField(null=True, blank=True)
    template = models.ForeignKey(Template, null=True, blank=True, on_delete=models.SET_NULL)
    params = models.JSONField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.MANUAL)
    difficulty = models.PositiveSmallIntegerField(default=2)
    created_by = models.CharField(max_length=80, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.section}] {self.text}"

    def spec(self) -> engine.PromptSpec:
        answers = [
            engine.AnswerSpec(a.canonical, a.display, list(a.aliases or []), a.prior, a.id)
            for a in self.answers.all()
        ]
        strip = self.kind == Kind.SET
        wrong = {engine.normalize(w.text, strip_articles=strip): w.message for w in self.wrong_answers.all()}
        return engine.PromptSpec(
            kind=self.kind,
            answers=answers,
            rule=self.rule,
            format=self.format,
            wrong=wrong,
            template=self.template_id,
        )


class Answer(models.Model):
    prompt = models.ForeignKey(Prompt, related_name="answers", on_delete=models.CASCADE)
    canonical = models.CharField(max_length=120)
    display = models.CharField(max_length=120)
    aliases = models.JSONField(default=list, blank=True)
    prior = models.FloatField(default=0)
    added_after_launch = models.BooleanField(default=False)

    class Meta:
        ordering = ["-prior", "id"]
        constraints = [models.UniqueConstraint(fields=["prompt", "canonical"], name="answer_unique_per_prompt")]

    def __str__(self):
        return self.display


class WrongAnswer(models.Model):
    prompt = models.ForeignKey(Prompt, related_name="wrong_answers", on_delete=models.CASCADE)
    text = models.CharField(max_length=120)
    message = models.CharField(max_length=200)

    def __str__(self):
        return self.text


class Puzzle(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled"
        LIVE = "live"
        ARCHIVED = "archived"

    number = models.PositiveIntegerField(unique=True)
    date = models.DateField(unique=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.SCHEDULED, db_index=True)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"Actillion #{self.number} ({self.date})"


class PuzzlePrompt(models.Model):
    puzzle = models.ForeignKey(Puzzle, related_name="slots", on_delete=models.CASCADE)
    prompt = models.ForeignKey(Prompt, related_name="slots", on_delete=models.PROTECT)
    order = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["puzzle", "order"]
        constraints = [models.UniqueConstraint(fields=["puzzle", "order"], name="slot_unique_order")]

    def __str__(self):
        return f"#{self.puzzle.number}.{self.order} {self.prompt.text}"


class AnswerCount(models.Model):
    puzzle_prompt = models.ForeignKey(PuzzlePrompt, related_name="counts", on_delete=models.CASCADE)
    key = models.CharField(max_length=120)
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["puzzle_prompt", "key"], name="count_unique_key")]


class PuzzlePromptStat(models.Model):
    puzzle_prompt = models.OneToOneField(PuzzlePrompt, related_name="stat", on_delete=models.CASCADE)
    answered = models.PositiveIntegerField(default=0)
    timeouts = models.PositiveIntegerField(default=0)


class School(models.Model):
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=80, blank=True)
    state = models.CharField(max_length=2, blank=True)
    nces_id = models.CharField(max_length=20, null=True, blank=True, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.city}, {self.state})" if self.city else self.name


class Player(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    anon_token_hash = models.CharField(max_length=64, unique=True, null=True, blank=True)
    school = models.ForeignKey(School, null=True, blank=True, on_delete=models.SET_NULL, related_name="players")
    display_name = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    invite_code = models.CharField(max_length=16, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # Cached for display; recomputed from Plays when a play finishes.
    streak = models.PositiveIntegerField(default=0)
    best_streak = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.display_name or f"Player {str(self.id)[:8]}"


class PlayerToken(models.Model):
    """Extra signed-in devices. The first device's token lives on Player.anon_token_hash."""

    player = models.ForeignKey(Player, related_name="tokens", on_delete=models.CASCADE)
    token_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Friendship(models.Model):
    a = models.ForeignKey(Player, related_name="+", on_delete=models.CASCADE)
    b = models.ForeignKey(Player, related_name="+", on_delete=models.CASCADE)
    via_code = models.CharField(max_length=16, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["a", "b"], name="friendship_unique_pair")]


class Play(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    puzzle = models.ForeignKey(Puzzle, related_name="plays", on_delete=models.CASCADE)
    player = models.ForeignKey(Player, related_name="plays", on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True, db_index=True)
    score = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["puzzle", "player"], name="one_play_per_puzzle")]


class Round(models.Model):
    play = models.ForeignKey(Play, related_name="rounds", on_delete=models.CASCADE)
    order = models.PositiveSmallIntegerField()
    opened_at = models.DateTimeField()
    deadline_at = models.DateTimeField()
    closed_at = models.DateTimeField(null=True, blank=True)
    raw = models.CharField(max_length=200, blank=True)
    key = models.CharField(max_length=120, null=True, blank=True)
    shown = models.CharField(max_length=120, blank=True)
    tier = models.CharField(max_length=10, null=True, blank=True)
    points = models.PositiveSmallIntegerField(default=0)
    share_at_submit = models.FloatField(null=True, blank=True)
    attempts = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["play", "order"]
        constraints = [models.UniqueConstraint(fields=["play", "order"], name="round_unique_order")]


class RejectedText(models.Model):
    puzzle_prompt = models.ForeignKey(PuzzlePrompt, related_name="rejected", on_delete=models.CASCADE)
    norm_text = models.CharField(max_length=120)
    count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-count"]
        constraints = [models.UniqueConstraint(fields=["puzzle_prompt", "norm_text"], name="rejected_unique_text")]


class DailySnapshot(models.Model):
    puzzle = models.OneToOneField(Puzzle, related_name="snapshot", on_delete=models.CASCADE)
    histogram = models.JSONField(default=list)
    players = models.PositiveIntegerField(default=0)
    avg = models.FloatField(default=0)
    shares = models.JSONField(default=dict)  # {order: {key: share}} for prior learning
    frozen_at = models.DateTimeField(auto_now_add=True)
