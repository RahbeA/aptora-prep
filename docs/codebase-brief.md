# Aptora codebase brief (for the course-system build)

Snapshot of the repository as of 2026-12-05. Paths are relative to the repo root. Where something doesn't exist, it says **not present**.

Repo layout:

```
backend/            Django project (config/) + apps: accounts, learning, family, ops, waitlist, contact
frontend/           React + Vite app (src/), Playwright e2e (e2e/)
deploy/start.sh     container entrypoint (migrate + content loaders + gunicorn)
Dockerfile          one image: builds the frontend, serves it from Django
railway.json        Railway deploy config
docs/               this file, postgres-cutover.md
```

The project is **not a git repository** in this checkout.

---

## 1. Frontend

| | |
|---|---|
| Framework | React **19.3** (`react`, `react-dom` ^19.3.1), `StrictMode` on |
| Language | **TypeScript** (`typescript` ^7.0.2), `strict`, `noUnusedLocals`, `noUnusedParameters` (`frontend/tsconfig.json`) |
| Build tool | **Vite 8** (`vite` ^8.4.0) with `@vitejs/plugin-react` and `@tailwindcss/vite`. `npm run build` = `tsc --noEmit && vite build && vite build --ssr src/entry-server.tsx && node scripts/prerender.mjs` |
| Routing | **react-router 8.5** in declarative mode: one `<Routes>` in `frontend/src/App.tsx`, `BrowserRouter` in `main.tsx`. Pages are `lazy()`-loaded. Every URL and tab title is defined in `frontend/src/routes.ts` (`paths`, `titles`, `titleFor`) |
| State management | **No library** (no Redux, Zustand, React Query). Local `useState`, and small module-level stores read with `useSyncExternalStore` (e.g. the study summary in `lib/learning.ts`, the signed-in user in `lib/auth.ts`). The only React context is the toast provider (`components/ds/feedback.tsx`) |
| Data fetching | Plain `fetch` wrapper `api<T>()` in `frontend/src/lib/api.ts` (session cookie + CSRF header, DRF error mapping to `ApiError`). One typed API object per area: `learning` (`lib/learning.ts`), `courses` (`lib/courses.ts`), `practiceApi`/`tutorApi` (`lib/practice.ts`), `progressApi`, `accountApi`, `familyApi`, `ops`. Generic loader hook `useLoad(key, fn)` in `lib/courses.ts` |
| Styling | **Tailwind CSS v4** (utility classes inline; theme tokens in `@theme` in `frontend/src/index.css`). A few component classes in `@layer components`: `.btn`, `.btn-primary`, `.btn-secondary`, `.btn-dark`, `.btn-danger`, `.btn-sm`, `.input`, `.chip`, `.card`, `.wrap`. No CSS modules |
| Component library | **None third-party.** Icons: `lucide-react`. In-house components in `components/ds/` (see §9) |
| SSR | Public marketing routes are pre-rendered at build time (`src/entry-server.tsx`, `scripts/prerender.mjs`). Everything under `/app`, `/ops` and `/parent` renders client-side only |

Excerpt, `frontend/src/lib/api.ts`:

```ts
export async function api<T>(path: string, body?: unknown, method?: "GET" | "POST" | "PUT"): Promise<T> {
  const verb = method ?? (body === undefined ? "GET" : "POST");
  if (verb !== "GET") await ensureCsrf();
  res = await fetch(`${API_BASE}/api/${path}`, { method: verb, credentials: "include", headers: { ... "X-CSRFToken": csrfToken() }, ... });
  // throws ApiError(message, status, fields) on failure
}
```

Excerpt, `frontend/src/lib/courses.ts`:

```ts
const L = "learning";
export const courses = {
  check: (slug: string, step: number, choice: number) => api<CheckResult>(`${L}/lessons/${slug}/check/`, { step, choice }),
  complete: (slug: string) => api<Completion>(`${L}/lessons/${slug}/complete/`, {}),
  ...
};
/** Load once per key; `reload` refetches. `notFound` is true on a 404. */
export function useLoad<T>(key: string | null, load: () => Promise<T>) { ... }
```

Folder structure (`frontend/src`):

