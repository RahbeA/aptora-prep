"""The daily loop: the clock, lazy rollover, plays, rounds, counters, results and boards.

The server owns the clock and the answer key. Accepted answers only leave the
server for a round that is already closed for that player.
"""

from __future__ import annotations

import datetime as dt
import logging
import secrets
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import Avg, Count, F, Max, Q
from django.utils import timezone

from . import engine
from .models import (
    AnswerCount,
    Friendship,
    Play,
    Player,
    Prompt,
    Puzzle,
    PuzzlePrompt,
    PuzzlePromptStat,
    RejectedText,
    Round,
)

logger = logging.getLogger(__name__)
ET = ZoneInfo("America/New_York")
# ACT Science is "coming soon" (learning.courses.COMING_SOON_SECTIONS): its slot is Math until it launches.
# Days already scheduled keep their slots.
SECTION_ORDER = ["Math", "English", "Math", "English", "Math", "Math", "Math"]
SPARE_SLOT = 5  # 0-based: the old Science slot, filled with a spare math template like an empty English slot
ROUNDS = 7
BANDS = [
    (0, 80, "Troposphere", "Still under the jets. Plenty of sky left."),
    (81, 330, "Stratosphere", "Above the weather. Solid run."),
    (331, 566, "Mesosphere", "Meteors burn up around here. Seriously high."),
    (567, 666, "Thermosphere", "The sky is black. Almost there."),
    (667, 700, "Space", "Past the Kármán line. An Ace Level run."),
]


class GameError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


# --------------------------------------------------------------------------
# Clock


def now() -> dt.datetime:
    """The one place that reads the time, so tests can move it."""
    return timezone.now()


def et_date(when: dt.datetime | None = None) -> dt.date:
    return (when or now()).astimezone(ET).date()


def next_reset(when: dt.datetime | None = None) -> dt.datetime:
    day = et_date(when) + dt.timedelta(days=1)
    return dt.datetime.combine(day, dt.time.min, tzinfo=ET)


def epoch() -> dt.date:
    return dt.date.fromisoformat(settings.ACTILLION_EPOCH)


def number_for(date: dt.date) -> int:
    return (date - epoch()).days + 1


def iso(when: dt.datetime | None) -> str | None:
    return when.astimezone(ET).isoformat(timespec="milliseconds") if when else None


# --------------------------------------------------------------------------
# Rollover (SPEC §8)


def today_puzzle(when: dt.datetime | None = None) -> Puzzle:
    day = et_date(when)
    puzzle = Puzzle.objects.filter(date=day).first()
    if puzzle and puzzle.status == Puzzle.Status.LIVE:
        return puzzle
    with transaction.atomic():
        puzzle = Puzzle.objects.filter(date=day).first() or _fallback_puzzle(day)
        Puzzle.objects.filter(date__lt=day).exclude(status=Puzzle.Status.ARCHIVED).update(
            status=Puzzle.Status.ARCHIVED
        )
        if puzzle.status != Puzzle.Status.LIVE:
            puzzle.status = Puzzle.Status.LIVE
            puzzle.save(update_fields=["status"])
    _freeze_yesterday(day)
    return puzzle


def _freeze_yesterday(day: dt.date) -> None:
    """Runs once a day, on the first request after midnight ET (SPEC §8: no cron needed).
    actillion_nightly does the same job if it's scheduled."""
    try:
        from .content import freeze_due

        freeze_due(day)
    except Exception:  # the game must not go down because a snapshot failed
        logger.exception("ACTILLION: freezing yesterday's snapshot failed")


def _fallback_puzzle(day: dt.date) -> Puzzle:
    """No puzzle was scheduled for today. Never let the game go down."""
    logger.error("ACTILLION: no puzzle scheduled for %s. Building a fallback day. Run actillion_generate.", day)
    prompts = pick_day_prompts(day)
    if prompts is None:
        from .content import emergency_math_prompts

        logger.error("ACTILLION: not enough approved prompts either. Using an all-template math day.")
        prompts = emergency_math_prompts(day)
    from .loader import schedule

    return schedule(prompts, day, number_for(day))


