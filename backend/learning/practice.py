"""Practice sessions, grading, mistake review and the question bank."""
from config.parsing import ascii_int
import hashlib
import random
import re
from collections import Counter, defaultdict
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from . import graders, mastery
from .courses import course_info, course_title, exam_label, live_sections, up_next, weak_slugs
from .models import Answer, PracticeForm, PracticeSession, Question, ReviewItem, Section, Skill, SkillMastery

XP_PER_CORRECT = 2
DAILY_XP = 15
REVIEW_CLEAR_AFTER = 2  # correct answers, on different days
LENGTHS = (5, 10, 20)
MAX_SESSION = 25
PICK_LENGTH = 10
PICK_FLOOR = 5  # a picked set is never shorter than this (or the whole bank, if that is smaller)
PICK_WEAK = 3  # the weakest skills, which fill most of a picked set
PICK_SKILLS = 8  # how far down the weak list a picked set may reach for variety
PICK_PER_SKILL = 3  # at most this many questions from one skill in a picked set
PICK_POSITION_SHARE = 0.4  # no answer letter is right on more than this share of a picked set
MINUTES_PER_QUESTION = 1.2  # untimed practice, with time to read the explanation


# ---------- Grading ----------


_number = graders.number


def response_of(q, choice=None, text="", response=None):
    """The structured response: given as-is, or built from the older (choice, text) pair."""
    return response if response is not None else graders.legacy_response(q, choice, text)


def is_correct(q, choice=None, text="", response=None):
    return graders.is_correct(q, response_of(q, choice, text, response))


def answer_label(q):
    return graders.answer_label(q)


def response_label(q, choice=None, text="", response=None):
    return graders.response_label(q, response_of(q, choice, text, response))


MARKER = re.compile(r"\{\{(\d+)(?:\|([^}]*))?\}\}")


def in_practice_pool():
    """Questions practice may serve: the catalog bank plus whole ACT forms an admin put in the practice
    bank. Never diagnostic items, never forms kept for full-length tests, and never a draft lesson's questions."""
    return Q(diagnostic=False, diagnostic_module__isnull=True, status=Question.Status.PUBLISHED) & (
        Q(form_section__isnull=True) | Q(form_section__form__usage=PracticeForm.Usage.PRACTICE)
    )


def visible_to(user):
    """Questions this student may open outside a lesson or a sitting (save, review, the tutor): anything practice may
    serve, plus anything they have already answered. Never a draft, diagnostic or held-back form question they
    haven't seen, however its id is guessed."""
    return in_practice_pool() | Q(id__in=Answer.objects.filter(user=user).values("question_id"))


def _form_passage_text(q):
    """A form passage as practice text. This question's underlined part becomes [[highlighted]];
    other questions' markers are dropped, so the passage reads cleanly on its own."""
    p = q.form_passage
    body = p.body or {}
    paras = body.get("paragraphs") or [x for part in body.get("parts") or [] for x in part.get("paragraphs") or []]

    def sub(m):
        mine = int(m.group(1)) == q.num
        if m.group(2) is not None:
            return f"[[{m.group(2)}]]" if mine else m.group(2)
        return f"[[[{m.group(1)}]]]" if mine else ""

    head = "\n\n".join(x for x in (p.title, p.label) if x)
    text = "\n\n".join(MARKER.sub(sub, x) for x in paras)
    return f"{head}\n\n{text}" if head else text


def _form_prompt(q):
    text = q.prompt or q.stem or ""
    if text:
        return MARKER.sub(lambda m: m.group(2) or f"[{m.group(1)}]", text)
    # English items with no stem ask about the highlighted part of the passage.
    return "Which choice is best for the highlighted part of the passage?"


def texts(q):
    """(passage, prompt, table) as a student sees them. Catalog questions store these directly;
    ACT form questions build them from their Passage row and {{n}} markers."""
    if not q.form_section_id:
        return q.passage, q.prompt, q.table
    if not q.form_passage_id:
        return "", _form_prompt(q), q.table
    return _form_passage_text(q), _form_prompt(q), q.table or q.form_passage.table


def public(q, seed=""):
    """What the student sees before answering. Never the answer key. `seed` keeps shuffles stable per attempt."""
    info = course_info(q.skill.domain)
    passage, prompt, table = texts(q)
    math, course, exam = info["math"], info["title"], info["exam_label"]
    return {
        "id": q.id, "kind": q.kind, "data": graders.public_data(q, seed), "passage": passage, "table": table,
        "prompt": prompt, "choices": q.choices, "spr": q.is_spr,
        "math": math, "difficulty": q.difficulty,
        "tag": f"{course} · {q.skill.domain.name} · {q.get_difficulty_display()}"
               + (" · Student-produced response" if q.is_spr else ""),
        "exam": exam, "skill": {"slug": q.skill.slug, "name": q.skill.name},
    }