```
App.tsx, main.tsx, entry-server.tsx, routes.ts, index.css
components/
  ds/        controls.tsx, feedback.tsx, meters.tsx, prose.tsx, table.tsx   (design-system primitives)
  app/       AppShell.tsx (Guard + layout + PageHeader), AppNav.tsx, SectionTabs.tsx
  learn/     bits.tsx (Rich text, BoxView, MathLine, Crumbs, Segs, useTitle, useMinWidth)
             questions/ (QuestionView + one file per question kind, registry.ts)
             blocks/ (one BlockDef per lesson step kind, registry.ts)
             sims/ (frame.tsx, one engine per simulator, *.math.ts with unit tests)
  ops/       ui.tsx (admin shell, Panel, ReasonDialog...), charts.tsx (SVG charts)
  ace/       engine.ts (mascot animation loop)        Ace.tsx (mascot component)
  home/, waitlist/, parent/   page sections
content/     blog.ts, exams.ts, faq.ts, games.ts (game round logic), legal.ts
lib/         api.ts, auth.ts, learning.ts, courses.ts, practice.ts, progress.ts, account.ts, family.ts, ops.ts, sound.ts, ...
pages/       public pages (Home.tsx, Auth.tsx, ...)
  app/       student app: Dashboard, Learn (courses/units/chapters), Lesson, Practice, PracticeSession,
             Assessment (SAT diagnostic), ActDiagnostic, Results, Flashcards, Games, Progress, Skills, Tutor, ...
  parent/    parent app
  ops/       admin console (Content, Forms, Database, Audit, Control, ...)
  dev/       Showcase.tsx (/dev/design-system, /dev/states: every ds component live),
             CourseKit.tsx (/dev/course-kit, dev builds only: every question kind, block and simulator from fixtures)
games/       arcade and quick games (TowerDefense, KartRace, BoatRace, BossLevel, AOrB, BeatAce, SpeedSprint,
             TrapHunter), the Obby (Obby, ObbyCard, ObbyRound), shared lib.tsx, content.ts/quick.ts starter sets,
             Gallery.tsx (/dev/game-kit)
```

Student lesson routes today: `/app/courses`, `/app/courses/:course`, `/app/courses/:course/units/:unit`, `/app/chapters/:chapter`, `/app/lessons/:lesson`.

Note: the README mentions `pages/app/Placeholder.tsx`; that file is **not present**.

## 2. Backend

| | |
|---|---|
| Framework | **Django 5.2** (installed 5.2.20) + **Django REST Framework 3.16** (installed 3.18.3). Python 3.13 in Docker (local venv is 3.14) |
| Other deps | `django-cors-headers`, `dj-database-url`, `psycopg[binary]`, `gunicorn`, `whitenoise[brotli]`, `google-auth`, `requests` (`backend/requirements.txt`) |
| API style | **REST/JSON** with DRF `APIView` classes (no ViewSets, no GraphQL, no server components). JSON renderer and parser only |
| Same origin | Django serves the built SPA (`config/urls.py` `spa_page`) and `/api/*`; Vite proxies `/api` to `:8000` in dev |
| Auth | **Django session cookie** + CSRF (`SessionAuthentication`). Email/password, plus Google sign-in via Firebase (backend verifies the ID token in `accounts/google.py`, then starts a normal Django session). Roles live on `accounts.Profile.role` (`student` / `parent`). Admin console uses separate `ops.AdminAccount` with optional TOTP 2FA |
| Throttling | DRF scoped throttles in `config/settings.py` `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` (e.g. `"learning": "120/min"` in production) |

URL roots (`backend/config/urls.py`):

```python
path("api/auth/", include("accounts.urls")),
path("api/learning/", include("learning.urls")),   # all student learning endpoints
path("api/family/", include("family.urls")),
path("api/ops/", include("ops.urls")),             # admin console
```

Where views live: `backend/<app>/views.py`, routes in `backend/<app>/urls.py`. Business logic is kept out of views, in plain modules: `learning/courses.py` (courses, lessons, checks), `learning/practice.py` (practice, grading, review queue), `learning/mastery.py`, `learning/progress.py` (goals, achievements, flashcards, games), `learning/services.py` (summary, SAT diagnostic grading, study time, streaks), `learning/sat_dx.py` (SAT diagnostic modules and routing), `learning/act_dx.py` (ACT diagnostic).

View convention, `backend/learning/views.py`:

```python
class IsStudent(BasePermission):
    message = "This area is for student accounts."
    def has_permission(self, request, view):
        profile = getattr(request.user, "profile", None)
        return not profile or profile.role != "parent"

class StudentView(APIView):
    authentication_classes = [SessionAuthentication]  # enforces CSRF on writes for signed-in users
    permission_classes = [IsAuthenticated, IsStudent]

class LessonCheckView(StudentView):
    def post(self, request, slug):
        ser = LessonCheckSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        result = courses.check_answer(request.user, get_lesson(slug), ser.validated_data["step"], ser.validated_data["choice"])
        if result is None:
            return Response({"detail": "That isn't a knowledge check in this lesson."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)
```

Existing `/api/learning/` endpoints (`backend/learning/urls.py`): `summary/`, `profile/`, `diagnostic/start/`, `act-diagnostic/{start,reset,<id>,<id>/begin,<id>/answer,<id>/submit-module,<id>/results,<id>/debug}/`, `attempts/<id>/{,save,submit,results}/`, `courses/`, `courses/<slug>/`, `units/<slug>/`, `chapters/<slug>/`, `lessons/<slug>/{,progress,check,complete}/`, `skills/`, `skills/<slug>/`, `practice/`, `practice/questions/`, `practice/sessions/{,<id>,<id>/answer,<id>/flag,<id>/finish}/`, `review/`, `tutor/...`, `assessments/`, `progress/`, `goals/...`, `achievements/`, `flashcards/{,rate}/`, `games/`, `games/<slug>/{rounds,items}/`, `obby/{,start,finish}/`, `search/`.

