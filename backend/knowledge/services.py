"""Knowledge updates and reads. Content (skills, prerequisites, tags) comes only from knowledge.content."""
import math
import uuid
from datetime import datetime, time

from django.db import IntegrityError, transaction
from django.utils import timezone

from . import bkt, content
from .models import AppliedAnswer, EventRound, SkillEvent, SkillKnowledge, SkillParams

SECONDARY_WEIGHT = 0.5
WEAK_BELOW = 0.4  # a skill under this is weak; a hard prerequisite under this blocks Mastered
# p_known -> the existing 0-3 display levels (learning.mastery.LEVEL_NAMES)
LEVEL_FLOORS = ((3, 0.95), (2, 0.7), (1, 0.4))
LEVEL_NAMES = ["Not started", "Familiar", "Proficient", "Mastered"]

MAX_RESULTS_PER_ROUND = 60
GAME_WEIGHT = 0.5  # game results are quick, low-stakes items: the same blend as a secondary skill
# Games alone never make a skill Mastered: game evidence can't raise p_known above this (Mastered is 0.95).
# Only practice, test and diagnostic answers can cross it.
GAME_CEILING = 0.9
MAX_GAME_UPDATES_PER_SKILL_PER_ROUND = 3  # more results on one skill are logged (applied=False), not applied
MAX_GAME_UPDATES_PER_SKILL_PER_DAY = 10  # across rounds, per local day
MAX_EVENT_SECONDS = 600

# How many options each game's items show (frontend/src/games and content/games.ts). The server decides
# `choices` for known games: fewer options means a bigger guess and weaker evidence, so a client must not be able
# to claim more options, or a typed answer, than the game has. None of today's games has typed answers.
#   fixed count: the client's value is ignored; ("upto", n): items are built with up to n options (duplicates
#   removed), so min(client value, n) is used.
GAME_CHOICES = {
    "a-or-b": 2, "comma-splice-sprint": 2, "transition-match": 3, "context-clues": 3, "kart-race": 3,
    # beat-ace: four choices on every item, the player's pick against Ace's; the client value is ignored like all fixed ones
    "beat-ace": 4, "speed-sprint": 4, "trap-hunter": 4, "tower-defense": 4, "boat-race": 4, "boss-level": 4,
    "percent-blitz": ("upto", 4), "cancel-out": ("upto", 4),
}
TYPED_GAMES = frozenset()  # games whose answers are typed (choices 0); none yet
UNKNOWN_GAME_CHOICES = 2  # a game missing above: the weakest multiple-choice evidence, whatever the client says
UPTO_DEFAULT_CHOICES = 3  # an ("upto", n) game whose client sent nothing: a middle value, not the cap


def game_choices(game, claimed):
    """The `choices` value to use for one result of `game`, given what the client sent (None if nothing)."""
    if claimed == 0:
        if game not in TYPED_GAMES:
            raise RoundError("This game has no typed answers, so `choices` can't be 0.")
        return 0
    known = GAME_CHOICES.get(game)
    if isinstance(known, int):
        return known
    if not known:
        return UNKNOWN_GAME_CHOICES
    cap = known[1]
    return min(claimed if claimed is not None else min(UPTO_DEFAULT_CHOICES, cap), cap)

# Answers saved inside a sitting before they are graded. Applied by apply_attempt, never from post_save.
ATTEMPT_SOURCES = frozenset({"diagnostic", "full_length", "section"})


# ---------- Parameters and state ----------


def params_for(codes):
    """{code: bkt.Params}, defaults where a skill has no SkillParams row."""
    rows = {p.skill: p.as_params() for p in SkillParams.objects.filter(skill__in=list(codes))}
    return {c: rows.get(c, bkt.Params()) for c in codes}


def priors(user, codes, params=None):
    """{code: starting p_known} for skills with no row yet, as of now: the ACT diagnostic seed (knowledge/seed.py)
    for skills the diagnostic didn't test, else p_init."""
    from .seed import priors as seeded

    codes = list(codes)
    return seeded(user, codes, params or params_for(codes))