def pick_day_prompts(day: dt.date, recent_days: int = 120) -> list[Prompt] | None:
    """Seven approved prompts in the section order, least recently used first."""
    cutoff = day - dt.timedelta(days=recent_days)
    pool = (
        Prompt.objects.filter(status=Prompt.Status.APPROVED)
        .annotate(last_used=Max("slots__puzzle__date"))
        .order_by(F("last_used").asc(nulls_first=True), "id")
    )
    chosen, templates = [], set()
    for section in SECTION_ORDER:
        pick = None
        for p in pool:
            if p in chosen or (p.template_id and p.template_id in templates):
                continue
            if p.section == section and (p.last_used is None or p.last_used < cutoff):
                pick = p
                break
        if pick is None:
            for p in pool:
                if p not in chosen and p.section == section:
                    pick = p
                    break
        if pick is None:
            return None
        chosen.append(pick)
        if pick.template_id:
            templates.add(pick.template_id)
    return chosen


# --------------------------------------------------------------------------
# Players


def hash_token(token: str) -> str:
    import hashlib

    return hashlib.sha256(token.encode()).hexdigest()


def new_invite_code() -> str:
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"
    return "".join(secrets.choice(alphabet) for _ in range(8))


def create_player() -> tuple[Player, str]:
    token = secrets.token_urlsafe(32)
    for _ in range(5):
        try:
            with transaction.atomic():
                player = Player.objects.create(anon_token_hash=hash_token(token), invite_code=new_invite_code())
            return player, token
        except IntegrityError:
            continue
    raise GameError("could not create a player", 500)


def player_for_token(token: str | None) -> Player | None:
    if not token or len(token) > 100:
        return None
    return Player.objects.filter(anon_token_hash=hash_token(token)).first()


def befriend(player: Player, code: str | None) -> bool:
    if not code:
        return False
    other = Player.objects.filter(invite_code=code).first()
    if not other or other.pk == player.pk:
        return False
    a, b = sorted([player, other], key=lambda p: str(p.pk))
    Friendship.objects.get_or_create(a=a, b=b, defaults={"via_code": code})
    return True


def friend_ids(player: Player) -> set:
    rows = Friendship.objects.filter(Q(a=player) | Q(b=player)).values_list("a_id", "b_id")
    return {x for pair in rows for x in pair} - {player.pk}


# --------------------------------------------------------------------------
# Plays and rounds


def start_play(player: Player, when=None) -> Play:
    puzzle = today_puzzle(when)
    play, _ = Play.objects.get_or_create(puzzle=puzzle, player=player)
    return play


def play_for(player: Player, play_id) -> Play:
    play = Play.objects.select_related("puzzle").filter(pk=play_id, player=player).first()
    if not play:
        raise GameError("that run isn’t yours", 404)
    return play


def _slot(play: Play, n: int) -> PuzzlePrompt:
    slot = (
        PuzzlePrompt.objects.select_related("prompt")
        .prefetch_related("prompt__answers", "prompt__wrong_answers")
        .filter(puzzle=play.puzzle, order=n)
        .first()
    )
    if not slot:
        raise GameError("no such round", 404)
    return slot


def _check_round_number(n: int) -> None:
    if not 1 <= n <= ROUNDS:
        raise GameError("no such round", 404)


def open_round(play: Play, n: int) -> tuple[Round, PuzzlePrompt]:
    _check_round_number(n)
    if play.puzzle.date != et_date():
        raise GameError("that run is over. a new Actillion is live", 410)
    with transaction.atomic():
        existing = Round.objects.filter(play=play, order=n).first()
        if existing:
            if existing.closed_at:
                raise GameError("that round is already closed", 409)
            return existing, _slot(play, n)  # a refresh resumes the same clock
        closed = Round.objects.filter(play=play, order__lt=n, closed_at__isnull=False).count()
        if closed != n - 1:
            raise GameError("open the rounds in order", 409)
        t = now()
        deadline = t + dt.timedelta(
            seconds=engine.COUNTDOWN_SECONDS + engine.ROUND_SECONDS + engine.GRACE_SECONDS
        )
        rnd = Round.objects.create(play=play, order=n, opened_at=t, deadline_at=deadline)
    return rnd, _slot(play, n)