## 3. Database

- **Engine:** PostgreSQL in production (`DATABASE_URL`, via `dj-database-url`). Falls back to **SQLite** (`backend/db.sqlite3`) when `DATABASE_URL` is unset (local dev).
- **ORM:** Django ORM. Migrations in `backend/<app>/migrations/` (learning is at `0012_practice_form_usage`).
- **Users:** Django's built-in `auth.User` (username = email) plus `accounts.Profile` (one-to-one) and `learning.StudyProfile` (one-to-one, holds exam/XP).

Content hierarchy: `Section` (= a course, e.g. SAT Math) → `Domain` (= a unit) → `Chapter` → `Skill`. `Question` belongs to a `Skill`. ACT practice forms: `PracticeForm` → `PracticeFormSection` → `Passage` / `Question` / `ScoreTable`. Diagnostics: `DiagnosticForm` → `DiagnosticModule` → `Passage` / `Question` (ACT-DX1 and SAT-DX1). SAT-DX1 items keep their short text in `Question.passage`/`Question.table` and point at no `Passage` row.

### `backend/accounts/models.py` (users)

Users are Django's built-in `django.contrib.auth.models.User` (username = email). Aptora adds:

```python
class Profile(models.Model):
    """Aptora-specific account details. The login identity is Django's User (username = email)."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent or guardian"

    class Grade(models.TextChoices):
        G8 = "8th", "8th"
        G9 = "9th", "9th"
        G10 = "10th", "10th"
        G11 = "11th", "11th"
        G12 = "12th", "12th"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=Role.choices)
    grade = models.CharField(max_length=8, choices=Grade.choices, blank=True)
    email_verified = models.BooleanField(default=False)
    prefs = models.JSONField(default=dict, blank=True)  # see accounts/prefs.py for keys and defaults
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} ({self.role})"
```

`accounts.Notification`, `accounts.EmailCode` and `accounts.GoogleIdentity` also exist (notifications, email codes, linked Google accounts).

### `backend/learning/models.py` (content, tests, questions, passages, responses, scores, diagnostic)

```python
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
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="questions")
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

    def choice_letters(self):
        """ACT form items alternate A–D / F–J by item number; everything else is A–D."""
        if self.num and (
            (self.form_section_id and self.form_section.form.exam == Exam.ACT)
            or self.diagnostic_module_id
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
    """A short interactive lesson. `steps` is a list of idea / worked / try / check blocks (see content/lessons.py)."""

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

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="practice_sessions")
    mode = models.CharField(max_length=10, choices=Mode.choices)
    title = models.CharField(max_length=120)
    question_ids = models.JSONField(default=list)
    # {"<question id>": {"choice": int|None, "text": str, "correct": bool}}. First answer only.
    answers = models.JSONField(default=dict)
    flagged = models.JSONField(default=list)
    current = models.PositiveSmallIntegerField(default=0)
    time_limit = models.PositiveIntegerField(null=True, blank=True)  # seconds; timed sets only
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
    last_missed_at = models.DateTimeField(null=True, blank=True)
    right_count = models.PositiveSmallIntegerField(default=0)
    last_right_on = models.DateField(null=True, blank=True)
    cleared_at = models.DateTimeField(null=True, blank=True)
    saved = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "question"], name="one_review_item_per_question")]
        ordering = ["-last_missed_at"]
```

Other learning models **not pasted** (they exist): `TrapCode`, `FlashDeck`, `FlashCard`, `GameItem`, `TutorConversation`, `TutorMessage`, `PersonalGoal`, `Achievement`, `CardState`, `GameRound` (summarised in §6).

Where results and scores live:
- **SAT diagnostic:** `Attempt.results` (JSON: score range, per-section `score`, per-domain correct/total).
- **ACT diagnostic:** `Attempt.results` (JSON from `learning/act_diagnostic_scoring.py`: `composite`, per-section `estimate`/`range` or `band` for Science, `categories`, `priorities`, `pacing`).
- **ACT full-form sittings:** designed for `AttemptSection` (`raw_score`, `scale_score`, `score_table`); no UI or endpoints use it yet.

## 4. How ACT and SAT test JSON is loaded today

All loaders are Django management commands, run on **every container boot** by `deploy/start.sh`:

```sh
python manage.py migrate --noinput
python manage.py load_content          # courses, skills, lessons, practice questions, flashcards, game items
python manage.py load_sat_diagnostic   # SAT-DX1 (adaptive: RW1 → RW2 easy/hard → M1 → M2 easy/hard, 7 Qs each, 36 min)
python manage.py load_act_forms        # ACT practice forms A01–A20
python manage.py load_act_diagnostic   # ACT-DX1
```