def trap_for(q, response, correct):
    """The named slip behind a wrong answer: the picked choice's distractor for multiple choice, or the
    question's one `key.trap` for structured kinds. {code, text} or None. Only ever sent with a reveal."""
    from .models import TrapCode

    if correct:
        return None
    if q.kind == Question.Kind.MCQ:
        c = response.get("choice") if isinstance(response, dict) else None
        code = (q.distractors or {}).get(str(c)) if isinstance(c, int) else None
    elif q.kind == Question.Kind.SPR:
        code = None
    else:
        code = (q.key or {}).get("trap") if isinstance(q.key, dict) else None
    if not code:
        return None
    t = TrapCode.objects.filter(code=code).first()
    return {"code": code, "text": t.description if t else code.replace("_", " ").capitalize()}


def reveal(q, choice=None, text="", response=None):
    """The answer and why. Only sent after the student has answered."""
    lesson = q.skill.lessons.first()
    fb = q.choice_feedback or {}
    resp = response_of(q, choice, text, response)
    picked = resp.get("choice") if q.kind == Question.Kind.MCQ and isinstance(resp, dict) else None
    correct = graders.is_correct(q, resp)
    return {
        "correct": correct, "response": resp, "trap": trap_for(q, resp, correct),
        "kind": q.kind,
        "answer": q.answer if q.kind == Question.Kind.MCQ else None, "answer_label": answer_label(q),
        # The key for structured kinds, so the player can mark the right parts. Only ever sent here.
        "solution": graders.public_solution(q) if q.kind not in (Question.Kind.MCQ, Question.Kind.SPR) else None,
        "explanation": q.explanation,
        "wrongs": [{"label": f"{'ABCD'[int(k)]}) {q.choices[int(k)]}", "text": t} for k, t in sorted(fb.items(), key=lambda kv: int(kv[0]))
                   if int(k) < len(q.choices)],
        "yours": graders.response_label(q, resp), "why": fb.get(str(picked), "") if picked is not None else "",
        "lesson": {"slug": lesson.slug, "title": lesson.title} if lesson else None,
    }


def tidy(text, limit=None):
    """Plain text of a passage or prompt: markers removed, line breaks kept, spaces collapsed."""
    t = re.sub(r"[ \t]+", " ", (text or "").replace("[[", "").replace("]]", ""))
    t = re.sub(r"\n\s*\n+", "\n", t).strip()
    return t[:limit] + "…" if limit and len(t) > limit else t


# ---------- Mistake review ----------


def update_review(user, q, correct, choice=None, text="", response=None):
    """Wrong answers add (or re-open) a review item. Right answers count toward clearing it."""
    today = timezone.localdate()
    if not correct:
        item, _ = ReviewItem.objects.get_or_create(user=user, question=q)
        item.times_missed += 1
        item.last_choice, item.last_text = choice, (text or "")[:40]
        item.last_response = response
        item.last_missed_at = timezone.now()
        item.right_count, item.last_right_on, item.cleared_at = 0, None, None
        item.save()
        return
    item = ReviewItem.objects.filter(user=user, question=q, times_missed__gt=0, cleared_at__isnull=True).first()
    if item and item.last_right_on != today:
        item.right_count += 1
        item.last_right_on = today
        if item.right_count >= REVIEW_CLEAR_AFTER:
            item.cleared_at = timezone.now()
        item.save()


def record(user, q, choice, text, source, response=None, confidence=None):
    """The one grading path: grade, then log it everywhere it matters (answer log and counters,
    mistake review, mastery). Returns (correct, skills that moved)."""
    resp = response_of(q, choice, text, response)
    correct = graders.is_correct(q, resp)
    if q.kind != Question.Kind.MCQ:
        choice = None
    if q.kind != Question.Kind.SPR:
        text = ""
    mastery.record_answer(user, q, choice, source, text=text, correct=correct, response=resp, confidence=confidence)
    update_review(user, q, correct, choice, text, response=resp)
    moved = mastery.update_mastery(user, [q.skill_id])
    return correct, moved


def open_items(user):
    return ReviewItem.objects.filter(user=user, times_missed__gt=0, cleared_at__isnull=True)


def due_items(user):
    today = timezone.localdate()
    return open_items(user).filter(Q(last_right_on__isnull=True) | Q(last_right_on__lt=today))


