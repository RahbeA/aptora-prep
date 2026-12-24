"""Publishing a lesson: the one place a lesson's status changes (the owner-only ops action calls it).

Publishing makes the lesson, its flashcard decks and its own draft questions visible to students in one step.
"Its questions" are the ones its steps point at plus the draft questions on its skills (that's how the course
drafts loader files them). Unpublishing hides the lesson again, plus the decks and course-map questions no
other published lesson still uses. Catalog-bank questions (on skills without a course-map code) are never
hidden by unpublishing, so the practice bank can't shrink by accident.
"""
from django.db import transaction
from django.db.models import Q

from .blocks import BLOCKS, question_refs
from .models import ContentStatus, FlashDeck, Lesson, Question

PUBLISHED, DRAFT = ContentStatus.PUBLISHED, ContentStatus.DRAFT


def _decks(lesson):
    return {s.get("deck") for s in lesson.steps or [] if isinstance(s, dict) and s.get("kind") == "cards" and s.get("deck")}


def _questions(lesson, status):
    """The lesson's questions now in `status`: those its steps name, plus those on its skills. Drafts only ever
    come from the lesson's own skills, so publishing one lesson can't publish another lesson's draft question."""
    refs = set(question_refs(lesson.steps or []))
    qs = Question.all_objects.filter(Q(slug__in=refs) | Q(skill__in=lesson.skills.all()), status=status)
    # An archived draft stays a draft: publishing never brings back a question someone archived.
    return qs.filter(skill__in=lesson.skills.all(), archived=False) if status == DRAFT else qs


def foreign_drafts(lesson):
    """Draft questions the lesson's steps name that belong to another lesson's skills. An archived draft doesn't
    count: publishing never brings one back, so there's nothing for its own lesson to publish first."""
    refs = set(question_refs(lesson.steps or []))
    return sorted(Question.all_objects.filter(slug__in=refs, status=DRAFT, archived=False).exclude(skill__in=lesson.skills.all())
                  .values_list("slug", flat=True))


def archived_refs(lesson, lock=False):
    """Questions the lesson's steps name that are archived: students would get an error on that step. With `lock`
    (inside a transaction), the named question rows are locked first, so an archive can't land after this check."""
    refs = set(question_refs(lesson.steps or []))
    if lock:
        list(Question.all_objects.select_for_update().filter(slug__in=refs).order_by("pk").values_list("pk", flat=True))
    return sorted(Question.all_objects.filter(slug__in=refs, archived=True).values_list("slug", flat=True))


def unpublishable(lesson):
    """Why this lesson can't be published yet ([] when it can)."""
    kinds = sorted({s.get("kind") for s in lesson.steps or [] if isinstance(s, dict)
                    and s.get("kind") in BLOCKS and not BLOCKS[s.get("kind")].rendered})
    return [f"The app can't show {k} steps yet." for k in kinds] + [
        f"Question {s} is a draft; publish its lesson first." for s in foreign_drafts(lesson)] + [
        f"Question {s} is archived; remove it from the lesson or restore it." for s in archived_refs(lesson)]


def lessons_using(slugs, lock=False):
    """{question slug: [published lesson slugs]} for the questions among `slugs` that a published, live lesson's
    steps name: archiving one would break that step (a 500 for students). With `lock`, every live lesson row is
    locked first (in pk order), the same rows set_lesson_status locks, so an archive and a publish can't race."""
    slugs = set(slugs)
    if lock:
        list(Lesson.all_objects.select_for_update().filter(archived=False).order_by("pk").values_list("pk", flat=True))
    out = {}
    for les in Lesson.objects.filter(archived=False).only("slug", "steps").order_by("slug"):
        for s in slugs & set(question_refs(les.steps or [])):
            out.setdefault(s, []).append(les.slug)
    return out


SKIPPED_ARCHIVES = []  # stale questions left live in this load run; each load command resets it first and summarizes it at the end


def reset_skipped_archives():
    """Start a load command's run with an empty list, so the summary only covers this run."""
    SKIPPED_ARCHIVES.clear()


def skipped_archives_summary(stderr):
    """Print, then clear, the loaders' skipped archives: they stay live in their form or diagnostic."""
    if SKIPPED_ARCHIVES:
        stderr.write(f"WARNING: {len(SKIPPED_ARCHIVES)} stale question(s) were NOT archived because a published lesson "
                     f"uses them, so they stay live in their form or diagnostic: {', '.join(SKIPPED_ARCHIVES)}. "
                     "Remove them from the lesson (ops console), then run this load again.")
    SKIPPED_ARCHIVES.clear()


def archivable(questions, stdout=None, verb="archived"):
    """For content loaders: the queryset without questions a published lesson uses, each skipped with a warning
    (they stay live until the lesson stops using them). `verb` names what was skipped ("archived", "deleted")."""
    used = lessons_using(questions.values_list("slug", flat=True))
    SKIPPED_ARCHIVES.extend(sorted(used))
    for q, ls in sorted(used.items()):
        msg = f"  WARNING: {q} not {verb}: published lesson {', '.join(ls)} uses it"
        if stdout:
            stdout.write(msg)
        else:
            import logging

            logging.getLogger(__name__).warning(msg.strip())
    return questions.exclude(slug__in=used)


def archive_refusal(used):
    """The message for questions that can't be archived (`used` from lessons_using)."""
    return "; ".join(f"Question {q} is used by published lesson {', '.join(ls)}" for q, ls in sorted(used.items())) + \
        ". Remove it from the lesson, or unpublish the lesson, before archiving it."


@transaction.atomic
def set_lesson_status(lesson, status):
    """Publish or unpublish `lesson` with its decks and questions. Returns what changed, for the audit log."""
    lesson = Lesson.all_objects.select_for_update().get(pk=lesson.pk)
    if status == PUBLISHED:
        problems = unpublishable(lesson)
        if problems:
            raise ValueError(" ".join(problems))
        questions = list(_questions(lesson, DRAFT).values_list("slug", flat=True))
        decks = list(FlashDeck.all_objects.filter(slug__in=_decks(lesson), status=DRAFT).values_list("slug", flat=True))
    else:
        others = Lesson.all_objects.filter(status=PUBLISHED).exclude(pk=lesson.pk)
        kept_refs, kept_decks = set(), set()
        for o in others.only("steps"):
            kept_refs.update(question_refs(o.steps or []))
            kept_decks.update(_decks(o))
        kept_skills = set(Lesson.skills.through.objects.filter(lesson__in=others).values_list("skill_id", flat=True))
        questions = list(_questions(lesson, PUBLISHED).filter(skill__code__isnull=False)
                         .exclude(slug__in=kept_refs).exclude(skill_id__in=kept_skills).values_list("slug", flat=True))
        decks = list(FlashDeck.all_objects.filter(slug__in=_decks(lesson) - kept_decks, status=PUBLISHED).values_list("slug", flat=True))
    Question.all_objects.filter(slug__in=questions).update(status=status)
    FlashDeck.all_objects.filter(slug__in=decks).update(status=status)
    before = lesson.status
    Lesson.all_objects.filter(pk=lesson.pk).update(status=status)
    return {"lesson": lesson.slug, "status": {"before": before, "after": status}, "questions": sorted(questions), "decks": sorted(decks)}
