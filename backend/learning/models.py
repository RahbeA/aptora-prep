"""Course content (exam > section > domain > skill > question) and each student's progress."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class Exam(models.TextChoices):
    SAT = "sat", "SAT"
    ACT = "act", "ACT"


class Difficulty(models.TextChoices):
    EASY = "easy", "Easy"
    MEDIUM = "medium", "Medium"
    HARD = "hard", "Hard"


# ---------- Content (loaded from learning/content by `manage.py load_content`) ----------
# `console_edited` marks items changed in the admin console; load_content no longer overwrites them.
# `archived` items are hidden from students (the default manager skips them) but kept for history.


class LiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(archived=False)



class Section(models.Model):
    exam = models.CharField(max_length=3, choices=Exam.choices)
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    order = models.PositiveSmallIntegerField(default=0)
    # Seconds allowed per question on timed tests, matching the real exam's pace.
    seconds_per_question = models.PositiveSmallIntegerField(default=75)
    # A section is a course in the app (SAT Math, ACT Science, ...).
    title = models.CharField(max_length=80, blank=True)
    icon = models.CharField(max_length=40, default="book-open")  # lucide icon name
    description = models.TextField(blank=True)
    console_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ["exam", "order"]

    def __str__(self):
        return f"{self.get_exam_display()} {self.name}"


class Domain(models.Model):
    """A unit of a course."""

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="domains")
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    order = models.PositiveSmallIntegerField(default=0)
    weight = models.PositiveSmallIntegerField(null=True, blank=True)  # approx. % of the section on test day
    description = models.TextField(blank=True)
    console_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ["section", "order"]

    def __str__(self):
        return self.name


class Chapter(models.Model):
    domain = models.ForeignKey(Domain, on_delete=models.CASCADE, related_name="chapters")
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    objective = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["domain", "order"]

    def __str__(self):
        return self.name


class Skill(models.Model):
    domain = models.ForeignKey(Domain, on_delete=models.CASCADE, related_name="skills")
    chapter = models.ForeignKey(Chapter, on_delete=models.SET_NULL, null=True, blank=True, related_name="skills")
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    objectives = models.JSONField(default=list, blank=True)
    prerequisites = models.ManyToManyField("self", symmetrical=False, blank=True, related_name="unlocks")
    order = models.PositiveSmallIntegerField(default=0)
    console_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ["domain", "order"]

    def __str__(self):
        return self.name


class PracticeForm(models.Model):
    """A full ACT (or later SAT) practice test, e.g. A01."""

    class Usage(models.TextChoices):
        # Kept whole for full-length tests: its questions never appear anywhere else.
        ASSESSMENT = "assessment", "Full-length test"
        # Split up into the practice question bank, by skill.
        PRACTICE = "practice", "Practice bank"

    code = models.CharField(max_length=8, unique=True)
    exam = models.CharField(max_length=3, choices=Exam.choices, default=Exam.ACT)
    content_hash = models.CharField(max_length=64, blank=True)
    # Set in the admin console (Content → Test forms). load_act_forms never changes it.
    usage = models.CharField(max_length=12, choices=Usage.choices, default=Usage.ASSESSMENT)

    def __str__(self):
        return self.code


class PracticeFormSection(models.Model):
    form = models.ForeignKey(PracticeForm, on_delete=models.CASCADE, related_name="form_sections")
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="practice_form_sections")
    order = models.PositiveSmallIntegerField(default=0)
    time_minutes = models.PositiveSmallIntegerField()
    directions = models.TextField(blank=True)
    max_raw = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["form", "order"]
        constraints = [
            models.UniqueConstraint(fields=["form", "section"], name="one_section_per_form"),
        ]

    def __str__(self):
        return f"{self.form.code} {self.section.slug}"


class DiagnosticForm(models.Model):
    """Official diagnostic for an exam, e.g. ACT-DX1."""

    code = models.CharField(max_length=16, unique=True)
    exam = models.CharField(max_length=3, choices=Exam.choices, default=Exam.ACT)
    version = models.PositiveSmallIntegerField(default=1)
    config = models.JSONField(default=dict)  # flow, optional_modules, routing, categories, times
    content_hash = models.CharField(max_length=64, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["exam"],
                condition=models.Q(is_active=True),
                name="one_active_diagnostic_per_exam",
            ),
        ]

    def __str__(self):
        return self.code


class DiagnosticModule(models.Model):
    diagnostic = models.ForeignKey(DiagnosticForm, on_delete=models.CASCADE, related_name="modules")
    code = models.CharField(max_length=8)  # E, M1, M2E, M2H, R, S
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="diagnostic_modules")
    stage = models.CharField(max_length=8, blank=True)  # flow step, e.g. M2
    route = models.CharField(max_length=8, blank=True)  # hard / easy
    optional = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)
    time_minutes = models.PositiveSmallIntegerField()
    target_seconds_per_item = models.PositiveSmallIntegerField(null=True, blank=True)
    directions = models.TextField(blank=True)

    class Meta:
        ordering = ["diagnostic", "order"]
        constraints = [
            models.UniqueConstraint(fields=["diagnostic", "code"], name="one_module_code_per_diagnostic"),
        ]

    def __str__(self):
        return f"{self.diagnostic.code} {self.code}"


class TrapCode(models.Model):
    code = models.CharField(max_length=40, primary_key=True)
    description = models.TextField()

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return self.code


class Passage(models.Model):
    form_section = models.ForeignKey(
        PracticeFormSection, null=True, blank=True, on_delete=models.CASCADE, related_name="passages"
    )
    diagnostic_module = models.ForeignKey(
        DiagnosticModule, null=True, blank=True, on_delete=models.PROTECT, related_name="passages"
    )
    ref = models.CharField(max_length=8)  # E1, R3, DX-E1
    position = models.PositiveSmallIntegerField(default=0)
    label = models.CharField(max_length=40, blank=True)
    title = models.CharField(max_length=200, blank=True)
    genre = models.CharField(max_length=80, blank=True)
    source = models.TextField(blank=True)
    body = models.JSONField(default=dict)  # {"paragraphs": [...]} or {"parts": [...]}
    table = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["form_section", "ref"],
                condition=models.Q(form_section__isnull=False),
                name="one_passage_ref_per_form_section",
            ),
            models.UniqueConstraint(
                fields=["diagnostic_module", "ref"],
                condition=models.Q(diagnostic_module__isnull=False),
                name="one_passage_ref_per_diagnostic_module",
            ),
            models.CheckConstraint(
                check=(
                    models.Q(form_section__isnull=False, diagnostic_module__isnull=True)
                    | models.Q(form_section__isnull=True, diagnostic_module__isnull=False)
                ),
                name="passage_exactly_one_parent",
            ),
        ]

    def __str__(self):
        parent = self.form_section or self.diagnostic_module
        return f"{parent} {self.ref}"


class Question(models.Model):
    class Kind(models.TextChoices):
        """How the question is answered. See learning/graders.py and docs/course-system.md."""

        MCQ = "mcq", "Multiple choice"
        SPR = "spr", "Typed answer"
        SPOT_MISTAKE = "spot_mistake", "Spot the mistake"
        HIGHLIGHT = "highlight", "Highlight the sentence"
        TAP_FIX = "tap_fix", "Tap to fix"
        ORDER = "order", "Put in order"
        GRAPH = "graph", "Graph"
        MATCH = "match", "Match"

    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="questions")
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.MCQ, db_index=True)
    # What the student sees for non-mcq/spr kinds (public), and the answer key (never sent before answering).
    data = models.JSONField(default=dict, blank=True)
    key = models.JSONField(default=dict, blank=True)
    slug = models.SlugField(unique=True)
    difficulty = models.CharField(max_length=6, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    passage = models.TextField(blank=True)
    table = models.JSONField(null=True, blank=True)  # {"headers": [...], "rows": [[...], ...]}
    prompt = models.TextField()
    choices = models.JSONField()  # list of strings
    answer = models.PositiveSmallIntegerField()  # index into choices
    explanation = models.TextField()
    choice_feedback = models.JSONField(null=True, blank=True)  # {"<choice index>": why that wrong answer is tempting}
    # Student-produced response (no choices): accepted answers, compared as numbers where possible.
    spr_answers = models.JSONField(null=True, blank=True)

    @property
    def is_spr(self):
        return bool(self.spr_answers)
    diagnostic = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)
    archived = models.BooleanField(default=False)
    console_edited = models.BooleanField(default=False)
    source_id = models.SlugField(max_length=32, unique=True, null=True, blank=True)
    form_section = models.ForeignKey(
        PracticeFormSection, null=True, blank=True, on_delete=models.PROTECT, related_name="questions"
    )
    diagnostic_module = models.ForeignKey(
        DiagnosticModule, null=True, blank=True, on_delete=models.PROTECT, related_name="questions"
    )
    # SAT keeps using the `passage` text field; ACT form items point at Passage rows.
    form_passage = models.ForeignKey(
        Passage, null=True, blank=True, on_delete=models.PROTECT, related_name="questions"
    )
    subskill_code = models.CharField(max_length=40, blank=True, db_index=True)
    reporting_category = models.CharField(max_length=8, blank=True)
    stem = models.TextField(null=True, blank=True)
    boxed = models.BooleanField(default=False)
    tags = models.JSONField(default=list, blank=True)
    origin = models.CharField(max_length=80, blank=True)
    num = models.PositiveSmallIntegerField(default=0)
    distractors = models.JSONField(default=dict, blank=True)

    objects = LiveManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["order"]
        base_manager_name = "all_objects"
        constraints = [
            models.UniqueConstraint(
                fields=["form_section", "num"],
                condition=models.Q(form_section__isnull=False),
                name="one_question_num_per_form_section",
            ),
            models.UniqueConstraint(
                fields=["diagnostic_module", "num"],
                condition=models.Q(diagnostic_module__isnull=False),
                name="one_question_num_per_diagnostic_module",
            ),
        ]

    def save(self, *args, **kwargs):
        # mcq and spr are told apart by spr_answers, so loaders that predate `kind` keep working.
        if self.kind in (self.Kind.MCQ, self.Kind.SPR):
            self.kind = self.Kind.SPR if self.is_spr else self.Kind.MCQ
        super().save(*args, **kwargs)

    def choice_letters(self):
        """ACT form items alternate A–D / F–J by item number; everything else is A–D."""
        if self.num and (
            (self.form_section_id and self.form_section.form.exam == Exam.ACT)
            or (self.diagnostic_module_id and self.diagnostic_module.diagnostic.exam == Exam.ACT)
        ):
            return list("ABCD") if self.num % 2 else list("FGHJ")
        return list("ABCD")

    def __str__(self):
        return self.slug


class ScoreTable(models.Model):
    form_section = models.ForeignKey(PracticeFormSection, on_delete=models.CASCADE, related_name="score_tables")
    version = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    is_estimated = models.BooleanField(default=True)
    method = models.TextField(blank=True)
    raw_to_scale = models.JSONField(default=list)  # index = raw score
    mean_difficulty = models.FloatField(null=True, blank=True)
    curve_shift = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["form_section", "-version"]
        constraints = [
            models.UniqueConstraint(fields=["form_section", "version"], name="one_version_per_form_section"),
            models.UniqueConstraint(
                fields=["form_section"],
                condition=models.Q(is_active=True),
                name="one_active_score_table_per_form_section",
            ),
        ]

    def __str__(self):
        return f"{self.form_section} v{self.version}"


class Lesson(models.Model):
    """A short interactive lesson. `steps` is a list of idea / worked / try / check blocks (see docs/course-system.md)."""

    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="lessons")
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=120)
    minutes = models.PositiveSmallIntegerField(default=10)
    order = models.PositiveSmallIntegerField(default=0)
    steps = models.JSONField(default=list)
    skills = models.ManyToManyField(Skill, related_name="lessons", blank=True)
    archived = models.BooleanField(default=False)
    console_edited = models.BooleanField(default=False)

    objects = LiveManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["chapter", "order"]
        base_manager_name = "all_objects"

    def __str__(self):
        return self.title


class FlashDeck(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=40, default="layers")
    meta = models.CharField(max_length=120, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    console_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name


class FlashCard(models.Model):
    """`key` is stable: students' review state is stored against "deck:key"."""

    deck = models.ForeignKey(FlashDeck, on_delete=models.CASCADE, related_name="cards")
    key = models.SlugField(max_length=60)
    front = models.CharField(max_length=300)
    back = models.CharField(max_length=300)
    example = models.CharField(max_length=400, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    archived = models.BooleanField(default=False)
    console_edited = models.BooleanField(default=False)

    objects = LiveManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["deck", "order"]
        base_manager_name = "all_objects"
        constraints = [models.UniqueConstraint(fields=["deck", "key"], name="one_card_key_per_deck")]

    def __str__(self):
        return self.front


class GameItem(models.Model):
    """One item in a game's bank. Binary games (correct / comma splice) use `ok`; others pick `answer` among `answer` + `wrong`."""

    game = models.SlugField(max_length=40, db_index=True)
    key = models.SlugField(max_length=60, unique=True)
    text = models.CharField(max_length=300)
    answer = models.CharField(max_length=120, blank=True)
    wrong = models.JSONField(default=list, blank=True)
    ok = models.BooleanField(null=True, blank=True)
    why = models.CharField(max_length=300)
    order = models.PositiveSmallIntegerField(default=0)
    archived = models.BooleanField(default=False)
    console_edited = models.BooleanField(default=False)

    objects = LiveManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["game", "order"]
        base_manager_name = "all_objects"

    def __str__(self):
        return f"{self.game}: {self.text[:40]}"


# ---------- Student progress ----------


class StudyProfile(models.Model):
    class Goal(models.TextChoices):
        SAT = "sat", "SAT"
        ACT = "act", "ACT"
        BOTH = "both", "Both"
        UNSURE = "unsure", "Not sure yet"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="study")
    exam = models.CharField(max_length=6, choices=Goal.choices, default=Goal.SAT)
    test_date = models.DateField(null=True, blank=True)
    target_score = models.PositiveSmallIntegerField(null=True, blank=True)
    study_days = models.CharField(max_length=7, default="1110110")  # Mon..Sun, "1" = studies that day
    daily_minutes = models.PositiveSmallIntegerField(default=30)
    lead_exam = models.CharField(max_length=3, choices=Exam.choices, blank=True)  # which exam leads when exam is "both"
    xp = models.PositiveIntegerField(default=0)
    onboarded = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def primary_exam(self):
        """The exam the diagnostic and plan use. "Both" and "Not sure" start with the SAT."""
        if self.exam == self.Goal.ACT or (self.exam == self.Goal.BOTH and self.lead_exam == Exam.ACT):
            return Exam.ACT
        return Exam.SAT

    def __str__(self):
        return f"{self.user} · {self.exam}"


