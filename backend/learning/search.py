"""App-wide search for the student Search page: lessons, skills, practice questions and flashcards."""
from django.db.models import Q

from .courses import course_title
from .models import FlashCard, Lesson, LessonProgress, SkillMastery, Skill
from .practice import search as question_search

LEVELS = ["Not started", "Familiar", "Proficient", "Mastered"]
PER_GROUP = 8


def site_search(user, profile, text):
    text = " ".join((text or "").split())[:80]
    if len(text) < 2:
        return {"q": text, "groups": []}
    groups = []

    lessons = list(Lesson.objects.filter(Q(title__icontains=text) | Q(chapter__name__icontains=text) | Q(skills__name__icontains=text))
                   .select_related("chapter__domain__section").distinct().order_by("chapter__domain__section__order", "order")[:PER_GROUP])
    prog = {p.lesson_id: p for p in LessonProgress.objects.filter(user=user, lesson__in=lessons)}
    rows = []
    for ls in lessons:
        p = prog.get(ls.id)
        state = "completed" if p and p.completed_at else "in progress" if p else f"{ls.minutes} min"
        sec = ls.chapter.domain.section
        rows.append({"title": ls.title, "meta": f"{course_title(sec)} · {ls.chapter.domain.name} · {state}", "to": f"/app/lessons/{ls.slug}"})
    if rows:
        groups.append({"key": "lessons", "label": "Lessons", "items": rows})

    skills = list(Skill.objects.filter(domain__section__isnull=False).filter(Q(name__icontains=text) | Q(domain__name__icontains=text) | Q(description__icontains=text))
                  .select_related("domain__section").order_by("domain__section__order", "domain__order", "order")[:PER_GROUP])
    levels = dict(SkillMastery.objects.filter(user=user, skill__in=skills).values_list("skill_id", "level"))
    rows = [{"title": s.name, "meta": f"{course_title(s.domain.section)} · {LEVELS[levels.get(s.id, 0)]}", "to": f"/app/skills/{s.slug}"} for s in skills]
    if rows:
        groups.append({"key": "skills", "label": "Skills", "items": rows})

    qs = question_search(user, profile, text, limit=PER_GROUP)
    rows = [{"title": " ".join(q["prompt"].replace("[[", "").replace("]]", "").split())[:160],
             "meta": " · ".join(x for x in [q["skill"]["name"], q["difficulty"].capitalize(),
                                            {"correct": "answered correctly", "missed": "missed"}.get(q["status"], "")] if x),
             "question": q["id"]} for q in qs]
    if rows:
        groups.append({"key": "questions", "label": "Questions", "items": rows})

    rows = [{"title": c.front, "meta": f"{c.deck.name} · {c.back}", "to": f"/app/flashcards?deck={c.deck.slug}"}
            for c in FlashCard.objects.filter(Q(front__icontains=text) | Q(back__icontains=text), deck__status="published").select_related("deck")[:PER_GROUP]]
    if rows:
        groups.append({"key": "flashcards", "label": "Flashcards", "items": rows[:PER_GROUP]})
    return {"q": text, "groups": groups}
