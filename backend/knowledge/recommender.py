"""Next up: the one thing a student should do now, for the home hub. Every pick carries one short sentence
that says why, built only from facts the pick was made from.

Order of decisions:
1. **Diagnostic.** No submitted diagnostic for the student's test: take it (or finish the one in progress).
   Without one there is no evidence to rank anything by.
2. **Full-length test (ACT, once the T1 runner is live).** One in progress: finish it. Otherwise one is due when
   the test date is within FULL_LENGTH_WINDOW_DAYS and the last full-length was FULL_LENGTH_EVERY_DAYS or more
   ago (or never), and the test is at least FULL_LENGTH_MIN_DAYS_LEFT days away.
3. **Ranked candidates**, valued at predicted points x (1 - p_known) (points: `predictor.gains`, composite points
   on the ACT reference form; without a reference form points count as 1). Habit fixes for behavior flags
   (strategy units, DESMOS videos) go first; then skill work by the state ladder in `_skill_action`, mistake
   review and pacing timed sets. Full rules: docs/knowledge-model.md section 8.
4. **Playable now.** A pick that opens a lesson the lesson page would show as locked is swapped for the lesson of
   its first unmet prerequisite (`_make_playable`), so no pick ever lands on a lock screen.
5. **Diagnostic priorities lead.** For DX_LEAD_DAYS after an ACT diagnostic, the pick for its top priority goes
   first (`_dx_lead`), so the plan starts where the results page said it would.
"""
import math
from dataclasses import dataclass, field, replace
from datetime import timedelta

from django.db.models import Max
from django.urls import Resolver404, resolve
from django.utils import timezone

from . import bkt, content, goals, predictor
from .behavior import PASSAGE_RATIO, behavior_flags
from .services import WEAK_BELOW, blocking_prerequisites, p_known_map

WORKING_BELOW = 0.7  # Proficient; plan top-ups use skills under this
CANDIDATE_BELOW = 0.95  # every skill short of Mastered is a candidate (valued at points x (1 - p_known))
TIMED_FROM = 0.8  # from here a skill's next step is timed questions
FAILING_CHECKS_MIN, FAILING_CHECKS_BELOW = 2, 0.5  # first-try lesson checks on a skill: at least 2, under half right
SIMULATOR_MINUTES = 5
PREREQ_DEPTH = 6  # how far down the hard-prerequisite graph to walk
TEST_WEEK_DAYS = 7  # no new lessons this close to the test: review and timed work only
FULL_LENGTH_WINDOW_DAYS = 56
FULL_LENGTH_EVERY_DAYS = 14
FULL_LENGTH_MIN_DAYS_LEFT = 7  # none in the last 7 days (test week = review and timed work); first offered at 8
MIN_SLOT_MINUTES = 10  # anything this short fits, even once the daily goal is met
REVIEW_MAX_ITEMS = 10  # a mistake-review session serves at most this many
TIMED_SET_ITEMS = 10  # a timed practice set is 10 questions
HISTORY_DAYS = 90  # lesson checks and last-practice dates read this far back
PRACTICE_ITEMS = 10  # a skill-practice session's default length
GAME_MINUTES = 2  # one 60-second round plus the results screen
COMING_SOON = frozenset({"SCI"})  # ACT Science is "coming soon": never recommended (see learning.courses.COMING_SOON_SECTIONS)
APP_SECTION_COMING_SOON = frozenset({"act-science"})
DX_LEAD_DAYS = 7  # for this long after an ACT diagnostic, its top priority leads next-up and the plan
LESSON_URL = "/app/lessons/"
TIMED_FLAGS = ("pacing_too_slow", "blanks_left", "passage_time_overrun")
ACT_RUNNER_URL = "/api/learning/act-tests/"  # T1's runner; full-length picks switch on when it resolves

# Course-map section -> the app's learning.Section slug (practice sessions take it as `subject`).
APP_SECTION = {("ACT", "ENG"): "act-english", ("ACT", "MATH"): "act-math", ("ACT", "READ"): "act-reading",
               ("ACT", "SCI"): "act-science", ("SAT", "RW"): "sat-rw", ("SAT", "MATH"): "sat-math"}
SECTION_NAME = {"ENG": "English", "MATH": "Math", "READ": "Reading", "SCI": "Science", "RW": "Reading and Writing"}
KIND_ORDER = ("diagnostic", "full_length", "section_test", "strategy", "review", "timed_set", "lesson", "video", "simulator", "game",
              "practice", "course")


@dataclass
class Pick:
    kind: str
    title: str
    reason: str
    minutes: int | None
    to: str
    start: dict | None = None  # POST body for /api/learning/practice/sessions/, when the pick is a session
    skill: str | None = None  # course-map code the pick works on
    for_skill: str | None = None  # the dependent skill when `skill` is its prerequisite
    points: float | None = None  # predicted composite points (ACT reference form), when known
    value: float = 0.0  # the ranking value: points, or weakness when there is no predictor
    fits: bool = True
    extra: dict = field(default_factory=dict)

    def as_dict(self):
        out = {"kind": self.kind, "title": self.title, "reason": self.reason, "minutes": self.minutes, "to": self.to}
        for key in ("start", "skill", "for_skill"):
            if getattr(self, key):
                out[key] = getattr(self, key)
        if self.points is not None:
            out["points"] = round(self.points, 1)
        if self.extra.get("fallback"):
            out["fallback"] = True  # nothing else had content: the hub words it as a stand-in, not a skill pick
        return out


