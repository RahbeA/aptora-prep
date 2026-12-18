"""Starting knowledge from the ACT diagnostic: where a skill has no evidence yet, start it where the student's
diagnostic says their section is, not at the flat prior.

Rule, per composite section (English, Math, Reading) of the student's latest submitted ACT diagnostic:
- The target is the diagnostic's section scale score (`results["sections"][<section>]["estimate"]`, the
  numbers behind the Aptora score).
- The seed is the one p_known that, given to every section skill the student has no evidence on, makes the
  predictor's expected scale score for that section on the reference form equal the target. Found by bisection
  between SEED_RANGE; two passes, so a secondary skill from another section uses that section's seed.
- It's clamped to SEED_RANGE. The floor sits above BKT's wrong-answer fixed point (bkt.py: seeds must not go
  below it), the cap keeps one diagnostic from marking a skill Mastered.
- Skills with evidence (a SkillKnowledge row) keep it. A skill the student meets for the first time starts at its
  seed, then moves with each answer as before. Science, whole-test skills and SAT-only skills keep p_init.
- No ACT diagnostic, no reference form, or a section without a scale score: p_init, as before.

Seeds are computed once per diagnostic and stored in its `results["knowledge_seed"]` (no migration), keyed by
SEED_VERSION (and recording the reference form used), so a later diagnostic or a new rule recomputes them.
"""
import logging

from . import content

log = logging.getLogger(__name__)

SEED_VERSION = 1
SEED_RANGE = (0.2, 0.9)
DX_SECTIONS = {"english": "ENG", "math": "MATH", "reading": "READ"}
BISECT_STEPS = 24


def _latest_act_diagnostic(user):
    from learning.models import Attempt

    return (Attempt.objects.filter(user=user, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED)
            .exclude(submitted_at__isnull=True).order_by("-submitted_at", "-id").first())


def targets(results):
    """{section code: diagnostic scale score} for the composite sections that have one."""
    out = {}
    for name, code in DX_SECTIONS.items():
        est = ((results or {}).get("sections") or {}).get(name, {}).get("estimate")
        if isinstance(est, (int, float)) and not isinstance(est, bool):
            out[code] = float(est)
    return out


def section_skills(test="ACT"):
    """{section code: [skill codes]} that a seed applies to."""
    out = {}
    for code, info in content.skills().items():
        sec = info.section_on(test)
        if sec in DX_SECTIONS.values() and not info.whole_test:
            out.setdefault(sec, []).append(code)
    return out


def solve(target_scores, form_code=None):
    """{section code: seed} meeting `target_scores` on the reference form (see the module docstring)."""
    from . import predictor
    from .services import params_for

    _form, form_sections = predictor.reference_form(form_code)
    params = params_for(list(content.skills()))
    groups = section_skills()
    models = []
    for fs in form_sections:
        sec = predictor.SECTIONS[fs.section.slug]
        if sec in target_scores and groups.get(sec):
            table = fs.score_tables.filter(is_active=True).order_by("-version").first().raw_to_scale
            models.append((sec, table, predictor._items(fs)))
    known, seeds = {}, {}
    lo_p, hi_p = SEED_RANGE
    for _ in range(2):
        for sec, table, items in models:
            def scale(p):
                k = {**known, **{c: p for c in groups[sec]}}
                return predictor.to_scale(table, sum(predictor.p_correct(t, k, params) for t in items))

            target = target_scores[sec]
            if scale(lo_p) >= target:
                p = lo_p
            elif scale(hi_p) <= target:
                p = hi_p
            else:
                lo, hi = lo_p, hi_p
                for _ in range(BISECT_STEPS):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if scale(mid) < target else (lo, mid)
                p = (lo + hi) / 2
            seeds[sec] = round(p, 4)
            known.update({c: seeds[sec] for c in groups[sec]})
    return seeds


def seeds_for(user):
    """{section code: seed} from the student's latest ACT diagnostic, or {} (everything keeps p_init)."""
    from . import predictor

    if user is None or not getattr(user, "pk", None):
        return {}
    dx = _latest_act_diagnostic(user)
    if dx is None:
        return {}
    results = dx.results or {}
    stored = results.get("knowledge_seed")
    if isinstance(stored, dict) and stored.get("version") == SEED_VERSION:  # computed once per diagnostic
        return {k: float(v) for k, v in (stored.get("sections") or {}).items()}
    want = targets(results)
    if not want:
        return {}
    try:
        form, _ = predictor.reference_form()
    except predictor.NoReferenceForm:
        return {}
    try:
        seeds = solve(want, form.code)
    except Exception:  # never let seeding break a page: fall back to p_init
        log.exception("knowledge: diagnostic seed failed for attempt %s", dx.pk)
        return {}
    from learning.models import Attempt

    Attempt.objects.filter(pk=dx.pk).update(results={**results, "knowledge_seed": {
        "version": SEED_VERSION, "form": form.code, "sections": seeds}})
    return seeds


def priors(user, codes, params):
    """{code: starting p_known}: the diagnostic seed for its section where there is one, else params[code].p_init."""
    seeds = seeds_for(user) if codes else {}
    out = {}
    for c in codes:
        info = content.skill(c) if seeds else None
        sec = info.section_on("ACT") if info and not info.whole_test else None
        out[c] = seeds.get(sec, params[c].p_init) if sec else params[c].p_init
    return out