| Content | Source files | Loader |
|---|---|---|
| ACT forms **A01–A20** | `backend/learning/content/act/AXX/{english,math,reading,scoring}.json` (no Science in forms) | `learning/management/commands/load_act_forms.py` → `learning/content/act_forms.py` (`import_forms`, `parse_form`, `validate_form`, `apply_form`). Skill codes mapped to app skills by `learning/content/act_skill_map.py` (`SKILL_MAP`). Content-hashed: unchanged forms are skipped; `--force`, `--form A01`, `--dry-run` flags |
| ACT diagnostic | `backend/learning/content/act/diagnostic/act_diagnostic_dx1.json` (+ `example_responses.json`, `example_result.json`) | `load_act_diagnostic.py` → `learning/content/act_diagnostic.py` (`import_diagnostic`) |
| SAT diagnostic SAT-DX1 (28 Qs served from 42) | JSON, `learning/content/sat/diagnostic/sat_diagnostic_dx1.json` | `load_sat_diagnostic` (`learning/content/sat_diagnostic.py`) |
| SAT/ACT practice bank, lesson checks | Python, `learning/content/practice.py` (`PRACTICE`), `learning/content/lessons.py` (`CHECKS`) | `load_content.py` |
| SAT form **S01** | **not present** (no SAT practice forms exist in the repo) | n/a |

ACT form item JSON shape (`act/A01/english.json`):

```json
{"section": "english", "form": "A01", "time_minutes": 35, "directions": "...",
 "passages": [{"id": "E1", "title": "The Library That Lends Tomatoes", "genre": "profile",
               "paragraphs": ["... she noticed that the old card catalog {{1|had sat}} empty ..."]}],
 "items": [{"num": 1, "passage": "E1", "skill": "usage.verb_tense", "stem": null,
            "choices": ["NO CHANGE", "has sat", "sits", "sitting"], "answer": 0,
            "explanation": "...", "difficulty": 1}]}
```

Passage markers: `{{n|text}}` = underlined text for question n; `{{n}}` = a numbered box/position marker.

`load_content` uses an `upsert()` that never overwrites rows with `console_edited=True` (edited in the admin console). Each `PracticeForm.usage` (`assessment` = kept whole for full-length tests, or `practice` = included in the practice bank) is set in the admin console at `/ops/forms`, and the loaders never change it.

## 5. How a question is rendered and answered today

There is no single shared "Question" component. Each runner renders its own layout and uses the shared `AnswerChoice` button:

| Surface | File | Answer endpoint | Recorded as |
|---|---|---|---|
| Practice sessions (all modes) | `frontend/src/pages/app/PracticeSession.tsx` (`Runner`) | `POST learning/practice/sessions/<id>/answer/` `{question, choice, text, elapsed, current}` | `Answer` (source `practice`), `PracticeSession.answers`, `ReviewItem`, mastery, XP |
| Lesson knowledge check | `frontend/src/components/learn/blocks/check.tsx` (shared `QuestionView`) | `POST learning/lessons/<slug>/check/` `{step, response, confidence}` | `Answer` (source `lesson`, first try only), `LessonProgress.passed_steps` |
| SAT diagnostic | `frontend/src/pages/app/Assessment.tsx` (own radio buttons) | autosave `POST learning/attempts/<id>/save/` `{answers, marked, current, time_left, elapsed, begin}` (answers: choice index, or text for typed answers); `submit/` closes the open module and opens the routed next one, and grades after the last | `Attempt.answers`; graded at submit into `Answer` (source `diagnostic`) |
| ACT diagnostic | `frontend/src/pages/app/ActDiagnostic.tsx` | `PUT learning/act-diagnostic/<id>/answer/` `{question, choice, guessed, flagged, time_ms}` | per-module state on the `Attempt`; `Answer` rows with `time_ms`, `guessed` |
| Results review | `frontend/src/pages/app/Results.tsx` | read only | n/a |

Shared choice button, `frontend/src/components/ds/controls.tsx`:

```tsx
export type ChoiceState = "default" | "selected" | "correct" | "incorrect";
export function AnswerChoice({ letter, state = "default", onClick, disabled, radio = false, children }) { ... }
// radio => role="radio" + aria-checked (put inside role="radiogroup"); else aria-pressed toggle.
// Graded states keep the letter and add a check + "Correct answer" label / an X icon.
```

Practice payload, built server-side by `learning/practice.py`:
- `public(q)` before answering: `{id, passage, table, prompt, choices, spr, math, difficulty, tag, exam, skill}`.
- `reveal(q, choice, text)` after answering: `{answer, answer_label, explanation, wrongs: [{label, text}], lesson}`.