def review_payload(user):
    now = timezone.now()
    week = now - timedelta(days=7)
    items = list(
        ReviewItem.objects.filter(user=user)
        .filter(Q(times_missed__gt=0, cleared_at__isnull=True) | Q(saved=True))
        .filter(question__in=Question.all_objects.filter(visible_to(user)))
        .select_related("question__skill__domain__section")
    )
    rows = []
    for it in items:
        q = it.question
        missed = it.times_missed > 0 and it.cleared_at is None
        passage, prompt, _ = texts(q)
        text = tidy(passage or prompt, 220)
        rows.append({
            "id": it.id, "question": q.id, "exam": course_info(q.skill.domain)["exam_label"],
            "skill": {"slug": q.skill.slug, "name": q.skill.name}, "times": it.times_missed, "missed": missed,
            "when": timezone.localtime(it.last_missed_at).date().isoformat() if it.last_missed_at else None,
            "recent": bool(it.last_missed_at and it.last_missed_at >= now - timedelta(days=3)),
            "text": text,
            "prompt": prompt if passage else "",
            "yours": response_label(q, it.last_choice, it.last_text, it.last_response) if missed else None,
            "correct": answer_label(q), "why": (q.choice_feedback or {}).get(str(it.last_choice), "") or q.explanation,
            "saved": it.saved, "progress": it.right_count,
        })
    rows.sort(key=lambda r: (r["when"] or ""), reverse=True)
    open_rows = [r for r in rows if r["missed"]]
    behind = Counter(r["skill"]["slug"] for r in open_rows)
    names = {r["skill"]["slug"]: r["skill"]["name"] for r in open_rows}
    recent_misses = Counter(
        Answer.objects.filter(user=user, correct=False, created_at__gte=week).values_list("question__skill__name", flat=True)
    )
    top = recent_misses.most_common(1)
    cleared = ReviewItem.objects.filter(user=user, cleared_at__isnull=False)
    return {
        "items": rows,
        "to_review": len(open_rows), "due": due_items(user).count(),
        "cleared_week": cleared.filter(cleared_at__gte=week).count(),
        "cleared_prev_week": cleared.filter(cleared_at__gte=week - timedelta(days=7), cleared_at__lt=week).count(),
        "focus": {"skill": top[0][0], "misses": top[0][1]} if top else None,
        "skills": [{"slug": s, "name": names[s], "count": n} for s, n in behind.most_common(6)],
    }


# ---------- Choosing questions ----------


def bank(sections):
    """Practice questions in these sections. None means any section, course-map units (no section) included."""
    qs = Question.objects.filter(in_practice_pool())
    if sections is not None:
        qs = qs.filter(skill__domain__section__in=sections)
    return qs.select_related(
        "skill__domain__section", "form_passage"
    )


def skill_accuracy(user, skill_ids):
    """Accuracy on each skill's latest 20 answers, for skills the student has answered."""
    out = {}
    rows = defaultdict(list)
    for sid, ok in Answer.objects.filter(user=user, question__skill_id__in=skill_ids).values_list("question__skill_id", "correct"):
        rows[sid].append(ok)
    for sid, oks in rows.items():
        recent = oks[:20]
        out[sid] = sum(recent) / len(recent)
    return out


def weakest_skills(user, exam, n=3, sections=None):
    """Skills to practice: lowest accuracy among answered ones, then the diagnostic's weak list, then the next lesson.
    Coming-soon courses (ACT Science) are left out unless they're the only course asked for."""
    sections = live_sections(sections or list(Section.objects.filter(exam=exam)))
    with_questions = set(bank(sections).values_list("skill_id", flat=True))
    skills = {s.id: s for s in Skill.objects.filter(id__in=with_questions).select_related("domain__section")}
    levels = dict(SkillMastery.objects.filter(user=user, skill_id__in=skills).values_list("skill_id", "level"))
    acc = skill_accuracy(user, list(skills))
    ranked = sorted([sid for sid in acc if levels.get(sid, 0) < 3], key=lambda sid: (acc[sid], levels.get(sid, 0)))
    for slug in weak_slugs(user, exam):
        s = next((k for k in skills.values() if k.slug == slug), None)
        if s and s.id not in ranked:
            ranked.append(s.id)
    lesson, _ = up_next(user, sections)
    if lesson:
        ranked += [s.id for s in lesson.skills.all() if s.id in skills and s.id not in ranked]
    ranked += [sid for sid in sorted(skills, key=lambda i: (skills[i].domain.section.order, skills[i].domain.order, skills[i].order))
               if sid not in ranked and levels.get(sid, 0) < 3]
    return [skills[sid] for sid in ranked[:n]]


