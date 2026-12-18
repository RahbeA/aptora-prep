"""Starting knowledge from the ACT diagnostic: where a skill has no evidence yet, start it where the student's
diagnostic says their section is, not at the flat prior.

Rule, per composite section (English, Math, Reading) of a submitted ACT diagnostic:
- The target is the diagnostic's section scale score (`results["sections"][<section>]["estimate"]`, the
  numbers behind the Aptora score).
- The seed is the one p_known that, given to every section skill, makes the predictor's expected scale score for
  that section on the reference form equal the target. Found by bisection between SEED_RANGE; two passes, so a
  secondary skill from another section uses that section's seed.
- It's clamped to SEED_RANGE. The floor sits above BKT's wrong-answer fixed point (bkt.py: seeds must not go
  below it), the cap keeps one diagnostic from marking a skill Mastered.

Which skills get it. A skill's starting value is decided once, when its SkillKnowledge row is created (its first
observation), from the latest eligible diagnostic submitted by then:
- A skill that diagnostic tested (any skill its answers tag, primary or secondary) starts at p_init and learns
  from those answers like any other evidence, so the diagnostic is never counted twice.
- Every other ACT English, Math or Reading skill starts at the section seed.
- Science, whole-test skills and SAT-only skills keep p_init, and so does everything when there's no eligible
  diagnostic, no reference form, or the section has no scale score.
- Rows that already exist keep their value: a seed only ever applies to a row being created.
- rebuild_user replays with the same rule, each skill's start taken as of its first observation's time.

Eligible: submitted at or after settings.KNOWLEDGE_SEED_SINCE (env KNOWLEDGE_SEED_SINCE, an ISO date or time).
Unset, nothing is seeded. Diagnostics from before it never seed, so existing students' estimates don't move.

Seeds and the tested skills are computed once per diagnostic and stored in its `results["knowledge_seed"]` (no
migration), keyed by SEED_VERSION; a failed solve stores `failed` so it isn't retried on every request.
"""
import logging

from . import content

log = logging.getLogger(__name__)

SEED_VERSION = 2
SEED_RANGE = (0.2, 0.9)
DX_SECTIONS = {"english": "ENG", "math": "MATH", "reading": "READ"}
BISECT_STEPS = 24


def seed_since():
    """The earliest diagnostic submit time that seeds (aware datetime), or None: seeding is off."""
    from datetime import datetime, time

    from django.conf import settings
    from django.utils import timezone
    from django.utils.dateparse import parse_date, parse_datetime

    raw = (getattr(settings, "KNOWLEDGE_SEED_SINCE", "") or "").strip()
    if not raw:
        return None
    when = parse_datetime(raw) or (datetime.combine(parse_date(raw), time.min) if parse_date(raw) else None)
    if when is None:
        log.warning("knowledge: KNOWLEDGE_SEED_SINCE %r isn't a date; diagnostic seeding is off", raw)
        return None
    return timezone.make_aware(when) if timezone.is_naive(when) else when


def _latest_act_diagnostic(user, as_of=None):
    """The latest eligible ACT diagnostic submitted by `as_of` (now by default), or None."""
    from learning.models import Attempt

    since = seed_since()
    if since is None:
        return None
    qs = Attempt.objects.filter(user=user, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                                submitted_at__gte=since)
    if as_of is not None:
        qs = qs.filter(submitted_at__lte=as_of)
    return qs.order_by("-submitted_at", "-id").first()


def tested_skills(attempt):
    """Course-map skills the diagnostic's answers tag (primary and secondary): they learn from those answers."""
    from learning.models import Answer

    from .services import _answered, tag_observations

    codes = set()
    for a in Answer.objects.filter(attempt_id=attempt.pk).select_related("question"):
        tags = content.question_tags(a.question) if _answered(a) else None
        if tags is not None:
            codes.update(o[0] for o in tag_observations(tags, a.correct))
    return codes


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


def _stored(dx):
    """(seeds, tested) for one diagnostic, solving and storing them the first time."""
    from . import predictor

    results = dx.results or {}
    stored = results.get("knowledge_seed")
    if isinstance(stored, dict) and stored.get("version") == SEED_VERSION:  # computed once per diagnostic
        return ({k: float(v) for k, v in (stored.get("sections") or {}).items()}, set(stored.get("tested") or []))
    want = targets(results)
    record = {"version": SEED_VERSION, "sections": {}, "tested": []}
    if want:
        try:
            form, _ = predictor.reference_form()
            record.update(form=form.code, sections=solve(want, form.code), tested=sorted(tested_skills(dx)))
        except predictor.NoReferenceForm:
            return {}, set()  # not stored: a form loaded later should still seed
        except Exception:  # never let seeding break a page; remember the failure so it isn't retried every request
            log.exception("knowledge: diagnostic seed failed for attempt %s", dx.pk)
            record = {"version": SEED_VERSION, "failed": True, "sections": {}, "tested": []}
    from learning.models import Attempt

    Attempt.objects.filter(pk=dx.pk).update(results={**results, "knowledge_seed": record})
    dx.results = {**results, "knowledge_seed": record}
    return dict(record["sections"]), set(record["tested"])


def seeds_for(user, as_of=None):
    """(seeds {section code: seed}, tested skill codes) from the latest eligible ACT diagnostic submitted by `as_of`
    (now by default), or ({}, set()). The live answer (as_of None) is cached on the user object, so one request
    (or a game round, which locks rows twice) looks the diagnostic up once."""
    if user is None or not getattr(user, "pk", None):
        return {}, set()
    if as_of is None and hasattr(user, "_knowledge_seed"):
        return user._knowledge_seed
    dx = _latest_act_diagnostic(user, as_of)
    out = _stored(dx) if dx is not None else ({}, set())
    if as_of is None:
        user._knowledge_seed = out
    return out


def forget(user):
    """Drop the cached seed (after a diagnostic is submitted)."""
    user.__dict__.pop("_knowledge_seed", None)


def priors_at(user, first_at, params):
    """{code: starting p_known} for rebuild_user: each skill as of `first_at[code]`, the time live would have
    created its row. Same rule as priors(), with the eligible diagnostics read once."""
    from learning.models import Attempt

    since = seed_since()
    dxs = [] if since is None else list(
        Attempt.objects.filter(user=user, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                               submitted_at__gte=since).order_by("submitted_at", "id"))
    out = {}
    for c, when in first_at.items():
        dx = next((d for d in reversed(dxs) if d.submitted_at <= when), None)
        seeds, tested = _stored(dx) if dx is not None else ({}, set())
        info = content.skill(c) if seeds and c not in tested else None
        sec = info.section_on("ACT") if info and not info.whole_test else None
        out[c] = seeds.get(sec, params[c].p_init) if sec else params[c].p_init
    return out


def priors(user, codes, params, as_of=None):
    """{code: starting p_known} for rows created as of `as_of` (now by default): the section seed for skills the
    diagnostic didn't test, else params[code].p_init."""
    seeds, tested = seeds_for(user, as_of) if codes else ({}, set())
    out = {}
    for c in codes:
        info = content.skill(c) if seeds and c not in tested else None
        sec = info.section_on("ACT") if info and not info.whole_test else None
        out[c] = seeds.get(sec, params[c].p_init) if sec else params[c].p_init
    return out
