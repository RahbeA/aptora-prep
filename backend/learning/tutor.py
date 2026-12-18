"""Ask Ace, the AI tutor.

No AI provider is connected yet. To connect one:
  1. Set AI_PROVIDER, AI_API_KEY and AI_MODEL (environment variables; see config/settings.py).
  2. Fill in `_call_provider` below. It receives the system prompt and the conversation so far, and
     returns Ace's reply as plain text.

Until then `configured()` is False: the app shows that the chat isn't connected yet, and everything
that doesn't need AI keeps working (explaining from stored explanations, "Similar problem", today's
question, quizzes through practice).
"""
from django.conf import settings
from django.utils import timezone

from .courses import course_info, course_title, exam_label
from .models import Answer, Question, ReviewItem, SkillMastery, TutorConversation, TutorMessage
from .practice import answer_label, response_label, texts, tidy

MAX_HISTORY = 20  # messages sent to the model per reply


class NotConfigured(Exception):
    pass


def provider_ready():
    return bool(settings.AI_API_KEY)


def configured():
    """A provider is connected and the tutor isn't switched off in the admin console."""
    from ops.models import config

    return provider_ready() and config().tutor_enabled


def _call_provider(system, history):
    """Send the conversation to the AI provider and return Ace's reply.

    `history` is a list of {"role": "user" | "assistant", "content": str}, oldest first.
    """
    # Connect the chosen provider here, e.g. with its official SDK, using settings.AI_API_KEY and settings.AI_MODEL.
    raise NotConfigured("No AI provider is connected yet.")


GUIDELINES = """You are Ace, the friendly tutor inside Aptora, an SAT and ACT prep app for high school students.
- Give a hint or a guiding question first. Give the full answer only when the student asks for it.
- Keep replies short: a few sentences, or a short numbered list for steps.
- Use plain language. No emojis. Never make up facts about the student, the tests, or test dates.
- Stay on SAT/ACT prep and studying. If asked about something else, steer back kindly.
- Never claim a score prediction is certain; practice scores are estimates."""


def system_prompt(convo):
    user = convo.user
    profile = getattr(user, "study", None)
    lines = [GUIDELINES, ""]
    from accounts.prefs import get as pref

    if not pref(user, "hints"):
        lines += ["This student turned off hints-first: when they ask about a question, explain the full solution directly.", ""]
    if profile:
        lines.append(f"The student is preparing for the {exam_label(profile.primary_exam)}.")
        if profile.effective_test_date:
            d = profile.effective_test_date
            lines.append(f"Their test date is {d:%B} {d.day}, {d.year}.")
    q = convo.question
    if q:
        lines += ["", f"They are asking about this {course_info(q.skill.domain)["title"]} question ({q.skill.name}):"]
        passage, prompt, _ = texts(q)
        if passage:
            lines.append(f"Passage: {passage}")
        lines.append(f"Question: {prompt}")
        if q.choices:
            lines.append("Choices: " + "; ".join(f"{'ABCD'[i]}) {c}" for i, c in enumerate(q.choices)))
        lines.append(f"Correct answer: {answer_label(q)}. Explanation: {q.explanation}")
        given = convo.context.get("yours")
        if given:
            lines.append(f"The student answered: {given}.")
    return "\n".join(lines)


def reply(convo):
    if not configured():
        raise NotConfigured
    history = [{"role": m.role, "content": m.text} for m in convo.messages.exclude(text="").order_by("-created_at", "-id")[:MAX_HISTORY]][::-1]
    return _call_provider(system_prompt(convo), history)


# ---------- Conversations that start without AI ----------


def latest_miss(user):
    item = (ReviewItem.objects.filter(user=user, times_missed__gt=0, cleared_at__isnull=True)
            .select_related("question__skill__domain__section").order_by("-last_missed_at").first())
    return item