The answer key is never sent before the student answers. `texts(q)` turns ACT form passages into practice text: this question's `{{n|x}}` becomes `[[x]]` (highlighted) and other markers are removed.

How it displays (PracticeSession):
- Two-column layout: the passage/table panel (`font-passage`, `Rich` text where `[[x]]` underlines) on the left, the question on the right.
- Choices are `AnswerChoice`; typed answers (`spr`) use a numeric input.
- After submitting, a feedback card shows Correct/Incorrect, `Answer: X`, the explanation, "WHY THE OTHERS ARE WRONG" (from `choice_feedback`), and links to the skill, the lesson and "Ask Ace".
- Retry is allowed, but only the first answer counts. Timed sets defer feedback to the end.

Grading and logging (`learning/practice.py`):

```python
def record(user, q, choice, text, source):
    """Log a graded answer everywhere it matters: answer log, counters, review, mastery."""
    correct = mastery.record_answer(user, q, choice if not q.is_spr else None, source, text=text, correct=is_correct(q, choice, text))
    update_review(user, q, correct, choice, text)
    moved = mastery.update_mastery(user, [q.skill_id])
    return correct, moved
```

Timing:
- **Practice:** the client counts seconds while the tab is visible (`take()` in `PracticeSession.tsx`) and sends `elapsed` with each answer and at finish. The server adds it to `PracticeSession.seconds` and to study time (`services.record_study`, capped at `MAX_STUDY_INCREMENT = 300` seconds per call).
- **ACT diagnostic:** sends `time_ms` per answer; the section clock is server-side (`module_started_at`).
- **SAT diagnostic:** sends `time_left` + `elapsed` with each autosave.
- **Lessons:** `POST lessons/<slug>/progress/` `{step?, elapsed?, bookmarked?, notes?}` saves into `LessonProgress` and adds study time.

## 6. Existing lessons, courses, progress, streaks, XP, study time, gamification

**Courses and lessons (present).**
- Model chain: `Section` → `Domain` → `Chapter` → `Skill`; `Lesson` belongs to a `Chapter`, links to `Skill`s, and stores its content as `steps` (JSON list).
- Content is authored in `backend/learning/content/lessons.py`. Only **9 lessons** exist today.
- **4 step kinds exist**, documented at the top of `lessons.py`:

```
- idea:   {"kind": "idea", "label", "title", "body": [paragraphs], "example"?: Box, "aside"?: str, "after"?: [paragraphs]}
- worked: {"kind": "worked", "label", "title", "setup": Box, "steps": [{"t": what to do, "m": the math or text}]}   # step-reveal
- try:    {"kind": "try", "label", "title", "setup"?: Box, "prompt"?: str, "choices": [{"label", "feedback", "correct", "lines"?, "result"?}]}  # ungraded
- check:  {"kind": "check", "label", "question": slug}   # graded server-side, recorded in Answer
A Box is {"lines": [...]} (monospace math), {"quote": str}, {"table": {...}} or {"text": str}. **bold** and [[highlight]] in text.
```

The step kinds are declared in four places, and all of them must change together to add a kind:
1. `learning/management/commands/load_content.py` `STEP_KINDS` + `_validate_lesson`.
2. `ops/content.py` `STEP_KINDS` (admin validation).
3. `frontend/src/lib/courses.ts` types (`IdeaStep | WorkedStep | TryStep | CheckStep`).
4. `frontend/src/pages/ops/Content.tsx` (`STEP_TEMPLATES`, `StepFields`, `StepPreview`).

The player is `frontend/src/pages/app/Lesson.tsx` (`Player` → `Idea`, `Worked`, `Try`, `Check`, `Complete`, `Notes`). Completing a lesson needs every check step passed (`LessonProgress.passed_steps`; `courses.complete_lesson` returns 409 otherwise) and gives `LESSON_XP = 20`.

**Progress tracking (present).**
- `SkillMastery` levels 0–3 (Not started / Familiar / Proficient / Mastered), computed from the `Answer` log in `learning/mastery.py`. Levels only go up.
- `LessonProgress` stores the step, `passed_steps` (indexes of passed check steps; migration 0014 carried `check_passed` over), `watched` videos, completion, bookmark, notes and seconds.
- A prerequisite skill below Familiar locks the skills that depend on it.

**Study time and streaks (present).**
- `DailyActivity` holds seconds per local day.
- `services.record_study(user, seconds)` adds time; `services.streak_info(user, goal_minutes)` returns the current and best streak and a 7-day strip. A streak day is a day the daily-minutes goal was met.

**XP (present).** A single integer, `StudyProfile.xp`. Sources:
- correct practice answers (`XP_PER_CORRECT = 2`);
- daily question bonus;
- lesson completion (20);
- diagnostics;
- games (up to 30 per round);
- tutor checks.

There are **no levels/ranks** derived from XP.

