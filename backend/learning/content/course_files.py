"""Course content as data files: one JSON file per lesson, with the lesson's own question bank.

    learning/content/course/<exam>/<course>/<unit>/<lesson-slug>.json
        exam   = sat | act                    (Section.exam)
        course = a section slug, e.g. sat-math
        unit   = a domain slug, e.g. sat-algebra

The folder names must match where the lesson's chapter skill lives in catalog.SECTIONS. `load_content`
upserts these by slug like the Python content; `manage.py validate_course` checks them without touching
the database. Shapes are documented in docs/course-system.md.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace

from learning import graders
from learning.blocks import Context, validate_steps

COURSE_DIR = Path(__file__).resolve().parent / "course"
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DIFFICULTIES = ("easy", "medium", "hard")
LESSON_FIELDS = {"slug", "title", "minutes", "chapter", "skills", "steps", "questions"}
QUESTION_FIELDS = {
    "slug", "kind", "skill", "difficulty", "prompt", "passage", "table", "choices", "answer", "spr_answers",
    "data", "key", "explanation", "feedback", "distractors", "tags",
}


def trap_codes():
    """Every trap code in the vendored diagnostic files (the shared list), without the database."""
    here = Path(__file__).resolve().parent
    codes = set()
    for f in (here / "act" / "diagnostic" / "act_diagnostic_dx1.json", here / "sat" / "diagnostic" / "sat_diagnostic_dx1.json", here / "trap_codes.json"):
        if f.exists():
            codes |= set(json.loads(f.read_text(encoding="utf-8")).get("trap_codes") or {})
    return codes


def extra_trap_codes():
    """{code: description} for the codes in trap_codes.json (the ones the diagnostics don't ship)."""
    f = Path(__file__).resolve().parent / "trap_codes.json"
    return json.loads(f.read_text(encoding="utf-8")).get("trap_codes") or {} if f.exists() else {}


def lesson_files(root=COURSE_DIR):
    return sorted(root.glob("*/*/*/*.json")) if root.is_dir() else []


def skill_places():
    """skill slug -> (exam, section slug, domain slug), straight from the catalog (no database needed)."""
    from learning.content.catalog import SECTIONS

    return {k[0]: (exam, s_slug, d[0]) for exam, s_slug, *_, domains in SECTIONS for d in domains for k in d[4]}


def question_ns(q):
    """A question dict as the attributes graders expect."""
    kind = q.get("kind") or ("spr" if q.get("spr_answers") else "mcq")
    return SimpleNamespace(kind=kind, choices=q.get("choices") or [], answer=q.get("answer", 0),
                           spr_answers=q.get("spr_answers"), data=q.get("data") or {}, key=q.get("key") or {}, pk=q.get("slug"))


def read(path):
    """(lesson dict, problems). Problems are about the file itself: unreadable JSON or the wrong top-level shape."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, [f"can't read: {e}"]
    if not isinstance(data, dict):
        return None, ["the file must hold one lesson object."]
    return data, []


def validate_question(q, places, trap_codes=None):
    errs = []
    if not isinstance(q, dict):
        return ["is not an object."]
    for f in sorted(set(q) - QUESTION_FIELDS):
        errs.append(f"unknown field {f!r}.")
    if not SLUG.match(str(q.get("slug") or "")):
        errs.append("needs a lowercase-hyphen slug.")
    if q.get("skill") not in places:
        errs.append(f"skill {q.get('skill')!r} isn't in the catalog.")
    if q.get("difficulty") not in DIFFICULTIES:
        errs.append("difficulty must be easy, medium or hard.")
    for f in ("prompt", "explanation"):
        if not str(q.get(f) or "").strip():
            errs.append(f"{f} is empty.")
    errs += graders.validate(question_ns(q))
    trap = (q.get("key") or {}).get("trap") if isinstance(q.get("key"), dict) else None
    if trap is not None and question_ns(q).kind in ("mcq", "spr"):
        errs.append("key.trap is for structured kinds; multiple choice uses distractors.")
    if trap_codes is not None:
        for tag in [*(q.get("distractors") or {}).values(), *([trap] if trap is not None else [])]:
            if tag not in trap_codes:
                errs.append(f"unknown trap code {tag!r}.")
    return errs


def validate_lesson(path, lesson, places, known_questions, trap_codes=None, root=COURSE_DIR):
    """Problems with one lesson file. `known_questions` is every question slug a check may point at."""
    errs = []
    for f in sorted(set(lesson) - LESSON_FIELDS):
        errs.append(f"unknown field {f!r}.")
    slug = str(lesson.get("slug") or "")
    if not SLUG.match(slug):
        errs.append("lesson needs a lowercase-hyphen slug.")
    elif path.stem != slug:
        errs.append(f"file name should be {slug}.json.")
    if not str(lesson.get("title") or "").strip():
        errs.append("lesson has no title.")
    if not isinstance(lesson.get("minutes"), int) or not 1 <= lesson["minutes"] <= 60:
        errs.append("minutes must be a whole number from 1 to 60.")
    chapter = lesson.get("chapter")
    if chapter not in places:
        errs.append(f"chapter {chapter!r} isn't a catalog skill.")
    else:
        try:
            exam, course, unit = path.relative_to(root).parts[:3]
        except ValueError:
            exam = course = unit = None
        if (exam, course, unit) != places[chapter]:
            errs.append(f"belongs in course/{'/'.join(places[chapter])}/ (its chapter's exam, course and unit).")
    skills = lesson.get("skills")
    if not isinstance(skills, list) or not skills:
        errs.append("tag at least one skill.")
    else:
        errs += [f"skill {s!r} isn't in the catalog." for s in skills if s not in places]
    steps = lesson.get("steps")
    if not isinstance(steps, list) or not steps:
        errs.append("add at least one step.")
    else:
        from learning.content.flashcards import DECKS

        decks = {d["slug"] for d in DECKS}
        errs += validate_steps(steps, Context(
            lambda s: s in known_questions,
            trap_exists=(lambda c: c in trap_codes) if trap_codes is not None else (lambda c: isinstance(c, str) and bool(c)),
            deck_exists=lambda d: d in decks,
            skill_exists=lambda k: k in places))
    for i, q in enumerate(lesson.get("questions") or [], 1):
        errs += [f"question {q.get('slug') if isinstance(q, dict) else i}: {p}" for p in validate_question(q, places, trap_codes)]
    return errs


def load_all(root=None, extra_question_slugs=(), trap_codes=None):
    """Read and check every lesson file. Returns (lessons, {path: [problems]}). Nothing touches the database."""
    root = root or COURSE_DIR
    places = skill_places()
    found, problems = [], {}
    for path in lesson_files(root):
        lesson, errs = read(path)
        if lesson is None:
            problems[path] = errs
        else:
            found.append((path, lesson))
    own = {}
    for path, lesson in found:
        for q in lesson.get("questions") or []:
            if isinstance(q, dict) and q.get("slug"):
                if q["slug"] in own or q["slug"] in extra_question_slugs:
                    problems.setdefault(path, []).append(f"question slug {q['slug']!r} is used more than once.")
                own[q["slug"]] = path
    known = set(own) | set(extra_question_slugs)
    lesson_slugs = {}
    for path, lesson in found:
        errs = validate_lesson(path, lesson, places, known, trap_codes, root)
        if lesson.get("slug") in lesson_slugs:
            errs.append(f"lesson slug {lesson['slug']!r} is also used by {lesson_slugs[lesson['slug']].name}.")
        lesson_slugs[lesson.get("slug")] = path
        if errs:
            problems.setdefault(path, []).extend(errs)
    return [lesson for _, lesson in found], problems


def question_defaults(q, skill, order):
    """Question model fields for a course-file question."""
    ns = question_ns(q)
    return {
        "skill": skill, "kind": ns.kind, "difficulty": q["difficulty"], "passage": q.get("passage", ""),
        "table": q.get("table"), "prompt": q["prompt"], "choices": q.get("choices") or [],
        "answer": q.get("answer", 0), "spr_answers": q.get("spr_answers") or None, "data": q.get("data") or {},
        "key": q.get("key") or {}, "explanation": q["explanation"], "choice_feedback": q.get("feedback"),
        "distractors": q.get("distractors") or {}, "tags": q.get("tags") or [], "diagnostic": False, "order": order,
    }