@dataclass
class Context:
    user: object
    exam: str  # "act" / "sat"
    test: str  # "ACT" / "SAT"
    daily_minutes: int
    done_minutes: int
    days_left: int | None
    today: object

    @property
    def remaining(self):
        return max(0, self.daily_minutes - self.done_minutes)

    @property
    def slot(self):
        return max(self.remaining, MIN_SLOT_MINUTES)


def context(user, today=None):
    from learning.models import DailyActivity, StudyProfile

    today = today or timezone.localdate()
    profile = StudyProfile.objects.filter(user=user).first()
    exam = profile.primary_exam if profile else "act"  # same as a new profile (ACT-first)
    test_date = profile.test_date if profile else None
    seconds = DailyActivity.objects.filter(user=user, date=today).values_list("seconds", flat=True).first() or 0
    return Context(
        user=user, exam=exam, test=exam.upper(),
        daily_minutes=goals.goal_minutes(profile.daily_minutes if profile else None, profile is not None),
        done_minutes=seconds // 60,
        days_left=(test_date - today).days if test_date and test_date >= today else None,
        today=today,
    )


def _plural(n, word, plural=None):
    return f"{n} {word if n == 1 else (plural or word + 's')}"


def _points_text(points):
    """A gain in whole points ("about 2 points"), "about half a point" from a quarter up to three quarters of a
    point, or "a little" under that: an estimate, so always "about", and no decimals in student copy."""
    if points < 0.25:
        return "a little"
    if points < 0.75:
        return "about half a point"
    return f"about {_plural(int(points + 0.5), 'point')}"


def _in_ten(share):
    """A share as "about 3 in 10" ("almost none" / "almost all" at the ends)."""
    n = int(share * 10 + 0.5)
    return "almost none" if n <= 0 else "almost all" if n >= 10 else f"about {n} in 10"


# ---------- 1. Diagnostic ----------


def _diagnostic(ctx):
    from learning.models import Attempt

    dx = Attempt.objects.filter(user=ctx.user, kind=Attempt.Kind.DIAGNOSTIC, exam=ctx.exam)
    if dx.filter(status=Attempt.Status.SUBMITTED).exists():
        return None
    minutes = _diagnostic_minutes(ctx.exam)
    open_ = dx.filter(status=Attempt.Status.IN_PROGRESS).order_by("-id").first()
    if open_:
        to = "/app/act-diagnostic" if ctx.exam == "act" else f"/app/assessments/{open_.id}"
        return Pick("diagnostic", f"Finish your {ctx.test} diagnostic",
                    f"You started the {ctx.test} diagnostic, so finish it to see where to begin.", minutes, to)
    to = "/app/act-diagnostic" if ctx.exam == "act" else "/app/assessments"
    return Pick("diagnostic", f"Take the {ctx.test} diagnostic",
                f"You haven't taken the {ctx.test} diagnostic yet, and it shows where to start.", minutes, to)


def _diagnostic_minutes(exam):
    from learning.services import diagnostic_overview

    try:
        return int(diagnostic_overview(exam)["minutes"]) or None
    except Exception:  # no active diagnostic form loaded: the pick still stands, without a length
        return None


# ---------- 2. Full-length test ----------


def runner_live():
    """True once T1's ACT runner is routed (its API resolves)."""
    try:
        resolve(ACT_RUNNER_URL)
        return True
    except Resolver404:
        return False


def _full_length(ctx):
    from learning.models import Attempt, PracticeForm

    if ctx.exam != "act" or not runner_live():
        return None
    runs = Attempt.objects.filter(user=ctx.user, kind=Attempt.Kind.FULL_LENGTH, exam="act")
    open_ = runs.filter(status=Attempt.Status.IN_PROGRESS).order_by("-id").first()
    if open_:
        return Pick("full_length", "Finish your ACT practice test", "You have an ACT practice test waiting to be finished.",
                    None, f"/app/act-test/{open_.id}")
    if ctx.days_left is None or not FULL_LENGTH_MIN_DAYS_LEFT < ctx.days_left <= FULL_LENGTH_WINDOW_DAYS:
        return None
    last = runs.filter(status=Attempt.Status.SUBMITTED).order_by("-submitted_at").values_list("submitted_at", flat=True).first()
    since = (ctx.today - timezone.localtime(last).date()).days if last else None
    if since is not None and since < FULL_LENGTH_EVERY_DAYS:
        return None
    form = PracticeForm.objects.filter(exam="act", usage=PracticeForm.Usage.ASSESSMENT).order_by("code").first()
    if form is None:
        return None
    from billing.gating import full_test_gated

    if full_test_gated(ctx.user):
        # Free plan, free full test used: suggest a timed section test instead. Not a gate (ranked() adds it
        # among the other picks, so lessons and practice still fill the plan), and not again for
        # FULL_LENGTH_EVERY_DAYS after one is submitted.
        recent = Attempt.objects.filter(
            user=ctx.user, kind=Attempt.Kind.SECTION, exam="act", status=Attempt.Status.SUBMITTED,
            submitted_at__date__gte=ctx.today - timedelta(days=FULL_LENGTH_EVERY_DAYS)).exists()
        sections = [fs for fs in form.form_sections.select_related("section").order_by("order")
                    if fs.section.slug in predictor.SECTIONS]
        if recent or not sections:
            return None
        return Pick("section_test", "Take a timed ACT section test",
                    f"Your ACT is in {_plural(ctx.days_left, 'day')}, and a timed section test keeps you at test pace.",
                    sections[0].time_minutes or None, "/app/act-tests", extra={"priority": 1})
    minutes = sum(fs.time_minutes for fs in form.form_sections.select_related("section")
                  if fs.section.slug in predictor.SECTIONS) or None
    days = _plural(ctx.days_left, "day")
    reason = (f"Your ACT is in {days} and your last full practice test was {_plural(since, 'day')} ago."
              if since is not None else f"Your ACT is in {days} and you haven't taken a full practice test yet.")
    return Pick("full_length", "Take a full ACT practice test", reason, minutes, "/app/act-tests")