**Achievements (present).** The catalog and rules are in `learning/progress.py` `catalog()`; earned badges are stored in `Achievement`. Goals are on the Goals page (`progress.goals_payload`), with `PersonalGoal` rows.

**Mistake review queue (present).**
- Every missed graded answer creates or reopens a `ReviewItem`. Two correct answers on different days clear it.
- UI: `/app/review` (`pages/app/Practice.tsx` `ReviewPage`); practice mode `review`.

**Flashcards (present).**
- `FlashDeck`/`FlashCard` content lives in `learning/content/flashcards.py`.
- Spaced repetition per user in `CardState`; missed questions become `mistake:<id>` cards automatically.
- UI: `pages/app/Flashcards.tsx`.

**Games.**
- 13 games in `learning/content/games.py`: the 5 original 60-second rounds (logic in `frontend/src/content/games.ts`, banks in `GameItem`), 4 arcade games (tower-defense, kart-race, boat-race, boss-level) and 4 quick games (a-or-b, beat-ace, speed-sprint, trap-hunter) in `frontend/src/games/`, listed in `ARCADE` (`games/ArcadeRound.tsx`).
- Every game saves through `record_round` into `GameRound`: at most 400 points a right answer and 120 answers, with play `seconds` clamped per game (`GAME_MAX_SECONDS`) and never more than the time since the student's previous round, so back-to-back posts can't fill the daily goal (which opens the Obby). `Tally` in `games/lib.tsx` scores the same way.
- Game answers live in the browser, so games never pull keyed questions from the practice bank. The quick games use the hand-checked sets in `games/quick.ts`.
- Ace's Obby is a reward, not a game round: `learning/obby.py` and `ObbyRun` allow one run a day after the daily goal, and store its coins (capped per run). The `ObbyCard` sits at the top of the Games page.
- Riley, Nova and Dex are practice racers, never other students.

**Course UI (branch `course-ui`):** confidence ratings, eight question kinds (mcq, spr, spot_mistake, highlight, tap_fix, order, graph, match), and the video, trap, cheatsheet, cards, mastery and sim (11 engines) steps. See docs/course-system.md. Mastery levels are still computed from answers only.

## 7. Media (images and video)

- **No media storage is configured.** `MEDIA_ROOT`/`MEDIA_URL` are not set; there's no S3, Cloudinary or Mux, and no upload endpoints. `DATA_UPLOAD_MAX_MEMORY_SIZE = 16 * 1024` (16 KB) limits request bodies.
- Static files: WhiteNoise serves Django static files and the built frontend (`frontend/dist`, compressed at build). `frontend/public/` holds only `ace-mascot.svg`, `logo-mark.svg`, `og-image.png` and `robots.txt` (80 KB total).
- Images in the UI are inline SVG/React components (Ace mascot, logo, illustrations).
- **Video player: not present.** There are no `<video>`/`<iframe>` embeds in the app.
- Audio: short synthesized sounds via the Web Audio API in `frontend/src/lib/sound.ts` (`playSound("correct" | "wrong" | "win")`). They're off unless the student enables Settings → Sound effects.

## 8. Math rendering, charts, canvas and game libraries

- **Math rendering: not present** (no KaTeX or MathJax). Math is plain Unicode text:
  - `MathLine`/`BoxView` `lines` (monospace) in `components/learn/bits.tsx`;
  - `withRadicals()` in `components/ds/prose.tsx`, which draws `√x` with an overline and adds sr-only "square root of" text;
  - `tabular-nums` for number columns.
- **Graphing: not present** (no Desmos, Recharts, D3 or Chart.js). The admin console has hand-written **SVG charts** in `frontend/src/components/ops/charts.tsx` (`LineChart`, `BarList`, `Funnel`, `Heatmap`, `Cohorts`, `Stacked`, `KpiTile`).
- **Canvas/game libraries: not present** (no Pixi, Phaser, Three, Matter, Konva). The only animation loop is the mascot's shared `requestAnimationFrame` loop in `frontend/src/components/ace/engine.ts`, which drives SVG/DOM.
- Tables: `DataTable` (`components/ds/table.tsx`), with an optional caption.

Runtime dependencies are deliberately few: `react`, `react-dom`, `react-router`, `lucide-react`, `firebase` (lazy-loaded for Google sign-in only), `qrcode`, and two fontsource fonts. Anything new needs to be added to `frontend/package.json`.

## 9. Design system

Theme tokens (`frontend/src/index.css`):

```css
@theme {
  --color-blue: #3478f6;   --color-blue-deep: #2563eb;  --color-navy: #101c38;   --color-sky: #f0f6ff;
  --color-slate: #64748b;  --color-line: #e2e8f0;       --color-canvas: #f8fafc; --color-press: #1b46a8;
  --color-correct: #16a34a; --color-incorrect: #dc2626; --color-streak: #f59e0b;
  --font-sans: "Inter Variable", system-ui, sans-serif;
  --font-display: "Gabarito Variable", "Inter Variable", system-ui, sans-serif;
  --font-passage: Georgia, "Times New Roman", serif;   /* reading passages, like test booklets */
}
```

