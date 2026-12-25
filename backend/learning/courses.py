"""Course, unit, chapter, lesson and skill-map payloads, and what to study next.

In the app a Section is a course, a Domain is a unit, and chapters hold skills and lessons.
"""
import logging
import time

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from . import mastery
from .mastery import LEVEL_NAMES, Learner
from .models import Answer, Attempt, Chapter, Domain, Exam, Lesson, LessonProgress, Question, Section, Skill, UnitPlacement

logger = logging.getLogger(__name__)

UNAVAILABLE_TEXT = "This question isn't available right now. Carry on with the lesson."
UNAVAILABLE_LOG_EVERY = 3600  # seconds
_LOGGED = {}  # (lesson slug, step indexes) -> when it was last logged


def unavailable_checks(lesson):
    """Indexes of check steps whose question students can't see (archived or missing). Every publish path refuses
    these; this is the last line, so one slip can't break the lesson: the step shows a short note, isn't graded and
    doesn't gate completion. Logged as an error so ops sees it."""
    refs = {i: s.get("question") for i, s in enumerate(lesson.steps or [])
            if isinstance(s, dict) and s.get("kind") == "check"}
    live = set(Question.objects.filter(slug__in=[r for r in refs.values() if r]).values_list("slug", flat=True))
    bad = {i for i, slug in refs.items() if slug not in live}
    key = (lesson.slug, tuple(sorted(bad)))
    if bad and time.monotonic() - _LOGGED.get(key, -UNAVAILABLE_LOG_EVERY) >= UNAVAILABLE_LOG_EVERY:
        _LOGGED[key] = time.monotonic()  # once per lesson (and set of steps) per hour per process, not per request
        logger.error("Lesson %s: check step(s) %s name a question students can't see (%s). Fix the lesson in ops.",
                     lesson.slug, sorted(bad), ", ".join(str(refs[i]) for i in sorted(bad)))
    return bad

LESSON_XP = 20
MAX_NOTES = 5000


def exam_label(exam):
    return dict(Exam.choices).get(exam, exam.upper())


def course_title(section):
    return section.title or f"{exam_label(section.exam)} {section.name}"


def course_units(sections, prefetch=("chapters__skills", "chapters__lessons")):
    """The units each course shows, in order: {section.id: [(n, unit), ...]}, n being the unit's number there.

    Course-map units come first, in UnitPlacement.order, once they have a published lesson (drafts and archived
    lessons don't count: the default manager skips them). When a course has any, its legacy units follow only if
    a student can still open a lesson in them and they aren't a copy of a unit already shown (same name, or every
    skill crosswalked into one). A course with no published course-map lesson shows its legacy units as before.
    A handful of queries however many units there are."""
    sections = list(sections)
    out = {s.id: [] for s in sections}
    exams = {s.id: s.exam for s in sections}
    placements = (UnitPlacement.objects.filter(section__in=sections, unit__id__in=Lesson.objects.values("chapter__domain_id"))
                  .select_related("unit").prefetch_related(*[f"unit__{p}" for p in prefetch]).order_by("order", "id"))
    mapped = {s.id: [] for s in sections}
    for p in placements:
        if p.test.lower() == exams[p.section_id]:
            mapped[p.section_id].append(p.unit)
    legacy = {s.id: [] for s in sections}
    for d in Domain.objects.filter(section__in=sections).select_related("section").prefetch_related(*prefetch).order_by("order", "id"):
        legacy[d.section_id].append(d)
    shown_ids = {u.id for units in mapped.values() for u in units}
    # Legacy units with a skill that isn't crosswalked into a course-map unit on show: they still teach something.
    own = set(Skill.objects.filter(domain__section__in=sections).exclude(map_skill__domain__in=shown_ids)
              .values_list("domain_id", flat=True)) if shown_ids else set()
    open_ids = set(Lesson.objects.filter(chapter__domain__section__in=sections)
                   .values_list("chapter__domain_id", flat=True)) if shown_ids else set()
    for s in sections:
        if not mapped[s.id]:
            out[s.id] = [(d.order + 1, d) for d in legacy[s.id]]
            continue
        names = {u.name.casefold() for u in mapped[s.id]}
        extra = [d for d in legacy[s.id] if d.id in own and d.id in open_ids and d.name.casefold() not in names]
        out[s.id] = [(i + 1, u) for i, u in enumerate(mapped[s.id] + extra)]
    return out


def unit_place(domain, user=None, course=None):
    """(section, n): the course a unit's pages link back to, and its number there. A legacy unit has its own
    section. A course-map unit sits in the course named by `course` (a Section slug, e.g. from the URL) when it
    is placed there, else in the student's primary exam's course, else its first placement. (None, n) when it
    isn't placed in any course."""
    section = domain.section
    if section is None:
        placed = [p.section for p in domain.placements.select_related("section").order_by("id")
                  if p.section is not None and p.test.lower() == p.section.exam]
        if placed:
            section = next((x for x in placed if x.slug == course), None)
            if section is None and user is not None:
                from .services import get_profile

                exam = get_profile(user).primary_exam
                section = next((x for x in placed if x.exam == exam), None)
            section = section or placed[0]
    if section is None:
        return None, domain.order + 1
    n = next((n for n, u in course_units([section], prefetch=())[section.id] if u.id == domain.id), domain.order + 1)
    return section, n


