from django.core.management.base import BaseCommand
from django.db import transaction

from learning.content import course_files
from learning.content.catalog import DIAGNOSTIC, PREREQS, SECTIONS
from learning.content.flashcards import DECKS
from learning.content.game_items import CLUES, SPLICES, TRANSITIONS
from learning.content.practice import PRACTICE
from learning.models import Chapter, Domain, FlashCard, FlashDeck, GameItem, Lesson, Question, Section, Skill, TrapCode


SKIPPED_LESSONS = []  # published lessons left unchanged because the file names an archived question


def upsert(model, defaults, **lookup):
    """update_or_create that leaves alone anything edited in the admin console (and finds archived rows)."""
    manager = getattr(model, "all_objects", model.objects)
    obj = manager.filter(**lookup).first()
    if obj is None:
        return manager.create(**lookup, **defaults), True
    if getattr(obj, "console_edited", False):
        return obj, False
    for k, v in defaults.items():
        setattr(obj, k, v)
    obj.save()
    return obj, True


def load_content():
    """Create or update every course, unit, chapter, skill, question and lesson. Safe to run repeatedly.

    Content removed from the catalog is left in the database (so student progress against it is kept);
    delete it in the admin if it should go.
    """
    SKIPPED_LESSONS.clear()  # the summary covers this run only
    skills = {}
    with transaction.atomic():
        for s_order, (exam, s_slug, s_name, spq, title, icon, desc, domains) in enumerate(SECTIONS):
            section, _ = upsert(
                Section, slug=s_slug,
                defaults={"exam": exam, "name": s_name, "order": s_order, "seconds_per_question": spq,
                          "title": title, "icon": icon, "description": desc},
            )
            for d_order, (d_slug, d_name, weight, d_desc, skill_list) in enumerate(domains):
                domain, _ = upsert(
                    Domain, slug=d_slug,
                    defaults={"section": section, "name": d_name, "order": d_order, "weight": weight, "description": d_desc},
                )
                for k_order, (k_slug, k_name, k_desc, objectives) in enumerate(skill_list):
                    # One chapter per skill for now; the model allows several skills per chapter later.
                    chapter, _ = upsert(
                        Chapter, slug=f"ch-{k_slug}",
                        defaults={"domain": domain, "name": k_name, "objective": objectives[0] if objectives else k_desc,
                                  "order": k_order},
                    )
                    skills[k_slug], _ = upsert(
                        Skill, slug=k_slug,
                        defaults={"domain": domain, "chapter": chapter, "name": k_name, "description": k_desc,
                                  "objectives": objectives, "order": k_order},
                    )

        for skill in skills.values():
            if not skill.console_edited:
                skill.prerequisites.clear()
        for pre, post in PREREQS:
            if not skills[post].console_edited:
                skills[post].prerequisites.add(skills[pre])

        for order, row in enumerate(DIAGNOSTIC):
            slug, skill, difficulty, passage, prompt, choices, answer, explanation, *rest = row
            assert 0 <= answer < len(choices), slug
            upsert(
                Question, slug=slug,
                defaults={
                    "skill": skills[skill], "difficulty": difficulty, "passage": passage, "prompt": prompt,
                    "choices": choices, "answer": answer, "explanation": explanation,
                    "diagnostic": False,
                    "table": rest[0] if rest else None, "order": order,
                },
            )

        for code, text in course_files.extra_trap_codes().items():
            TrapCode.objects.update_or_create(code=code, defaults={"description": text})

        # Course files (learning/content/course/...): lessons with their own question banks, any question kind.
        # They take the first practice-order numbers, so a lesson's own questions come before the older Python bank.
        code_slugs = {q["slug"] for q in PRACTICE}
        file_lessons, problems = course_files.load_all(extra_question_slugs=code_slugs, trap_codes=course_files.trap_codes())
        if problems:
            raise ValueError("Course files have problems (run manage.py validate_course):\n" + "\n".join(
                f"{path.name}: {p}" for path, ps in problems.items() for p in ps))
        file_questions = [q for lesson in file_lessons for q in lesson.get("questions") or []]
        for order, q in enumerate(file_questions):
            upsert(Question, slug=q["slug"], defaults=course_files.question_defaults(q, skills[q["skill"]], 1000 + order))

        for order, q in enumerate(PRACTICE):
            spr = q.get("spr")
            if spr:
                assert "choices" not in q, q["slug"]
            else:
                assert 0 <= q["answer"] < len(q["choices"]), q["slug"]
            upsert(
                Question, slug=q["slug"],
                defaults={
                    "skill": skills[q["skill"]], "difficulty": q["difficulty"], "passage": q.get("passage", ""),
                    "table": q.get("table"), "prompt": q["prompt"], "choices": q.get("choices", []),
                    "answer": q.get("answer", 0), "spr_answers": spr, "explanation": q["explanation"],
                    "choice_feedback": q.get("feedback"), "diagnostic": False, "order": 1000 + len(file_questions) + order,
                },
            )

        orders = {}
        from learning.blocks import question_refs

        for lesson in file_lessons:  # already checked by course_files.load_all
            chapter = Chapter.objects.get(slug=f"ch-{lesson['chapter']}")
            orders[chapter.id] = orders.get(chapter.id, -1) + 1
            live = Lesson.all_objects.filter(slug=lesson["slug"]).first()
            archived = list(Question.all_objects.filter(slug__in=question_refs(lesson["steps"]), archived=True)
                            .values_list("slug", flat=True))
            # Same blocker as ops validate: a published lesson must never name an archived question. A new lesson
            # would be created published, so it's skipped too; a draft (or console-edited) one is left to ops.
            if archived and (live is None or (live.status == Lesson.Status.PUBLISHED and not live.console_edited)):
                SKIPPED_LESSONS.append(f"{lesson['slug']} ({'new, not created' if live is None else 'left unchanged'}; "
                                       f"archived: {', '.join(archived)})")
                continue
            obj, changed = upsert(
                Lesson, slug=lesson["slug"],
                defaults={"chapter": chapter, "title": lesson["title"], "minutes": lesson["minutes"],
                          "order": orders[chapter.id], "steps": lesson["steps"]},
            )
            if changed:
                obj.skills.set([skills[s] for s in lesson["skills"]])

        for d_order, d in enumerate(DECKS):
            deck, _ = upsert(FlashDeck, {"name": d["name"], "icon": d["icon"], "meta": d["meta"], "order": d_order}, slug=d["slug"])
            for c_order, (key, front, back, ex) in enumerate(d["cards"]):
                upsert(FlashCard, {"front": front, "back": back, "example": ex, "order": c_order}, deck=deck, key=key)

        for order, (key, text, ok, why) in enumerate(SPLICES):
            upsert(GameItem, {"game": "comma-splice-sprint", "text": text, "ok": ok, "answer": "", "wrong": [], "why": why, "order": order}, key=key)
        for game, bank in (("transition-match", TRANSITIONS), ("context-clues", CLUES)):
            for order, (key, text, answer, wrong, why) in enumerate(bank):
                upsert(GameItem, {"game": game, "text": text, "answer": answer, "wrong": wrong, "ok": None, "why": why, "order": order}, key=key)
    return len(skills), len(DIAGNOSTIC) + len(PRACTICE) + len(file_questions), len(file_lessons)