def start(user, kind, question_id=None, text=""):
    """Create a conversation with an opening line from Ace. Openers are fixed text, so they work without AI."""
    if kind == "mistake":
        from .practice import visible_to

        item, q = None, None
        if question_id:
            item = (ReviewItem.objects.filter(user=user, question_id=question_id,
                                              question__in=Question.all_objects.filter(visible_to(user)))
                    .select_related("question__skill").first())
            q = item.question if item else (
                Question.objects.filter(visible_to(user), id=question_id).select_related("skill").first())
        if q is None:  # no question asked for, or one this student may not open: their latest miss
            item = latest_miss(user)
            q = item.question if item else None
        if not q:
            return None
        yours = response_label(q, item.last_choice, item.last_text) if item and item.times_missed else None
        convo = TutorConversation.objects.create(user=user, title=f"Mistake: {q.skill.name}", question=q,
                                                 context={"yours": yours} if yours else {})
        opener = (f"You picked {yours} on this one. Before I explain, what made that choice look right?" if yours
                  else "Let's look at this one together. What's your first instinct?")
    elif kind == "concept":
        from .practice import weakest_skills

        skill = (weakest_skills(user, user.study.primary_exam, 1) or [None])[0]
        title = skill.name if skill else "A new concept"
        convo = TutorConversation.objects.create(user=user, title=title)
        opener = (f"Let's work on {skill.name}. In one sentence, what do you already know about it?" if skill
                  else "Which skill do you want to work on?")
    elif kind == "plan":
        convo = TutorConversation.objects.create(user=user, title="This week's plan")
        opener = "Let's plan your week. How much time can you study on each day this week?"
    else:
        title = (text or "New chat").strip()
        convo = TutorConversation.objects.create(user=user, title=title[:40] + ("…" if len(title) > 40 else ""))
        opener = ""
    if opener:
        TutorMessage.objects.create(conversation=convo, role="assistant", text=opener)
    return convo


def show_answer(convo):
    """The stored answer and explanation for the question this chat is about. No AI needed."""
    q = convo.question
    if not q:
        return None
    return TutorMessage.objects.create(conversation=convo, role="assistant",
                                       text=f"The answer is {answer_label(q)}. {q.explanation}")


def similar_problem(convo):
    """Another question on the same skill (or the student's weakest), as a 'try one' card. No AI needed."""
    from .practice import weakest_skills

    user = convo.user
    skill = convo.question.skill if convo.question else (weakest_skills(user, user.study.primary_exam, 1) or [None])[0]
    if not skill:
        return None
    shown = set(convo.messages.exclude(problem=None).values_list("problem_id", flat=True))
    if convo.question_id:
        shown.add(convo.question_id)
    answered = set(Answer.objects.filter(user=user, question__skill=skill).values_list("question_id", flat=True))
    pool = list(
        # The chat's "try one" card is multiple choice or a typed answer only.
        Question.objects.filter(skill=skill, diagnostic=False, diagnostic_module__isnull=True, form_section__isnull=True, status="published",
                                kind__in=[Question.Kind.MCQ, Question.Kind.SPR])
        .exclude(id__in=shown)
        .order_by("order")
    )
    pool.sort(key=lambda q: q.id in answered)
    if not pool:
        return None
    return TutorMessage.objects.create(conversation=convo, role="assistant", text="Same skill, slightly different setup:", problem=pool[0])


def lobby(user):
    from .practice import daily_streak, open_items, weakest_skills

    profile = user.study
    exam = profile.primary_exam
    levels = SkillMastery.objects.filter(user=user, level__gt=0).select_related("skill").order_by("-level", "-updated_at")
    facts = []
    if profile.effective_test_date and profile.effective_test_date >= timezone.localdate():
        facts.append(f"{exam_label(exam)} on {profile.effective_test_date:%b} {profile.effective_test_date.day}")
    strong = levels.first()
    if strong:
        facts.append(f"Strong on {strong.skill.name.lower()}")
    weak = weakest_skills(user, exam, 1)
    if weak:
        facts.append(f"Working on {weak[0].name.lower()}")
    miss = latest_miss(user)
    today = _daily_done(user)
    return {
        "enabled": configured(),
        "exam_label": exam_label(exam),
        "facts": facts,
        "missed": open_items(user).count(),
        "latest_miss": miss.question_id if miss else None,
        "weakest": weak[0].name if weak else None,
        "daily": {"done": today, "streak": daily_streak(user)},
        "recent": [{"id": c.id, "title": c.title, "updated": timezone.localtime(c.updated_at).isoformat()}
                   for c in TutorConversation.objects.filter(user=user)[:6]],
    }


def _daily_done(user):
    from .models import PracticeSession

    s = PracticeSession.objects.filter(user=user, mode="daily", started_at__date=timezone.localdate()).first()
    return bool(s and s.finished_at)


def convo_payload(convo):
    from .practice import public

    msgs = []
    for m in convo.messages.select_related("problem__skill__domain__section"):
        msgs.append({"id": m.id, "role": m.role, "text": m.text,
                     "problem": public(m.problem, f"{convo.user_id}:tutor:{m.id}") if m.problem else None})
    q = convo.question
    return {
        "id": convo.id, "title": convo.title, "hints": convo.hints, "xp": convo.xp, "enabled": configured(),
        "context": {
            "tag": f"{course_info(q.skill.domain)['title']} · {q.skill.name}", "text": tidy(texts(q)[0] or texts(q)[1], 220),
            "yours": convo.context.get("yours"), "correct": answer_label(q), "question": q.id,
        } if q else None,
        "messages": msgs,
    }
