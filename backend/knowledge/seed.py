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

Eligible: submitted at or after settings.KNOWLEDGE_SEED_SINCE (env KNOWLEDGE_SEED_SINCE, an ISO date and time with
an explicit offset). Unset or unparseable, nothing is seeded. Diagnostics from before it never seed, so existing students' estimates don't move.

Seeds and the tested skills are computed once per diagnostic and stored in its `results["knowledge_seed"]` (no
migration), keyed by SEED_VERSION; a failed solve stores `failed` so it isn't retried on every request.
"""
import functools
import logging
from datetime import timedelta

from . import content

log = logging.getLogger(__name__)

SEED_VERSION = 2
SEED_RANGE = (0.2, 0.9)
DX_SECTIONS = {"english": "ENG", "math": "MATH", "reading": "READ"}
BISECT_STEPS = 24


RETRY_AFTER = timedelta(hours=1)  # a failed solve is tried again after this long, not on every request


@functools.lru_cache(maxsize=8)
def parse_since(raw):
    """KNOWLEDGE_SEED_SINCE -> aware datetime, or None (seeding off). It must be an ISO date and time with an
    explicit offset, e.g. 2026-12-28T09:00:00-05:00 or 2026-12-28T14:00:00Z. Anything else, including a date with
    no time, a time with no offset or an impossible date, logs one warning and turns seeding off; it never raises."""
    from django.utils.dateparse import parse_datetime

    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        when = parse_datetime(raw)
    except (ValueError, TypeError):
        when = None
    if when is None or when.tzinfo is None:
        log.warning("knowledge: KNOWLEDGE_SEED_SINCE %r isn't an ISO date and time with an offset "
                    "(e.g. 2026-12-28T09:00:00-05:00); diagnostic seeding is off", raw)
        return None
    return when


def seed_since():
    """The earliest diagnostic submit time that seeds (aware datetime), or None: seeding is off. Parsed once per
    value (checked at startup by KnowledgeConfig.ready)."""
    from django.conf import settings

    return parse_since(getattr(settings, "KNOWLEDGE_SEED_SINCE", "") or "")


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


def _usable(stored):
    """A stored record to read back as is: this SEED_VERSION, and either a success or a failure still inside its
    RETRY_AFTER cool-down (a cooled-down failure is solved again)."""
    from django.utils import timezone
    from django.utils.dateparse import parse_datetime

    if not isinstance(stored, dict) or stored.get("version") != SEED_VERSION:
        return False
    if not stored.get("failed"):
        return True
    at = parse_datetime(stored.get("failed_at") or "")
    return at is not None and timezone.now() - at < RETRY_AFTER


def _stored(dx, refresh=False):
    """(seeds, tested) for one diagnostic, solving and storing them the first time. `refresh` (rebuild_user)
    recomputes them from today's question mapping and parameters and stores them again."""
    from django.db import transaction
    from django.utils import timezone

    from learning.models import Attempt

    from . import predictor

    results = dx.results or {}
    stored = results.get("knowledge_seed")
    if not refresh and _usable(stored):
        return ({k: float(v) for k, v in (stored.get("sections") or {}).items()}, set(stored.get("tested") or []))
    want = targets(results)
    record = {"version": SEED_VERSION, "sections": {}, "tested": []}
    if want:
        try:
            form, _ = predictor.reference_form()
            record.update(form=form.code, sections=solve(want, form.code), tested=sorted(tested_skills(dx)))
        except predictor.NoReferenceForm:
            # Not stored, so a form loaded later still seeds. In a rebuild, drop a record from before (it was solved
            # on a form that's gone), so live reads match the rebuild: no seed until a form is back.
            if refresh and "knowledge_seed" in results:
                with transaction.atomic():
                    row = Attempt.objects.select_for_update().filter(pk=dx.pk).only("id", "results").first()
                    if row is not None:
                        row.results = {k: v for k, v in (row.results or {}).items() if k != "knowledge_seed"}
                        row.save(update_fields=["results"])
                        dx.results = row.results
            return {}, set()
        except Exception:  # never let seeding break a page; retried after RETRY_AFTER, not on every request
            log.exception("knowledge: diagnostic seed failed for attempt %s", dx.pk)
            record = {"version": SEED_VERSION, "failed": True, "failed_at": timezone.now().isoformat(),
                      "sections": {}, "tested": []}
    with transaction.atomic():  # re-read under a lock, so a concurrent write to results isn't lost
        row = Attempt.objects.select_for_update().filter(pk=dx.pk).only("id", "results").first()
        if row is not None:
            row.results = {**(row.results or {}), "knowledge_seed": record}
            row.save(update_fields=["results"])
            dx.results = row.results
    return dict(record["sections"]), set(record["tested"])


def _request_cache():
    """{user pk: (seeds, tested)} for the current request (content.start_request/end_request), else None."""
    req = content._request
    if not getattr(req, "active", False):
        return None
    if getattr(req, "seeds", None) is None:
        req.seeds = {}
    return req.seeds


def seeds_for(user, as_of=None):
    """(seeds {section code: seed}, tested skill codes) from the latest eligible ACT diagnostic submitted by `as_of`
    (now by default), or ({}, set()). The live answer (as_of None) is cached for the request, by user id, so every
    user object in it (the request's, a freshly loaded attempt.user) shares one lookup; outside a request it's
    cached on the user object."""
    if user is None or not getattr(user, "pk", None):
        return {}, set()
    cache = _request_cache() if as_of is None else None
    if as_of is None:
        if cache is not None and user.pk in cache:
            return cache[user.pk]
        if cache is None and hasattr(user, "_knowledge_seed"):
            return user._knowledge_seed
    dx = _latest_act_diagnostic(user, as_of)
    out = _stored(dx) if dx is not None else ({}, set())
    if as_of is None:
        if cache is not None:
            cache[user.pk] = out
        else:
            user._knowledge_seed = out
    return out


def forget(user):
    """Drop the cached seed for this user: the request's cache (so the request user's own object reads fresh too)
    and the object's. learning.hooks.attempt_graded calls it on every submit (act_dx.finish included)."""
    cache = _request_cache()
    if cache is not None:
        cache.pop(getattr(user, "pk", None), None)
    user.__dict__.pop("_knowledge_seed", None)


def priors_at(user, first_at, params):
    """{code: starting p_known} for rebuild_user: each skill as of `first_at[code]`, the time live would have
    created its row. Same rule as priors(), with the eligible diagnostics read once."""
    from learning.models import Attempt

    since = seed_since()
    dxs = [] if since is None else list(
        Attempt.objects.filter(user=user, exam="act", kind=Attempt.Kind.DIAGNOSTIC, status=Attempt.Status.SUBMITTED,
                               submitted_at__gte=since).order_by("submitted_at", "id"))
    # Every eligible diagnostic is recomputed from today's mapping and parameters, not only those some row starts
    # from: a retake that only re-tested existing skills still seeds rows created later, live.
    fresh = {dx.pk: _stored(dx, refresh=True) for dx in dxs}
    out = {}
    for c, when in first_at.items():
        dx = next((d for d in reversed(dxs) if d.submitted_at <= when), None)
        seeds, tested = fresh[dx.pk] if dx is not None else ({}, set())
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