def round_payload(rnd: Round, slot: PuzzlePrompt) -> dict:
    spec = slot.prompt.spec()
    clock_starts = rnd.opened_at + dt.timedelta(seconds=engine.COUNTDOWN_SECONDS)
    return {
        "round": rnd.order,
        "prompt": {
            "text": slot.prompt.text,
            "section": slot.prompt.section,
            "kind": slot.prompt.kind,
            "hint": engine.input_hint(spec),
            "symbols": engine.input_symbols(spec),
        },
        "openedAt": iso(rnd.opened_at),
        "clockStartsAt": iso(clock_starts),
        "roundEndsAt": iso(clock_starts + dt.timedelta(seconds=engine.ROUND_SECONDS)),
        "deadlineAt": iso(rnd.deadline_at),
        "serverNow": iso(now()),
        "seconds": engine.ROUND_SECONDS,
    }


def _most_common(slot: PuzzlePrompt) -> str:
    counts = dict(AnswerCount.objects.filter(puzzle_prompt=slot).values_list("key", "count"))
    spec = slot.prompt.spec()
    best, best_score = None, -1.0
    for a in spec.answers:
        score = counts.get(engine.key_of_listed(spec, a.canonical), 0) + engine.K * a.prior
        if score > best_score:
            best, best_score = a, score
    return best.display if best else ""


def round_result(rnd: Round, slot: PuzzlePrompt) -> dict:
    """The result of a closed round. Safe to send: the round is over for this player."""
    play_done = rnd.order == ROUNDS
    if not rnd.tier:
        return {"result": "out", "round": rnd.order, "mostCommon": _most_common(slot), "finished": play_done}
    tier = engine.TIER_BY_KEY[rnd.tier]
    listed = slot.prompt.spec().answer_for_key(rnd.key) is not None
    return {
        "result": "ok",
        "round": rnd.order,
        "tier": tier.key,
        "points": rnd.points,
        "shown": rnd.shown,
        "share": round(rnd.share_at_submit or 0, 2),
        "listed": listed,
        "firstToSay": (rnd.share_at_submit or 0) == 0,
        "climbKm": engine.altitude_km(rnd.points),
        "finished": play_done,
    }


def _close_timeout(rnd: Round, slot: PuzzlePrompt) -> None:
    rnd.closed_at = now()
    rnd.tier, rnd.points = None, 0
    rnd.save(update_fields=["closed_at", "tier", "points"])
    PuzzlePromptStat.objects.filter(puzzle_prompt=slot).update(timeouts=F("timeouts") + 1)
    _maybe_finish(rnd.play)