def _weak_or_any(user, exam, n, sections):
    """weakest_skills, or None (any skill in `sections`) once nothing is left to work on: a student with every
    live skill Mastered still gets questions, from the live courses only (`sections` never holds Science unless
    it was asked for)."""
    return weakest_skills(user, exam, n, sections) or None


def _order(user, questions):
    """Unseen first, then ones last answered wrong, then right ones answered longest ago."""
    last = {}
    for qid, ok, at in Answer.objects.filter(user=user, question__in=questions).values_list("question_id", "correct", "created_at").order_by("created_at"):
        last[qid] = (ok, at)

    def key(q):
        if q.id not in last:
            return (0, 0, q.order)
        ok, at = last[q.id]
        return (2 if ok else 1, at.timestamp(), q.order)

    return sorted(questions, key=key)


def _interleave(groups, n):
    out, groups = [], [g for g in groups if g]
    while groups and len(out) < n:
        for g in list(groups):
            if g:
                out.append(g.pop(0))
                if len(out) >= n:
                    break
            if not g:
                groups.remove(g)
    return out


def choose(user, *, sections, skills=None, level="mixed", n=10, focus="weak"):
    qs = bank(sections)
    if level in ("easy", "medium", "hard"):
        qs = qs.filter(difficulty=level)
    if focus == "mistakes":
        ids = list(due_items(user).values_list("question_id", flat=True))
        return list(qs.filter(id__in=ids))[:n]
    if focus == "new":
        started = SkillMastery.objects.filter(user=user, level__gt=0).values_list("skill_id", flat=True)
        qs = qs.exclude(skill_id__in=started)
    if skills is not None:
        qs = qs.filter(skill__in=skills)
    by_skill = defaultdict(list)
    for q in qs:
        by_skill[q.skill_id].append(q)
    order = [s.id for s in skills] if skills else list(by_skill)
    return _interleave([_order(user, by_skill[sid]) for sid in order], n)


def _pick_pool(user, sections):
    """Questions a picked set may use: the live bank, minus anything the student already got right today.
    The set never drops under PICK_FLOOR (or the whole bank, if smaller): when fewer than that are left, today's
    right answers top it up, least recently answered first, so a student never loops on one missed question."""
    pool = list(bank(sections))
    done = {}
    for qid, at in (Answer.objects.filter(user=user, correct=True, created_at__date=timezone.localdate(), question__in=pool)
                    .values_list("question_id", "created_at").order_by("created_at")):
        done[qid] = at
    fresh = [q for q in pool if q.id not in done]
    short = min(PICK_FLOOR, len(pool)) - len(fresh)
    if short <= 0:
        return fresh
    return fresh + sorted((q for q in pool if q.id in done), key=lambda q: (done[q.id], q.id))[:short]


def pick_length(user, sections, n=PICK_LENGTH):
    """How many questions the next picked set will have (pick_set takes all of this pool, up to n)."""
    return min(n, len(_pick_pool(user, sections)))


def pick_rng(user):
    """One pick per moment: the practice card previews with this and Start builds with it, so they show the same
    questions. It changes as soon as a session is started, so the next set is shuffled afresh."""
    return random.Random(f"{user.id}:pick:{PracticeSession.objects.filter(user=user).count()}")


