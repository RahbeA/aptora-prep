"""Knowledge updates and reads. Content (skills, prerequisites, tags) comes only from knowledge.content."""
import uuid

from django.db import IntegrityError, transaction

from . import bkt, content
from .models import EventRound, SkillEvent, SkillKnowledge, SkillParams

SECONDARY_WEIGHT = 0.5
WEAK_BELOW = 0.4  # a skill under this is weak; a hard prerequisite under this blocks Mastered
# p_known -> the existing 0-3 display levels (learning.mastery.LEVEL_NAMES)
LEVEL_FLOORS = ((3, 0.95), (2, 0.7), (1, 0.4))
LEVEL_NAMES = ["Not started", "Familiar", "Proficient", "Mastered"]

MAX_RESULTS_PER_ROUND = 60
MAX_UPDATES_PER_SKILL_PER_ROUND = 10  # more results on one skill in one round are logged but don't move BKT
MAX_EVENT_SECONDS = 600


# ---------- Parameters and state ----------


def params_for(codes):
    """{code: bkt.Params}, defaults where a skill has no SkillParams row."""
    rows = {p.skill: p.as_params() for p in SkillParams.objects.filter(skill__in=list(codes))}
    return {c: rows.get(c, bkt.Params()) for c in codes}


def p_known_map(user, codes=None):
    """{code: p_known} for the given skills (all course-map skills by default). Unseen skills sit at p_init."""
    codes = list(codes) if codes is not None else list(content.skills())
    stored = dict(SkillKnowledge.objects.filter(user=user, skill__in=codes).values_list("skill", "p_known"))
    params = params_for([c for c in codes if c not in stored])
    return {c: stored[c] if c in stored else params[c].p_init for c in codes}


def observe(user, code, correct, difficulty=3, choices=0, weight=1.0, params=None):
    """Apply one observation to one skill. Locks the row so concurrent answers don't lose updates."""
    params = params or params_for([code])[code]
    with transaction.atomic():
        row = SkillKnowledge.objects.select_for_update().filter(user=user, skill=code).first()
        if row is None:
            try:
                with transaction.atomic():
                    row = SkillKnowledge.objects.create(user=user, skill=code, p_known=params.p_init)
            except IntegrityError:  # created by a concurrent request
                row = SkillKnowledge.objects.select_for_update().get(user=user, skill=code)
        row.p_known = bkt.update(row.p_known, correct, params, difficulty=difficulty, choices=choices, weight=weight)
        row.n_obs += 1
        row.save(update_fields=["p_known", "n_obs", "updated_at"])
    return row.p_known


def apply_tags(user, tags, correct):
    """An answer on a tagged question: primary skill at full weight, each secondary at half weight.
    Returns {code: new p_known}."""
    out = {}
    for code, weight in [(tags.primary, 1.0)] + [(s, SECONDARY_WEIGHT) for s in tags.secondary if s != tags.primary]:
        if content.is_skill(code):
            out[code] = observe(user, code, correct, tags.difficulty, tags.choices, weight)
    return out


def apply_answer(answer):
    """Update knowledge from a learning.Answer. Questions without a course-map skill are skipped."""
    tags = content.question_tags(answer.question)
    if tags is None:
        return {}
    return apply_tags(answer.user, tags, answer.correct)


# ---------- Game events ----------


class RoundError(ValueError):
    pass


def _clean_result(r, allowed):
    if not isinstance(r, dict):
        raise RoundError("Each result must be an object.")
    code = r.get("skill")
    if not content.is_skill(code):
        raise RoundError(f"Unknown skill: {str(code)[:40]}")
    if content.skill(code).whole_test:
        raise RoundError(f"{code} is a whole-test strategy skill; games can't report it.")
    if allowed is not None and code not in allowed:
        raise RoundError(f"{code} isn't mapped to this game.")
    if not isinstance(r.get("correct"), bool):
        raise RoundError("`correct` must be true or false.")
    seconds = r.get("seconds")
    if seconds is not None:
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or seconds < 0:
            raise RoundError("`seconds` must be a non-negative number.")
        seconds = min(int(seconds), MAX_EVENT_SECONDS)
    choices = r.get("choices", 2)
    if isinstance(choices, bool) or not isinstance(choices, int) or not (choices == 0 or 2 <= choices <= 6):
        raise RoundError("`choices` must be 0 (typed) or 2 to 6.")
    return code, r["correct"], seconds, choices