class Attempt(models.Model):
    class Kind(models.TextChoices):
        DIAGNOSTIC = "diagnostic", "Diagnostic"
        FULL_LENGTH = "full_length", "Full-length form"
        SECTION = "section", "Section sitting"

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In progress"
        SUBMITTED = "submitted", "Submitted"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attempts")
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.DIAGNOSTIC)
    exam = models.CharField(max_length=3, choices=Exam.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.IN_PROGRESS)
    practice_form = models.ForeignKey(
        PracticeForm, null=True, blank=True, on_delete=models.PROTECT, related_name="attempts"
    )
    question_ids = models.JSONField(default=list)
    answers = models.JSONField(default=dict)  # {"<question id>": choice index}
    marked = models.JSONField(default=list)  # question ids marked for review
    current = models.PositiveSmallIntegerField(default=0)
    time_limit = models.PositiveIntegerField()  # seconds
    time_left = models.PositiveIntegerField()  # seconds; paused while saved and away
    results = models.JSONField(null=True, blank=True)
    served_modules = models.JSONField(default=list)  # diagnostic module codes in the order served
    current_module = models.CharField(max_length=8, blank=True)
    module_started_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(kind="diagnostic", exam="act", status="in_progress"),
                name="one_open_act_diagnostic_per_user",
            ),
        ]

    def __str__(self):
        return f"{self.user} · {self.get_exam_display()} {self.kind} · {self.status}"