# ---------- 3. Ranked candidates ----------


class Catalog:
    """What exists to assign on `test`, and what the student has done with it, loaded once per call. Content
    built for the other exam is left out: the app's pages for it wouldn't load it for this student."""

    def __init__(self, user, test):
        from learning.models import Answer, GameRound, Lesson, LessonProgress, Question, Video
        from learning.practice import in_practice_pool

        self.test = test
        self.lessons = {}  # slug -> Lesson (live only; archived and draft lessons don't exist for students)
        self.by_skill = {}  # course-map code or legacy slug -> [lesson slug, ...]
        self.strategy = []  # lessons that fix a behavior (Lesson.behaviors or their unit's behaviors)
        for lesson in (Lesson.objects.select_related("chapter__domain__section").prefetch_related("skills", "chapter__skills")
                       .order_by("order", "id")):
            if not content.exam_matches(_lesson_exam(lesson), test):
                continue
            self.lessons[lesson.slug] = lesson
            for s in lesson.skills.all():
                for key in filter(None, (getattr(s, "code", None), s.slug)):
                    self.by_skill.setdefault(key, []).append(lesson.slug)
            if self.behaviors_of(lesson):
                self.strategy.append(lesson)
        progress = LessonProgress.objects.filter(user=user, lesson__slug__in=self.lessons)
        self.completed = set(progress.filter(completed_at__isnull=False).values_list("lesson__slug", flat=True))
        self.started = set(progress.values_list("lesson__slug", flat=True))
        self.videos = {}  # course-map code -> [(Video, lesson slug)] for published videos in an existing lesson
        self.desmos = []  # [(Video, lesson slug)] published DESMOS-type videos
        for v in (Video.objects.filter(status=Video.Status.PUBLISHED, test__in=[test, "BOTH"])
                  .exclude(mux_playback_id="").prefetch_related("skills").order_by("priority", "video_id")):
            lesson = next((s for s in v.lesson_slugs or [] if s in self.lessons), None)
            if not lesson:
                continue
            if v.type == Video.Type.DESMOS:
                self.desmos.append((v, lesson))
            for s in v.skills.all():
                if s.code:
                    self.videos.setdefault(s.code, []).append((v, lesson))
        legacy = {slug for code in content.skills() for slug in content.legacy_skills(code)}
        self.practice = set(Question.objects.filter(in_practice_pool(), skill__slug__in=legacy,
                                                    skill__domain__section__exam=test.lower())
                            .values_list("skill__slug", flat=True).distinct())

        # Lesson checks (first attempt per question) and the last practice answer, per course-map skill, over the
        # last HISTORY_DAYS only: this runs on every request, and older work says little about the next step.
        self.checks, self.last_practice, seen = {}, {}, set()
        since = timezone.now() - timedelta(days=HISTORY_DAYS)
        answers = (Answer.objects.filter(user=user, source__in=(Answer.Source.LESSON, Answer.Source.PRACTICE),
                                         created_at__gte=since)
                   .select_related("question__skill__domain__section", "question__form_section__form",
                                   "question__diagnostic_module__diagnostic")
                   .order_by("created_at", "id"))
        for a in answers:
            tags = content.question_tags(a.question)
            if tags is None:
                continue
            if a.source == Answer.Source.LESSON:
                if a.question_id in seen:
                    continue
                seen.add(a.question_id)
                n, right = self.checks.get(tags.primary, (0, 0))
                self.checks[tags.primary] = (n + 1, right + bool(a.correct))
            else:
                self.last_practice[tags.primary] = a.created_at
        self.last_game = dict(GameRound.objects.filter(user=user).values_list("game").annotate(last=Max("created_at")))

    @staticmethod
    def behaviors_of(lesson):
        return set(lesson.behaviors or []) | set(getattr(lesson.chapter.domain, "behaviors", None) or [])

    def lessons_for(self, code):
        info = content.skill(code)
        slugs = []
        if info and info.lesson_slug in self.lessons:
            slugs.append(info.lesson_slug)
        for key in [code, *content.legacy_skills(code)]:
            slugs.extend(s for s in self.by_skill.get(key, []) if s not in slugs)
        return [self.lessons[s] for s in slugs]

    def checks_failing(self, code):
        """(missed, answered) when the student's first-try lesson checks on this skill are failing, else None."""
        n, right = self.checks.get(code, (0, 0))
        if n >= FAILING_CHECKS_MIN and right / n < FAILING_CHECKS_BELOW:
            return n - right, n
        return None

    def video(self, code, kind):
        return next(((v, lesson) for v, lesson in self.videos.get(code, []) if v.type == kind), None)


def _lesson_exam(lesson):
    """"act"/"sat" for a legacy lesson (its unit's Section), the unit's test for a course-map one (may be BOTH)."""
    domain = lesson.chapter.domain
    return domain.section.exam if domain.section_id else domain.test


@dataclass
class Action:
    kind: str
    title: str
    minutes: int | None
    to: str
    start: dict | None = None
    reason: str = ""  # set when the ladder step has its own reason; else the skill's reason is used


def _video_action(video, lesson):
    minutes = math.ceil(video.target_minutes) if video.target_minutes else None
    return Action("video", f"Watch: {video.title}", minutes, f"/app/lessons/{lesson}")


