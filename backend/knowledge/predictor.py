"""Aptora predicted score: what the student would likely score on a reference ACT form today.

For each question on the form:
    P(correct) = p_eff * (1 - slip) + (1 - p_eff) * guess
where p_eff is the primary skill's p_known, times (0.5 + 0.5 * p_known) for each secondary skill (secondaries
count at half weight, as in BKT updates), and slip/guess come from the primary skill's parameters adjusted for
the question's difficulty and number of choices (bkt.item_slip_guess). Slip is scaled by PREDICT_SLIP_SCALE:
BKT's tracking slip (0.1) absorbs noise in practice data, but on a test, a student who has truly mastered a
skill misses its items far less often than 1 in 10.

Expected raw per section = sum of P; variance = sum of P(1 - P). Scale scores come from the form's active
ScoreTable (linear between whole raw scores). A section's range is expected raw +/- one standard deviation.
The composite is the rounded average of English, Math and Reading (Science is out of launch scope); its range
is +/- one composite SD = sqrt(sum of section variances) / 3, with each section's SD taken in scale space
(half the scale width of its +/- 1 SD raw range), since the sections vary independently.

"Most points if mastered" for a skill = the scale points gained if its p_known were 1, everything else equal.
Whole-test strategy skills are never listed. This is an estimate, not an official score (LAUNCH_PLAN decision 11).
"""
import math

from . import bkt, content
from .services import p_known_map, params_for

LABEL = "Skill-based estimate"
NOTE = ("An estimate on the ACT 1-36 scale of what you'd score on one of our practice forms, from your answers "
        "on Aptora. Skills you haven't worked on yet count at a starting level. It isn't an official ACT score.")
REFERENCE_FORM = "A01"
SHOW_FROM_OBSERVATIONS = 10  # the Progress page hides the prediction until this many knowledge updates
PREDICT_SLIP_SCALE = 0.2  # predictive slip = 0.2 x tracking slip (0.02 for a typical item with defaults)
SECTIONS = {"act-english": "ENG", "act-math": "MATH", "act-reading": "READ"}  # composite sections, in order
TOP_SKILLS = 3
COMPOSITE_MIN, COMPOSITE_MAX = 1, 36


def half_up(x):
    """ACT rounding: .5 goes up (Python's round() goes to even)."""
    return int(math.floor(x + 0.5))


class NoReferenceForm(LookupError):
    pass


def reference_form(code=None):
    """The ACT practice form to predict on: `code`, else A01, else the first form with all three tables."""
    from learning.models import PracticeForm

    forms = PracticeForm.objects.filter(exam="act").order_by("code")
    if code:
        forms = forms.filter(code=code)
    for form in sorted(forms, key=lambda f: (f.code != REFERENCE_FORM, f.code)):
        sections = {fs.section.slug: fs for fs in form.form_sections.select_related("section")}
        if all(slug in sections and sections[slug].score_tables.filter(is_active=True).exists() for slug in SECTIONS):
            return form, [sections[slug] for slug in SECTIONS]
    raise NoReferenceForm(f"No ACT practice form {code or ''} with score tables for English, Math and Reading.".replace("  ", " "))


def to_scale(table, raw):
    """Scale score for a (possibly fractional) raw score, linear between the table's whole raw scores."""
    raw = max(0.0, min(float(raw), len(table) - 1))
    lo = int(math.floor(raw))
    hi = min(lo + 1, len(table) - 1)
    return table[lo] + (table[hi] - table[lo]) * (raw - lo)


def _p_eff(tags, known):
    p = known.get(tags.primary, bkt.P_INIT)
    for s in tags.secondary:
        p *= 0.5 + 0.5 * known.get(s, bkt.P_INIT)
    return p


def p_correct(tags, known, params):
    """P(correct) for one question at today's knowledge."""
    pr = params.get(tags.primary, bkt.Params())
    slip, guess = bkt.item_slip_guess(pr, tags.difficulty, tags.choices)
    slip *= PREDICT_SLIP_SCALE
    p = _p_eff(tags, known)
    return p * (1 - slip) + (1 - p) * guess


def _items(form_section):
    from learning.models import Question

    out = []
    questions = (Question.objects.filter(form_section=form_section).select_related("form_section__form")
                 .prefetch_related("secondary_skills"))
    for q in questions:
        tags = content.question_tags(q)
        if tags is None:  # untagged: counted at the default prior on its own, with the item's guess
            tags = content.QuestionTags(primary="", difficulty=3, choices=len(q.choices or []))
        out.append(tags)
    return out