class AttemptSection(models.Model):
    """Snapshot of one form section inside a scored sitting. Past scores stay on this ScoreTable version."""

    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name="attempt_sections")
    form_section = models.ForeignKey(PracticeFormSection, on_delete=models.PROTECT, related_name="attempt_sections")
    started_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    raw_score = models.PositiveSmallIntegerField(null=True, blank=True)
    scale_score = models.PositiveSmallIntegerField(null=True, blank=True)
    score_table = models.ForeignKey(ScoreTable, on_delete=models.PROTECT, related_name="attempt_sections")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["attempt", "form_section"], name="one_section_per_attempt"),
        ]

    def __str__(self):
        return f"{self.attempt_id} {self.form_section}"


class SkillMastery(models.Model):
    """0 not started, 1 familiar, 2 proficient, 3 mastered."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mastery")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="+")
    level = models.PositiveSmallIntegerField(default=0)
    correct = models.PositiveIntegerField(default=0)
    attempted = models.PositiveIntegerField(default=0)
    mastered_at = models.DateTimeField(null=True, blank=True)  # when the level first reached Mastered
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "skill"], name="one_mastery_per_skill")]


class DailyActivity(models.Model):
    """Seconds of study per local day. Drives the daily goal and the streak."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activity")
    date = models.DateField()
    seconds = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "date"], name="one_activity_per_day")]
        ordering = ["-date"]


class LessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="+")
    step = models.PositiveSmallIntegerField(default=0)
    passed_steps = models.JSONField(default=list, blank=True)  # indexes of gating steps passed (blocks.gated)
    watched = models.JSONField(default=list, blank=True)  # indexes of video steps watched to the end, or marked watched
    completed_at = models.DateTimeField(null=True, blank=True)
    bookmarked = models.BooleanField(default=False)
    notes = models.TextField(blank=True)  # private to the student, never shown to parents
    seconds = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "lesson"], name="one_progress_per_lesson")]


class Answer(models.Model):
    """Every graded answer a student gives. Mastery is computed from this log."""

    class Source(models.TextChoices):
        DIAGNOSTIC = "diagnostic", "Diagnostic"
        LESSON = "lesson", "Lesson check"
        PRACTICE = "practice", "Practice"
        FULL_LENGTH = "full_length", "Full-length form"
        SECTION = "section", "Section sitting"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="answer_log")
    question = models.ForeignKey(Question, on_delete=models.PROTECT, related_name="+")
    attempt = models.ForeignKey(Attempt, null=True, blank=True, on_delete=models.CASCADE, related_name="answer_log")
    choice = models.PositiveSmallIntegerField(null=True, blank=True)
    text = models.CharField(max_length=40, blank=True)  # typed answer for student-produced responses
    response = models.JSONField(null=True, blank=True)  # the full structured response, shape set by Question.kind
    confidence = models.PositiveSmallIntegerField(null=True, blank=True)  # 1 guess, 2 unsure, 3 sure
    correct = models.BooleanField()
    source = models.CharField(max_length=12, choices=Source.choices)
    time_ms = models.PositiveIntegerField(null=True, blank=True)
    guessed = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class PracticeSession(models.Model):
    class Mode(models.TextChoices):
        PICK = "pick", "Picked for you"
        CUSTOM = "custom", "Custom set"
        SKILL = "skill", "One skill"
        REVIEW = "review", "Mistake review"
        QUICK = "quick", "Quick 5"
        TIMED = "timed", "Timed set"
        QUESTION = "question", "Single question"
        DAILY = "daily", "Today's question"
        MASTERY = "mastery", "Mastery check"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="practice_sessions")
    mode = models.CharField(max_length=10, choices=Mode.choices)
    title = models.CharField(max_length=120)
    question_ids = models.JSONField(default=list)
    # {"<question id>": {"choice": int|None, "text": str, "correct": bool}}. First answer only.
    answers = models.JSONField(default=dict)
    flagged = models.JSONField(default=list)
    current = models.PositiveSmallIntegerField(default=0)
    time_limit = models.PositiveIntegerField(null=True, blank=True)  # seconds; timed sets only
    # Mastery checks: {"lesson": slug, "step": i, "skills": [slugs], "pass_pct": int}. Empty otherwise.
    config = models.JSONField(default=dict, blank=True)
    seconds = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]


