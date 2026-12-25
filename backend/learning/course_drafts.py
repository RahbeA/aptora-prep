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

Two things the loader decides, so every lesson gets them without a content rewrite:
- step order (`interleave`): the draft's checks are spread through the teaching instead of all coming last;
- `minutes` (`honest_minutes`): worked out from the lesson's words, playable videos and questions. The draft's own
  `minutes` is ignored.
When a reload moves the steps of a lesson students have started, their progress moves with them (`moved_progress`).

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


PASSIVE = ("idea", "worked", "video", "trap", "cheatsheet")  # nothing to answer or do
READING_WPM = 180
SECONDS_PER_QUESTION = 45
MIN_MINUTES = 3
NOT_READ = {"kind", "label", "code", "provider", "video_id", "question", "deck", "skills", "engine", "config",
            "expressions", "viewport", "check", "examples", "practice", "captions_url", "chapters"}


def _build(teaching, checks, concept, wanted):
    """One pass over the teaching steps, dropping checks in. Returns (steps, checks left, video pairs left touching)."""
    out, left, run, touching, worked = [], list(checks), 0, 0, 0
    for i, st in enumerate(teaching):
        kind = st.get("kind")
        both_videos = bool(out) and out[-1].get("kind") == "video" and kind == "video"
        if kind in PASSIVE and (run >= 2 or both_videos):
            if left:
                out.append(left.pop(0))
                run = 0
            elif both_videos:
                touching += 1
        out.append(st)
        run = run + 1 if kind in PASSIVE else 0
        spot = "idea" if i == concept else None
        if kind == "worked":
            worked += 1
            spot = f"worked{worked}"
        if spot in wanted and left:
            out.append(left.pop(0))
            run = 0
    return out, left, touching


def interleave(steps, difficulty_of=None):
    """Spread a lesson's checks through its teaching, so a student answers something every step or two.

    Order: opener, the idea, a check, worked example 1, a check, worked example 2, a check, the remaining
    checks, then everything from the mastery check on. Rules, in priority order:
    1. two videos never sit back to back while a check is left to put between them;
    2. never more than two steps in a row with nothing to answer, while a check is left;
    3. a check right after the idea, then after each worked example (the later ones give way first when the
       checks are needed for rule 1).
    Checks go easiest first (`difficulty_of(slug)`, then the draft's order), so the early ones build confidence.
    A video the draft puts before the idea moves to just after the idea's check. Nothing else changes order,
    and no step's content changes."""
    steps = list(steps)
    cut = next((i for i, st in enumerate(steps) if st.get("kind") in ("mastery", "cheatsheet", "cards")), len(steps))
    head, tail = steps[:cut], steps[cut:]
    checks = [st for st in head if st.get("kind") == "check"]
    if not checks:
        return steps
    rank = difficulty_of or (lambda slug: 3)
    checks = [st for _, _, st in sorted(((rank(st.get("question")), i, st) for i, st in enumerate(checks)),
                                        key=lambda x: x[:2])]
    teaching = [st for st in head if st.get("kind") != "check"]
    first_worked = next((i for i, st in enumerate(teaching) if st.get("kind") == "worked"), len(teaching))
    ideas = [i for i, st in enumerate(teaching[:first_worked]) if st.get("kind") == "idea"]
    concept = next((i for i in ideas if i > 0), ideas[0] if ideas else None)
    if concept:  # videos between the opener and the idea wait until the idea has been checked
        early = [st for st in teaching[1:concept] if st.get("kind") == "video"]
        kept = [st for st in teaching[1:concept] if st.get("kind") != "video"]
        teaching = teaching[:1] + kept + [teaching[concept]] + early + teaching[concept + 1:]
        concept = 1 + len(kept)
    spots = ["idea"] + [f"worked{n}" for n in range(1, sum(st.get("kind") == "worked" for st in teaching) + 1)]
    best = None
    for keep in range(len(spots), -1, -1):  # give up the last worked example's check first
        out, left, touching = _build(teaching, checks, concept, set(spots[:keep]))
        if best is None or touching < best[2]:
            best = (out, left, touching)
        if not touching:
            break
    return best[0] + best[1] + tail


def _words(value, skip=NOT_READ):
    if isinstance(value, str):
        return len(value.split())
    if isinstance(value, dict):
        return sum(_words(v) for k, v in value.items() if k not in skip)
    if isinstance(value, list):
        return sum(_words(v) for v in value)
    return 0


