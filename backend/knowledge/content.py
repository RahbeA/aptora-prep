"""The knowledge model's only door into course content: skills, prerequisites, question tags, game mappings.

Everything else in `knowledge` calls the functions at the bottom of this file and never reads `learning`
content tables or the course-map CSVs directly. That keeps the switch to Lane 2's K0 tables to one place.

Today (`SOURCE = "fixtures"`) skills and prerequisites come from copies of the real course-map CSVs in
`knowledge/fixtures/` (the `content/` folder is not in the Docker image). `manage.py sync_knowledge_fixtures`
refreshes them and a test fails if they drift. Question tags join `question-skill-map.csv` (by question slug)
with the fields `learning.Question` already has.

After K0 merges, `DatabaseProvider` reads the K0 tables and `SOURCE` flips to "db". Skill codes are the
course-map `skill_id` strings in both cases, so no stored knowledge row changes. See docs/knowledge-model.md.
"""
import csv
from dataclasses import dataclass, field
from functools import cached_property, lru_cache
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"
FIXTURE_FILES = ("course-map.csv", "prerequisites.csv", "question-skill-map.csv")
OPTIONAL_FIXTURE_FILES = ("interactives.csv",)  # Lane 5's games/simulators map; used once it exists

SOURCE = "fixtures"  # "db" once K0's tables are loaded (import_course_map + apply_skill_crosswalk)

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
    is_whole_test: bool | None = None  # None: derived from the unit ID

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


class FixtureProvider:
    """Reads the course-map CSV copies in knowledge/fixtures/. Each file is parsed once per provider."""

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
                                     is_whole_test=r["unit_id"] in WHOLE_TEST_UNITS)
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
        info = self.skills.get(primary)
        typed = question.kind != "mcq" or not question.choices
        return QuestionTags(
            primary=primary,
            secondary=secondary,
            difficulty=_DIFFICULTY.get(question.difficulty, 3),
            choices=0 if typed else len(question.choices),
            trap_codes=dict(question.distractors or {}),
            desmos_able=None,  # K0 adds Question.desmos_able
            est_seconds=None,  # K0 adds Question.est_seconds
            test_format=question_exam(question),
        )


class DatabaseProvider:
    """Reads Lane 2's K0 tables. Written in the follow-up PR once K0's field names are merged; the fields it
    needs are listed in docs/knowledge-model.md ("What K0 must provide"). Same attributes as FixtureProvider."""

    def __getattr__(self, name):
        raise NotImplementedError("knowledge: the K0 database provider lands after K0 merges; keep SOURCE = 'fixtures'.")


@lru_cache(maxsize=1)
def provider():
    return DatabaseProvider() if SOURCE == "db" else FixtureProvider()


def clear_cache():
    """Drop cached content (tests, or after a content import)."""
    provider.cache_clear()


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


def game_skills(game):
    """The skills a game is mapped to, or None if the map doesn't list the game yet (any course-map skill is
    accepted until then)."""
    return provider().game_skills.get(game)