def pick_set(user, exam, sections, n=PICK_LENGTH, rng=None):
    """The "picked for you" set: weak skills first, but varied.

    At most PICK_PER_SKILL questions from one skill, nothing answered correctly today, unseen and missed questions
    before ones already answered right, and the right answer spread across A to D (choices are never reordered:
    explanations name choices by letter and "NO CHANGE" is always A, so the set is balanced instead). The caps give
    way, position first, when the pool is too small to fill the set. The order is random per session and is
    stored on the session, so a reload or resume shows the same order."""
    rng = rng or random.Random()
    pool = _pick_pool(user, sections)
    ranked = [s.id for s in weakest_skills(user, exam, PICK_SKILLS, sections)]
    by_skill = defaultdict(list)
    for q in pool:
        by_skill[q.skill_id].append(q)
    rest = [sid for sid in by_skill if sid not in ranked]
    rng.shuffle(rest)
    order = [sid for sid in ranked if sid in by_skill] + rest

    last = {}
    for qid, ok, at in (Answer.objects.filter(user=user, question__in=pool).values_list("question_id", "correct", "created_at")
                        .order_by("created_at")):
        last[qid] = (ok, at)

    def key(q):  # unseen, then last answered wrong, then right ones answered longest ago; random within a tier
        if q.id not in last:
            return (0, rng.random())
        ok, at = last[q.id]
        return (2, at.timestamp()) if ok else (1, rng.random())

    queues = {sid: sorted(by_skill[sid], key=key) for sid in order}
    position_cap = max(1, int(n * PICK_POSITION_SHARE))
    chosen, per_skill, per_position = [], Counter(), Counter()

    def position(q):
        return q.answer if q.kind == Question.Kind.MCQ and not q.is_spr else None

    def fill(sids, skill_cap, spread):
        took = True
        while took and len(chosen) < n:
            took = False
            for sid in sids:
                if len(chosen) >= n:
                    break
                if skill_cap and per_skill[sid] >= skill_cap:
                    continue
                for q in queues[sid]:
                    pos = position(q)
                    if spread and pos is not None and per_position[pos] >= position_cap:
                        continue
                    queues[sid].remove(q)
                    chosen.append(q)
                    per_skill[sid] += 1
                    if pos is not None:
                        per_position[pos] += 1
                    took = True
                    break

    weak = order[:PICK_WEAK]  # most of the set comes from here, as before; the rest adds variety
    fill(weak, PICK_PER_SKILL, True)
    fill(order, PICK_PER_SKILL, True)
    fill(weak, PICK_PER_SKILL, False)
    fill(order, PICK_PER_SKILL, False)
    fill(order, None, False)
    rng.shuffle(chosen)
    return chosen


def _sections_for(profile_exam, subject):
    """The sections a session draws from: one course when it's named, else every live course (never Science)."""
    secs = Section.objects.filter(exam=profile_exam)
    if subject and subject != "both":
        return list(secs.filter(slug=subject))
    return live_sections(secs)


@transaction.atomic
def start_session(user, profile, data):
    mode = data.get("mode", "pick")
    exam = profile.primary_exam
    n = ascii_int(data.get("length")) or 10
    n = n if n in LENGTHS else 10
    time_limit = None
    config = {}
    if mode == "question":
        q = Question.objects.filter(id=data.get("question")).first()
        if not q:
            return None, "That question doesn't exist."
        if not Question.objects.filter(in_practice_pool(), pk=q.pk).exists():
            return None, "That question isn't available in practice."
        questions, title = [q], q.skill.name
    elif mode == "skill":
        skill = Skill.objects.filter(slug=data.get("skill")).select_related("domain__section").first()
        if not skill:
            return None, "That skill doesn't exist."
        section = skill.domain.section
        questions = choose(user, sections=[section] if section else None, skills=[skill], n=n)
        title = skill.name
    elif mode == "review":
        ids = list(due_items(user).values_list("question_id", flat=True)[:n]) or list(open_items(user).values_list("question_id", flat=True)[:n])
        questions, title = list(Question.objects.filter(id__in=ids).select_related("skill__domain__section")), "Mistake review"
    elif mode == "quick":
        sections = _sections_for(exam, "both")
        questions = choose(user, sections=sections, skills=_weak_or_any(user, exam, 5, sections), n=5)
        title = "Quick 5"
    elif mode == "timed":
        sections = _sections_for(exam, data.get("subject") or "both")
        questions = choose(user, sections=sections, skills=_weak_or_any(user, exam, 6, sections), n=10, focus="any")
        time_limit = sum(q.skill.domain.section.seconds_per_question for q in questions)
        from accounts.prefs import get as pref

        if pref(user, "extended_time"):
            time_limit = round(time_limit * 1.5)  # the student's own setting, not an official accommodation
        title = "Timed set"
    elif mode == "daily":
        existing = PracticeSession.objects.filter(user=user, mode="daily", started_at__date=timezone.localdate()).first()
        if existing:
            return existing, None
        sections = _sections_for(exam, "both")
        pool = choose(user, sections=sections, skills=_weak_or_any(user, exam, 3, sections), n=6, level="mixed")
        if not pool:
            return None, "No questions available yet."
        seed = int(hashlib.sha256(f"{user.id}:{timezone.localdate()}".encode()).hexdigest(), 16)
        questions, title = [pool[seed % len(pool)]], "Today's question"
    elif mode == "custom":
        subject = data.get("subject") or "both"
        focus = data.get("focus") or "weak"
        sections = _sections_for(exam, subject)
        skills = _weak_or_any(user, exam, 3, sections) if focus == "weak" else None
        questions = choose(user, sections=sections, skills=skills, n=n, focus=focus, level=data.get("level") or "mixed")
        title = {"weak": "Weak skills mix", "mistakes": "Mistakes", "new": "New material", "any": "Mixed practice"}.get(focus, "Practice")
    elif mode == "mastery":
        from .models import Lesson

        lesson = Lesson.objects.filter(slug=data.get("lesson")).first()
        i = data.get("step")
        step = lesson.steps[i] if lesson and isinstance(i, int) and 0 <= i < len(lesson.steps) else None
        if not step or step.get("kind") != "mastery":
            return None, "That isn't a mastery check."
        skills = list(Skill.objects.filter(slug__in=step["skills"]).select_related("domain__section"))
        n = step["count"]
        sections = {sk.domain.section for sk in skills}
        # A course-map skill has no section: then don't filter by section at all (the skills already narrow it).
        # Leave out the questions this lesson has already asked with the answers shown (its checks, and its video
        # and trap practice), unless the skills have too few others: then they fill the gaps, never a short check.
        from .blocks import question_refs
        from .courses import step_questions

        asked = set(question_refs(lesson.steps))
        asked |= {q.slug for j, st in enumerate(lesson.steps) if st.get("kind") == "trap" for q in step_questions(lesson, j)}
        pool = choose(user, sections=None if None in sections else list(sections), skills=skills, n=n + len(asked), focus="any")
        questions = ([q for q in pool if q.slug not in asked] + [q for q in pool if q.slug in asked])[:n]
        title = step.get("title") or "Mastery check"
        config = {"lesson": lesson.slug, "step": i, "skills": step["skills"], "pass_pct": step["pass_pct"]}
    else:  # pick
        sections = _sections_for(exam, "both")
        questions = pick_set(user, exam, sections, rng=pick_rng(user))
        title = "Weak skills mix"
    questions = questions[:MAX_SESSION]
    if not questions:
        return None, "No questions match those settings yet. Try a different mix."
    s = PracticeSession.objects.create(user=user, mode=mode, title=title, question_ids=[q.id for q in questions], time_limit=time_limit,
                                       config=config)
    return s, None


