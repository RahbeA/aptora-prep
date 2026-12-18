"""Bayesian Knowledge Tracing, v1. Pure functions: no database, so every number can be checked by hand.

One observation (an answer or a game result on a skill):
1. Adjust slip and guess for the item's difficulty (1-5, 3 = a typical test question).
2. Bayes: P(known | result).
3. Learning: the student may have learned from the item, so p += (1 - p) * p_learn.
4. Weight: a secondary skill moves half way from its old value to the full update (weight 0.5).

Knowledge goes down after wrong answers: a wrong answer from a student who knows the skill needs a slip,
which is rare, so the posterior drops.
"""
from dataclasses import dataclass

P_INIT = 0.3
P_LEARN = 0.15
P_SLIP = 0.1
P_GUESS_TYPED = 0.05  # typed answers: guessing right is unlikely

SLIP_PER_LEVEL = 0.25  # slip grows 25% per difficulty level above 3 (shrinks below)
GUESS_PER_LEVEL = 0.15  # guess shrinks 15% per difficulty level above 3 (grows below)
SLIP_RANGE = (0.02, 0.3)
GUESS_RANGE = (0.01, 0.6)
P_RANGE = (0.001, 0.999)  # never certain either way, so one answer can always move it


@dataclass(frozen=True)
class Params:
    p_init: float = P_INIT
    p_learn: float = P_LEARN
    p_slip: float = P_SLIP
    p_guess: float | None = None  # None: from the item (1 / choices, or 0.05 typed)


def _clamp(x, lo_hi):
    lo, hi = lo_hi
    return max(lo, min(hi, x))


def base_guess(choices):
    """1 / number of choices; typed answers (0 choices) use 0.05."""
    return 1 / choices if choices and choices >= 2 else P_GUESS_TYPED


def item_slip_guess(params, difficulty=3, choices=0):
    """Slip and guess for one item. Harder items: more slip, less guess."""
    d = _clamp(int(difficulty or 3), (1, 5)) - 3
    guess = params.p_guess if params.p_guess is not None else base_guess(choices)
    slip = _clamp(params.p_slip * (1 + SLIP_PER_LEVEL * d), SLIP_RANGE)
    guess = _clamp(guess * (1 - GUESS_PER_LEVEL * d), GUESS_RANGE)
    return slip, guess


def posterior(p, correct, slip, guess):
    """P(known | this result)."""
    if correct:
        return p * (1 - slip) / (p * (1 - slip) + (1 - p) * guess)
    return p * slip / (p * slip + (1 - p) * (1 - guess))


def update(p, correct, params=Params(), difficulty=3, choices=0, weight=1.0):
    """The new p_known after one observation."""
    slip, guess = item_slip_guess(params, difficulty, choices)
    post = posterior(p, correct, slip, guess)
    full = post + (1 - post) * params.p_learn
    return _clamp(p + weight * (full - p), P_RANGE)