def record_round(user, game, round_id, results):
    """Write one game round's per-skill results as SkillEvents and update knowledge.

    `results`: [{"skill": course-map skill_id, "correct": bool, "seconds": number?, "choices": int?}].
    `choices` defaults to 2 (A or B); 0 means a typed answer. Raises RoundError on bad input.
    Returns (EventRound, created). A repeated round_id returns the existing round and changes nothing.
    """
    from learning.progress import game_meta  # read-only: the game catalog

    if not game_meta(game):
        raise RoundError("Unknown game.")
    try:
        round_id = uuid.UUID(str(round_id))
    except (TypeError, ValueError, AttributeError):
        raise RoundError("`round_id` must be a UUID.") from None
    if not isinstance(results, list) or not results:
        raise RoundError("`results` must be a non-empty list.")
    if len(results) > MAX_RESULTS_PER_ROUND:
        raise RoundError(f"At most {MAX_RESULTS_PER_ROUND} results per round.")
    allowed = content.game_skills(game)
    cleaned = [_clean_result(r, allowed) for r in results]

    with transaction.atomic():
        try:
            with transaction.atomic():
                rnd = EventRound.objects.create(user=user, game=game, round_id=round_id)
        except IntegrityError:
            return EventRound.objects.get(user=user, round_id=round_id), False
        params = params_for({c for c, *_ in cleaned})
        per_skill = {}
        events = []
        for code, correct, seconds, choices in cleaned:
            per_skill[code] = per_skill.get(code, 0) + 1
            applied = per_skill[code] <= MAX_UPDATES_PER_SKILL_PER_ROUND
            events.append(SkillEvent(user=user, skill=code, correct=correct, source=SkillEvent.Source.GAME,
                                     seconds=seconds, round=rnd, applied=applied))
            if applied:
                observe(user, code, correct, difficulty=3, choices=choices, params=params[code])
        SkillEvent.objects.bulk_create(events)
    return rnd, True


# ---------- Reads: levels, mastery gate, test views ----------


def level_for(p_known):
    """p_known -> 0 Not started, 1 Familiar, 2 Proficient, 3 Mastered (before the prerequisite gate)."""
    for level, floor in LEVEL_FLOORS:
        if p_known >= floor:
            return level
    return 0


def blocking_prerequisites(code, known):
    """Hard prerequisites under WEAK_BELOW. `known` is a {code: p_known} that covers them."""
    return [p for p in content.hard_prerequisites(code) if known.get(p, bkt.P_INIT) < WEAK_BELOW]


def display_level(code, known):
    """The 0-3 level to show. A skill can't show as Mastered while a hard prerequisite is below 0.4."""
    level = level_for(known[code])
    if level == 3 and blocking_prerequisites(code, known):
        return 2
    return level


def _with_prereqs(codes):
    out = set(codes)
    for c in codes:
        out.update(content.hard_prerequisites(c))
    return out


def skill_states(user, codes):
    """{code: {"p_known", "n_obs", "level"}} with the prerequisite gate applied."""
    codes = list(codes)
    known = p_known_map(user, _with_prereqs(codes))
    n_obs = dict(SkillKnowledge.objects.filter(user=user, skill__in=codes).values_list("skill", "n_obs"))
    return {c: {"p_known": round(known[c], 4), "n_obs": n_obs.get(c, 0), "level": display_level(c, known)} for c in codes}


def test_view(user, test):
    """One test's view of the student: every skill on that test's course (BOTH skills included, with the
    same state on ACT and SAT), plus section averages that leave out whole-test strategy skills."""
    infos = content.skills_for_test(test)
    states = skill_states(user, [s.code for s in infos])
    skills, sections = [], {}
    for s in infos:
        st = states[s.code]
        section = s.section_on(test)
        skills.append({"skill": s.code, "title": s.title, "section": section, "whole_test": s.whole_test, **st})
        if not s.whole_test and section:
            sections.setdefault(section, []).append(st["p_known"])
    return {
        "test": test,
        "skills": skills,
        "sections": {k: {"p_known": round(sum(v) / len(v), 4), "skills": len(v)} for k, v in sorted(sections.items())},
    }


# ---------- Prerequisite awareness ----------


def prerequisite_first(user, code, known=None):
    """What to study for `code`: if it is weak and one of its hard prerequisites is also weak, the weakest
    such prerequisite; otherwise `code` itself. One step only: the recommender (a later PR) decides how far
    down the graph to walk."""
    known = known if known is not None else p_known_map(user, _with_prereqs([code]))
    if known.get(code, bkt.P_INIT) >= WEAK_BELOW:
        return code
    weak = blocking_prerequisites(code, known)
    if not weak:
        return code
    return min(weak, key=lambda p: (known.get(p, bkt.P_INIT), p))