def ordered_chapters(sections):
    """Every chapter of these courses in the order a student meets them. Each carries `course` (its Section
    here) and `unit_n` (its unit's number in that course), since a course-map unit has no section of its own."""
    sections = sorted(sections, key=lambda s: (s.order, s.id))
    units = course_units(sections)
    out = []
    for s in sections:
        for n, d in units[s.id]:
            for ch in d.chapters.all():
                ch.course, ch.unit_n = s, n
                out.append(ch)
    return out


def chapter_number(ch, unit_n=None):
    """"unit.chapter", e.g. "3.1". A legacy unit's chapters are stored from order 0, so it's order + 1 as always.
    A course-map unit's are stored from 1 (and may skip): there it's the chapter's place among the unit's chapters,
    so every unit starts at .1."""
    n = unit_n or getattr(ch, "unit_n", None) or ch.domain.order + 1
    if ch.domain.section_id is not None:
        return f"{n}.{ch.order + 1}"
    before = sum(1 for c in ch.domain.chapters.all() if (c.order, c.id) < (ch.order, ch.id))
    return f"{n}.{before + 1}"


def latest_diagnostic(user, exam):
    return Attempt.objects.filter(user=user, kind=Attempt.Kind.DIAGNOSTIC, exam=exam, status=Attempt.Status.SUBMITTED).first()


# ---------- What to study next ----------


def _chapter_level(learner, ch):
    skills = list(ch.skills.all())
    return min((learner.level(s.id) for s in skills), default=0)


def _chapter_locked(learner, ch):
    skills = list(ch.skills.all())
    return bool(skills) and all(learner.locked(s.id) for s in skills)


# Courses that are "coming soon" (ACT Science, until Rahbe confirms Kentucky's state ACT includes it). Their
# lessons stay open from the course page, but they're never the up-next lesson, here or in the recommender.
COMING_SOON_SECTIONS = frozenset({"act-science"})
COMING_SOON_DECKS = frozenset({"science"})  # flashcard decks of coming-soon courses: only shown when opened by name


def live_sections(sections):
    """`sections` without the coming-soon courses, unless those are all that was asked for (a coming-soon
    course's own page or practice still works)."""
    sections = list(sections)
    if any(s.slug not in COMING_SOON_SECTIONS for s in sections):
        return [s for s in sections if s.slug not in COMING_SOON_SECTIONS]
    return sections


def up_next(user, sections, learner=None, weak_slugs=()):
    """The lesson to do next in these courses: one already started, else a weak skill from the diagnostic,
    else the first unlocked chapter the student isn't yet Familiar with. Returns (lesson, resume) or (None, False).
    Across courses, coming-soon ones (COMING_SOON_SECTIONS) are never picked; a coming-soon course's own page
    (asked for on its own) still gets its next lesson."""
    chapters = ordered_chapters(live_sections(sections))
    learner = learner or Learner(user)
    lesson_ids = {l.id for ch in chapters for l in ch.lessons.all()}
    started = (
        LessonProgress.objects.filter(user=user, lesson_id__in=lesson_ids, completed_at__isnull=True)
        .select_related("lesson").order_by("-updated_at").first()
    )
    if started:
        started.lesson.chapter = next(ch for ch in chapters if ch.id == started.lesson.chapter_id)  # carries course, unit_n
        return started.lesson, True

    def open_lesson(ch):
        if _chapter_locked(learner, ch):
            return None
        return next((l for l in ch.lessons.all() if learner.lesson_state(l) != "done"), None)

    by_skill = {s.slug: ch for ch in chapters for s in ch.skills.all()}
    for slug in weak_slugs:
        ch = by_skill.get(slug)
        lesson = ch and open_lesson(ch)
        if lesson:
            return lesson, False
    for ch in chapters:
        if _chapter_level(learner, ch) == 0:
            lesson = open_lesson(ch)
            if lesson:
                return lesson, False
    for ch in chapters:
        lesson = open_lesson(ch)
        if lesson:
            return lesson, False
    return None, False


def weak_slugs(user, exam):
    dx = latest_diagnostic(user, exam)
    return [n["slug"] for n in (dx.results.get("needs_work") or [])] if dx else []


def next_payload(user, lesson, resume, learner):
    ch = lesson.chapter
    section, unit_n = getattr(ch, "course", None), getattr(ch, "unit_n", None)
    if section is None:
        section, unit_n = unit_place(ch.domain, user)
    info = _course_info(section, ch.domain)
    p = learner.progress.get(lesson.id)
    steps = len(lesson.steps)
    skill = ch.skills.first()
    left = lesson.minutes if not p else max(1, round(lesson.minutes * (1 - p.step / max(1, steps))))
    return {
        "lesson": lesson.slug, "title": lesson.title, "minutes": lesson.minutes, "minutes_left": left, "resume": resume,
        "step": p.step if p else 0, "steps": steps,
        "chapter": ch.slug, "chapter_name": ch.name, "chapter_n": chapter_number(ch, unit_n),
        "unit": ch.domain.slug, "unit_name": ch.domain.name, "unit_n": unit_n,
        "course": info["slug"], "course_title": info["title"], "exam_label": info["exam_label"],
        "skill": skill.name if skill else ch.name, "objective": ch.objective,
    }