def report_drafts(cmd):
    """Load the course-map drafts (learning/course_drafts.py), report what happened and return the problems."""
    from learning.course_drafts import load_drafts

    stats = {}
    d_lessons, d_questions, problems = load_drafts(stats=stats)
    if d_lessons or problems:
        cmd.stdout.write(
            f"Course-map drafts: {d_lessons} lessons and {d_questions} questions checked; "
            f"{stats['new_lessons']} lessons and {stats['new_questions']} questions were new and start as drafts. "
            "Existing lessons and questions keep their status (publish from the ops console).")
    for name, ps in problems.items():
        for p in ps:
            cmd.stderr.write(f"  skipped {name}: {p}")
    return problems


class Command(BaseCommand):
    help = "Load courses, skills, questions and lessons from learning/content (create or update)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--skip-drafts", action="store_true",
            help="Don't load the course-map drafts (deploy/start.sh loads them with load_course_drafts after import_course_map).")

    def handle(self, *args, **options):
        n_skills, n_questions, n_lessons = load_content()
        self.stdout.write(f"Content loaded: {n_skills} skills, {n_questions} questions, {n_lessons} lessons.")
        if SKIPPED_LESSONS:
            self.stderr.write(f"WARNING: {len(SKIPPED_LESSONS)} lesson(s) were skipped because the file names an archived "
                              f"question: {'; '.join(SKIPPED_LESSONS)}. Restore the question or change the lesson file, "
                              "then load again.")
            SKIPPED_LESSONS.clear()
        if not options["skip_drafts"]:
            report_drafts(self)