class ReviewItem(models.Model):
    """A missed (or saved) question. Cleared after two correct answers on different days."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="review_items")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="+")
    times_missed = models.PositiveSmallIntegerField(default=0)
    last_choice = models.PositiveSmallIntegerField(null=True, blank=True)
    last_text = models.CharField(max_length=40, blank=True)
    last_response = models.JSONField(null=True, blank=True)  # structured response for non-mcq/spr kinds
    last_missed_at = models.DateTimeField(null=True, blank=True)
    right_count = models.PositiveSmallIntegerField(default=0)
    last_right_on = models.DateField(null=True, blank=True)
    cleared_at = models.DateTimeField(null=True, blank=True)
    saved = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "question"], name="one_review_item_per_question")]
        ordering = ["-last_missed_at"]


class TutorConversation(models.Model):
    """A chat with Ace. Private to the student."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tutor_chats")
    title = models.CharField(max_length=120)
    question = models.ForeignKey(Question, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    context = models.JSONField(default=dict, blank=True)  # e.g. the student's answer to `question`
    hints = models.PositiveSmallIntegerField(default=0)
    xp = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]


class TutorMessage(models.Model):
    conversation = models.ForeignKey(TutorConversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=10, choices=[("user", "Student"), ("assistant", "Ace")])
    text = models.TextField(blank=True)
    problem = models.ForeignKey(Question, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]