# ---------- Courses ----------


def course_pct(learner, skill_ids):
    if not skill_ids:
        return 0
    return round(100 * sum(learner.level(s) for s in skill_ids) / (3 * len(skill_ids)))


def courses_index(user, profile):
    learner = Learner(user)
    sections = list(Section.objects.all())
    units = course_units(sections, prefetch=("skills",))
    primary = profile.primary_exam
    other = Exam.ACT if primary == Exam.SAT else Exam.SAT
    both = profile.exam == "both"
    out = []
    for exam in (primary, other):
        for s in [s for s in sections if s.exam == exam]:
            ids = [k.id for _, d in units[s.id] for k in d.skills.all()]
            out.append({"slug": s.slug, "title": course_title(s), "exam": s.exam, "exam_label": exam_label(s.exam),
                        "icon": s.icon, "pct": course_pct(learner, ids), "primary": exam == primary})
    # Default to the course holding the student's next lesson.
    lesson, _ = up_next(user, [s for s in sections if s.exam == primary], learner, weak_slugs(user, primary))
    default = (lesson.chapter.course.slug if lesson else "") or next(c["slug"] for c in out)
    return {"courses": out, "default": default, "primary_exam": primary,
            "groups": {primary: f"{exam_label(primary)} · {'your exams' if both else 'primary exam'}",
                       other: f"{exam_label(other)} · {'your exams' if both else 'exploring'}"}}


def _chapter_row(learner, ch, current_lesson):
    skills = list(ch.skills.all())
    lessons = list(ch.lessons.all())
    states = [learner.lesson_state(l) for l in lessons]
    done = states.count("done")
    level = min((learner.level(s.id) for s in skills), default=0)
    locked = _chapter_locked(learner, ch)
    is_current = bool(current_lesson and current_lesson.chapter_id == ch.id)
    if is_current:
        status = "current"
    elif skills and all(learner.level(s.id) == 3 for s in skills):
        status = "mastered"
    elif locked:
        status = "locked"
    elif level >= 1 or done or "in_progress" in states:
        status = "in_progress"
    else:
        status = "not_started"
    resume = next((l for l, st in zip(lessons, states) if st == "in_progress"), None)
    target = (current_lesson if is_current else None) or resume or next((l for l, st in zip(lessons, states) if st != "done"), None)
    mastered_on = [learner.mastered_on.get(s.id) for s in skills]
    return {
        "slug": ch.slug, "n": chapter_number(ch), "name": ch.name, "objective": ch.objective, "status": status,
        "level": level, "locked": locked, "lessons": len(lessons), "lessons_done": done,
        "lesson_index": (lessons.index(target) + 1) if target else None,
        "target": target.slug if target else None, "target_started": bool(target and learner.lesson_state(target) == "in_progress"),
        "skills": len(skills), "skills_mastered": sum(1 for s in skills if learner.level(s.id) == 3),
        "mastered_on": max(mastered_on).isoformat() if mastered_on and all(mastered_on) else None,
        "pct": course_pct(learner, [s.id for s in skills]),
    }


def _diagnostic_ref(user, section):
    dx = latest_diagnostic(user, section.exam)
    if not dx:
        return None
    raw = dx.results.get("sections") or []
    if isinstance(raw, dict):  # ACT-DX1 format: {"english": {...}, "math": {...}}
        sec = raw.get(section.slug.removeprefix("act-"))
    else:  # SAT diagnostic format: [{"name": ..., ...}]
        sec = next((s for s in raw if s.get("name") == section.name), None)
    sec = sec or {}
    # SAT sections carry "score" and per-domain counts; ACT-DX1 sections carry "estimate" (or only a
    # "band" for Science) and no domain breakdown.
    return {"id": dx.id, "date": timezone.localtime(dx.submitted_at).date().isoformat(), "score": sec.get("score", sec.get("estimate")),
            "domains": {d["name"]: [d["correct"], d["total"]] for d in sec.get("domains", [])}}


def course_payload(user, section):
    learner = Learner(user)
    lesson, resume = up_next(user, [section], learner, weak_slugs(user, section.exam))
    units = []
    all_skills = []
    lessons_total = lessons_done = minutes_left = 0
    for n, d in course_units([section])[section.id]:
        for ch in d.chapters.all():
            ch.unit_n = n
        rows = [_chapter_row(learner, ch, lesson) for ch in d.chapters.all()]
        skill_ids = [s.id for ch in d.chapters.all() for s in ch.skills.all()]
        all_skills += skill_ids
        for ch in d.chapters.all():
            for l in ch.lessons.all():
                lessons_total += 1
                if learner.lesson_state(l) == "done":
                    lessons_done += 1
                else:
                    minutes_left += l.minutes
        units.append({"slug": d.slug, "n": n, "name": d.name, "weight": d.weight, "description": d.description,
                      "pct": course_pct(learner, skill_ids), "current": any(r["status"] == "current" for r in rows),
                      "chapters": rows})
    levels = [learner.level(s) for s in all_skills]
    return {
        "slug": section.slug, "title": course_title(section), "exam": section.exam, "exam_label": exam_label(section.exam),
        "icon": section.icon, "description": section.description, "pct": course_pct(learner, all_skills),
        "counts": {"skills": len(levels), "mastered": levels.count(3), "in_progress": sum(1 for l in levels if 0 < l < 3),
                   "not_started": levels.count(0)},
        "mastered_pct": round(100 * levels.count(3) / max(1, len(levels))),
        "learning_pct": round(100 * sum(1 for l in levels if 0 < l < 3) / max(1, len(levels))),
        "chapters": sum(len(u["chapters"]) for u in units),
        "chapters_mastered": sum(1 for u in units for c in u["chapters"] if c["status"] == "mastered"),
        "lessons_total": lessons_total, "lessons_done": lessons_done, "minutes_left": minutes_left,
        "units": units,
        "next": next_payload(user, lesson, resume, learner) if lesson else None,
        "diagnostic": _diagnostic_ref(user, section),
    }


