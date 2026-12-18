"""Mastery rules. Levels only ever go up.

- Familiar (1): complete a lesson that teaches the skill, or get all of its diagnostic questions right
  (at least one of them medium or hard).
- Proficient (2): Familiar, at least 10 medium-or-hard answers, and 8 of the latest 10 correct.
- Mastered (3): Proficient, and hard questions answered correctly on two days at least 7 days apart.

Lesson checks are graded and logged like any answer, but they count toward Familiar at most: they are
taught moments, not independent evidence, so they never count toward Proficient or Mastered.

A skill is locked while it is Not started and any prerequisite that has a lesson is below Familiar.
"""
from collections import defaultdict
from django.db.models import F
from django.utils import timezone

from .models import Answer, Lesson, LessonProgress, Question, Skill, SkillMastery

PROFICIENT_WINDOW = 10
PROFICIENT_CORRECT = 8
MASTERED_GAP_DAYS = 7
LEVEL_NAMES = ["Not started", "Familiar", "Proficient", "Mastered"]


def record_answer(user, question, choice, source, text="", correct=None, response=None, confidence=None):
    if correct is None:
        correct = choice == question.answer
    if confidence not in (1, 2, 3):
        confidence = None
    Answer.objects.create(user=user, question=question, choice=choice, text=text[:40], correct=correct, source=source,
                          response=response, confidence=confidence)
    m, _ = SkillMastery.objects.get_or_create(user=user, skill_id=question.skill_id)
    SkillMastery.objects.filter(pk=m.pk).update(attempted=F("attempted") + 1, correct=F("correct") + int(correct))
    return correct


def skill_evidence(user, skill_ids):
    """Per skill: medium/hard answers newest first, and the local dates of correct hard answers.
    Lesson-check answers are left out (they can't lift a skill past Familiar)."""
    answers = defaultdict(list)
    hard_days = defaultdict(set)
    rows = (
        Answer.objects.filter(user=user, question__skill_id__in=skill_ids, question__difficulty__in=["medium", "hard"])
        .exclude(source=Answer.Source.LESSON)
        .values_list("question__skill_id", "question__difficulty", "correct", "created_at")
        .order_by("-created_at", "-id")
    )
    for skill_id, difficulty, correct, created in rows:
        answers[skill_id].append(correct)
        if difficulty == "hard" and correct:
            hard_days[skill_id].add(timezone.localtime(created).date())
    return answers, hard_days


def lessons_done(user, skill_ids):
    """Skill ids that have at least one completed lesson."""
    return set(
        Lesson.skills.through.objects.filter(
            skill_id__in=skill_ids,
            lesson_id__in=LessonProgress.objects.filter(user=user, completed_at__isnull=False).values("lesson_id"),
        ).values_list("skill_id", flat=True)
    )


def _spread(days):
    return (max(days) - min(days)).days if len(days) >= 2 else 0


def earned_level(current, lesson_done, recent, hard_days):
    familiar = current >= 1 or lesson_done
    window = recent[:PROFICIENT_WINDOW]
    proficient = familiar and (current >= 2 or (len(window) == PROFICIENT_WINDOW and sum(window) >= PROFICIENT_CORRECT))
    mastered = proficient and (current >= 3 or _spread(hard_days) >= MASTERED_GAP_DAYS)
    return 3 if mastered else 2 if proficient else 1 if familiar else 0


def update_mastery(user, skill_ids):
    """Raise levels the evidence now supports. Returns {skill_id: (old, new)} for skills that moved."""
    skill_ids = list(set(skill_ids))
    if not skill_ids:
        return {}
    answers, hard_days = skill_evidence(user, skill_ids)
    done = lessons_done(user, skill_ids)
    existing = {m.skill_id: m for m in SkillMastery.objects.filter(user=user, skill_id__in=skill_ids)}
    moved = {}
    for sid in skill_ids:
        m = existing.get(sid)
        old = m.level if m else 0
        new = earned_level(old, sid in done, answers[sid], hard_days[sid])
        if new > old:
            if not m:
                m = SkillMastery(user=user, skill_id=sid)
            m.level = new
            if new == 3 and not m.mastered_at:
                m.mastered_at = timezone.now()
            m.save()
            moved[sid] = (old, new)
    return moved