def session_seed(s):
    """Keeps shuffles (e.g. order items) the same for a session across reloads."""
    return f"{s.user_id}:practice:{s.id}"


def _response(q, a):
    """A stored session answer as a structured response (older rows only have choice and text)."""
    return a.get("response") if isinstance(a.get("response"), dict) else response_of(q, a.get("choice"), a.get("text", ""))


def _deferred(s):
    """Timed sets and mastery checks show no answers until the end."""
    return s.mode in ("timed", "mastery") and not s.finished_at


def session_payload(s):
    qs = {q.id: q for q in Question.objects.filter(id__in=s.question_ids).select_related("skill__domain__section")}
    items = []
    for qid in s.question_ids:
        q = qs.get(qid)
        if not q:
            continue
        row = public(q, session_seed(s))
        a = s.answers.get(str(qid))
        if a:
            row["answered"] = {"choice": a.get("choice"), "text": a.get("text", ""), "response": _response(q, a)}
            if not _deferred(s):
                row["answered"]["correct"] = a["correct"]
                row["reveal"] = reveal(q, response=_response(q, a))
        items.append(row)
    return {
        "id": s.id, "mode": s.mode, "title": s.title, "questions": items, "flagged": s.flagged, "current": s.current,
        "time_limit": s.time_limit, "seconds": s.seconds, "finished": bool(s.finished_at), "deferred": _deferred(s),
        "mastery": _mastery_head(s),
    }


@transaction.atomic
def answer(user, s, qid, choice=None, text="", elapsed=0, current=None, response=None, confidence=None):
    """Grade one answer in a session. Any question kind: `response` is the structured answer, and the older
    (choice, text) pair still works for multiple choice and typed answers. Returns None if it doesn't fit."""
    from .services import get_profile, record_study

    s = PracticeSession.objects.select_for_update().get(pk=s.pk)
    if qid not in s.question_ids:
        return None
    q = Question.objects.select_related("skill__domain__section").get(id=qid)
    text = (text or "").strip()[:40]
    resp = response_of(q, choice, text, response)
    if not isinstance(resp, dict):
        return None
    if q.kind == Question.Kind.MCQ:
        c = resp.get("choice")
        if not isinstance(c, int) or isinstance(c, bool) or not 0 <= c < len(q.choices):
            return None
        choice = c
    elif q.kind == Question.Kind.SPR:
        text = str(resp.get("text") or "").strip()[:40]
        resp = {"text": text}
    record_study(user, elapsed)
    s.seconds += max(0, min(int(elapsed or 0), 300))
    if current is not None:
        s.current = min(current, len(s.question_ids) - 1)
    key = str(qid)
    first = key not in s.answers and not s.finished_at
    moved = {}
    if first:
        correct, moved = record(user, q, choice, text, Answer.Source.PRACTICE, response=resp, confidence=confidence)
        s.answers[key] = {"choice": choice if q.kind == Question.Kind.MCQ else None, "text": text if q.kind == Question.Kind.SPR else "",
                          "response": resp, "correct": correct}
        if correct:
            p = get_profile(user)
            p.xp += XP_PER_CORRECT
            p.save(update_fields=["xp"])
    else:
        correct = graders.is_correct(q, resp)
    s.save()
    if _deferred(s):
        return {"saved": True}
    return {
        "correct": correct, "first": first, "reveal": reveal(q, response=resp),
        "moved": [{"skill": q.skill.name, "to": mastery.LEVEL_NAMES[new]} for _, (old, new) in moved.items()],
    }