def unit_payload(user, domain, course=None):
    learner = Learner(user)
    section = domain.section
    place, n = unit_place(domain, user, course)
    chapters = list(domain.chapters.prefetch_related("skills", "lessons"))
    for ch in chapters:
        ch.unit_n = n
    if section is not None:
        lesson, _ = up_next(user, [section], learner, weak_slugs(user, section.exam))
    else:  # a course-map unit: the first lesson in it the student hasn't finished and can open (none if all locked)
        lesson = next((l for ch in chapters if not _chapter_locked(learner, ch)
                       for l in ch.lessons.all() if learner.lesson_state(l) != "done"), None)
    rows = [_chapter_row(learner, ch, lesson) for ch in chapters]
    skills = [s for ch in chapters for s in ch.skills.all()]
    ids = {s.id for s in skills}
    outside = skills_with_pages().filter(id__in={p for s in skills for p in learner.prereqs.get(s.id, [])} - ids).select_related("domain__section")
    lessons = [l for ch in chapters for l in ch.lessons.all()]
    dx = _diagnostic_ref(user, section) if section is not None else None
    levels = [learner.level(s.id) for s in skills]
    return {
        "course": _course_ref(place, domain, exam=True),
        "slug": domain.slug, "code": domain.code, "n": n, "name": domain.name, "weight": domain.weight, "description": domain.description,
        "pct": course_pct(learner, list(ids)),
        "mastered_pct": round(100 * levels.count(3) / max(1, len(levels))),
        "learning_pct": round(100 * sum(1 for l in levels if 0 < l < 3) / max(1, len(levels))),
        "skills": len(skills), "skills_mastered": levels.count(3),
        "lessons_total": len(lessons), "lessons_done": sum(1 for l in lessons if learner.lesson_state(l) == "done"),
        "chapters": rows,
        "objectives": [{"text": ch.objective, "level": r["level"]} for ch, r in zip(chapters, rows)],
        "prerequisites": [{"slug": s.slug, "name": s.name, "course": course_info(s.domain)["title"], "level": learner.level(s.id)} for s in outside],
        "diagnostic": {"id": dx["id"], "date": dx["date"], "result": dx["domains"].get(domain.name)} if dx and dx["domains"].get(domain.name) else None,
    }


def course_info(domain):
    """The course a unit (and so its chapters, lessons, skills and questions) belongs to. A course-map unit has
    no legacy section yet, so it's named from the map's test and section codes, with no course page to link to
    (slug ""). Use this instead of reaching through domain.section, which is None for course-map units."""
    return _course_info(domain.section, domain)


def _course_info(section, domain):
    """course_info for a unit shown in `section` (unit_place), or by the map's codes when section is None."""
    if section is not None:
        return {"slug": section.slug, "title": course_title(section), "exam": section.exam,
                "exam_label": exam_label(section.exam), "name": section.name, "order": section.order,
                "math": section.slug.endswith("math")}
    test = {"BOTH": "SAT and ACT"}.get(domain.test, domain.test)
    name = domain.get_section_code_display() if domain.section_code else ""
    return {"slug": "", "title": f"{test} {name}".strip(), "exam": domain.test, "exam_label": test, "name": name,
            "order": 99, "math": domain.section_code == "MATH"}


def units_with_pages():
    """Units a student can open: every legacy unit, and a course-map unit once it has a published lesson."""
    live = Lesson.objects.values("chapter__domain_id")
    return Domain.objects.filter(Q(section__isnull=False) | Q(id__in=live))


def skills_with_pages():
    """Skills a student can open: every legacy skill, and a course-map skill once a published lesson teaches it."""
    live = Lesson.objects.values("skills")
    return Skill.objects.filter(Q(domain__section__isnull=False) | Q(id__in=live))


def _page_ids(ids):
    """The ids among these that a student can open (see skills_with_pages)."""
    return set(skills_with_pages().filter(id__in=ids).values_list("id", flat=True)) if ids else set()


def _course_ref(section, domain, exam=False):
    """The {slug, title} (and exam_label) a payload links its course with."""
    info = _course_info(section, domain)
    keys = ("slug", "title", "exam_label") if exam else ("slug", "title")
    return {k: info[k] for k in keys}