def requirements(level, has_lesson, recent, hard_days):
    """The next level's name and the real rules for reaching it, as checklist rows."""
    window = recent[:PROFICIENT_WINDOW]
    right = sum(window)
    if level == 0:
        if has_lesson:
            return "Familiar", [{"label": "Complete the lesson", "done": False}]
        return "Familiar", [{"label": "Get all of this skill's diagnostic questions right", "done": False}]
    if level == 1:
        return "Proficient", [
            {"label": f"Answer {PROFICIENT_WINDOW} medium or hard questions", "done": len(recent) >= PROFICIENT_WINDOW,
             "progress": f"{min(len(recent), PROFICIENT_WINDOW)} / {PROFICIENT_WINDOW}"},
            {"label": f"Get {PROFICIENT_CORRECT} of your latest {PROFICIENT_WINDOW} right",
             "done": len(window) == PROFICIENT_WINDOW and right >= PROFICIENT_CORRECT,
             "progress": f"{right} / {PROFICIENT_CORRECT}"},
        ]
    if level == 2:
        days = sorted(hard_days)
        return "Mastered", [
            {"label": "Answer a hard question correctly", "done": bool(days)},
            {"label": f"Do it again at least {MASTERED_GAP_DAYS} days later",
             "done": _spread(hard_days) >= MASTERED_GAP_DAYS},
        ]
    return None, []


def progress_pct(level, recent, hard_days, lesson_started=False):
    """Rough progress toward Mastered, for meters. Each level is a third."""
    if level >= 3:
        return 100
    if level == 2:
        return 67 + (16 if hard_days else 0)
    if level == 1:
        window = recent[:PROFICIENT_WINDOW]
        return 33 + round(33 * min(1, sum(window) / PROFICIENT_CORRECT) * min(1, len(window) / PROFICIENT_WINDOW))
    return 10 if lesson_started else 0


class Learner:
    """Everything needed to show a student's state across a set of skills, loaded in a few queries."""

    def __init__(self, user, skills=None):
        self.user = user
        skills = list(skills if skills is not None else Skill.objects.all())
        self.skill_ids = [s.id for s in skills]
        self.levels = dict(SkillMastery.objects.filter(user=user).values_list("skill_id", "level"))
        self.mastered_on = {
            sid: timezone.localtime(at).date()
            for sid, at in SkillMastery.objects.filter(user=user, level=3).values_list("skill_id", "updated_at")
        }
        self.prereqs = defaultdict(list)
        self.unlocks = defaultdict(list)
        for post, pre in Skill.prerequisites.through.objects.values_list("skill_id", "prerequisite_id"):
            self.prereqs[post].append(pre)
            self.unlocks[pre].append(post)
        self.lessons_by_skill = defaultdict(list)
        # Only lessons students can open: a prerequisite whose lesson is still a draft (or archived) teaches
        # nothing yet, so it can't lock anything (publishing is unit by unit, not in prerequisite order).
        for lesson_id, skill_id in Lesson.skills.through.objects.filter(
                lesson__status=Lesson.Status.PUBLISHED, lesson__archived=False).values_list("lesson_id", "skill_id"):
            self.lessons_by_skill[skill_id].append(lesson_id)
        self.progress = {p.lesson_id: p for p in LessonProgress.objects.filter(user=user)}

    def level(self, skill_id):
        return self.levels.get(skill_id, 0)

    def teachable(self, skill_id):
        return bool(self.lessons_by_skill.get(skill_id))

    def lesson_started(self, skill_id):
        return any(lid in self.progress for lid in self.lessons_by_skill.get(skill_id, []))

    def blocking(self, skill_id):
        """Prerequisites holding this skill locked."""
        return [p for p in self.prereqs.get(skill_id, []) if self.teachable(p) and self.level(p) < 1]

    def locked(self, skill_id):
        return self.level(skill_id) == 0 and not self.lesson_started(skill_id) and bool(self.blocking(skill_id))

    def status(self, skill_id):
        """m mastered, p proficient, f familiar, n not started, l locked."""
        if self.locked(skill_id):
            return "l"
        return {3: "m", 2: "p", 1: "f"}.get(self.level(skill_id), "n")

    def lesson_state(self, lesson):
        p = self.progress.get(lesson.id)
        if not p:
            return "not_started"
        return "done" if p.completed_at else "in_progress"


def questions_answered(user, skill_id, limit=8):
    """The latest result on each question this student has answered for a skill."""
    seen, rows = set(), []
    for a in Answer.objects.filter(user=user, question__skill_id=skill_id).select_related("question")[:200]:
        if a.question_id in seen:
            continue
        seen.add(a.question_id)
        q: Question = a.question
        from .practice import texts  # practice imports this module

        passage, prompt, _ = texts(q)
        text = " ".join((passage or prompt).replace("[[", "").replace("]]", "").split())
        rows.append({"prompt": text[:140] + ("…" if len(text) > 140 else ""), "difficulty": q.difficulty,
                     "correct": a.correct, "source": a.get_source_display()})
        if len(rows) >= limit:
            break
    return rows