def _rotation(ctx, catalog, code, info):
    """Practice and ready games for the skill, least recently used first (never used counts as oldest)."""
    options = []
    slug = next((s for s in content.legacy_skills(code) if s in catalog.practice), None)
    if slug:
        n = PRACTICE_ITEMS
        options.append((catalog.last_practice.get(code), 0, Action(
            "practice", f"Practice: {info.title}", practice_minutes(ctx.test, info, n), f"/app/practice?skill={slug}",
            {"mode": "skill", "skill": slug, "length": n})))
    for i, game in enumerate(content.ready_interactives(code, kind="game", test=ctx.test), start=1):
        options.append((catalog.last_game.get(game["id"]), i, Action(
            "game", f"Play {game['name']}", GAME_MINUTES, f"/app/games/{game['id']}")))
    options.sort(key=lambda o: (o[0] is not None, o[0] or 0, o[1]))
    return [o[2] for o in options]


def _skill_action(ctx, catalog, code, p):
    """The ladder (LAUNCH_PLAN section 4) for one skill at p_known `p`, as an Action or None:
    1. lesson checks failing on a lesson already started: the skill's EXP video, else a ready simulator;
    2. a lesson in progress: finish it;
    3. a lesson not started (under TIMED_FROM, not in the test week): the lesson;
    4. under WEAK_BELOW: a WALK video, else the EXP video;
    5. under TIMED_FROM: practice or a game, rotating;
    6. from TIMED_FROM: a timed set on the skill's section.
    Steps whose content doesn't exist are skipped."""
    info = content.skill(code)
    test_week = ctx.days_left is not None and ctx.days_left <= TEST_WEEK_DAYS
    lessons = catalog.lessons_for(code)
    touched = [les for les in lessons if les.slug in catalog.started]
    failing = catalog.checks_failing(code)
    if failing and (touched or not lessons):
        missed, n = failing
        why = f"You missed {missed} of {_plural(n, 'check question')} on {info.title}, so "
        exp = catalog.video(code, "EXP")
        if exp:
            act = _video_action(*exp)
            act.reason = why + "this video explains it another way."
            return act
        for sim in content.ready_interactives(code, kind="simulator", placement="lesson", test=ctx.test):
            les = next((les for les in lessons), None)
            if les:
                return Action("simulator", f"Try the {sim['name']} simulator", SIMULATOR_MINUTES,
                              f"/app/lessons/{les.slug}", reason=why + "try it hands-on here.")
    for les in touched:
        if les.slug not in catalog.completed:
            return Action("lesson", f"Finish: {les.title}", les.minutes, f"/app/lessons/{les.slug}")
    if p < TIMED_FROM and not test_week:
        for les in lessons:
            if les.slug not in catalog.started:
                return Action("lesson", f"Lesson: {les.title}", les.minutes, f"/app/lessons/{les.slug}")
    if p < WEAK_BELOW and not test_week:
        for kind in ("WALK", "EXP"):
            found = catalog.video(code, kind)
            if found:
                return _video_action(*found)
    if p < TIMED_FROM:
        options = _rotation(ctx, catalog, code, info)
        return options[0] if options else None
    section = info.section_on(ctx.test)
    if (ctx.test, section) in APP_SECTION:
        slug = APP_SECTION[(ctx.test, section)]
        return Action("timed_set", f"Timed set: {ctx.test} {SECTION_NAME[section]}",
                      practice_minutes(ctx.test, info, TIMED_SET_ITEMS), "/app/practice",
                      {"mode": "timed", "subject": slug},
                      reason=f"You're getting {info.title} right, so now try it against the clock.")
    return None


def practice_minutes(test, info, n):
    """n questions at the skill's section pace on `test` (content.DEFAULT_SECONDS), in whole minutes."""
    pace = content.DEFAULT_SECONDS.get((test, info.section_on(test))) or 75
    return math.ceil(n * pace / 60)


def _ready_skill(code, known):
    """Walk down weak hard prerequisites until one whose own hard prerequisites are met."""
    seen = {code}
    for _ in range(PREREQ_DEPTH):
        weak = [p for p in blocking_prerequisites(code, known) if p not in seen]
        if not weak:
            return code
        code = min(weak, key=lambda p: (known.get(p, bkt.P_INIT), p))
        seen.add(code)
    return code


def _skill_picks(ctx, catalog, known, gain):
    """One pick per skill that can be worked on now, valued at points x (1 - p_known). A prerequisite reached
    from a weak dependent keeps the dependent (the most valuable one) for its sentence, and ranks by the larger
    of the two values. Timed sets are merged to one per section."""
    targets = {}  # ready skill -> {"value", "dependent", "dep_points"}
    for code, info in content.skills().items():
        p = known.get(code, bkt.P_INIT)
        if info.whole_test or info.section_on(ctx.test) in (None, *COMING_SOON) or p >= CANDIDATE_BELOW:
            continue
        target = _ready_skill(code, known)
        t = targets.setdefault(target, {"value": gain(target) * (1 - known.get(target, bkt.P_INIT)),
                                        "dependent": None, "dep_points": None})
        if target != code:
            value = gain(code) * (1 - p)
            t["value"] = max(t["value"], value)
            if t["dependent"] is None or gain(code) > t["dep_points"]:
                t["dependent"], t["dep_points"] = code, gain(code)
    picks, timed = [], {}
    for code, t in targets.items():
        p = known.get(code, bkt.P_INIT)
        act = _skill_action(ctx, catalog, code, p)
        if act is None:
            continue
        pick = Pick(act.kind, act.title, act.reason, act.minutes, act.to, start=act.start, skill=code,
                    for_skill=t["dependent"], value=t["value"],
                    extra={"p": p, "dep_points": t["dep_points"], "own_points": gain(code)})
        if act.kind == "timed_set":
            key = act.start["subject"]
            if key not in timed or pick.value > timed[key].value:
                timed[key] = pick
            continue
        picks.append(pick)
    return picks + list(timed.values())