def chapter_payload(user, chapter, course=None):
    learner = Learner(user)
    domain = chapter.domain
    section, unit_n = unit_place(domain, user, course)
    skills = list(chapter.skills.all())
    lessons = list(chapter.lessons.all())
    blocking = sorted({p for s in skills for p in learner.blocking(s.id)})
    pages = _page_ids({x for s in skills for x in learner.prereqs.get(s.id, []) + learner.unlocks.get(s.id, [])})
    prereqs = sorted({p for s in skills for p in learner.prereqs.get(s.id, [])} & pages)
    unlocks = sorted({u for s in skills for u in learner.unlocks.get(s.id, [])} & pages)
    names = dict(Skill.objects.filter(id__in=set(prereqs) | set(unlocks)).values_list("id", "name"))
    slugs = dict(Skill.objects.filter(id__in=set(prereqs) | set(unlocks)).values_list("id", "slug"))
    lesson_rows = []
    for l in lessons:
        p = learner.progress.get(l.id)
        lesson_rows.append({"slug": l.slug, "title": l.title, "minutes": l.minutes, "status": learner.lesson_state(l),
                            "step": p.step if p else 0, "steps": len(l.steps), "bookmarked": bool(p and p.bookmarked)})
    siblings = list(domain.chapters.order_by("order").values_list("slug", "name"))
    idx = [s for s, _ in siblings].index(chapter.slug)
    return {
        "course": _course_ref(section, domain, exam=True),
        "unit": {"slug": domain.slug, "n": unit_n, "name": domain.name},
        "slug": chapter.slug, "n": chapter_number(chapter, unit_n), "name": chapter.name, "objective": chapter.objective,
        "description": skills[0].description if skills else "",
        "objectives": [o for s in skills for o in s.objectives],
        "locked": _chapter_locked(learner, chapter),
        "level": min((learner.level(s.id) for s in skills), default=0),
        "pct": course_pct(learner, [s.id for s in skills]),
        "lessons": lesson_rows,
        "skills": [{"slug": s.slug, "name": s.name, "level": learner.level(s.id), "status": learner.status(s.id)} for s in skills],
        "prerequisites": [{"slug": slugs[p], "name": names[p], "level": learner.level(p), "blocking": p in blocking} for p in prereqs],
        "unlocks": [{"slug": slugs[u], "name": names[u]} for u in unlocks],
        "prev": {"slug": siblings[idx - 1][0], "name": siblings[idx - 1][1]} if idx > 0 else None,
        "next": {"slug": siblings[idx + 1][0], "name": siblings[idx + 1][1]} if idx + 1 < len(siblings) else None,
    }


# ---------- Lessons ----------


def check_seed(user, lesson, step_index):
    """Keeps a check's shuffles (e.g. order items) the same for this student and step across reloads."""
    return f"{user.id}:lesson:{lesson.id}:{step_index}"


def _public_question(user, lesson, step_index, q):
    """The same shape as practice.public, so one question player shows both. Never the key."""
    from .practice import public

    return public(q, check_seed(user, lesson, step_index))


def _passed(p):
    return sorted({i for i in (p.passed_steps or []) if isinstance(i, int)}) if p else []


def trap_examples(step, section=None, n=2, exclude=(), lesson=None):
    """The questions a trap spotlight practises: its own `examples`, or else up to two bank multiple-choice
    questions whose wrong choices carry that trap code. The fallback stays on topic: questions on the lesson's
    own skills, or failing that from the lesson's unit, or else none (a trap code alone is shared by unrelated
    skills and courses). Always the same ones, in order. `section` is no longer used."""
    from django.db.models import Q

    from .practice import in_practice_pool

    if step.get("examples"):
        found = {q.slug: q for q in Question.objects.filter(slug__in=step["examples"]).select_related("skill__domain__section")}
        return [found[x] for x in step["examples"] if x in found]
    code = step.get("code")
    if not code or lesson is None:
        return []
    own = set(lesson.skills.values_list("id", flat=True))
    unit = lesson.chapter.domain_id
    pool = (Question.objects.filter(in_practice_pool(), kind=Question.Kind.MCQ).exclude(distractors={})
            .filter(Q(skill_id__in=own) | Q(map_skill_id__in=own) | Q(skill__domain_id=unit) | Q(map_skill__domain_id=unit))
            .select_related("skill__domain__section").order_by("id"))
    hits = [q for q in pool if code in (q.distractors or {}).values() and q.slug not in exclude]
    mine = [q for q in hits if q.skill_id in own or q.map_skill_id in own]
    return (mine or hits)[:n]


def step_questions(lesson, i):
    """Practice questions inside a video or trap step (not checks; they never gate)."""
    s = lesson.steps[i] if 0 <= i < len(lesson.steps) else None
    if not s:
        return []
    if s["kind"] == "video":
        found = {q.slug: q for q in Question.objects.filter(slug__in=s.get("practice") or []).select_related("skill__domain__section")}
        return [found[x] for x in s.get("practice") or [] if x in found]
    if s["kind"] == "trap":
        from .blocks import question_refs

        return trap_examples(s, lesson.chapter.domain.section, exclude=set(question_refs(lesson.steps)), lesson=lesson)
    return []


def resolve_video(step):
    """A step whose video_id is a manifest ID plays the Video table's Mux upload once the video is
    published, and shows "coming soon" (empty video_id) until then. Other steps keep their provider's own ID."""
    from .models import Video

    vid = step.get("video_id")
    if not Video.is_manifest_id(vid):
        return {}
    v = Video.objects.filter(video_id=vid).first()
    return {"video": vid, "provider": "mux", "video_id": v.mux_playback_id if v and v.playable else ""}


