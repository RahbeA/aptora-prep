"""Links from ACT-DX1's "Likely priorities" into the recommender.

Each priority is a (section, category) of the diagnostic. Its skills are the course-map skills of the
diagnostic's own questions in that category (their question-skill-map tags). The link is, in order:
1. the recommender's best pick on one of those skills (or one whose dependent is one of them), so it is the
   same lesson, video, practice or game the plan would assign;
2. else skill practice on one of the questions' app skills that has practice questions;
3. else None: the results page shows the priority as plain text, never a dead link.
"""
from dataclasses import replace

from . import content, recommender


def _section_key(question):
    from learning.act_dx import SECTION_KEY

    section = question.diagnostic_module.section if question.diagnostic_module_id else None
    return SECTION_KEY.get(section.slug, section.name.lower()) if section else None


def _category_questions(attempt):
    """{(section key, category): [Question, ...]} for the modules this attempt was served."""
    from learning.act_diagnostic_scoring import category_of
    from learning.models import Question

    qs = (Question.objects.filter(diagnostic_module__code__in=attempt.served_modules or [],
                                  diagnostic_module__diagnostic__code="ACT-DX1")
          .select_related("skill__domain__section", "diagnostic_module__section", "form_section__form",
                          "diagnostic_module__diagnostic"))
    out = {}
    for q in qs:
        if q.subskill_code:
            out.setdefault((_section_key(q), category_of(q.subskill_code)), []).append(q)
    return out


def skill_codes(questions):
    """The course-map skills (primary tags) of these diagnostic questions."""
    return {t.primary for t in (content.question_tags(q) for q in questions) if t}


def dx_priorities(user, attempt):
    """[{"section", "category", "label", "est_section_gain", "pick": Pick dict | None}] for the attempt's
    `priorities.focus_first`, in its order."""
    from learning.models import Question
    from learning.practice import in_practice_pool

    focus = ((attempt.results or {}).get("priorities") or {}).get("focus_first") or []
    if not focus:
        return []
    by_category = _category_questions(attempt)
    ctx = recommender.context(user)
    picks = None  # the ungated ranking, loaded once and only when some priority has skills
    out = []
    for p in focus:
        questions = by_category.get((p.get("section"), p.get("category")), [])
        codes = skill_codes(questions)
        pick = None
        if codes:
            if picks is None:
                ctx_act = ctx if ctx.test == "ACT" else replace(ctx, test="ACT", exam="act")
                picks = recommender.candidates(ctx_act)[1]
            found = next((k for k in picks if not k.extra.get("fallback") and (k.skill in codes or k.for_skill in codes)), None)
            pick = found.as_dict() if found else None
        if pick is None:
            slugs = [q.skill.slug for q in questions if q.skill_id]
            slug = (Question.objects.filter(in_practice_pool(), skill__slug__in=slugs)
                    .values_list("skill__slug", flat=True).first()) if slugs else None
            if slug:
                name = next(q.skill.name for q in questions if q.skill_id and q.skill.slug == slug)
                pick = {"kind": "practice", "title": f"Practice: {name}",
                        "reason": f"Your diagnostic flagged {p.get('label')}, and this set practices it.",
                        "minutes": None, "to": f"/app/practice?skill={slug}",
                        "start": {"mode": "skill", "skill": slug, "length": recommender.PRACTICE_ITEMS}}
        out.append({"section": p.get("section"), "category": p.get("category"), "label": p.get("label"),
                    "status": p.get("status"), "est_section_gain": p.get("est_section_gain"), "pick": pick})
    return out