def daily_streak(user):
    """Days in a row with today's question answered, ending today (or yesterday)."""
    days = {timezone.localtime(d).date() for d in PracticeSession.objects.filter(user=user, mode="daily", finished_at__isnull=False)
            .values_list("started_at", flat=True)}
    today = timezone.localdate()
    day = today if today in days else today - timedelta(days=1)
    n = 0
    while day in days:
        n += 1
        day -= timedelta(days=1)
    return n


@transaction.atomic
def finish(user, s, elapsed=0):
    from .services import get_profile, record_study

    s = PracticeSession.objects.select_for_update().get(pk=s.pk)
    bonus = 0
    if not s.finished_at:
        record_study(user, elapsed)
        s.seconds += max(0, min(int(elapsed or 0), 300))
        s.finished_at = timezone.now()
        s.save()
        if s.mode == "daily" and any(a["correct"] for a in s.answers.values()):
            bonus = DAILY_XP
            p = get_profile(user)
            p.xp += bonus
            p.save(update_fields=["xp"])
    answers = s.answers.values()
    qs = {q.id: q for q in Question.objects.filter(id__in=s.question_ids).select_related("skill__domain__section")}
    results = []
    for qid in s.question_ids:
        a = s.answers.get(str(qid))
        q = qs.get(qid)
        if q:
            results.append({"id": qid, "prompt": tidy(texts(q)[0] or texts(q)[1], 140).replace("\n", " "), "skill": q.skill.name,
                            "correct": a["correct"] if a else None, "reveal": reveal(q, response=_response(q, a)) if a else None})
    by_skill = {}
    for qid in s.question_ids:
        q, a = qs.get(qid), s.answers.get(str(qid))
        if q and a:
            row = by_skill.setdefault(q.skill_id, {"slug": q.skill.slug, "name": q.skill.name, "right": 0, "total": 0})
            row["total"] += 1
            row["right"] += 1 if a["correct"] else 0
    from .models import DailyActivity

    today = DailyActivity.objects.filter(user=user, date=timezone.localdate()).values_list("seconds", flat=True).first() or 0
    right = sum(1 for a in answers if a["correct"])
    return {
        # Real numbers only: XP is what answer() and the daily bonus already paid out, minutes are this session's
        # share of today's study time against the student's own daily goal.
        "xp": right * XP_PER_CORRECT + (DAILY_XP if s.mode == "daily" and right else 0),
        "goal": {"added_minutes": s.seconds // 60, "today_minutes": today // 60,  # both floored, so they agree
                 "goal_minutes": get_profile(user).daily_minutes},
        "skills": list(by_skill.values()),
        "correct": sum(1 for a in answers if a["correct"]), "answered": len(s.answers), "total": len(s.question_ids),
        "seconds": s.seconds, "flagged": len(s.flagged), "missed": sum(1 for a in answers if not a["correct"]),
        "bonus_xp": bonus, "results": results, "mode": s.mode,
        "mastery": mastery_result(user, s, qs) if s.mode == "mastery" else None,
    }


def _mastery_head(s):
    """What a mastery check shows while it runs: how many right to pass, and the lesson to go back to."""
    if s.mode != "mastery":
        return None
    from .courses import pass_mark

    return {"need": pass_mark(len(s.question_ids), s.config.get("pass_pct", 0)), "lesson": s.config.get("lesson")}