def honest_minutes(steps, flashcards=(), playable=None):
    """How long the lesson really takes, in whole minutes (never under 3):
    reading at 180 words a minute, plus the videos that play, plus 45 seconds a question.

    - Words: every step's own text, and the flashcards. A check's question text isn't counted; its 45 seconds is.
    - Videos: `playable` is {video_id: minutes} for the videos students can play now. One that isn't playable
      shows its written steps instead, so those are counted as reading and the video's minutes are not. The
      number goes up when the video is published and the drafts are next loaded.
    - Questions: each check, each question of the mastery check, each practice question on a playable video, and
      one for each activity (simulator, Desmos, try it)."""
    playable = playable or {}
    words, video, questions = _words(list(flashcards)), 0.0, 0
    for st in steps:
        kind = st.get("kind")
        if kind == "video" and st.get("video_id") in playable:
            video += playable[st["video_id"]] or st.get("minutes") or 0
            questions += len(st.get("practice") or [])
            continue
        words += _words(st)
        if kind == "check":
            questions += 1
        elif kind == "mastery":
            questions += st.get("count") or 0
        elif kind in ("sim", "desmos", "try"):
            questions += 1
        elif kind == "trap":
            questions += len(st.get("examples") or [])
    return max(MIN_MINUTES, int(words / READING_WPM + video + questions * SECONDS_PER_QUESTION / 60 + 0.5))


def _keys(steps):
    """A name for each step that survives a move: its question, its video, or its kind and title (numbered when
    two steps share one)."""
    seen, out = {}, []
    for st in steps:
        kind = st.get("kind")
        key = (kind, st.get("question") if kind == "check" else st.get("video_id") if kind == "video" else st.get("title"))
        seen[key] = seen.get(key, 0) + 1
        out.append(key + (seen[key],))
    return out


def moved_progress(old_steps, new_steps, step, passed, watched):
    """A student's (step, passed_steps, watched) after a lesson's steps moved.

    Passed checks and watched videos follow their step to its new place. The student resumes at the first step
    they haven't been shown, so nothing unseen is skipped; they may meet a step again that they had already read.
    A student who had reached the end stays at the end."""
    new_at = {k: i for i, k in enumerate(_keys(new_steps))}
    where = {i: new_at[k] for i, k in enumerate(_keys(old_steps)) if k in new_at}
    if step >= len(old_steps):
        at = len(new_steps)
    else:
        seen = {where[i] for i in range(step) if i in where}
        at = next((i for i in range(len(new_steps)) if i not in seen), len(new_steps))

    def move(xs):
        return sorted({where[i] for i in xs or [] if isinstance(i, int) and i in where})

    return at, move(passed), move(watched)


def _steps(lesson, skill_slugs):
    """The draft's steps as stored: course-map skill IDs in mastery steps become skill slugs, the checks are
    spread through the teaching (`interleave`), and a cards step for the lesson's deck goes just before the cheat
    sheet (or at the end)."""
    out = []
    for st in lesson["steps"]:
        st = dict(st)
        if st.get("kind") == "mastery":
            st["skills"] = [skill_slugs.get(s, s) for s in st.get("skills") or []]
        out.append(st)
    levels = {q.get("slug"): q.get("difficulty") for q in lesson.get("questions") or []}
    out = interleave(out, lambda slug: levels[slug] if isinstance(levels.get(slug), int) else 3)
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
    from learning.models import Chapter, Domain, FlashCard, FlashDeck, Lesson, LessonProgress, Question, Skill, Video

    files = draft_files(root)
    if not files:
        return 0, 0, {}
    skills = {s.code: s for s in Skill.objects.filter(code__isnull=False).select_related("domain")}
    units = {d.code: d for d in Domain.objects.filter(code__isnull=False)}
    if not skills:
        return 0, 0, {"course map": ["isn't imported (run manage.py import_course_map), so no drafts were loaded"]}
    slugs = {code: s.slug for code, s in skills.items()}
    playable = {v.video_id: v.target_minutes for v in Video.objects.exclude(mux_playback_id="") if v.playable}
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
            values = {"chapter": chapter, "title": lesson["title"][:120], "order": 0,
                      "minutes": honest_minutes(steps, lesson.get("flashcards") or (), playable), "steps": steps, "behaviors": lesson.get("behaviors") or []}
            obj = Lesson.all_objects.filter(slug=lesson["slug"]).first()
            if obj is None:  # new lessons are drafts; publishing is Rahbe's call, never the loader's
                obj = Lesson.all_objects.create(slug=lesson["slug"], status=Lesson.Status.DRAFT, **values)
                stats["new_lessons"] += 1
                obj.skills.set([skills[s] for s in ids])
            elif not obj.console_edited:
                # Steps moved (not just reworded): students part-way through keep their place and their passes.
                # The rows are locked so a save from a student mid-lesson can't write old indices back over them.
                if _keys(obj.steps) != _keys(steps):
                    for p in LessonProgress.objects.select_for_update().filter(lesson=obj):
                        p.step, p.passed_steps, p.watched = moved_progress(obj.steps, steps, p.step, p.passed_steps, p.watched)
                        p.save(update_fields=["step", "passed_steps", "watched"])
                for k, v in values.items():
                    setattr(obj, k, v)
                obj.save()
                obj.skills.set([skills[s] for s in ids])
            n_lessons += 1
    return n_lessons, n_questions, problems