def p_known_map(user, codes=None):
    """{code: p_known} for the given skills (all course-map skills by default). Unseen skills sit at their prior."""
    codes = list(codes) if codes is not None else list(content.skills())
    stored = dict(SkillKnowledge.objects.filter(user=user, skill__in=codes).values_list("skill", "p_known"))
    start = priors(user, [c for c in codes if c not in stored])
    return {c: stored[c] if c in stored else start[c] for c in codes}


def _lock_rows(user, codes, params, start=None):
    """Create missing rows at their prior (or at `start[code]`, given by rebuild_user), then lock every row (in code
    order, so concurrent writers can't deadlock)."""
    start = start or priors(user, codes, params)  # the same queries every time, whether rows exist or not
    SkillKnowledge.objects.bulk_create(
        [SkillKnowledge(user=user, skill=c, p_known=start[c]) for c in codes], ignore_conflicts=True)
    return {r.skill: r for r in SkillKnowledge.objects.select_for_update().filter(user=user, skill__in=codes).order_by("skill")}


def apply_observations(user, observations, start=None):
    """Fold observations into knowledge, in order. `observations`: [(code, correct, difficulty, choices, weight)]
    or the same with a sixth item, `ceiling`: an observation with a ceiling can't raise p_known above it (it
    never lowers a value already above it either; wrong answers still count). Each skill's row is locked once,
    its updates are folded in memory, and all rows are written in one statement. Returns {code: p_known}."""
    codes = sorted({o[0] for o in observations})
    if not codes:
        return {}
    params = params_for(codes)
    with transaction.atomic():
        rows = _lock_rows(user, codes, params, start)
        for code, correct, difficulty, choices, weight, *rest in observations:
            row = rows[code]
            new = bkt.update(row.p_known, correct, params[code], difficulty=difficulty, choices=choices, weight=weight)
            row.p_known = settle(row.p_known, new, correct, rest[0] if rest else None)
            row.n_obs += 1
        now = timezone.now()
        for row in rows.values():
            row.updated_at = now
        SkillKnowledge.objects.bulk_update(list(rows.values()), ["p_known", "n_obs", "updated_at"])
    return {c: rows[c].p_known for c in codes}


def settle(old, new, correct, ceiling=None):
    """The p_known to store after one BKT update from `old` to `new`.

    A wrong answer never raises it. Plain BKT's learning step adds (1 - p) * p_learn after every item, so below the
    wrong-answer fixed point (bkt.wrong_fixed_point, 0.158-0.195 depending on the item and weight) a miss would nudge p up,
    and a near-zero practice section could raise the predicted score. Wrong answers above the fixed point still lower
    p exactly as before. A `ceiling` (game evidence) caps how far a correct answer can raise p."""
    if not correct:
        return min(new, old)
    if ceiling is not None and new > old:
        return min(new, max(old, ceiling))
    return new


def observe(user, code, correct, difficulty=3, choices=0, weight=1.0):
    """Apply one observation to one skill. Returns the new p_known."""
    return apply_observations(user, [(code, correct, difficulty, choices, weight)])[code]


def tag_observations(tags, correct):
    """An answer on a tagged question: primary skill at full weight, each secondary at half weight."""
    out = []
    for code, weight in [(tags.primary, 1.0)] + [(s, SECONDARY_WEIGHT) for s in tags.secondary if s != tags.primary]:
        if content.is_skill(code):
            out.append((code, correct, tags.difficulty, tags.choices, weight))
    return out


# ---------- Answers (learning.Answer), through the AppliedAnswer ledger ----------


def belongs_to_attempt(answer):
    """Sitting answers are saved before they are graded (ACT-DX1 autosaves correct=False, then grading sets
    `correct` with .update()), so they must wait for apply_attempt."""
    return bool(answer.attempt_id) or answer.source in ATTEMPT_SOURCES


def _answered(answer):
    """False for a row that holds no answer: a sitting's Desmos graph saved before (or without) a pick is an Answer
    with choice None, no text and only {"desmos": ...} as its response. It must not count as a wrong answer."""
    if answer.choice is not None or (answer.text or "").strip():
        return True
    response = answer.response if isinstance(answer.response, dict) else {}
    return any(k != "desmos" for k in response)