def _skill_reason(pick, basis):
    if pick.reason:
        return pick.reason
    title = content.skill(pick.skill).title
    numbers = basis == "predicted_points"
    if pick.for_skill:
        dep, dep_points = content.skill(pick.for_skill).title, pick.extra.get("dep_points") or 0
        if numbers and dep_points >= 0.05:
            return (f"{title} comes first: you need it for {dep}, which could add {_points_text(dep_points)} "
                    f"to your predicted ACT score.")
        return f"{title} comes first: you need it for {dep}."
    own = pick.extra.get("own_points") or 0
    if numbers and own >= 0.05:
        return f"Getting {title} down could add {_points_text(own)} to your predicted ACT score."
    return f"You haven't nailed {title} yet, and this is your next step."


# ---------- Behavior flags: strategy units and Desmos videos ----------

DESMOS_FLAGS = ("desmos_underused", "desmos_overused")


def _slow_text(where):
    return f"Your recent {where} answers took longer than the test clock allows."


def _flag_share_and_reason(ctx, section, flag, detail, items):
    """(share of the section's items the habit costs, one-sentence reason). The share only orders habit
    fixes against each other and timed sets; see docs/knowledge-model.md section 8."""
    where = f"{ctx.test} {SECTION_NAME.get(section, section)}"
    if flag == "pacing_too_slow":
        return 1 - 1 / detail["time_ratio"], _slow_text(where)
    if flag == "pacing_too_fast":
        return ((1 - detail["accuracy"]) / 2,
                f"You rushed {where}: quick answers, {_in_ten(detail['accuracy'])} right.")
    if flag == "blanks_left":
        return detail["blanks"] / max(detail.get("items") or items, 1), \
            f"You left {_plural(detail['blanks'], where + ' question')} blank recently."
    if flag == "passage_time_overrun":
        return ((1 - 1 / PASSAGE_RATIO) * detail["passages"] / max(detail["of"], 1),
                f"You ran over time on {detail['passages']} of {detail['of']} recent {where} passages.")
    if flag == "careless_errors":
        return detail["misses"] / max(items, 1), \
            f"You missed {detail['misses']} of {detail['items']} recent {where} questions on things you usually get right."
    if flag == "trap_prone":
        code, n = max(detail["traps"].items(), key=lambda kv: (kv[1], kv[0]))
        return n / max(items, 1), f"You fell for the same kind of wrong answer {_plural(n, 'time')} in recent {where} questions."
    if flag == "desmos_underused":
        return ((1 - detail["used_rate"]) * detail["items"] / max(items, 1) / 2,
                f"You used Desmos on {_in_ten(detail['used_rate'])} of your recent {where} questions where it saves time.")
    if flag == "desmos_overused":
        return (detail["used_rate"] * detail["items"] / max(items, 1) / 2,
                f"You used Desmos on {_in_ten(detail['used_rate'])} of your recent {where} questions where it slows you down.")
    return None


def _strategy_for(ctx, catalog, flag, section):
    """An unfinished strategy lesson that fixes `flag` on this test: the section's own unit first, then a
    whole-test one."""
    options = []
    for les in catalog.strategy:
        if flag not in catalog.behaviors_of(les) or les.slug in catalog.completed:
            continue
        domain = les.chapter.domain
        if (getattr(domain, "section_code", "") or "") in COMING_SOON or (
                domain.section_id and domain.section.slug in APP_SECTION_COMING_SOON):
            continue  # a Science strategy lesson is coming soon too
        test = getattr(domain, "test", "") or ""
        if test and test not in (ctx.test, "BOTH"):
            continue
        same = (getattr(domain, "section_code", "") or "") == section
        options.append((not same, les.slug not in catalog.started, les.order, les.slug, les))
    return min(options)[-1] if options else None


def _habit_fix(ctx, catalog, section, flag, used):
    """The content that fixes `flag` in `section`, as an Action, or None: a DESMOS video for the Desmos flags,
    else the strategy unit. `used` (slugs and video ids) keeps one item from fixing two flags."""
    if flag in DESMOS_FLAGS:
        vid = next(((v, les) for v, les in catalog.desmos
                    if v.test in (ctx.test, "BOTH") and les not in catalog.completed), None)
        if vid and vid[0].video_id not in used:
            used.add(vid[0].video_id)
            return _video_action(*vid)
        return None
    les = _strategy_for(ctx, catalog, flag, section)
    if les and les.slug not in used:
        used.add(les.slug)
        verb = "Finish" if les.slug in catalog.started else "Strategy"
        return Action("strategy", f"{verb}: {les.title}", les.minutes, f"/app/lessons/{les.slug}")
    return None


def _behavior_picks(ctx, catalog, flags, pace_gain):
    """One pick per raised flag that has content: its strategy unit, or a DESMOS video for Desmos flags.
    These go ahead of skill work (a habit costs points on every question) until they're done."""
    picks, used = [], set()
    for section, data in flags.items():
        for flag, detail in data["flags"].items():
            found = _flag_share_and_reason(ctx, section, flag, detail, data["items"])
            if not found:
                continue
            share, reason = found
            act = _habit_fix(ctx, catalog, section, flag, used)
            if act:
                picks.append(Pick(act.kind, act.title, reason, act.minutes, act.to, value=pace_gain(section, share),
                                  extra={"priority": 1, "behavior": flag}))
    return picks


HABIT_LABEL = {
    "pacing_too_slow": "Slow pacing", "pacing_too_fast": "Rushing", "blanks_left": "Blank answers",
    "passage_time_overrun": "Over time on passages", "careless_errors": "Careless misses",
    "trap_prone": "Falling for traps", "desmos_underused": "Desmos underused", "desmos_overused": "Desmos overused",
}

