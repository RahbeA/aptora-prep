"""Load Lane 5's course-map lesson drafts (learning/content/course_drafts/<unit_id>/<skill_id>.json).

The format is documented in that folder's README and checked by its validate_drafts.py. Everything here
is keyed by course-map IDs, so the course map must be imported first (`manage.py import_course_map`);
without it nothing loads and the reason is reported.

What a draft becomes:
- a Lesson (status DRAFT on create; the loader never changes an existing lesson's status, so a lesson
  Rahbe has published stays published) in a Chapter named after its first skill, in the unit's Domain;
- its questions (status DRAFT when created, or the lesson's status if the lesson already exists; an existing
  question's status is never changed), on the course-map Skill, with difficulty 1-2 easy, 3 medium, 4-5 hard, the section 8
  tags (test_format, desmos_able, est_seconds, secondary skills) and trap codes as `distractors`;
- a FlashDeck from its flashcards (also a DRAFT), shown by a cards step placed before the cheat sheet.

Excluded: ACT Science units (ACT-SCI-*), until Rahbe confirms Kentucky's state ACT includes Science.
Drafts that fail a check are skipped and reported; they never stop the rest of the content loading.
"""
from __future__ import annotations

import json
from pathlib import Path

from learning.blocks import Context, validate_steps

DRAFTS_DIR = Path(__file__).resolve().parent / "content" / "course_drafts"
EXCLUDED_UNIT_PREFIXES = ("ACT-SCI-",)
DIFFICULTY = {1: "easy", 2: "easy", 3: "medium", 4: "hard", 5: "hard"}
QUESTION_ORDER_BASE = 5000  # after the catalog bank and course files


def difficulty(n):
    """Lane 5's 1-5 scale (3 = a typical test question) as the app's easy / medium / hard."""
    if n not in DIFFICULTY:
        raise ValueError(f"difficulty must be 1 to 5, not {n!r}")
    return DIFFICULTY[n]


def draft_files(root=DRAFTS_DIR):
    return sorted(p for p in Path(root).glob("*/*.json")) if Path(root).is_dir() else []


def _deck_slug(lesson):
    return lesson["skill_ids"][0].lower()  # FlashDeck.slug is 50 characters; lesson slugs run longer


def _steps(lesson, skill_slugs):
    """The draft's steps as stored: course-map skill IDs in mastery steps become skill slugs, and a cards step
    for the lesson's deck goes just before the cheat sheet (or at the end)."""
    out = []
    for st in lesson["steps"]:
        st = dict(st)
        if st.get("kind") == "mastery":
            st["skills"] = [skill_slugs.get(s, s) for s in st.get("skills") or []]
        out.append(st)
    if lesson.get("flashcards"):
        cards = {"kind": "cards", "label": "Flashcards", "deck": _deck_slug(lesson)}
        at = next((i for i, st in enumerate(out) if st.get("kind") == "cheatsheet"), len(out))
        out.insert(at, cards)
    return out