def apply_answers(answers):
    """Apply graded learning.Answers that aren't in the AppliedAnswer ledger yet, oldest first, and record them
    there. Answers on questions without a course-map skill are recorded too (nothing to apply).
    Returns how many answers were newly applied."""
    answers = sorted(answers, key=lambda a: (a.created_at, a.pk))
    if not answers:
        return 0
    with transaction.atomic():
        done = set(AppliedAnswer.objects.filter(answer_id__in=[a.pk for a in answers]).values_list("answer_id", flat=True))
        fresh = [a for a in answers if a.pk not in done]
        if not fresh:
            return 0
        # A concurrent caller that recorded one of these first makes this raise and roll back: nothing counts twice.
        AppliedAnswer.objects.bulk_create([AppliedAnswer(answer_id=a.pk) for a in fresh])
        by_user = {}
        for a in fresh:
            if not _answered(a):  # ledgered anyway, so it's never looked at again
                continue
            tags = content.question_tags(a.question)
            if tags is not None:
                by_user.setdefault(a.user_id, (a.user, []))[1].extend(tag_observations(tags, a.correct))
        for user, observations in by_user.values():
            apply_observations(user, observations)
    return len(fresh)


def apply_answer(answer):
    """A standalone answer (practice, lesson check), from post_save. Sitting answers are left to apply_attempt."""
    if belongs_to_attempt(answer):
        return 0
    return apply_answers([answer])


def apply_attempt(attempt):
    """Apply every graded answer of a learning.Attempt, once. Returns answers newly applied.

    Contract: an attempt's grading is final only when the attempt is SUBMITTED. Before that, rows can still be
    autosaves (ACT-DX1 writes correct=False on every pick) or per-section grades that the final submit can
    change, so this does nothing (returns 0) until the attempt, re-read under a row lock, is submitted. Once
    #29 (T1) lands, Lane 2 calls it after the final grade commits (learning/hooks.py attempt_graded:
    services.grade, act_dx.finish and the T1 runner's finish). Calling it again is a no-op."""
    from learning.models import Answer, Attempt

    with transaction.atomic():
        status = Attempt.objects.select_for_update().filter(pk=attempt.pk).values_list("status", flat=True).first()
        if status != Attempt.Status.SUBMITTED:
            return 0
        return apply_answers(list(Answer.objects.filter(attempt_id=attempt.pk).select_related("question", "user")))


# ---------- Game events ----------


class RoundError(ValueError):
    pass


def _clean_result(r, allowed, game):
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
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or seconds < 0:
            raise RoundError("`seconds` must be a finite, non-negative number.")
        seconds = min(int(seconds), MAX_EVENT_SECONDS)
    choices = r.get("choices")
    if choices is not None and (isinstance(choices, bool) or not isinstance(choices, int)
                                or not (choices == 0 or 2 <= choices <= 6)):
        raise RoundError("`choices` must be 0 (typed) or 2 to 6.")
    return code, r["correct"], seconds, game_choices(game, choices)