How the tokens are used:
- Tailwind names: `bg-navy`, `text-blue-deep`, `bg-sky`, `border-line`, `font-display`, `font-passage`. Body text is `text-navy` on white.
- Headings use `font-display`. Buttons are `.btn .btn-primary|.btn-secondary|.btn-dark|.btn-danger [.btn-sm]`, with a 3px "pressed" bottom shadow on primary.
- Cards are mostly `rounded-2xl border border-line bg-white`.

Reusable components:
- `components/ds/controls.tsx`: `Switch`, `Segmented`, `FilterChips`, `AnswerChoice`, `Timer`, `FlagButton`, `StatTile`, `Tip`.
- `components/ds/feedback.tsx`: `EmptyState`, `Skeleton`, `CardSkeleton`, `ErrorState`, `OfflineBanner`, `LockedCard`, `UpgradePrompt`, `AceBubble`, `Dialog` (native `<dialog>`), `ToastProvider`/`useToast`.
- `components/ds/meters.tsx`: `MasteryMeter`, `DifficultyMeter`, `ProgressBar`.
- `components/ds/prose.tsx`: `Prose` (bullets → list, `______` read as "blank"), `withRadicals`.
- `components/ds/table.tsx`: `DataTable`.
- `components/learn/bits.tsx`: `Rich` (`**bold**`, `[[highlight]]`), `BoxView`, `MathLine`, `Crumbs`, `Segs`, `useTitle`, `useMinWidth`.
- `components/app/AppShell.tsx`: `Guard` (role gate), `AppShell` (signed-in layout), `PageHeader`.
- `components/Ace.tsx`: `Ace` mascot with `mood` (`idle`, `happy`, `encouraging`, `proud`, `curious`, ...) and `intro` actions (`correct`, `incorrect`, `hop`, ...). Used for feedback moments.

All shared components can be viewed live at `/dev/design-system` and `/dev/states` (`pages/dev/Showcase.tsx`).

