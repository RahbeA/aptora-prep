"""The knowledge model's only door into course content: skills, prerequisites, question tags, game mappings.

Everything else in `knowledge` calls the functions at the bottom of this file and never reads `learning`
content tables or the course-map CSVs directly. That keeps the switch to Lane 2's K0 tables to one place.

With `SOURCE = "db"` (the default), `DatabaseProvider` reads Lane 2's K0 tables once `import_course_map`
has loaded them. Until then (a fresh database, tests, a branch without K0), `FixtureProvider` reads copies of
the real course-map CSVs in `knowledge/fixtures/` (the `content/` folder is not in the Docker image);
`manage.py sync_knowledge_fixtures` refreshes them and a test fails if they drift. Skill codes are the
course-map `skill_id` strings either way, so no stored knowledge row changes. See docs/knowledge-model.md.
"""
import csv
import logging
import threading
import time
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

log = logging.getLogger(__name__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
FIXTURE_FILES = ("course-map.csv", "prerequisites.csv", "question-skill-map.csv", "skill-crosswalk.csv")
OPTIONAL_FIXTURE_FILES = ("interactives.csv",)  # Lane 5's games/simulators map; used once it exists

SOURCE = "db"  # K0's tables when the course map is loaded there, else the fixtures; "fixtures" forces the CSVs

TESTS = ("ACT", "SAT")
WHOLE_TEST_UNITS = frozenset({"ACT-ENG-U90", "ACT-ENG-U99", "SAT-RW-U90", "SAT-RW-U99"})
HARD, SOFT = "hard", "soft"

# Course-map section -> the section it reports under on each test. SAT folds English and Reading into RW.
_SECTION_ON_TEST = {
    "ACT": {"ENG": "ENG", "MATH": "MATH", "READ": "READ", "SCI": "SCI"},
    "SAT": {"ENG": "RW", "READ": "RW", "RW": "RW", "MATH": "MATH"},
}
_DIFFICULTY = {"easy": 2, "medium": 3, "hard": 4}  # learning.Question.difficulty -> 1-5 (3 = typical test item)

# Seconds per question at test pace, from the official section formats (ACT1 Tables 2.1-2.4: English 50 in
# 35 min, Math 45 in 50, Reading 36 in 40, Science 40 in 40; SAT1: RW 54 in 64 min, Math 44 in 70). Used when
# a question has no `est_seconds` tag yet (every question until Lane 5 tags them).
DEFAULT_SECONDS = {
    ("ACT", "ENG"): 42, ("ACT", "MATH"): 67, ("ACT", "READ"): 67, ("ACT", "SCI"): 60,
    ("SAT", "RW"): 71, ("SAT", "MATH"): 95,
}


def question_exam(question):
    """ACT or SAT: the exam a learning.Question was written for. Same rule as K0's apply_skill_crosswalk."""
    try:
        if question.form_section_id:
            exam = question.form_section.form.exam
        elif question.diagnostic_module_id:
            exam = question.diagnostic_module.diagnostic.exam
        else:
            section = question.skill.domain.section
            exam = section.exam if section else None
    except AttributeError:
        return None
    return exam.upper() if exam else None


@dataclass(frozen=True)
class SkillInfo:
    code: str  # course-map skill_id, e.g. BOTH-MATH-U05-S02
    test: str  # ACT, SAT or BOTH
    section: str  # course-map section: ENG, MATH, READ, SCI, RW
    unit_id: str
    title: str
    is_whole_test: bool | None = None  # from K0 (Skill.is_whole_test); None: derived from the unit ID
    lesson_slug: str = ""  # the course-map lesson for this skill (it may not be written yet)

    @property
    def whole_test(self):
        """ACT/SAT Strategy and Test Week skills: taught, but never part of section mastery or the predictor."""
        return self.is_whole_test if self.is_whole_test is not None else self.unit_id in WHOLE_TEST_UNITS

    def on_test(self, test):
        return self.test in (test, "BOTH")

    def section_on(self, test):
        """The section this skill reports under on `test`, or None if it isn't on that test."""
        if not self.on_test(test):
            return None
        return _SECTION_ON_TEST[test].get(self.section)


@dataclass(frozen=True)
class Prerequisite:
    skill: str
    prerequisite: str
    strength: str  # hard or soft


@dataclass(frozen=True)
class QuestionTags:
    """The content contract for one question (CONTENT_PLAN section 8). None means "not tagged yet"."""

    primary: str
    secondary: tuple = ()
    difficulty: int = 3  # 1-5
    choices: int = 0  # number of answer choices; 0 = typed answer
    trap_codes: dict = field(default_factory=dict)  # {"<choice index>": trap code}
    desmos_able: bool | None = None
    est_seconds: int | None = None
    test_format: str | None = None  # ACT or SAT: the exam the question was written for (as K0 fills it)


def _load_all(prov):
    """Read every cached table now (provider() calls this inside its lock, so no request builds one lazily)."""
    for name in dir(type(prov)):
        if isinstance(getattr(type(prov), name, None), cached_property):
            getattr(prov, name)
    return prov


class FixtureProvider:
    """Reads the course-map CSV copies in knowledge/fixtures/. Each file is parsed once per provider."""

    load = _load_all

    def __init__(self, folder=FIXTURES):
        self.folder = Path(folder)

    def _rows(self, name):
        path = self.folder / name
        if not path.is_file():
            return []
        with path.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    @cached_property
    def skills(self):
        """{code: SkillInfo}"""
        return {
            r["skill_id"]: SkillInfo(r["skill_id"], r["test"], r["section"], r["unit_id"], r["skill_title"],
                                     is_whole_test=r["unit_id"] in WHOLE_TEST_UNITS, lesson_slug=r["lesson_slug"])
            for r in self._rows("course-map.csv")
        }

    @cached_property
    def prerequisites(self):
        """{skill code: [Prerequisite, ...]}"""
        out = {}
        for r in self._rows("prerequisites.csv"):
            out.setdefault(r["skill_id"], []).append(Prerequisite(r["skill_id"], r["prerequisite_skill_id"], r["strength"]))
        return out

    @cached_property
    def question_skills(self):
        """{question slug: (primary, (secondary, ...))}. DEBUG-only example rows are skipped."""
        out = {}
        for r in self._rows("question-skill-map.csv"):
            if r["source"] == "example":
                continue
            secondary = tuple(s for s in (r.get("secondary_skill_ids") or "").split(";") if s)
            out[r["question_slug"]] = (r["skill_id"], secondary[:2])
        return out

    @cached_property
    def interactives(self):
        """Every interactives.csv row: {"id", "kind", "name", "skills", "placements", "test", "status"}."""
        return [
            {"id": r["interactive_id"], "kind": r["kind"], "name": r["name"],
             "skills": frozenset(x for x in r["skill_ids"].split(";") if x),
             "placements": frozenset(x for x in r["placements"].split(";") if x), "test": r["test"], "status": r["status"]}
            for r in self._rows("interactives.csv")
        ]

    @cached_property
    def legacy_skills(self):
        """{course-map code: [old learning.Skill slug, ...]} from skill-crosswalk.csv (legacy app skills whose
        lessons and practice map onto the course-map skill)."""
        out = {}
        for r in self._rows("skill-crosswalk.csv"):
            out.setdefault(r["new_skill_id"], []).append(r["old_skill_slug"])
        return out

    @cached_property
    def game_skills(self):
        """{game slug: frozenset(skill codes)} from interactives.csv. Empty until Lane 5 builds that file."""
        out = {}
        for r in self._rows("interactives.csv"):
            if r.get("kind") == "game":
                out[r["interactive_id"]] = frozenset(s for s in r["skill_ids"].split(";") if s)
        return out

    def question_tags(self, question):
        mapped = self.question_skills.get(question.slug)
        if not mapped:
            return None
        primary, secondary = mapped
        return QuestionTags(
            primary=primary,
            secondary=secondary,
            difficulty=_DIFFICULTY.get(question.difficulty, 3),
            choices=_choices(question),
            trap_codes=dict(question.distractors or {}),
            desmos_able=None,  # K0 adds Question.desmos_able
            est_seconds=None,  # K0 adds Question.est_seconds
            test_format=question_exam(question),
        )


def _choices(question):
    return 0 if question.kind != "mcq" or not question.choices else len(question.choices)


class DatabaseProvider:
    """Reads Lane 2's K0 tables. Same attributes as FixtureProvider.

    - Skills: `Skill` rows with a `code` (legacy rows have none). Section = `Skill.section_code`, unit =
      `Skill.domain.code`, whole-test = `Skill.is_whole_test` or `Domain.is_whole_test`.
    - Prerequisites: `SkillPrerequisite(skill, prerequisite, strength)` between course-map skills only (the
      table also holds legacy edges).
    - Question tags: the course-map skill is `Question.map_skill.code` (`Question.skill` stays the legacy app
      skill); secondaries are `Question.secondary_skills` with a code; plus `desmos_able`, `est_seconds` and
      `test_format` (ACT or SAT).
    - Game mappings: there is no table for interactives.csv, so they still come from the fixture copy.
    Data is read once per provider instance; call `clear_cache()` after an import.
    """

    load = _load_all

    @staticmethod
    def available():
        """True when K0's schema exists, import_course_map has loaded the course map, and apply_skill_crosswalk
        has tagged the questions: no question that question-skill-map.csv maps is missing its `map_skill`.
        Between the two importers (or if the crosswalk failed) the database would tag nothing, so the
        fixtures are used and a warning is logged."""
        from django.db import DatabaseError
        from learning.models import Question, Skill

        if not any(f.name == "code" for f in Skill._meta.get_fields()):
            return False
        try:
            if not Skill.objects.filter(code__isnull=False).exists():
                return False
            untagged = Question.all_objects.filter(slug__in=list(FixtureProvider().question_skills),
                                                   map_skill__isnull=True).count()
        except DatabaseError:
            return False
        if untagged:
            log.warning("knowledge: %d mapped questions have no map_skill (run apply_skill_crosswalk); "
                        "reading the course map from the fixtures", untagged)
            return False
        return True

    @cached_property
    def skills(self):
        from learning.models import Skill

        rows = Skill.objects.filter(code__isnull=False).select_related("domain").order_by("code")
        return {
            s.code: SkillInfo(s.code, s.test, s.section_code, (s.domain.code or "") if s.domain else "", s.name,
                              is_whole_test=bool(s.is_whole_test or (s.domain and s.domain.is_whole_test)),
                              lesson_slug=s.lesson_slug or "")
            for s in rows
        }

    @cached_property
    def legacy_skills(self):
        """{course-map code: [legacy learning.Skill slug, ...]} from `Skill.map_skill` (apply_skill_crosswalk);
        the crosswalk CSV if that hasn't run."""
        from learning.models import Skill

        out = {}
        rows = Skill.objects.filter(map_skill__code__isnull=False).values_list("map_skill__code", "slug").order_by("slug")
        for code, slug in rows:
            out.setdefault(code, []).append(slug)
        return out or FixtureProvider().legacy_skills

    @cached_property
    def _codes_by_id(self):
        from learning.models import Skill

        return dict(Skill.objects.filter(code__isnull=False).values_list("id", "code"))

    @cached_property
    def prerequisites(self):
        from learning.models import SkillPrerequisite

        out = {}
        rows = SkillPrerequisite.objects.filter(skill__code__isnull=False, prerequisite__code__isnull=False)
        for skill, pre, strength in rows.values_list("skill__code", "prerequisite__code", "strength").order_by("id"):
            out.setdefault(skill, []).append(Prerequisite(skill, pre, strength))
        return out

    @cached_property
    def _secondaries(self):
        """{question id: (code, ...)} for every question with secondary course-map skills."""
        from learning.models import Question

        out = {}
        through = Question.secondary_skills.through.objects.filter(skill__code__isnull=False)
        for qid, code in through.values_list("question_id", "skill__code").order_by("question_id", "skill__code"):
            out.setdefault(qid, []).append(code)
        return {k: tuple(v) for k, v in out.items()}

    @cached_property
    def _known_questions(self):
        from learning.models import Question

        return set(Question.all_objects.values_list("id", flat=True))

    def _secondary_for(self, question):
        """From a `prefetch_related("secondary_skills")` if the caller did one, else the bulk map loaded with the
        provider, else (a question newer than the cache) one query."""
        prefetched = getattr(question, "_prefetched_objects_cache", {}).get("secondary_skills")
        if prefetched is not None:
            return tuple(sorted(s.code for s in prefetched if s.code))
        if question.pk in self._known_questions:
            return self._secondaries.get(question.pk, ())
        return tuple(sorted(question.secondary_skills.filter(code__isnull=False).values_list("code", flat=True)))

    @cached_property
    def game_skills(self):
        return FixtureProvider().game_skills

    @cached_property
    def interactives(self):
        return FixtureProvider().interactives  # no table for interactives.csv

    def question_tags(self, question):
        sid = question.map_skill_id
        if sid in self._codes_by_id:
            primary = self._codes_by_id[sid]
        elif sid:  # a skill added after this provider loaded: one query, then remembered (a miss as None)
            primary = type(question).map_skill.field.related_model.objects.filter(
                pk=sid).values_list("code", flat=True).first()
            self._codes_by_id[sid] = primary
        else:
            primary = None
        if not primary:
            return None
        return QuestionTags(
            primary=primary,
            secondary=tuple(s for s in self._secondary_for(question) if s != primary)[:2],
            difficulty=_DIFFICULTY.get(question.difficulty, 3),
            choices=_choices(question),
            trap_codes=dict(question.distractors or {}),
            desmos_able=question.desmos_able,
            est_seconds=question.est_seconds or None,
            test_format=question.test_format or question_exam(question),
        )


CACHE_SECONDS = 300  # web workers re-read the course map this often, so an import shows up without a restart
_cached = {"provider": None, "at": 0.0}
_request = threading.local()
_rebuild_lock = threading.Lock()


def provider():
    """SOURCE "db": K0's tables once the course map is loaded there, else the fixtures (tests, fresh
    databases, branches without K0). SOURCE "fixtures": always the fixtures. Cached per process for
    CACHE_SECONDS: the importers run in their own process and can't clear a web worker's cache."""
    pinned = getattr(_request, "provider", None)
    if pinned is not None:
        return pinned
    current = _cached["provider"]
    if current is None or time.monotonic() - _cached["at"] > CACHE_SECONDS:
        with _rebuild_lock:  # one thread rebuilds; the others wait and reuse its result
            if _cached["provider"] is None or time.monotonic() - _cached["at"] > CACHE_SECONDS:
                chosen = DatabaseProvider() if SOURCE == "db" and DatabaseProvider.available() else FixtureProvider()
                chosen.load()  # every table read here, inside the lock, before any thread can see it
                _cached["provider"], _cached["at"] = chosen, time.monotonic()
            current = _cached["provider"]
    if getattr(_request, "active", False):
        _request.provider = current  # the rest of this request reads the same snapshot
    return current


def start_request(**kwargs):
    """request_started: pin the provider the request first reads, so a cache refresh mid-request can't mix two."""
    _request.active, _request.provider, _request.seeds = True, None, None


def end_request(**kwargs):
    _request.active, _request.provider, _request.seeds = False, None, None


def clear_cache():
    """Drop cached content (tests, or after a content import in this process)."""
    _cached["provider"] = None
    _request.provider = None


# ---------- The interface the rest of `knowledge` uses ----------


def skills():
    """{code: SkillInfo} for every course-map skill."""
    return provider().skills


def skill(code):
    return provider().skills.get(code)


def is_skill(code):
    return isinstance(code, str) and code in provider().skills


def skills_for_test(test):
    """Skills on one test's course: its own skills plus every BOTH skill."""
    return [s for s in provider().skills.values() if s.on_test(test)]


def prerequisites(code):
    """Every prerequisite edge of a skill (hard and soft)."""
    return list(provider().prerequisites.get(code, []))


def hard_prerequisites(code):
    return [p.prerequisite for p in provider().prerequisites.get(code, []) if p.strength == HARD]


def question_tags(question):
    """QuestionTags for a learning.Question, or None if it has no course-map skill yet."""
    return provider().question_tags(question)


def est_seconds(tags, test, section):
    """Expected seconds for a question: its `est_seconds` tag, else the section's official pace, else None."""
    if tags is not None and tags.est_seconds:
        return tags.est_seconds
    return DEFAULT_SECONDS.get((test, section))


def ready_interactives(code, kind=None, placement="practice", test=None):
    """Interactives that can be assigned for a skill: status `ready` (they report per-skill results), mapped to
    the skill, with the placement, and (given `test`) built for that exam or BOTH. `needs_wiring` and planned
    ones are never returned."""
    return [i for i in provider().interactives if i["status"] == "ready" and code in i["skills"]
            and (kind is None or i["kind"] == kind) and placement in i["placements"]
            and (test is None or exam_matches(i.get("test"), test))]


def exam_matches(exam, test):
    """True when content tagged `exam` ("act"/"ACT"/"BOTH"/empty) can be served on `test` ("ACT"/"SAT")."""
    return (exam or "").upper() in ("", "BOTH", test)


def legacy_skills(code):
    """Old learning.Skill slugs that map to a course-map skill (skill-crosswalk.csv; K0: Skill.map_skill)."""
    return list(provider().legacy_skills.get(code, []))


def game_skills(game):
    """The skills a game is mapped to, or None if the map doesn't list the game yet (any course-map skill is
    accepted until then)."""
    return provider().game_skills.get(game)