def mastery_result(user, s, qs):
    """Pass or not yet, right answers by skill, the skills' current levels, and lessons to review.
    Levels come from mastery.update_mastery like any practice answer; this only reports them."""
    from .courses import pass_mark
    from .mastery import LEVEL_NAMES
    from .models import Lesson, SkillMastery

    total = len(s.question_ids)
    right = sum(1 for a in s.answers.values() if a.get("correct"))
    need = pass_mark(total, s.config.get("pass_pct", 0))
    by = {}
    for qid in s.question_ids:
        q = qs.get(qid)
        if q:
            row = by.setdefault(q.skill_id, {"slug": q.skill.slug, "name": q.skill.name, "right": 0, "total": 0})
            row["total"] += 1
            row["right"] += 1 if (s.answers.get(str(qid)) or {}).get("correct") else 0
    levels = dict(SkillMastery.objects.filter(user=user, skill_id__in=by).values_list("skill_id", "level"))
    for sid, row in by.items():
        row["level"] = levels.get(sid, 0)
        row["level_name"] = LEVEL_NAMES[row["level"]]
    missed = [sid for sid, r in by.items() if r["right"] < r["total"]]
    review = [{"slug": l.slug, "title": l.title, "minutes": l.minutes}
              for l in Lesson.objects.filter(skills__in=missed).distinct().order_by("chapter__order", "order")[:3]]
    return {"passed": right >= need, "right": right, "total": total, "need": need, "skills": list(by.values()),
            "review": review, "lesson": s.config.get("lesson"), "weakest": by[missed[0]]["slug"] if missed else None}


def toggle_saved(user, q, saved):
    item, created = ReviewItem.objects.get_or_create(user=user, question=q)
    if not saved and item.times_missed == 0:
        item.delete()
        return
    item.saved = saved
    item.save(update_fields=["saved"])


# ---------- Practice home and search ----------


def home_payload(user, profile):
    exam = profile.primary_exam
    sections = list(Section.objects.filter(exam=exam).order_by("order"))
    live = live_sections(sections)  # the timed set's pace: Science is never in a mixed timed set
    picked = pick_set(user, exam, live, rng=pick_rng(user))  # the very set Start will deliver, so the card never over-promises
    pick_n = len(picked)
    pick_names = dict(Skill.objects.filter(id__in={q.skill_id for q in picked}).values_list("id", "name"))
    pick_skills = [pick_names[sid] for sid, _ in Counter(q.skill_id for q in picked).most_common(3)]
    levels = dict(SkillMastery.objects.filter(user=user).values_list("skill_id", "level"))
    counts = Counter(bank(sections).values_list("skill_id", flat=True))
    today = timezone.localdate()
    daily = PracticeSession.objects.filter(user=user, mode="daily", started_at__date=today).first()
    subjects = []
    for sec in sections:
        rows = []
        for s in Skill.objects.filter(domain__section=sec).select_related("domain").order_by("domain__order", "order"):
            rows.append({"slug": s.slug, "name": s.name, "unit": s.domain.name, "level": levels.get(s.id, 0), "questions": counts.get(s.id, 0)})
        subjects.append({"slug": sec.slug, "title": course_title(sec), "skills": rows})
    return {
        "exam_label": exam_label(exam), "total": sum(counts.values()),
        "pick": {"skills": pick_skills, "length": pick_n, "minutes": max(1, round(pick_n * MINUTES_PER_QUESTION))},
        "due": due_items(user).count(), "to_review": open_items(user).count(),
        "timed": {"questions": 10, "minutes": round(sum(sec.seconds_per_question for sec in live) / len(live) * 10 / 60) if live else 0},
        "subjects": subjects,
        "daily": {"done": bool(daily and daily.finished_at), "started": bool(daily), "streak": daily_streak(user)},
    }


def search(user, profile, text, limit=40):
    qs = bank(list(Section.objects.filter(exam=profile.primary_exam)))
    text = (text or "").strip()
    if text:
        qs = qs.filter(Q(prompt__icontains=text) | Q(passage__icontains=text) | Q(skill__name__icontains=text) | Q(skill__domain__name__icontains=text))
    qs = list(qs.order_by("skill__domain__section__order", "skill__domain__order", "skill__order", "order")[:limit])
    last = {}
    for qid, ok in Answer.objects.filter(user=user, question__in=qs).values_list("question_id", "correct").order_by("created_at"):
        last[qid] = ok
    saved = set(ReviewItem.objects.filter(user=user, saved=True, question__in=qs).values_list("question_id", flat=True))
    out = []
    for q in qs:
        row = public(q, f"{user.id}:search")
        row["status"] = None if q.id not in last else ("correct" if last[q.id] else "missed")
        row["saved"] = q.id in saved
        row["preview"] = " ".join((texts(q)[0] or texts(q)[1]).replace("[[", "").replace("]]", "").split())[:200]
        out.append(row)
    return out