def _model(form_section, known, params):
    """The section at today's knowledge: expected raw, its scale score, and each skill's raw gain if mastered."""
    table = form_section.score_tables.filter(is_active=True).order_by("-version").first().raw_to_scale
    items = _items(form_section)
    probs = [p_correct(t, known, params) for t in items]
    expected = sum(probs)
    gains = {}
    for t, p in zip(items, probs):
        for code in {t.primary, *t.secondary}:
            info = content.skill(code)
            if not info or info.whole_test or known.get(code, bkt.P_INIT) >= 1:
                continue
            gains.setdefault(code, [0.0, 0])
            gains[code][0] += p_correct(t, {**known, code: 1.0}, params) - p
            gains[code][1] += 1
    return {
        "form_section": form_section, "table": table, "items": items, "probs": probs, "expected": expected,
        "sd": math.sqrt(sum(p * (1 - p) for p in probs)), "scale": to_scale(table, expected), "gains": gains,
        # Raw points above guessing: what the section loses on items the student never reaches or leaves blank.
        "above_guess": sum(max(0.0, p - bkt.base_guess(t.choices)) for t, p in zip(items, probs)),
    }


def _section(m, known):
    table, expected, sd, scale = m["table"], m["expected"], m["sd"], m["scale"]
    ranked = sorted(
        ((to_scale(table, expected + g) - scale, g, n, code) for code, (g, n) in m["gains"].items()),
        key=lambda r: (-r[0], -r[1], r[3]),
    )
    top = [
        {"skill": code, "title": content.skill(code).title, "points": round(points, 1), "raw_points": round(g, 2),
         "questions": n, "p_known": round(known.get(code, bkt.P_INIT), 3)}
        for points, g, n, code in ranked[:TOP_SKILLS] if g > 0
    ]
    return {
        "section": SECTIONS[m["form_section"].section.slug],
        "name": m["form_section"].section.name,
        "score": half_up(scale),
        "low": half_up(to_scale(table, expected - sd)),
        "high": half_up(to_scale(table, expected + sd)),
        "expected_raw": round(expected, 1),
        "max_raw": len(m["items"]),
        "top_skills": top,
        "_scale": scale,
        "_scale_sd": (to_scale(table, expected + sd) - to_scale(table, expected - sd)) / 2,
    }


def _models(known, form_code=None):
    _form, form_sections = reference_form(form_code)
    params = params_for(list(content.skills()))
    return [_model(fs, known, params) for fs in form_sections]


def gains(known, form_code=None):
    """What the recommender ranks by, in composite points on the reference form:
    {"skills": {code: points if mastered}, "pace": {section: points recovered per unit of lost fraction}}.
    A skill on several sections sums its sections. `pace[s] * f` is the composite gain from no longer losing
    fraction `f` of section s's items to time (unreached or blank items score only a guess).
    Raises NoReferenceForm when there's no ACT form with score tables."""
    skills, pace = {}, {}
    for m in _models(known, form_code):
        n = len(SECTIONS)
        for code, (g, _q) in m["gains"].items():
            skills[code] = skills.get(code, 0.0) + (to_scale(m["table"], m["expected"] + g) - m["scale"]) / n
        sec = SECTIONS[m["form_section"].section.slug]
        pace[sec] = (m["scale"] - to_scale(m["table"], m["expected"] - m["above_guess"])) / n
    return {"skills": skills, "pace": pace}


def predict(user, form_code=None, known=None):
    """The predicted ACT score on a reference form. `known` ({code: p_known}) overrides the student's state."""
    form, form_sections = reference_form(form_code)
    if known is None:
        known = p_known_map(user)
    params = params_for(list(content.skills()))
    sections = [_section(_model(fs, known, params), known) for fs in form_sections]
    n = len(sections)
    score = half_up(sum(s["score"] for s in sections) / n)
    mean = sum(s.pop("_scale") for s in sections) / n
    sd = math.sqrt(sum(s.pop("_scale_sd") ** 2 for s in sections)) / n
    low = max(COMPOSITE_MIN, min(score, half_up(mean - sd)))
    high = min(COMPOSITE_MAX, max(score, half_up(mean + sd)))
    return {
        "label": LABEL,
        "note": NOTE,
        "test": "ACT",
        "form": form.code,
        "composite": {"score": score, "low": low, "high": high},
        "sections": sections,
    }