class PersonalGoal(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="personal_goals")
    text = models.CharField(max_length=140)
    done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]


class Achievement(models.Model):
    """An earned badge. The catalog and the rules live in learning/progress.py."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="achievements")
    key = models.CharField(max_length=60)
    earned_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "key"], name="one_achievement_per_key")]


class CardState(models.Model):
    """Spaced-repetition state for one flashcard. `card` is "deck:key" or "mistake:<question id>"."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cards")
    card = models.CharField(max_length=80)
    interval = models.PositiveSmallIntegerField(default=0)  # days until next review once learned
    due_on = models.DateField()
    reps = models.PositiveSmallIntegerField(default=0)
    lapses = models.PositiveSmallIntegerField(default=0)
    reviewed_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "card"], name="one_state_per_card")]


class GameRound(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="game_rounds")
    game = models.SlugField(max_length=40)
    score = models.PositiveIntegerField()
    correct = models.PositiveSmallIntegerField()
    answered = models.PositiveSmallIntegerField()
    best_streak = models.PositiveSmallIntegerField(default=0)
    daily = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ObbyRun(models.Model):
    """One run of Ace's Obby. A reward: at most one per local day, only after that day's goal is met."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="obby_runs")
    date = models.DateField()
    coins = models.PositiveSmallIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "date"], name="one_obby_run_per_day")]
        ordering = ["-date"]