def _mini_seed(user, lesson, i, j):
    return f"{user.id}:lesson:{lesson.id}:{i}:{j}"


def _step_payload(user, lesson, i, s, checks, p):
    from .models import FlashCard, FlashDeck, PracticeSession, TrapCode
    from .practice import public

    kind = s["kind"]
    if kind == "check":
        return {"kind": "check", "label": s.get("label", "Knowledge check"), "question": _public_question(user, lesson, i, checks[s["question"]])}
    if kind in ("video", "trap"):
        out = {k: v for k, v in s.items() if k not in ("practice", "examples")}
        out["questions"] = [public(q, _mini_seed(user, lesson, i, j)) for j, q in enumerate(step_questions(lesson, i))]
        if kind == "video":
            out["watched"] = bool(p and i in (p.watched or []))
            out.update(resolve_video(s))
        else:
            out["trap_text"] = TrapCode.objects.filter(code=s.get("code")).values_list("description", flat=True).first() or ""
        return out
    if kind == "cards":
        deck = FlashDeck.objects.filter(slug=s.get("deck")).first()
        return {**s, "deck_name": deck.name if deck else "", "count": FlashCard.objects.filter(deck=deck).count() if deck else 0}
    if kind == "mastery":
        names = dict(Skill.objects.filter(slug__in=s.get("skills") or []).values_list("slug", "name"))
        last = (PracticeSession.objects.filter(user=user, mode=PracticeSession.Mode.MASTERY, finished_at__isnull=False,
                                               config__lesson=lesson.slug, config__step=i).order_by("-finished_at").first())
        result = None
        if last:
            right = sum(1 for a in last.answers.values() if a.get("correct"))
            result = {"session": last.id, "right": right, "total": len(last.question_ids), "passed": right >= pass_mark(len(last.question_ids), last.config.get("pass_pct", 0))}
        return {**s, "skill_names": [names.get(x, x) for x in s.get("skills") or []], "need": pass_mark(s.get("count", 0), s.get("pass_pct", 0)), "last": result}
    return s