def record_round(user, game, round_id, results):
    """Write one game round's per-skill results as SkillEvents and update knowledge.

    `results`: [{"skill": course-map skill_id, "correct": bool, "seconds": number?, "choices": int?}].
    `choices` is decided on the server (GAME_CHOICES): fixed per game, or capped at the game's real option
    count; 0 (typed) is refused for games without typed answers. Raises RoundError on bad input.
    Applied at GAME_WEIGHT, capped per skill per round and per day; results over a cap are logged applied=False.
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
    cleaned = [_clean_result(r, allowed, game) for r in results]

    with transaction.atomic():
        try:
            with transaction.atomic():
                rnd = EventRound.objects.create(user=user, game=game, round_id=round_id)
        except IntegrityError:
            return EventRound.objects.get(user=user, round_id=round_id), False
        codes = sorted({c for c, *_ in cleaned})
        params = params_for(codes)
        _lock_rows(user, codes, params)  # held until commit, so the daily count below can't race another round
        day_start = timezone.make_aware(datetime.combine(timezone.localdate(), time.min))
        today = dict.fromkeys(codes, 0)
        applied_today = SkillEvent.objects.filter(user=user, skill__in=codes, applied=True, created_at__gte=day_start)
        for code in applied_today.values_list("skill", flat=True):
            today[code] += 1
        in_round = dict.fromkeys(codes, 0)
        events, observations = [], []
        for code, correct, seconds, choices in cleaned:
            applied = in_round[code] < MAX_GAME_UPDATES_PER_SKILL_PER_ROUND and today[code] < MAX_GAME_UPDATES_PER_SKILL_PER_DAY
            if applied:
                in_round[code] += 1
                today[code] += 1
                observations.append((code, correct, 3, choices, GAME_WEIGHT, GAME_CEILING))
            events.append(SkillEvent(user=user, skill=code, correct=correct, source=SkillEvent.Source.GAME,
                                     seconds=seconds, choices=choices, round=rnd, applied=applied))
        SkillEvent.objects.bulk_create(events)
        apply_observations(user, observations)
    return rnd, True


# ---------- Backfill: rebuild one student's knowledge from scratch ----------

def _replayable_answers(user):
    """The answers the live paths would have applied: standalone answers (practice, lesson checks...) and
    answers of submitted attempts. Autosaved or in-progress sitting answers are left out, as live."""
    from django.db.models import Q

    from learning.models import Answer, Attempt

    standalone = Q(attempt__isnull=True) & ~Q(source__in=ATTEMPT_SOURCES)
    graded = Q(attempt__status=Attempt.Status.SUBMITTED)
    return list(Answer.objects.filter(user=user).filter(standalone | graded)
                .select_related("question", "attempt").prefetch_related("question__secondary_skills").order_by("created_at", "pk"))


def rebuild_user(user, dry_run=False):
    """Clear this student's SkillKnowledge and AppliedAnswer rows, then replay every answer and applied game event
    in time order (answers by created_at, then pk; events by created_at, then id; an answer goes first on a tie).

    Same updates as live: tag observations for answers, GAME_WEIGHT capped at GAME_CEILING for game events (the
    per-round and per-day caps stay as recorded in SkillEvent.applied). Questions are tagged with today's
    content, so a rebuild after a content change re-keys old answers. Deterministic: running it twice gives the
    same rows. One transaction per student, with the student's row locked so two rebuilds can't interleave.
    Returns {"answers", "events", "skills"}; with dry_run nothing is written."""
    from django.contrib.auth import get_user_model

    with transaction.atomic():
        get_user_model().objects.select_for_update().filter(pk=user.pk).first()
        answers = _replayable_answers(user)
        events = list(SkillEvent.objects.filter(user=user, applied=True).select_related("round").order_by("created_at", "id"))
        timeline = sorted([((a.created_at, 0, a.pk), a) for a in answers] + [((e.created_at, 1, e.pk), e) for e in events],
                          key=lambda t: t[0])
        observations, first_at = [], {}
        for _, item in timeline:
            # When live applies it: a sitting's answers at its submit, the rest as they're saved. A skill's row
            # is created (and its starting value decided) at its first one.
            when = item.attempt.submitted_at if getattr(item, "attempt_id", None) and item.attempt.submitted_at else item.created_at
            before = len(observations)
            if isinstance(item, SkillEvent):
                if content.is_skill(item.skill):
                    # Older rows have no `choices`: decide it the way live play does for a client that sent none.
                    choices = item.choices if item.choices is not None else game_choices(
                        item.round.game if item.round_id else None, None)
                    observations.append((item.skill, item.correct, 3, choices, GAME_WEIGHT, GAME_CEILING))
            elif _answered(item):  # as live: a row with no answer (a graph-only save) is not a wrong answer
                tags = content.question_tags(item.question)
                if tags is not None:
                    observations.extend(tag_observations(tags, item.correct))
            for o in observations[before:]:
                first_at[o[0]] = min(first_at.get(o[0], when), when)
        skills = len({o[0] for o in observations})
        if not dry_run:
            from .seed import forget, priors_at

            # Before the delete: priors_at locks the diagnostics (seed write), and apply_attempt takes the
            # diagnostic's lock before knowledge rows, so the same order here can't deadlock.
            start = priors_at(user, first_at, params_for(list(first_at)))
            SkillKnowledge.objects.filter(user=user).delete()
            AppliedAnswer.objects.filter(answer__user=user).delete()
            AppliedAnswer.objects.bulk_create([AppliedAnswer(answer_id=a.pk) for a in answers])
            apply_observations(user, observations, start=start)
            forget(user)
    return {"answers": len(answers), "events": len(events), "skills": skills}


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
