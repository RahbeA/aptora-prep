"""Course content (exam > section > domain > skill > question) and each student's progress."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class Exam(models.TextChoices):
    SAT = "sat", "SAT"
    ACT = "act", "ACT"


class CourseTest(models.TextChoices):
    """Which test a course-map skill, unit, question or video belongs to. BOTH = shared by the ACT and SAT courses."""

    ACT = "ACT", "ACT"
    SAT = "SAT", "SAT"
    BOTH = "BOTH", "Both"


class MapSection(models.TextChoices):
    """The section code in course-map IDs (`<TEST>-<SEC>-U<nn>-S<nn>`)."""

    ENG = "ENG", "English"
    MATH = "MATH", "Math"
    READ = "READ", "Reading"
    SCI = "SCI", "Science"
    RW = "RW", "Reading and Writing"


# The fixed list of test-taking behaviors strategy units fix (CONTENT_PLAN section 8).
BEHAVIORS = (
    "pacing_too_slow", "pacing_too_fast", "blanks_left", "careless_errors",
    "trap_prone", "desmos_underused", "desmos_overused", "passage_time_overrun",
)


def validate_behaviors(value):
    from django.core.exceptions import ValidationError

    if not isinstance(value, list) or any(b not in BEHAVIORS for b in value):
        raise ValidationError(f"Behaviors must be a list drawn from: {', '.join(BEHAVIORS)}.")


def _codes(skills):
    """Course-map codes for these skills. A legacy skill counts as the course-map skill it maps to."""
    codes = set()
    for s in skills:
        code = s.code or (s.map_skill.code if s.map_skill_id else None)
        if code:
            codes.add(code)
    return sorted(codes)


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
    """A unit of a course.

    Course-map units (`code` set, e.g. ACT-MATH-U02) come from `import_course_map`. They have no `section`:
    a BOTH unit sits in both the ACT and the SAT course, so where a unit appears, and in what order, is in
    UnitPlacement. Legacy units (`code` empty) keep their single `section` and are what the app shows today.
    """

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="domains", null=True, blank=True)
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    order = models.PositiveSmallIntegerField(default=0)
    weight = models.PositiveSmallIntegerField(null=True, blank=True)  # approx. % of the section on test day
    description = models.TextField(blank=True)
    console_edited = models.BooleanField(default=False)
    # Course map (content/course-map/course-map.csv). Empty on legacy units.
    code = models.CharField(max_length=16, unique=True, null=True, blank=True)  # unit_id
    test = models.CharField(max_length=4, choices=CourseTest.choices, blank=True)
    section_code = models.CharField(max_length=4, choices=MapSection.choices, blank=True)
    is_strategy = models.BooleanField(default=False)  # U00, U90, U99 and the Desmos Playbook
    # U90 (strategy) and U99 (Test Week): whole-test units filed under ENG/RW only because of the ID pattern.
    # They never count toward English or RW mastery or section scores.
    is_whole_test = models.BooleanField(default=False)
    behaviors = models.JSONField(default=list, blank=True, validators=[validate_behaviors])  # strategy units only

    class Meta:
        ordering = ["section", "order"]

    def __str__(self):
        return self.name

    @property
    def skill_ids(self):
        return _codes(self.skills.select_related("map_skill"))


class UnitPlacement(models.Model):
    """Where a course-map unit sits in a test's course. A BOTH unit has one row per test.

    `order` runs over the whole course: U90 (whole-test strategy) first, then each section's units, U99
    (Test Week) last. `section` is the app course (Section) the unit belongs to on that test.
    """

    test = models.CharField(max_length=4, choices=[(CourseTest.ACT, "ACT"), (CourseTest.SAT, "SAT")])
    unit = models.ForeignKey(Domain, on_delete=models.CASCADE, related_name="placements")
    section = models.ForeignKey(Section, on_delete=models.SET_NULL, null=True, blank=True, related_name="unit_placements")
    order = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["test", "order"]
        constraints = [models.UniqueConstraint(fields=["test", "unit"], name="one_placement_per_test_unit")]

    def __str__(self):
        return f"{self.test} {self.order}: {self.unit.code}"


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
    prerequisites = models.ManyToManyField(
        "self", symmetrical=False, blank=True, related_name="unlocks",
        through="SkillPrerequisite", through_fields=("skill", "prerequisite"),
    )
    order = models.PositiveSmallIntegerField(default=0)
    console_edited = models.BooleanField(default=False)
    # Course map. `code` is the course-map skill_id (e.g. BOTH-MATH-U02-S01); empty on legacy skills.
    code = models.CharField(max_length=20, unique=True, null=True, blank=True)
    test = models.CharField(max_length=4, choices=CourseTest.choices, blank=True)
    section_code = models.CharField(max_length=4, choices=MapSection.choices, blank=True)
    is_whole_test = models.BooleanField(default=False)  # in a U90/U99 unit: never counts toward a section
    priority = models.PositiveSmallIntegerField(null=True, blank=True)  # course-map work order, 1 = first
    lesson_slug = models.SlugField(max_length=120, blank=True)
    # Legacy skills only: the course-map skill skill-crosswalk.csv sends this skill to.
    map_skill = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="legacy_skills")

    class Meta:
        ordering = ["domain", "order"]

    def __str__(self):
        return self.code or self.name


class SkillPrerequisite(models.Model):
    """`skill` needs `prerequisite`. hard = can't learn it without; soft = helps (content/course-map/prerequisites.csv).

    The table is the one Django made for `Skill.prerequisites` before strengths existed (hence the column
    names), so older edges are `hard`.
    """

    class Strength(models.TextChoices):
        HARD = "hard", "Hard"
        SOFT = "soft", "Soft"

    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="prerequisite_links", db_column="from_skill_id")
    prerequisite = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="dependent_links", db_column="to_skill_id")
    strength = models.CharField(max_length=4, choices=Strength.choices, default=Strength.HARD)

    class Meta:
        db_table = "learning_skill_prerequisites"
        unique_together = [("skill", "prerequisite")]

    def __str__(self):
        return f"{self.skill} needs {self.prerequisite} ({self.strength})"


class PracticeForm(models.Model):
    """A full practice test: an ACT form (A01) or an adaptive SAT form (S01)."""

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
    # SAT forms: draft until both section files say published (load_sat_forms). Students never see a draft form.
    status = models.CharField(max_length=10, choices=[("draft", "Draft"), ("published", "Published")], default="published")

    def __str__(self):
        return self.code


class PracticeFormSection(models.Model):
    form = models.ForeignKey(PracticeForm, on_delete=models.CASCADE, related_name="form_sections")
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="practice_form_sections")
    order = models.PositiveSmallIntegerField(default=0)
    time_minutes = models.PositiveSmallIntegerField()
    directions = models.TextField(blank=True)
    max_raw = models.PositiveSmallIntegerField()
    # SAT: {"after": "RW1", "easy": "RW2E", "hard": "RW2H", "hard_if_score_at_least": N}. Empty on ACT forms.
    routing = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["form", "order"]
        constraints = [
            models.UniqueConstraint(fields=["form", "section"], name="one_section_per_form"),
        ]

    def __str__(self):
        return f"{self.form.code} {self.section.slug}"


class FormModule(models.Model):
    """One module of an adaptive SAT form section: module 1, or the easier or harder module 2."""

    form_section = models.ForeignKey(PracticeFormSection, on_delete=models.CASCADE, related_name="modules")
    code = models.CharField(max_length=8)  # RW1, RW2E, RW2H, M1, M2E, M2H
    stage = models.PositiveSmallIntegerField()  # 1 or 2
    tier = models.CharField(max_length=8, blank=True)  # "" on module 1; easier / harder
    order = models.PositiveSmallIntegerField(default=0)
    time_minutes = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=120, blank=True)
    directions = models.TextField(blank=True)

    class Meta:
        ordering = ["form_section", "order"]
        constraints = [
            models.UniqueConstraint(fields=["form_section", "code"], name="one_module_code_per_form_section"),
        ]

    def __str__(self):
        return f"{self.form_section} {self.code}"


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


class ContentStatus(models.TextChoices):
    """Draft content is hidden from students; publishing is an owner action in ops (learning/publishing.py)."""

    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"


class Question(models.Model):
    Status = ContentStatus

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
    # A draft lesson's own questions start as drafts: kept out of practice, search, traps and the tutor until
    # the lesson is published (learning/publishing.py). Everything that existed before the field is published.
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PUBLISHED, db_index=True)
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
    # SAT forms: the module the question is in (num counts within the module).
    form_module = models.ForeignKey(
        FormModule, null=True, blank=True, on_delete=models.PROTECT, related_name="questions"
    )
    subskill_code = models.CharField(max_length=40, blank=True, db_index=True)
    reporting_category = models.CharField(max_length=8, blank=True)
    stem = models.TextField(null=True, blank=True)
    boxed = models.BooleanField(default=False)
    tags = models.JSONField(default=list, blank=True)
    origin = models.CharField(max_length=80, blank=True)
    num = models.PositiveSmallIntegerField(default=0)
    # Trap code per distractor: {"<choice index>": "<trap code>"}.
    distractors = models.JSONField(default=dict, blank=True)
    # Content-to-model tags (CONTENT_PLAN section 8). `skill` stays the legacy app skill the current
    # course, practice and mastery screens use; `map_skill` is the course-map primary skill.
    map_skill = models.ForeignKey(Skill, on_delete=models.PROTECT, null=True, blank=True, related_name="map_questions")
    secondary_skills = models.ManyToManyField(Skill, blank=True, related_name="secondary_questions")
    desmos_able = models.BooleanField(null=True, blank=True)  # null = not tagged yet
    est_seconds = models.PositiveSmallIntegerField(null=True, blank=True)
    test_format = models.CharField(max_length=4, choices=CourseTest.choices, blank=True)

    objects = LiveManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["order"]
        base_manager_name = "all_objects"
        constraints = [
            models.UniqueConstraint(
                fields=["form_section", "num"],
                condition=models.Q(form_section__isnull=False, form_module__isnull=True),
                name="one_question_num_per_form_section",
            ),
            models.UniqueConstraint(
                fields=["form_module", "num"],
                condition=models.Q(form_module__isnull=False),
                name="one_question_num_per_form_module",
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

    @property
    def trap_codes(self):
        return self.distractors or {}


class ScoreTable(models.Model):
    form_section = models.ForeignKey(PracticeFormSection, on_delete=models.CASCADE, related_name="score_tables")
    version = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    is_estimated = models.BooleanField(default=True)
    method = models.TextField(blank=True)
    # index = raw score. SAT: {"easier": [...], "harder": [...]}, picked by the module 2 tier the student took.
    raw_to_scale = models.JSONField(default=list)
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


class PublishedLessonManager(LiveManager):
    """Lessons students can see: not archived and published. Drafts show only in ops (Lesson.all_objects)."""

    def get_queryset(self):
        return super().get_queryset().filter(status=Lesson.Status.PUBLISHED)


class Lesson(models.Model):
    """A short interactive lesson. `steps` is a list of idea / worked / try / check blocks (see docs/course-system.md).

    `status`: a draft lesson is hidden from students and the recommender (the default manager and every related
    manager skip it) but listed in ops. Only the owner-only ops action (learning/publishing.set_lesson_status)
    changes it, together with the lesson's deck and questions; lessons that existed before the field default to
    PUBLISHED."""

    Status = ContentStatus

    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="lessons")
    slug = models.SlugField(max_length=120, unique=True)  # course-map lesson ids run past 50 characters
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PUBLISHED, db_index=True)
    title = models.CharField(max_length=120)
    minutes = models.PositiveSmallIntegerField(default=10)
    order = models.PositiveSmallIntegerField(default=0)
    steps = models.JSONField(default=list)
    skills = models.ManyToManyField(Skill, related_name="lessons", blank=True)
    behaviors = models.JSONField(default=list, blank=True, validators=[validate_behaviors])
    archived = models.BooleanField(default=False)
    console_edited = models.BooleanField(default=False)

    objects = PublishedLessonManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["chapter", "order"]
        base_manager_name = "all_objects"

    def __str__(self):
        return self.title

    @property
    def skill_ids(self):
        return _codes(self.skills.select_related("map_skill"))


class Video(models.Model):
    """One row of content/videos/manifest.csv, synced by `import_video_manifest` (CONTENT_PLAN section 5).

    Lesson video steps point at `video_id`; the step plays once `mux_playback_id` is filled in.
    """

    class Type(models.TextChoices):
        STRAT = "STRAT", "Strategy"
        UNIT = "UNIT", "Unit deep dive"
        EXP = "EXP", "Explainer"
        WALK = "WALK", "Walkthrough"
        DESMOS = "DESMOS", "Desmos technique"
        TRAP = "TRAP", "Trap"

    class Status(models.TextChoices):
        PLANNED = "planned", "Planned (no spec yet)"
        SPEC_READY = "spec_ready", "Spec ready"
        SCRIPTED = "scripted", "Scripted"
        RENDERED = "rendered", "Rendered"
        UPLOADED = "uploaded", "Uploaded"
        PUBLISHED = "published", "Published"
        RETIRED = "retired", "Retired"

    ID_PATTERN = r"(ACT|SAT|BOTH)-(ENG|MATH|READ|SCI|RW)-U\d{2}(-S\d{2})?-(STRAT|UNIT|EXP|WALK|DESMOS|TRAP)-\d{2}"

    video_id = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=120)
    type = models.CharField(max_length=6, choices=Type.choices)
    test = models.CharField(max_length=4, choices=CourseTest.choices)
    section_code = models.CharField(max_length=4, choices=MapSection.choices)
    unit = models.ForeignKey(Domain, on_delete=models.SET_NULL, null=True, blank=True, related_name="videos")
    skills = models.ManyToManyField(Skill, blank=True, related_name="videos")
    lesson_slugs = models.JSONField(default=list, blank=True)
    target_minutes = models.FloatField(null=True, blank=True)
    priority = models.PositiveSmallIntegerField(null=True, blank=True)  # 1 launch ... 4 nice to have
    depends_on = models.JSONField(default=list, blank=True)  # video_ids
    # Generation fields: only the manifest sets these.
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PLANNED)
    spec_path = models.CharField(max_length=200, blank=True)
    mux_playback_id = models.CharField(max_length=100, blank=True)
    updated_at = models.DateField(null=True, blank=True)  # the manifest's date of the last status change
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["priority", "video_id"]

    def __str__(self):
        return self.video_id

    @property
    def skill_ids(self):
        return _codes(self.skills.select_related("map_skill"))

    @property
    def playable(self):
        """Only published videos play in lessons."""
        return bool(self.mux_playback_id) and self.status == self.Status.PUBLISHED

    @classmethod
    def is_manifest_id(cls, value):
        import re

        return isinstance(value, str) and re.fullmatch(cls.ID_PATTERN, value) is not None


class PublishedDeckManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Lesson.Status.PUBLISHED)


class FlashDeck(models.Model):
    """`status` works like Lesson.status: a draft lesson's deck is a draft too, hidden from students' flashcards
    and search, listed in ops. Existing decks default to published."""

    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=40, default="layers")
    meta = models.CharField(max_length=120, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    console_edited = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=Lesson.Status.choices, default=Lesson.Status.PUBLISHED, db_index=True)

    objects = PublishedDeckManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ["order"]
        base_manager_name = "all_objects"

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

    class TestPreset(models.TextChoices):
        NONE = "", "None"
        KY_STATE_2027 = "ky_state_2027", "Kentucky state ACT, March 2027"
        NATIONAL = "national", "A national test date"
        NOT_BOOKED = "not_booked", "Not booked yet"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="study")
    exam = models.CharField(max_length=6, choices=Goal.choices, default=Goal.ACT)  # launch is ACT-first (Kentucky)
    test_date = models.DateField(null=True, blank=True)
    target_score = models.PositiveSmallIntegerField(null=True, blank=True)
    study_days = models.CharField(max_length=7, default="1110110")  # Mon..Sun, "1" = studies that day
    daily_minutes = models.PositiveSmallIntegerField(default=30)
    lead_exam = models.CharField(max_length=3, choices=Exam.choices, blank=True)  # which exam leads when exam is "both"
    # How the test date was chosen. A preset such as the Kentucky state ACT may have no exact test_date yet
    # (content/test_dates.py PRESETS); "national" means test_date is one of the national dates.
    test_preset = models.CharField(max_length=16, choices=TestPreset.choices, blank=True, default="")
    current_score = models.PositiveSmallIntegerField(null=True, blank=True)  # optional, the student's own latest score
    school = models.CharField(max_length=120, blank=True)  # optional, free text
    xp = models.PositiveIntegerField(default=0)
    onboarded = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def effective_test_date(self):
        """The test date to show and count down to. A preset's announced day wins over the stored one, so students
        who chose the Kentucky preset before its day was set get it as soon as it's added to test_dates.PRESETS."""
        from .content.test_dates import preset_date

        return preset_date(self.test_preset) or self.test_date

    @property
    def primary_exam(self):
        """The exam the diagnostic and plan use. "Both" and "Not sure" start with the SAT unless they lean ACT,
        the same rule the profile serializer uses for score ranges and presets."""
        if self.exam == self.Goal.ACT or (self.exam in (self.Goal.BOTH, self.Goal.UNSURE) and self.lead_exam == Exam.ACT):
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
    # ACT runner and ACT-DX1: time and a half from the student's own setting, fixed when the sitting starts.
    extended_time = models.BooleanField(default=False)
    # Test tools the student left behind: {"highlights": {"<section>:<passage ref>": [[para, start, end]]},
    # "eliminated": {"<question id>": [choice index]}}. Written only through learning.test_tools.
    tools = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        indexes = [models.Index(fields=["user", "kind", "status"], name="attempt_user_kind_status_idx")]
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

    # No single-column index: answer_user_created_idx and answer_user_question_idx both start with user (F6).
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="answer_log", db_index=False)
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
    # Last save: a changed or resent answer moves it; queryset .update() calls (grading) don't. Blank on rows
    # from before it existed. A timed-out ACT section counts study time up to its last answer saved (services).
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["user", "created_at"], name="answer_user_created_idx"),
            models.Index(fields=["user", "question"], name="answer_user_question_idx"),
        ]
        constraints = [
            # One row per question per diagnostic sitting: act_dx.save_answer upserts on exactly these fields.
            models.UniqueConstraint(
                fields=["user", "attempt", "question"],
                condition=models.Q(source="diagnostic", attempt__isnull=False),
                name="one_dx_answer_per_question",
            ),
        ]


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
        indexes = [models.Index(fields=["user", "mode", "started_at"], name="practice_user_mode_start_idx")]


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
        indexes = [
            models.Index(fields=["user", "game"], name="gameround_user_game_idx"),
            models.Index(fields=["user", "created_at"], name="gameround_user_created_idx"),  # newest round
        ]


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