def pass_mark(count, pct):
    """Right answers needed to pass: the pass percentage of the count, rounded up."""
    return -(-count * pct // 100)


def lesson_payload(user, lesson):
    learner = Learner(user)
    ch = lesson.chapter
    domain, section = ch.domain, ch.domain.section
    place, unit_n = unit_place(domain, user)
    checks = {q.slug: q for q in Question.objects.filter(slug__in=[s.get("question") for s in lesson.steps if s["kind"] == "check" and s.get("question")]).select_related("skill__domain__section")}
    p = learner.progress.get(lesson.id)
    bad = unavailable_checks(lesson)
    steps = [{"kind": "idea", "label": s.get("label") or "Knowledge check", "title": "Check unavailable",
              "body": [UNAVAILABLE_TEXT], "unavailable": True} if i in bad
             else _step_payload(user, lesson, i, s, checks, p) for i, s in enumerate(lesson.steps)]
    outline = [{"slug": l.slug, "title": l.title, "status": learner.lesson_state(l)} for l in ch.lessons.all()]
    # A course-map unit has no legacy section yet: its lessons run within the unit.
    scope = {"chapter__domain__section": section} if section is not None else {"chapter__domain": domain}
    later = list(Lesson.objects.filter(**scope).order_by("chapter__domain__order", "chapter__order", "order"))
    i = [l.id for l in later].index(lesson.id)
    nxt = next((l for l in later[i + 1:] if learner.lesson_state(l) != "done" and not _chapter_locked(learner, l.chapter)), None)
    skills = list(lesson.skills.all())
    return {
        "slug": lesson.slug, "title": lesson.title, "minutes": lesson.minutes, "xp": LESSON_XP,
        "course": _course_ref(place, domain),
        "math": course_info(domain)["math"],  # shows the Desmos calculator
        "unit": {"slug": domain.slug, "name": domain.name},
        "chapter": {"slug": ch.slug, "n": chapter_number(ch, unit_n), "name": ch.name},
        "steps": steps, "outline": outline,
        "skills": [{"slug": s.slug, "name": s.name, "level": learner.level(s.id)} for s in skills],
        "locked": _chapter_locked(learner, ch) and not p,
        "blocking": [{"slug": b.slug, "name": b.name, "level": learner.level(b.id)}
                     for b in Skill.objects.filter(id__in={x for s in skills for x in learner.blocking(s.id)})],
        "progress": {"step": p.step if p else 0, "passed": _passed(p), "completed": bool(p and p.completed_at),
                     "bookmarked": bool(p and p.bookmarked), "notes": p.notes if p else ""},
        "next": {"slug": nxt.slug, "title": nxt.title, "minutes": nxt.minutes} if nxt else None,
    }


def save_progress(user, lesson, step=None, elapsed=0, bookmarked=None, notes=None, watched=None):
    from .services import MAX_STUDY_INCREMENT, record_study

    p, _ = LessonProgress.objects.get_or_create(user=user, lesson=lesson)
    if step is not None:
        p.step = max(0, min(step, len(lesson.steps)))
    if bookmarked is not None:
        p.bookmarked = bookmarked
    if notes is not None:
        p.notes = notes[:MAX_NOTES]
    if watched is not None and 0 <= watched < len(lesson.steps) and lesson.steps[watched].get("kind") == "video":
        p.watched = sorted(set(p.watched or []) | {watched})
    elapsed = max(0, min(int(elapsed or 0), MAX_STUDY_INCREMENT))
    p.seconds += elapsed
    p.save()
    record_study(user, elapsed)
    return p


def check_answer(user, lesson, step_index, choice=None, response=None, confidence=None, item=None):
    """Grade a knowledge check, or (with `item`) one practice question inside a video or trap step.
    Only the first attempt counts toward mastery; retries are for learning. Only checks are passed.
    Takes a structured `response` for any question kind, or the older `choice` for multiple choice.
    Returns None when the step isn't a check or the response can't be read."""
    from . import graders
    from .practice import record, reveal, response_of

    step = lesson.steps[step_index] if 0 <= step_index < len(lesson.steps) else None
    if not step:
        return None
    if item is not None:
        minis = step_questions(lesson, step_index)
        if not 0 <= item < len(minis):
            return None
        q = minis[item]
    elif step["kind"] == "check":
        q = Question.objects.select_related("skill__domain__section").filter(slug=step.get("question")).first()
        if q is None:  # archived or missing: not gradable (logged by unavailable_checks)
            unavailable_checks(lesson)
            return None
    else:
        return None
    resp = response_of(q, choice, "", response)
    if not isinstance(resp, dict):
        return None
    if q.kind == Question.Kind.MCQ and not (isinstance(resp.get("choice"), int) and 0 <= resp["choice"] < len(q.choices)):
        return None
    with transaction.atomic():
        first = not Answer.objects.filter(user=user, question=q, source=Answer.Source.LESSON).exists()
        if first:
            correct, _ = record(user, q, resp.get("choice"), resp.get("text", ""), Answer.Source.LESSON,
                                response=resp, confidence=confidence)
        else:
            correct = graders.is_correct(q, resp)
        p, _ = LessonProgress.objects.select_for_update().get_or_create(user=user, lesson=lesson)
        if correct and item is None and step_index not in _passed(p):
            p.passed_steps = _passed(p) + [step_index]
            p.save(update_fields=["passed_steps", "updated_at"])
    out = reveal(q, response=resp)
    feedback = out["why"]
    return {**out, "correct": correct, "first": first, "feedback": "" if correct else feedback, "passed": _passed(p)}


def complete_lesson(user, lesson):
    from .services import get_profile

    from .blocks import gating_steps

    needed = set(gating_steps(lesson.steps)) - unavailable_checks(lesson)  # an unavailable check can't block it
    with transaction.atomic():
        p, _ = LessonProgress.objects.select_for_update().get_or_create(user=user, lesson=lesson)
        if not needed <= set(_passed(p)):
            return None
        first = p.completed_at is None
        if first:
            p.completed_at = timezone.now()
        p.step = len(lesson.steps)
        p.save()
        xp = 0
        if first:
            profile = get_profile(user)
            profile.xp += LESSON_XP
            profile.save(update_fields=["xp"])
            xp = LESSON_XP
        skills = list(lesson.skills.all())
        moved = mastery.update_mastery(user, [s.id for s in skills])
        if first:
            from .hooks import track

            transaction.on_commit(lambda: track("lesson_complete", user, {"lesson": lesson.slug, "skills": lesson.skill_ids}))
    return {
        "xp": xp, "minutes": round(p.seconds / 60),
        "skills": [{"slug": s.slug, "name": s.name, "from": LEVEL_NAMES[moved[s.id][0]], "to": LEVEL_NAMES[moved[s.id][1]]}
                   for s in skills if s.id in moved],
    }


# ---------- Skill map ----------

LANES = 4


def _layout(skills, prereqs):
    """One column per unit (at most four), skills top to bottom. A skill always sits below every
    prerequisite shown on the map, so lines run downward."""
    ids = {s.id for s in skills}
    units = []
    for s in skills:
        if s.domain_id not in units:
            units.append(s.domain_id)
    lane_of = {u: i % LANES for i, u in enumerate(units)}
    depth = {}

    def d(sid, seen=()):
        if sid not in depth:
            ps = [p for p in prereqs.get(sid, []) if p in ids and p not in seen]
            depth[sid] = 1 + max((d(p, seen + (sid,)) for p in ps), default=-1)
        return depth[sid]

    for s in skills:
        d(s.id)
    pos, next_row = {}, {lane: 0 for lane in range(LANES)}
    for s in sorted(skills, key=lambda s: (depth[s.id], units.index(s.domain_id), s.order)):
        lane = lane_of[s.domain_id]
        above = [pos[p][0] for p in prereqs.get(s.id, []) if p in pos]
        row = max([next_row[lane]] + [r + 1 for r in above])
        pos[s.id] = (row, lane)
        next_row[lane] = row + 1
    return pos, (max(r for r, _ in pos.values()) + 1) if pos else 0


def skill_map(user, section):
    learner = Learner(user)
    skills = list(Skill.objects.filter(domain__section=section).select_related("domain").prefetch_related("lessons").order_by("domain__order", "order"))
    lesson, _ = up_next(user, [section], learner, weak_slugs(user, section.exam))
    current_skills = {s.id for s in lesson.skills.all()} if lesson else set()
    answers, hard_days = mastery.skill_evidence(user, [s.id for s in skills])
    pos, rows = _layout(skills, learner.prereqs)
    ids = {s.id for s in skills}
    by_id = {s.id: s for s in skills}
    outside = {p for s in skills for p in learner.prereqs.get(s.id, []) + learner.unlocks.get(s.id, []) if p not in ids}
    by_id.update({s.id: s for s in Skill.objects.filter(id__in=outside)})
    nodes = []
    for s in skills:
        status = learner.status(s.id)
        lvl = learner.level(s.id)
        nodes.append({
            "slug": s.slug, "name": s.name, "unit": s.domain.name, "description": s.description,
            "level": lvl, "status": status, "current": s.id in current_skills,
            "pct": mastery.progress_pct(lvl, answers[s.id], hard_days[s.id], learner.lesson_started(s.id)),
            "row": pos[s.id][0], "lane": pos[s.id][1],
            "requires": [by_id[p].name for p in learner.prereqs.get(s.id, [])],
            "unlocks": [by_id[u].name for u in learner.unlocks.get(s.id, [])],
            "lesson": next((l.slug for l in s.lessons.all()), None),
        })
    edges = [{"from": by_id[p].slug, "to": s.slug} for s in skills for p in learner.prereqs.get(s.id, []) if p in ids]
    counts = {k: sum(1 for n in nodes if n["status"] in v) for k, v in
              {"mastered": "m", "learning": "fp", "not_started": "n", "locked": "l"}.items()}
    return {"course": {"slug": section.slug, "title": course_title(section), "exam_label": exam_label(section.exam)},
            "nodes": nodes, "edges": edges, "rows": rows, "counts": counts,
            "selected": next((n["slug"] for n in nodes if n["current"]), nodes[0]["slug"] if nodes else None)}


def skill_payload(user, skill):
    learner = Learner(user)
    level = learner.level(skill.id)
    answers, hard_days = mastery.skill_evidence(user, [skill.id])
    all_answers = list(Answer.objects.filter(user=user, question__skill=skill).select_related("question").order_by("created_at", "id"))
    by_diff = {d: [0, 0] for d in ("easy", "medium", "hard")}
    for a in all_answers:
        by_diff[a.question.difficulty][1] += 1
        by_diff[a.question.difficulty][0] += a.correct
    lessons = list(skill.lessons.select_related("chapter"))
    next_name, reqs = mastery.requirements(level, bool(lessons), answers[skill.id], hard_days[skill.id])
    lesson_rows = [{"slug": l.slug, "title": l.title, "minutes": l.minutes, "status": learner.lesson_state(l)} for l in lessons]
    related = skills_with_pages().filter(id__in=set(learner.prereqs.get(skill.id, [])) | set(learner.unlocks.get(skill.id, [])))
    rel = {s.id: s for s in related}  # skills with no page yet (no published lesson) are left out: no dead links
    todo = next((l for l in lesson_rows if l["status"] != "done"), None)
    steps = []
    if todo:
        steps.append({"label": f"{'Finish' if todo['status'] == 'in_progress' else 'Take'} the lesson ({todo['minutes']} min)",
                      "to": f"/app/lessons/{todo['slug']}"})
    if level >= 1 or not todo:
        steps.append({"label": "Practice medium and hard questions", "to": f"/app/practice?skill={skill.slug}"})
    if level >= 2:
        steps.append({"label": "Come back for hard questions next week", "to": f"/app/practice?skill={skill.slug}"})
    return {
        "slug": skill.slug, "name": skill.name, "description": skill.description, "objectives": skill.objectives,
        "course": _course_ref(skill.domain.section, skill.domain), "unit": skill.domain.name,
        "chapter": skill.chapter.slug if skill.chapter_id else None,
        "level": level, "status": learner.status(skill.id), "locked": learner.locked(skill.id),
        "pct": mastery.progress_pct(level, answers[skill.id], hard_days[skill.id], learner.lesson_started(skill.id)),
        "next_level": next_name, "requirements": reqs,
        "performance": {
            "attempts": len(all_answers), "correct": sum(a.correct for a in all_answers),
            "recent": [a.correct for a in all_answers[-20:]], "by_difficulty": by_diff,
        },
        "questions": mastery.questions_answered(user, skill.id),
        "lessons": lesson_rows,
        "next_steps": steps,
        "prerequisites": [{"slug": rel[p].slug, "name": rel[p].name, "level": learner.level(p)} for p in learner.prereqs.get(skill.id, []) if p in rel],
        "unlocks": [{"slug": rel[u].slug, "name": rel[u].name, "level": learner.level(u)} for u in learner.unlocks.get(skill.id, []) if u in rel],
    }


def unit_cheatsheet(user, domain):
    """Every cheat sheet in a unit's lessons, in course order, for one printable page."""
    lessons = Lesson.objects.filter(chapter__domain=domain).select_related("chapter").order_by("chapter__order", "order")
    sheets = [{"lesson": l.slug, "lesson_title": l.title, "title": s.get("title", ""), "sections": s.get("sections") or []}
              for l in lessons for s in l.steps if isinstance(s, dict) and s.get("kind") == "cheatsheet"]
    return {"unit": {"slug": domain.slug, "name": domain.name}, "course": _course_ref(unit_place(domain, user)[0], domain),
            "sheets": sheets}