def habits(user, test, flags=None):
    """The Progress page's habit list: every raised behavior flag on `test`, with the one-sentence evidence and
    the content that fixes it (strategy unit or Desmos video; a timed set for pacing flags without one).
    [{"section", "section_name", "flag", "label", "sentence", "fix": {"kind", "title", "minutes", "to", "start"}|None}].
    `flags`: behavior_flags(user, test), if the caller already has it."""
    ctx = replace(context(user), test=test, exam=test.lower())
    flags = live_flags((flags or behavior_flags(user, test))["sections"])
    catalog = Catalog(user, test) if any(d["flags"] for d in flags.values()) else None
    out, used, learner = [], set(), None
    for section, data in flags.items():
        for flag, detail in data["flags"].items():
            found = _flag_share_and_reason(ctx, section, flag, detail, data["items"])
            if not found:
                continue
            act = _habit_fix(ctx, catalog, section, flag, used)
            if act and act.to.startswith(LESSON_URL) and act.to[len(LESSON_URL):] in catalog.lessons:
                from learning.mastery import Learner

                learner = learner or Learner(user)
                if lesson_locked(learner, catalog.lessons[act.to[len(LESSON_URL):]]):
                    act = None  # never link a habit to a lock screen
            fix = None
            if act:
                fix = {"kind": act.kind, "title": act.title, "minutes": act.minutes, "to": act.to, "start": act.start}
            elif flag in TIMED_FLAGS and (test, section) in APP_SECTION:
                fix = {"kind": "timed_set", "title": f"Timed set: {test} {SECTION_NAME[section]}", "minutes": None,
                       "to": "/app/practice", "start": {"mode": "timed", "subject": APP_SECTION[(test, section)]}}
            out.append({"section": section, "section_name": SECTION_NAME.get(section, section), "flag": flag,
                        "label": HABIT_LABEL.get(flag, flag), "sentence": found[1], "fix": fix})
    return out


def _review_pick(ctx, known, gain):
    from learning.practice import due_items

    due = list(due_items(ctx.user).select_related(
        "question__skill__domain__section", "question__form_section__form", "question__diagnostic_module__diagnostic"))
    due = [item for item in due if (content.question_exam(item.question) or ctx.test) == ctx.test]  # this test's only
    if not due:
        return None
    n = min(len(due), REVIEW_MAX_ITEMS)
    seconds, values = 0, [0.0]
    for item in due[:n]:
        tags = content.question_tags(item.question)
        info = content.skill(tags.primary) if tags else None
        section = info.section_on(ctx.test) if info else None
        seconds += content.est_seconds(tags, ctx.test, section) or 75
        if tags:
            values.append(gain(tags.primary) * (1 - known.get(tags.primary, bkt.P_INIT)))
    reason = f"{_plural(len(due), 'question')} you missed {'is' if len(due) == 1 else 'are'} due for review today."
    return Pick("review", "Mistake review", reason, max(1, math.ceil(seconds / 60)), "/app/review",
                start={"mode": "review"}, value=max(values))


def _timed_pick(ctx, pace_gain, flags):
    from learning.models import Section

    best = None
    for section, data in flags.items():
        for flag, detail in data["flags"].items():
            if flag not in TIMED_FLAGS or (ctx.test, section) not in APP_SECTION:
                continue
            if flag == "pacing_too_slow":
                share = 1 - 1 / detail["time_ratio"]
                why = _slow_text(f"{ctx.test} {SECTION_NAME[section]}")
            elif flag == "blanks_left":
                share = detail["blanks"] / max(detail.get("items") or data["items"], 1)
                why = f"You left {_plural(detail['blanks'], ctx.test + ' ' + SECTION_NAME[section] + ' question')} blank recently."
            else:
                share = (1 - 1 / PASSAGE_RATIO) * detail["passages"] / max(detail["of"], 1)
                why = f"You ran over time on {detail['passages']} of {detail['of']} recent {ctx.test} {SECTION_NAME[section]} passages."
            value = pace_gain(section, share)
            if best is None or value > best[0]:
                best = (value, section, why)
    if best is None:
        return None
    value, section, why = best
    slug = APP_SECTION[(ctx.test, section)]
    per_q = Section.objects.filter(slug=slug).values_list("seconds_per_question", flat=True).first() or 75
    return Pick("timed_set", f"Timed set: {ctx.test} {SECTION_NAME[section]}", why,
                max(1, round(per_q * TIMED_SET_ITEMS / 60)), "/app/practice",
                start={"mode": "timed", "subject": slug}, value=value)


def _gain_functions(ctx, known):
    """(skill gain, pace gain, basis). Points on the ACT reference form, else weakness (no number shown)."""
    if ctx.test == "ACT":
        try:
            g = predictor.gains(known)
            return (lambda code: g["skills"].get(code, 0.0),
                    lambda section, share: g["pace"].get(section, 0.0) * share, "predicted_points")
        except predictor.NoReferenceForm:
            pass
    return (lambda code: 1.0, lambda section, share: share, "weakness")  # value = 1 x (1 - p_known)