def load_drafts(root=DRAFTS_DIR, stats=None):
    """Create or update every draft. Returns (lessons loaded, questions loaded, {file name: [problems]}).
    Pass a dict as `stats` to also get {"new_lessons", "new_questions"}: how many were created now (as drafts)."""
    stats = {} if stats is None else stats
    stats.update(new_lessons=0, new_questions=0)
    from django.db import transaction

    from learning import graders
    from learning.content import course_files
    from learning.management.commands.load_content import upsert
    from learning.models import Chapter, Domain, FlashCard, FlashDeck, Lesson, Question, Skill

    files = draft_files(root)
    if not files:
        return 0, 0, {}
    skills = {s.code: s for s in Skill.objects.filter(code__isnull=False).select_related("domain")}
    units = {d.code: d for d in Domain.objects.filter(code__isnull=False)}
    if not skills:
        return 0, 0, {"course map": ["isn't imported (run manage.py import_course_map), so no drafts were loaded"]}
    slugs = {code: s.slug for code, s in skills.items()}
    problems, n_lessons, n_questions = {}, 0, 0
    order = QUESTION_ORDER_BASE

    for path in files:
        name = f"{path.parent.name}/{path.name}"
        try:
            lesson = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as e:
            problems[name] = [f"isn't valid JSON ({e})"]
            continue
        unit = lesson.get("unit_id") or ""
        if unit.startswith(EXCLUDED_UNIT_PREFIXES):
            continue
        errs = []
        if unit not in units:
            errs.append(f"unit {unit!r} isn't in the imported course map")
        ids = lesson.get("skill_ids") or []
        missing = [s for s in ids if s not in skills]
        if not ids or missing:
            errs.append(f"skills not in the imported course map: {missing or 'none listed'}")
        qs = lesson.get("questions") or []
        for q in qs:
            if q.get("skill_id") not in skills:
                errs.append(f"question {q.get('slug')!r}: skill {q.get('skill_id')!r} isn't in the course map")
            if q.get("difficulty") not in DIFFICULTY:
                errs.append(f"question {q.get('slug')!r}: difficulty must be 1 to 5")
            errs += [f"question {q.get('slug')!r}: {e}" for e in graders.validate(course_files.question_ns(q))]
        if errs:
            problems[name] = errs
            continue
        steps = _steps(lesson, slugs)
        own = {q["slug"] for q in qs}
        ctx = Context(lambda s: s in own or Question.all_objects.filter(slug=s).exists(),
                      skill_exists=lambda k: k in slugs.values(), deck_exists=lambda d: d == _deck_slug(lesson))
        errs = validate_steps(steps, ctx)
        live = Lesson.all_objects.filter(slug=lesson["slug"]).only("status", "console_edited").first()
        if live is not None and live.status == Lesson.Status.PUBLISHED and not live.console_edited:
            from learning.blocks import question_refs

            # Same blocker as ops validate / unpublishable: a published lesson must never name an archived question.
            errs += [f"question {s} is archived; this published lesson was left unchanged"
                     for s in Question.all_objects.filter(slug__in=question_refs(steps), archived=True)
                     .values_list("slug", flat=True)]
        if errs:
            problems[name] = errs
            continue

        with transaction.atomic():
            existing = Lesson.all_objects.filter(slug=lesson["slug"]).values_list("status", flat=True).first()
            new_status = existing or Lesson.Status.DRAFT  # for questions created now; publishing moves the rest
            first = skills[ids[0]]
            chapter, _ = upsert(Chapter, {"domain": units[unit], "name": lesson["title"][:120], "order": first.order},
                                slug=ids[0].lower())
            for code in ids:
                if skills[code].chapter_id is None:
                    Skill.objects.filter(pk=skills[code].pk).update(chapter=chapter)
            for q in qs:
                fields = course_files.question_defaults(
                    {**q, "difficulty": difficulty(q["difficulty"]), "distractors": q.get("trap_codes") or {}},
                    skills[q["skill_id"]], order)
                fields.update(map_skill=skills[q["skill_id"]], test_format=q.get("test_format") or "",
                              desmos_able=q.get("desmos_able"), est_seconds=q.get("est_seconds"))
                if not Question.all_objects.filter(slug=q["slug"]).exists():
                    fields["status"] = new_status
                    stats["new_questions"] += 1
                obj, changed = upsert(Question, fields, slug=q["slug"])
                if changed:
                    obj.secondary_skills.set([skills[s] for s in q.get("secondary_skill_ids") or [] if s in skills])
                order += 1
                n_questions += 1
            if lesson.get("flashcards"):
                deck_slug = _deck_slug(lesson)
                deck = FlashDeck.all_objects.filter(slug=deck_slug).first()
                if deck is None:
                    deck = FlashDeck.all_objects.create(slug=deck_slug, name=lesson["title"][:80], icon="layers",
                                                        meta=lesson["unit_id"], status=Lesson.Status.DRAFT)
                elif not deck.console_edited:
                    FlashDeck.all_objects.filter(pk=deck.pk).update(name=lesson["title"][:80])
                for c_order, c in enumerate(lesson["flashcards"]):
                    upsert(FlashCard, {"front": c["front"][:300], "back": c["back"][:300],
                                       "example": (c.get("example") or "")[:400], "order": c_order},
                           deck=deck, key=f"c{c_order + 1}")
            values = {"chapter": chapter, "title": lesson["title"][:120], "minutes": lesson["minutes"],
                      "order": 0, "steps": steps, "behaviors": lesson.get("behaviors") or []}
            obj = Lesson.all_objects.filter(slug=lesson["slug"]).first()
            if obj is None:  # new lessons are drafts; publishing is Rahbe's call, never the loader's
                obj = Lesson.all_objects.create(slug=lesson["slug"], status=Lesson.Status.DRAFT, **values)
                stats["new_lessons"] += 1
                obj.skills.set([skills[s] for s in ids])
            elif not obj.console_edited:
                for k, v in values.items():
                    setattr(obj, k, v)
                obj.save()
                obj.skills.set([skills[s] for s in ids])
            n_lessons += 1
    return n_lessons, n_questions, problems