def submit_answer(play: Play, n: int, raw: str) -> dict:
    _check_round_number(n)
    raw = str(raw or "")[:200]
    with transaction.atomic():  # IMMEDIATE on SQLite; a row lock on Postgres (below): counts are exact
        # Lock the round first (then the prompt's stat row): one lock order everywhere, and a
        # double-submit or a racing timeout sees the round's committed state.
        rnd = Round.objects.select_for_update().filter(play=play, order=n).first()
        if not rnd:
            raise GameError("open the round first", 409)
        slot = _slot(play, n)
        if rnd.closed_at:
            return {**round_result(rnd, slot), "alreadyClosed": True}
        t = now()
        attempt = {"raw": raw, "at": iso(t)}
        if t > rnd.deadline_at:
            attempt["result"] = "late"
            rnd.attempts = [*rnd.attempts, attempt]
            rnd.save(update_fields=["attempts"])
            _close_timeout(rnd, slot)
            return round_result(rnd, slot)
        spec = slot.prompt.spec()
        res = engine.check(spec, raw)
        attempt["result"] = res.result
        rnd.attempts = [*rnd.attempts, attempt][-30:]
        if res.result == "reject":
            rnd.save(update_fields=["attempts"])
            norm = engine.normalize(raw, strip_articles=spec.kind == "set")[:120]
            if norm:
                RejectedText.objects.get_or_create(puzzle_prompt=slot, norm_text=norm)
                RejectedText.objects.filter(puzzle_prompt=slot, norm_text=norm).update(count=F("count") + 1)
            return {"result": "reject", "message": res.message}
        if res.result == "fix":
            rnd.save(update_fields=["attempts"])
            return {"result": "fix", "suggestion": res.suggestion}

        # A right answer: read the counts before this one, freeze the tier, then count it.
        # Locking this prompt's stat row serializes right answers to the same prompt on Postgres, so
        # every submission sees an exact count (SQLite's IMMEDIATE transactions already do this).
        PuzzlePromptStat.objects.get_or_create(puzzle_prompt=slot)
        stat = PuzzlePromptStat.objects.select_for_update().get(puzzle_prompt=slot)
        count_before = (
            AnswerCount.objects.filter(puzzle_prompt=slot, key=res.key).values_list("count", flat=True).first() or 0
        )
        share = engine.share_at_submit(count_before, stat.answered, res.prior)
        tier = engine.tier_for_share(share)
        AnswerCount.objects.get_or_create(puzzle_prompt=slot, key=res.key)
        AnswerCount.objects.filter(puzzle_prompt=slot, key=res.key).update(count=F("count") + 1)
        PuzzlePromptStat.objects.filter(pk=stat.pk).update(answered=F("answered") + 1)
        rnd.raw, rnd.key, rnd.shown = raw, res.key, res.shown
        rnd.tier, rnd.points, rnd.share_at_submit = tier.key, tier.points, share
        rnd.closed_at = t
        rnd.save()
        _maybe_finish(play)
        return round_result(rnd, slot)


def time_out(play: Play, n: int) -> dict:
    _check_round_number(n)
    with transaction.atomic():
        # Lock the round first (then the prompt's stat row): one lock order everywhere, and a
        # double-submit or a racing timeout sees the round's committed state.
        rnd = Round.objects.select_for_update().filter(play=play, order=n).first()
        if not rnd:
            raise GameError("open the round first", 409)
        slot = _slot(play, n)
        if not rnd.closed_at:
            _close_timeout(rnd, slot)
        return round_result(rnd, slot)


def _maybe_finish(play: Play) -> None:
    rounds = list(Round.objects.filter(play=play, closed_at__isnull=False))
    if len(rounds) < ROUNDS or play.finished_at:
        return
    play.score = sum(r.points for r in rounds)
    play.finished_at = now()
    play.save(update_fields=["score", "finished_at"])
    cache.delete(f"actillion:hist:{play.puzzle_id}")


# --------------------------------------------------------------------------
# Today, results and boards


def band_for(score: int):
    return next((b for b in BANDS if b[0] <= score <= b[1]), BANDS[0])


def player_summary(player: Player, puzzle: Puzzle) -> dict:
    finished = Play.objects.filter(player=player, finished_at__isnull=False)
    agg = finished.aggregate(avg=Avg("score"), best=Max("score"), n=Count("id"))
    play = Play.objects.filter(player=player, puzzle=puzzle).first()
    out = {
        "played": agg["n"],
        "avg": round(agg["avg"] or 0),
        "bestScore": agg["best"] or 0,
        "name": player.display_name,
        "friends": len(friend_ids(player)),
        "playId": None,
    }
    if play:
        rounds = list(play.rounds.order_by("order"))
        closed = [r for r in rounds if r.closed_at]
        out.update(
            {
                "playId": str(play.pk),
                "finished": bool(play.finished_at),
                "score": play.score if play.finished_at else sum(r.points for r in closed),
                "tiers": [r.tier for r in closed],
                "nextRound": len(closed) + 1 if not play.finished_at else None,
            }
        )
    return out


def today_payload(player: Player | None) -> dict:
    puzzle = today_puzzle()
    sections = list(puzzle.slots.order_by("order").values_list("prompt__section", flat=True))
    return {
        "number": puzzle.number,
        "date": puzzle.date.isoformat(),
        "resetsAt": iso(next_reset()),
        "serverNow": iso(now()),
        "sections": sections,
        "player": player_summary(player, puzzle) if player else None,
    }