**Dark mode: not present.** The UI is light only (there's no `prefers-color-scheme` handling and no dark theme). `.sheet-dark` is a dot-grid background used on navy hero cards, not a theme.

Accessibility preferences are set as classes on `<html>` by `PrefsEffects` (`lib/account.ts`) and must be respected:
- `reduce-motion` (and the OS `prefers-reduced-motion`): all animations and transitions are off and `.confetti` is hidden;
- `a11y-large` (zoom 1.125);
- `a11y-dyslexia` (changes `.font-passage`).

Student prefs also include `sound`, `timer`, `hints`, `explain` and `extended_time` (`backend/accounts/prefs.py`).

## 10. Testing, linting, deployment

- **Backend tests:** Django `TestCase`, run with `cd backend && DJANGO_DEBUG=1 .venv/bin/python manage.py test`.
  - **123 tests**, all passing on the last run. They're spread over `learning/tests.py` (the largest), `ops/tests.py`, `family/tests.py`, `accounts/tests.py`, `accounts/test_google.py`, `waitlist/tests.py`, `contact/tests.py` and `config/tests.py`.
  - Content is loaded in `setUpTestData` (`load_content()`, `call_command("load_act_forms", form="A01")`).
- **Frontend type check:** `npx tsc --noEmit -p .` (also the first step of `npm run build`).
- **Frontend unit tests:** `npm run test:unit` (tsc plus Node's built-in test runner over `src/**/*.test.ts`; the simulator math).
- **E2E:** Playwright (`frontend/playwright.config.ts`, `frontend/e2e/act-dx.spec.ts` + `helpers.ts`, 13 ACT-diagnostic scenarios, Chromium, base URL `http://localhost:5173`, needs both dev servers). The browser must be installed once with `npx playwright install chromium`, or use `--project=chrome` to run in the installed Google Chrome. `e2e/course-ui.spec.ts` covers the course UI at 1280 and 375 (every question kind by mouse and keyboard, a goal per simulator, a round of every game) and needs `E2E_EMAIL`/`E2E_PASSWORD` for a local student. There's also a root `e2e/artifacts/` folder of saved runs.
- **Linting/formatting: not present.**
  - No ESLint config (`eslint.config.*` missing), no Prettier, no ruff/flake8 config.
  - The code does contain `// eslint-disable-next-line react-hooks/exhaustive-deps` and `# noqa` comments, so keep hooks dependency-correct by hand.
- **Deployment:** **Railway**, from the root `Dockerfile` (`railway.json`, healthcheck `/healthz`).
  - Stage 1 builds the frontend (Node 22).
  - Stage 2 runs Django on Python 3.13 with gunicorn; `deploy/start.sh` migrates and runs the three content loaders on every boot.
  - Postgres is attached on Railway.
  - Env vars include `DJANGO_SECRET_KEY`, `DATABASE_URL`, `FIREBASE_*`, `AI_PROVIDER`/`AI_API_KEY`/`AI_MODEL` (the AI tutor provider is a stub, `learning/tutor.py` `_call_provider`) and `MAINTENANCE_MODE`.
- **CI: not present** (no `.github/` workflows or other CI config).
- **Local run:** `.claude/launch.json` (backend `DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 8000`; frontend `npm run dev` on 5173). `backend/.env` is read for local development only.

## 11. Conventions to follow when adding ~25 interactive component types

**Content and data**
- **Content lives in code, keyed by stable slugs.** Lessons, questions, decks and games are Python data in `backend/learning/content/*.py`, upserted by slug on every deploy. Never rename or reuse a slug once students have progress against it. New block types should be JSON inside `Lesson.steps` (as today) unless they need relational data.
- **Every new step/block kind must be registered in all four places:**
  1. `load_content.py` `STEP_KINDS` + validation;
  2. `ops/content.py` `STEP_KINDS` + validation;
  3. TS types in `frontend/src/lib/courses.ts`;
  4. the admin lesson editor in `frontend/src/pages/ops/Content.tsx` (template, fields, preview).

  Document the JSON shape in the docstring at the top of `learning/content/lessons.py`.
- **Admin edits win.** Rows with `console_edited=True` are skipped by loaders. `archived=True` hides a row through the `LiveManager` default manager, while `all_objects` still sees everything.

**Grading and answer keys**
- **Grading happens on the server.** The answer key is never sent before the student answers (see `practice.public()` vs `reveal()`). Graded interactions POST the student's response and get back `{correct, explanation, feedback}`. Ungraded practice (`try` steps) may carry feedback client-side.
- **Every graded answer goes through one path:** `mastery.record_answer` → `Answer` row (with `source`, `time_ms`, `guessed`), `practice.update_review` (mistake queue), then `mastery.update_mastery`. Only the first attempt counts toward mastery; retries are for learning. New answer types (typed, ordering, matching, highlight) need an `is_correct`-style grader server-side and a `response_label` for review screens. `Answer.choice` is a small int and `Answer.text` is 40 chars, so richer responses need a schema change.
- **Study time:** send visible-tab seconds (`elapsed`) with interactions. The server adds them with `services.record_study()` (capped per call). XP increments `StudyProfile.xp` in the server-side logic module, not in views.

**Backend code layout**
- **Views stay thin:** subclass `StudentView`, validate with a DRF `Serializer`, call a function in a logic module, and return `Response(dict)`. Errors are `{"detail": "..."}` or field errors, which `ApiError` maps to `fields` on the frontend.
- **Admin changes** go through `OpsView`. Mutations need a reason (`need_reason`) and are recorded with `ops.audit.record(...)`.

**Frontend code layout**
- Add API calls to the relevant `lib/*.ts` object, typed with `api<T>()`.
- Pages go in `pages/app/*.tsx`. Register URLs and titles in `routes.ts` first, then `App.tsx` (lazy).
- Shared primitives go in `components/ds/`, and should be added to the `/dev/design-system` showcase.
- Learning-specific bits go in `components/learn/`.

**Styling and accessibility**
- **Tailwind only:** use the theme tokens (`navy`, `blue-deep`, `sky`, `line`, `slate`, `canvas`, `correct`, `incorrect`, `streak`), `.btn*` classes, `font-display` for headings and `font-passage` for reading passages. Don't add a component library or CSS modules.
- **Accessibility is enforced in existing code; keep it up:**
  - Choices are `role="radio"` in a `role="radiogroup"` with roving tabindex and arrow keys (see `Assessment.tsx` `onChoiceKey`).
  - Toggles use `aria-pressed`; timers use `role="timer"`; results never rely on color alone (icon + text label).
  - Use `aria-live` for feedback, `sr-only` text for symbols (e.g. `withRadicals`), and visible `focus-visible` outlines.
  - Every interaction must work by keyboard. Drag-and-drop types (ordering, matching) need a keyboard alternative.
- **Respect motion and sound prefs.** Animations must stop under `html.reduce-motion` and `prefers-reduced-motion`; any canvas or game loop must check these and pause when `document.visibilityState` is hidden. Sounds only through `playSound()`, which already checks the user's preference.
- **Layout patterns:** test-like screens use a sticky header and footer with independently scrolling passage and question panels at ≥800px, stacked on phones. The `Ace` mascot reacts to correct and incorrect answers (`mood`/`intro`). Phone width (375px) is a first-class target.

**Tone and verification**
- **Copy tone:** plain, short, second person, no hype. Scores are labelled as estimates, never official.
- **Verify:** `npx tsc --noEmit -p .` must be clean, and `manage.py test` must pass. Add backend tests next to the existing ones in `learning/tests.py` for each new graded type.