def cold_start_values(test="ACT"):
    """(basis, {code: value}): what ranked() values each skill at for a student with no data yet (every skill at
    the prior). As in _skill_picks, a skill reached as a weak hard prerequisite also carries its dependent's value,
    because the recommender sends a new student to the prerequisite first. On the ACT with a reference form the
    values are predicted composite points; otherwise (the SAT, or no form) every skill is worth the same and
    basis is "weakness". The ops publish queue orders units by this."""
    known = {}
    gain, basis = (lambda code: 1.0), "weakness"
    if test == "ACT":
        try:
            g = predictor.gains(known)["skills"]
            gain, basis = (lambda code: g.get(code, 0.0)), "predicted_points"
        except predictor.NoReferenceForm:
            pass
    values = {}
    for code, info in content.skills().items():
        if info.whole_test or info.section_on(test) in (None, *COMING_SOON):
            continue
        value = gain(code) * (1 - bkt.P_INIT)
        values[code] = max(values.get(code, 0.0), value)
        target = _ready_skill(code, known)
        if target != code:
            values[target] = max(values.get(target, 0.0), value)
    return basis, values


def live_flags(flags):
    """Behavior flags without the coming-soon sections: a Science habit never drives a pick, a timed set or a
    Progress habit while Science is "coming soon"."""
    return {s: d for s, d in flags.items() if s not in COMING_SOON}


def _coming_soon(ctx, pick):
    """A pick in a coming-soon section (ACT Science): its skill, or a practice session on that course."""
    for code in (pick.skill, pick.for_skill):
        info = content.skill(code) if code else None
        if info and info.section_on(ctx.test) in COMING_SOON:
            return True
    subject = (pick.start or {}).get("subject")
    return subject in {APP_SECTION[(ctx.test, s)] for s in COMING_SOON if (ctx.test, s) in APP_SECTION}


def _fallback(ctx, known):
    """The pick when nothing else can be assigned (little or no published content yet), so the hub never shows an
    empty card: a mixed practice set while the test has practice questions, else the course page. Both are real
    pages that work with whatever is live."""
    from learning.models import Question
    from learning.practice import in_practice_pool

    open_skills = any(known.get(code, bkt.P_INIT) < CANDIDATE_BELOW for code, info in content.skills().items()
                      if not info.whole_test and info.section_on(ctx.test) not in (None, *COMING_SOON))
    pool = (Question.objects.filter(in_practice_pool(), skill__domain__section__exam=ctx.exam)
            .exclude(skill__domain__section__slug__in=APP_SECTION_COMING_SOON))
    if pool.exists():
        why = ("Lessons for your weakest skills aren't ready yet, so here's a mixed practice set."
               if open_skills else "You've reached Mastered on every skill we track, so a mixed practice set keeps you sharp.")
        return Pick("practice", "Mixed practice", why, math.ceil(PRACTICE_ITEMS * 75 / 60), "/app/practice",
                    start={"mode": "pick"}, extra={"fallback": True})
    return Pick("course", "Explore your course", "Your course page lists every lesson that's ready right now.",
                None, "/app/courses", extra={"fallback": True})


# ---------- Playable now, and the diagnostic's priorities first ----------


def lesson_locked(learner, lesson):
    """True when the lesson page would show this lesson as locked. This is the page's own rule
    (learning.courses.lesson_payload: the chapter is locked and the student hasn't started the lesson), called
    rather than copied, so a pick and the page can't disagree."""
    from learning.courses import _chapter_locked

    return _chapter_locked(learner, lesson.chapter) and lesson.id not in learner.progress


def _open_lesson(catalog, learner, lesson, by_id, seen):
    """`lesson` if the student can open it now; else the first lesson they can open among its unmet
    prerequisites' lessons, walking down (`seen` guards against cycles); else None."""
    if lesson.slug in seen:
        return None
    seen.add(lesson.slug)
    if not lesson_locked(learner, lesson):
        return lesson
    for skill in lesson.chapter.skills.all():
        for pre in learner.blocking(skill.id):
            for lesson_id in learner.lessons_by_skill.get(pre, []):
                cand = by_id.get(lesson_id)  # this test's lessons only
                if cand is None or cand.slug in catalog.completed:
                    continue
                found = _open_lesson(catalog, learner, cand, by_id, seen)
                if found:
                    return found
    return None


def _only_step_to(catalog, learner, lesson, target, by_id):
    """True when `target` is the one lesson left between the student and `lesson`: a single prerequisite is
    still unmet, and `target` is its only unfinished lesson. Otherwise "it unlocks" would promise too much."""
    blocking = {pre for skill in lesson.chapter.skills.all() for pre in learner.blocking(skill.id)}
    if len(blocking) != 1:
        return False
    left = [by_id[i] for i in learner.lessons_by_skill.get(next(iter(blocking)), []) if i in by_id]
    return [les.id for les in left if les.slug not in catalog.completed] == [target.id]


def _make_playable(ctx, catalog, picks):
    """Every pick that opens a lesson must open one the student can do right now. A locked one is swapped for the
    lesson of its first unmet prerequisite (one swap per lesson); with none to open, the pick is dropped."""
    def lesson_of(pick):
        return catalog.lessons.get(pick.to[len(LESSON_URL):]) if pick.to.startswith(LESSON_URL) else None

    if not any(lesson_of(p) for p in picks):
        return picks
    from learning.mastery import Learner

    learner = Learner(ctx.user)
    by_id = {les.id: les for les in catalog.lessons.values()}
    out, swapped = [], []
    for pick in picks:
        lesson = lesson_of(pick)
        target = _open_lesson(catalog, learner, lesson, by_id, set()) if lesson else None
        if lesson is None or target is lesson:
            out.append(pick)
        elif target is not None:
            verb = "Finish" if target.slug in catalog.started else "Lesson"
            swapped.append(replace(
                pick, kind="lesson", title=f"{verb}: {target.title}", minutes=target.minutes,
                to=f"{LESSON_URL}{target.slug}", start=None, points=None,
                reason=(f"{target.title} comes first because it unlocks {lesson.title}."
                        if _only_step_to(catalog, learner, lesson, target, by_id)
                        else f"{target.title} is a step toward {lesson.title}."),
                extra={**pick.extra, "unlocks": lesson.slug}))
    taken = {p.to for p in out}
    for pick in sorted(swapped, key=lambda p: (-p.extra.get("priority", 0), -p.value)):
        if pick.to not in taken:
            taken.add(pick.to)
            out.append(pick)
    return out