def histogram(puzzle: Puzzle) -> list[int]:
    key = f"actillion:hist:{puzzle.pk}"
    hist = cache.get(key)
    if hist is None:
        hist = [0] * 71
        for score in Play.objects.filter(puzzle=puzzle, finished_at__isnull=False).values_list("score", flat=True):
            hist[min(70, score // 10)] += 1
        cache.set(key, hist, 60)
    return hist


def percentile(puzzle: Puzzle, score: int) -> tuple[float, int]:
    done = Play.objects.filter(puzzle=puzzle, finished_at__isnull=False)
    n = done.count()
    if not n:
        return 0.0, 0
    lower = done.filter(score__lt=score).count()
    tied = done.filter(score=score).count()
    return round((lower + tied / 2) / n * 100, 1), n


def _shown_for_key(spec: engine.PromptSpec, key: str) -> str:
    if spec.kind == "point":
        p = engine.parse_point(key)
        return engine.point_shown(*p) if p else key
    if spec.kind == "expr":
        line = engine.parse_line(key)
        return engine.line_shown(*line) if line else key
    return engine.pretty_key(key)


def answer_key(slot: PuzzlePrompt, your_key: str | None) -> dict:
    spec = slot.prompt.spec()
    counts = dict(AnswerCount.objects.filter(puzzle_prompt=slot).values_list("key", "count"))
    stat = PuzzlePromptStat.objects.filter(puzzle_prompt=slot).first()
    answered = stat.answered if stat else 0
    rows, listed_keys = [], set()
    for a in spec.answers:
        key = engine.key_of_listed(spec, a.canonical)
        listed_keys.add(key)
        share = engine.share_at_submit(counts.get(key, 0), answered, a.prior)
        rows.append((key, a.display, share, counts.get(key, 0)))
    for key, count in counts.items():
        if key in listed_keys or (count < 3 and key != your_key):
            continue
        rows.append((key, _shown_for_key(spec, key), engine.share_at_submit(count, answered, 0), count))
    rows.sort(key=lambda r: (r[2], r[1]))
    return {
        "order": slot.order,
        "section": slot.prompt.section,
        "text": slot.prompt.text,
        "kind": slot.prompt.kind,
        "answered": answered,
        "answers": [
            {
                "text": text,
                "share": round(share, 3),
                "tier": engine.tier_for_share(share).key,
                "count": count,
                "you": key == your_key,
            }
            for key, text, share, count in rows
        ],
    }


def results_payload(play: Play) -> dict:
    if not play.finished_at:
        raise GameError("finish all 7 rounds first", 409)
    puzzle = play.puzzle
    rounds = {r.order: r for r in play.rounds.all()}
    slots = list(puzzle.slots.select_related("prompt").prefetch_related("prompt__answers", "prompt__wrong_answers"))
    pct, players = percentile(puzzle, play.score)
    band = band_for(play.score)
    summary = player_summary(play.player, puzzle)
    counts = {
        (c["puzzle_prompt_id"], c["key"]): c["count"]
        for c in AnswerCount.objects.filter(puzzle_prompt__puzzle=puzzle).values("puzzle_prompt_id", "key", "count")
    }
    round_rows = []
    for slot in slots:
        r = rounds[slot.order]
        round_rows.append(
            {
                "order": slot.order,
                "section": slot.prompt.section,
                "text": slot.prompt.text,
                "shown": r.shown,
                "tier": r.tier,
                "points": r.points,
                "others": max(0, counts.get((slot.pk, r.key), 0) - 1) if r.key else 0,
                "mostCommon": None if r.tier else _most_common(slot),
            }
        )
    tiers = [rounds[s.order].tier for s in slots]
    return {
        "number": puzzle.number,
        "date": puzzle.date.isoformat(),
        "score": play.score,
        "altitudeKm": engine.altitude_km(play.score),
        "percentile": pct,
        "players": players,
        "histogram": histogram(puzzle),
        "rounds": round_rows,
        "key": [answer_key(s, rounds[s.order].key) for s in slots],
        "band": {"name": band[2], "line": band[3], "from": band[0], "to": band[1]},
        "bands": [{"from": b[0], "to": b[1], "name": b[2], "line": b[3]} for b in BANDS],
        "logbook": {k: summary[k] for k in ("played", "avg", "bestScore")},
        "resetsAt": iso(next_reset()),
        "shareText": engine.share_text(puzzle.number, play.score, tiers),
        "player": {"name": summary["name"]},
    }


MAX_FRIENDS = 200


def _who(p: Player, me: Player) -> str:
    return "You" if p.pk == me.pk else (p.display_name or "Climber")


def leaderboard(player: Player) -> dict:
    """The Friends board: you plus everyone connected to you by an invite link or code.

    today: everyone, ranked by today's score; friends who haven't finished come last.
    week: total of the last 7 puzzles, so one bad day doesn't sink you.
    """
    puzzle = today_puzzle()
    ids = set(list(friend_ids(player))[:MAX_FRIENDS]) | {player.pk}
    people = {p.pk: p for p in Player.objects.filter(pk__in=ids)}
    plays = {p.player_id: p for p in Play.objects.filter(puzzle=puzzle, player_id__in=ids)}

    done = sorted(
        (p for p in plays.values() if p.finished_at),
        key=lambda p: (-p.score, p.finished_at),
    )
    today, rank, last = [], 0, None
    for i, play in enumerate(done):
        if play.score != last:
            rank, last = i + 1, play.score
        today.append({"rank": rank, "name": _who(people[play.player_id], player), "score": play.score,
                      "altitudeKm": engine.altitude_km(play.score), "me": play.player_id == player.pk,
                      "status": "done"})
    waiting = [pk for pk in ids if pk not in {p.player_id for p in done}]
    for pk in sorted(waiting, key=lambda pk: (pk != player.pk, _who(people[pk], player).lower())):
        status = "climbing" if pk in plays else "waiting"
        today.append({"rank": None, "name": _who(people[pk], player), "score": None, "altitudeKm": None,
                      "me": pk == player.pk, "status": status})

    since = puzzle.date - dt.timedelta(days=6)
    totals = {pk: {"total": 0, "days": 0} for pk in ids}
    for pid, score in Play.objects.filter(
        player_id__in=ids, finished_at__isnull=False, puzzle__date__gte=since, puzzle__date__lte=puzzle.date
    ).values_list("player_id", "score"):
        totals[pid]["total"] += score
        totals[pid]["days"] += 1
    order = sorted(ids, key=lambda pk: (-totals[pk]["total"], pk != player.pk, _who(people[pk], player).lower()))
    week, rank, last = [], 0, None
    for i, pk in enumerate(order):
        t = totals[pk]
        if t["total"] != last:
            rank, last = i + 1, t["total"]
        week.append({"rank": rank if t["days"] else None, "name": _who(people[pk], player), "score": t["total"],
                     "days": t["days"], "me": pk == player.pk})

    return {"board": "friends", "number": puzzle.number, "friends": len(ids) - 1, "name": player.display_name,
            "code": player.invite_code, "today": today, "week": week}


def add_friend(player: Player, code: str) -> dict:
    code = "".join(ch for ch in str(code or "") if ch.isalnum())[:16]
    other = Player.objects.filter(invite_code__iexact=code).first() if code else None
    if other is None:
        raise GameError("no climber has that code. check it and try again", 404)
    if other.pk == player.pk:
        raise GameError("that's your own code. send it to a friend instead")
    befriend(player, other.invite_code)
    return {"ok": True, "name": other.display_name or "Climber"}


def inviter_card(code: str) -> dict | None:
    """Who sent this invite link and how they did today. No answers in here."""
    other = Player.objects.filter(invite_code=code).first() if code and code.isalnum() else None
    if other is None:
        return None
    puzzle = today_puzzle()
    play = Play.objects.filter(puzzle=puzzle, player=other, finished_at__isnull=False).first()
    return {
        "name": other.display_name or "",
        "number": puzzle.number,
        "score": play.score if play else None,
        "band": band_for(play.score)[2] if play else None,
    }


def set_name(player: Player, name: str) -> str:
    name = " ".join(str(name or "").split())[:40]
    if not name:
        raise GameError("add your first name")
    player.display_name = name
    player.save(update_fields=["display_name"])
    return name