def _dx_lead(ctx, picks):
    """For DX_LEAD_DAYS after the student's latest ACT diagnostic, move the pick for its top priority to the
    front, so the plan starts with what the results page promised. The top priority is the first
    `priorities.focus_first` entry with a pick that fits today (matched as links.dx_priorities does: a pick on one
    of the category's skills, or on a skill one of them needs first). No such pick: the order is unchanged."""
    from learning.models import Attempt

    if ctx.exam != "act" or not picks:
        return picks
    attempt = (Attempt.objects.filter(user=ctx.user, kind=Attempt.Kind.DIAGNOSTIC, exam="act",
                                      status=Attempt.Status.SUBMITTED, submitted_at__isnull=False)
               .order_by("-submitted_at", "-id").first())
    if attempt is None or not 0 <= (ctx.today - timezone.localtime(attempt.submitted_at).date()).days < DX_LEAD_DAYS:
        return picks
    focus = ((attempt.results or {}).get("priorities") or {}).get("focus_first") or []
    if not focus:
        return picks
    from . import links

    by_category = links._category_questions(attempt)
    for i, p in enumerate(focus):
        codes = links.skill_codes(by_category.get((p.get("section"), p.get("category")), []))
        found = next((k for k in picks if k.fits and not k.extra.get("fallback")
                      and (k.skill in codes or k.for_skill in codes)), None) if codes else None
        if found is None:
            continue
        label = p.get("label")
        if not label:
            reason = found.reason
        elif found.skill not in codes or found.extra.get("unlocks"):
            reason = f"Your diagnostic flagged {label}, and this is the first step toward it."
        elif i == 0:
            reason = f"Your diagnostic put {label} at the top of your list, so start here."
        else:
            reason = f"Your diagnostic flagged {label} as a priority, so start here."
        lead = replace(found, reason=reason, extra={**found.extra, "dx_priority": label})
        return [lead] + [k for k in picks if k is not found]
    return picks


def gate(ctx):
    """(gate pick or None, section-test suggestion or None): the diagnostic or a due full-length test."""
    suggestion = None
    for check in (_diagnostic, _full_length):
        pick = check(ctx)
        if pick and pick.kind == "section_test":
            suggestion = pick  # a free student's stand-in for the full test: ranked with the rest, never a gate
        elif pick:
            return pick, suggestion
    return None, suggestion


def ranked(user, today=None):
    """(context, basis, [Pick, ...] best first). Diagnostic and full-length gates come first when they apply;
    after an ACT diagnostic its top priority leads (`_dx_lead`). Every lesson pick can be opened now.
    Never empty: with nothing assignable the list is the one fallback pick (`_fallback`)."""
    ctx = context(user, today)
    pick, suggestion = gate(ctx)
    if pick:
        return ctx, None, [pick]
    basis, picks = candidates(ctx, suggestion)
    return ctx, basis, _dx_lead(ctx, picks)


def candidates(ctx, suggestion=None):
    """(basis, [Pick, ...] best first) after the gates: habit fixes, skill work, review and timed sets, or the
    fallback pick when none of them has content."""
    user = ctx.user
    known = p_known_map(user)
    gain, pace_gain, basis = _gain_functions(ctx, known)
    catalog = Catalog(user, ctx.test)
    numbers = basis == "predicted_points"
    picks = _skill_picks(ctx, catalog, known, gain)
    for pick in picks:
        own = pick.extra["own_points"]
        pick.points = own if numbers and own >= 0.05 else None
        pick.reason = _skill_reason(pick, basis)
    flags = live_flags(behavior_flags(ctx.user, ctx.test)["sections"])
    pacing = _timed_pick(ctx, pace_gain, flags)  # the best live section; Science is never in `flags`
    if pacing:  # one timed set per section: the pacing one, with its why, replaces the ladder's
        picks = [p for p in picks if not (p.kind == "timed_set" and p.start == pacing.start)]
    for extra in [_review_pick(ctx, known, gain), pacing,
                  *_behavior_picks(ctx, catalog, flags, pace_gain)]:
        if extra:
            extra.points = None  # their value isn't a skill's points; the sentence carries the why
            picks.append(extra)
    if suggestion:
        picks.append(suggestion)
    picks = [p for p in _make_playable(ctx, catalog, picks) if not _coming_soon(ctx, p)]
    if not picks:
        picks = [_fallback(ctx, known)]
    for pick in picks:
        pick.fits = pick.minutes is None or pick.minutes <= ctx.slot
    picks.sort(key=lambda p: (not p.fits, -p.extra.get("priority", 0), -p.value, KIND_ORDER.index(p.kind),
                              p.extra.get("p", 1), p.skill or "", p.title))
    return basis, picks


def next_up(user, today=None):
    """The home hub's pick: {"test", "basis", "daily_goal", "pick"}. With nothing else assignable (little or no
    published content) the pick is the fallback: mixed practice, else the course page; it is never empty."""
    ctx, basis, picks = ranked(user, today)
    return {
        "test": ctx.test,
        "basis": basis,
        "daily_goal": {"minutes": ctx.daily_minutes, "done": ctx.done_minutes, "met": ctx.done_minutes >= ctx.daily_minutes},
        "pick": picks[0].as_dict() if picks else None,
    }

