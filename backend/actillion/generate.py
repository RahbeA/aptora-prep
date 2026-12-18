"""Math prompts from templates (SPEC §2a). No AI involved.

Each template takes parameters and returns a prompt in the loader's JSON shape:
text, rule (the JSON AST from engine.py), format, a listed answer set and a
prior share per answer. Priors are fractions (0.45 means 45%).

The rule decides what's right. The listed answers only carry priors and the
answer key shown after the round, so an infinite answer space lists a sample.
"""

import datetime as dt
import math
import random
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from . import engine

REUSE_DAYS = 120  # a template never repeats the same parameters inside this window
MIN_ANSWERS = 10
MAX_TOP_PRIOR = 0.50
TOTAL_PRIOR = 0.95  # leave room for answers nobody predicted


# --------------------------------------------------------------------------
# Helpers


def _minus(text: str) -> str:
    return text.replace("-", "−")


def _num(v) -> str:
    """Canonical text for a number answer (what a player would type)."""
    v = Fraction(v)
    return engine.key_number(v)


def _term(c: int) -> str:
    """'+ 3' or '− 3' after an x term; '' for 0."""
    if c == 0:
        return ""
    return f" + {c}" if c > 0 else f" − {abs(c)}"


def _line_text(m: int, c: int) -> str:
    slope = "" if m == 1 else "−" if m == -1 else _minus(str(m))
    return f"y = {slope}x{_term(c)}"


def _ans(canonical: str, display: str | None = None) -> dict:
    return {"canonical": canonical, "display": display or _minus(canonical), "aliases": []}


def assign_priors(weighted: list[tuple[dict, float]], total: float = TOTAL_PRIOR) -> list[dict]:
    """Scale raw weights so they sum to `total`, then cap the top at MAX_TOP_PRIOR.

    Answers come back sorted by prior, highest first, rounded to 3 places.
    """
    s = sum(w for _, w in weighted) or 1
    out = []
    for a, w in weighted:
        out.append({**a, "prior": w * total / s})
    out.sort(key=lambda a: -a["prior"])
    if out and out[0]["prior"] > MAX_TOP_PRIOR:
        out[0]["prior"] = MAX_TOP_PRIOR
    for a in out:
        a["prior"] = round(a["prior"], 3)
    return out


def _tail(n: int, total: float) -> list[float]:
    """n small weights that shrink slowly and sum to total."""
    if n <= 0:
        return []
    raw = [0.85**i for i in range(n)]
    s = sum(raw)
    return [total * r / s for r in raw]


def _dedupe(answers: list[tuple[dict, float]], kind: str, fmt=None) -> list[tuple[dict, float]]:
    """Keep the first answer for each counting key; add up the weights of repeats."""
    spec = engine.PromptSpec(kind=kind, answers=[], format=fmt)
    seen: dict[str, int] = {}
    out: list[list] = []
    for a, w in answers:
        key = engine.key_of_listed(spec, a["canonical"])
        if key in seen:
            out[seen[key]][1] += w
            continue
        seen[key] = len(out)
        out.append([a, w])
    return [(a, w) for a, w in out]


# --------------------------------------------------------------------------
# Templates


@dataclass
class TemplateDef:
    id: str
    kind: str
    difficulty: int  # 1 easy-to-be-rare, 2 medium, 3 hard
    params: Callable[[], list[dict]]  # every parameter set this template allows
    build: Callable[[dict], dict]  # params -> prompt data (no section/template/params keys)
    finite: Callable[[dict], list[str]] | None = None  # brute-force answer keys, if the set is finite


# frac_equal ------------------------------------------------------------------

FRAC_DECIMALS = ["0.75", "0.6", "0.4", "0.25", "0.8", "0.2", "0.125", "0.375", "0.625", "0.875",
                 "0.35", "0.45", "0.15", "0.65", "0.85", "0.55", "1.5", "1.25", "2.5", "0.05"]


def _frac_equal(p):
    d = Fraction(p["d"])
    a, b = d.numerator, d.denominator
    places = len(p["d"].split(".")[1]) if "." in p["d"] else 0
    tens = 10**places
    weighted = [(_ans(f"{a}/{b}"), 45)]
    weighted.append((_ans(f"{d * tens}/{tens}"), 15))  # the "Overthought" x100 form
    for k in range(2, 13):
        weighted.append((_ans(f"{a * k}/{b * k}"), 10 if k <= 3 else 6 * 0.7 ** (k - 4)))
    return {
        "text": f"Name a fraction equal to {p['d']}",
        "kind": "number",
        "format": ["fraction"],
        "rule": {"eq": ["x", {"div": [a, b]}]},
        "answers": assign_priors(_dedupe(weighted, "number", ["fraction"])),
    }


# prime_between ----------------------------------------------------------------


def _primes(a, b):
    return [n for n in range(a + 1, b) if engine.is_prime(n)]


def _prime_params():
    out = []
    for a in range(10, 300, 10):
        for width in (40, 50, 60):
            if 10 <= len(_primes(a, a + width)) <= 16:
                out.append({"a": a, "b": a + width})
    return out


def _prime_between(p):
    ps = _primes(p["a"], p["b"])
    weighted = [(_ans(str(ps[0])), 30), (_ans(str(ps[-1])), 17)]
    middle = ps[1:-1]
    for n, w in zip(middle, _tail(len(middle), 48)):
        weighted.append((_ans(str(n)), w))
    return {
        "text": f"Name a prime number between {p['a']} and {p['b']}",
        "kind": "number",
        "format": ["int"],
        "rule": {"all": [{"prime": "x"}, {"gt": ["x", p["a"]]}, {"lt": ["x", p["b"]]}]},
        "answers": assign_priors(weighted),
    }


# multiple_between -------------------------------------------------------------


def _multiples(k, a, b):
    return [n for n in range(a + 1, b) if n % k == 0]


def _multiple_params():
    out = []
    for k in (3, 4, 6, 7, 8, 9, 11, 12, 13, 15):
        for a in range(10, 200, 10):
            for count in (12, 15):
                b = a + k * count
                if b <= 400 and 10 <= len(_multiples(k, a, b)) <= 16:
                    out.append({"k": k, "a": a, "b": b})
    return out


def _multiple_between(p):
    ms = _multiples(p["k"], p["a"], p["b"])
    weighted = []
    for i, n in enumerate(ms):
        if i == 0:
            w = 32
        elif n % 10 == 0:
            w = 12
        elif i == len(ms) - 1:
            w = 6
        else:
            w = 4 * 0.85**i
        weighted.append((_ans(str(n)), w))
    return {
        "text": f"Name a multiple of {p['k']} between {p['a']} and {p['b']}",
        "kind": "number",
        "format": ["int"],
        "rule": {"all": [{"int": "x"}, {"mult": [p["k"], "x"]}, {"gt": ["x", p["a"]]}, {"lt": ["x", p["b"]]}]},
        "answers": assign_priors(weighted),
    }


# point_on_line ----------------------------------------------------------------


def _line_params():
    return [{"m": m, "c": c} for m in (-4, -3, -2, -1, 2, 3, 4, 5) for c in range(-6, 7) if c != 0]


def _point_on_line(p):
    m, c = p["m"], p["c"]

    def pt(x):
        x = Fraction(x)
        y = m * x + c
        return _ans(f"({_num(x)},{_num(y)})", engine.point_shown(x, y))

    weights = {1: 33, 0: 19, 2: 11, 3: 7, -1: 6, 4: 4, 5: 3, 10: 3, -2: 2, -3: 1.5, 6: 1}
    weighted = [(pt(x), w) for x, w in weights.items()]
    weighted += [(pt(Fraction(1, 2)), 0.8), (pt(Fraction(-1, 2)), 0.3), (pt(Fraction(1, 3)), 0.2)]
    return {
        "text": f"Name a point (x, y) on the line {_line_text(m, c)}",
        "kind": "point",
        "format": ["int", "decimal", "fraction"],
        "rule": {"eq": ["y", {"add": [{"mul": [m, "x"]}, c]}]},
        "answers": assign_priors(weighted),
    }


# int_square_gt ----------------------------------------------------------------


def _int_square_params():
    return [{"n": n} for n in range(20, 150) if math.isqrt(n) ** 2 != n and n % 5 in (0, 2, 3)]


def _int_square_gt(p):
    n = p["n"]
    s = math.isqrt(n) + 1  # smallest positive x with x^2 > n
    weighted = [(_ans(str(s)), 38)]
    if s < 10:
        weighted.append((_ans("10"), 19))
    for i, x in enumerate(range(s + 1, s + 10)):
        weighted.append((_ans(str(x)), 11 * 0.7**i))
    weighted.append((_ans("100"), 2))
    for i, x in enumerate(range(-s, -s - 5, -1)):
        weighted.append((_ans(str(x)), 1.2 * 0.6**i))
    return {
        "text": f"Name an integer x where x² > {n}",
        "kind": "number",
        "format": ["int"],
        "rule": {"gt": [{"pow": ["x", 2]}, n]},
        "answers": assign_priors(_dedupe(weighted, "number")),
    }


# between_fracs ----------------------------------------------------------------


def _between_params():
    out, seen = [], set()
    for q in range(2, 9):
        for pn in range(1, q):
            for s in range(2, 9):
                for r in range(1, 2 * s):
                    lo, hi = Fraction(pn, q), Fraction(r, s)
                    if lo.denominator != q or hi.denominator != s or (lo, hi) in seen:
                        continue
                    if Fraction(3, 20) <= hi - lo <= Fraction(1, 2) and hi <= 2:
                        seen.add((lo, hi))
                        params = {"p": pn, "q": q, "r": r, "s": s}
                        if len(_between_fracs(params)["answers"]) >= MIN_ANSWERS:
                            out.append(params)
    return out


def _between_fracs(p):
    lo, hi = Fraction(p["p"], p["q"]), Fraction(p["r"], p["s"])
    mid = (lo + hi) / 2
    weighted = []
    one_dp = [Fraction(n, 10) for n in range(0, 21) if lo < Fraction(n, 10) < hi]
    for v in one_dp:
        closeness = 1 / (1 + float(abs(v - mid)) * 20)
        weighted.append((_ans(_num(v)), 40 * closeness))
    half_steps = [Fraction(n, 20) for n in range(0, 41) if lo < Fraction(n, 20) < hi and n % 2]
    for v in half_steps:
        weighted.append((_ans(_num(v)), 6))
    weighted.append((_ans(_num(mid)), 8))
    fracs = sorted({Fraction(a, b) for b in range(2, 13) for a in range(1, 2 * b) if lo < Fraction(a, b) < hi})
    for v in fracs:
        weighted.append((_ans(f"{v.numerator}/{v.denominator}"), 0.6))
    return {
        "text": f"Name a number between {p['p']}/{p['q']} and {p['r']}/{p['s']}",
        "kind": "number",
        "format": ["int", "decimal", "fraction"],
        "rule": {"all": [{"gt": ["x", {"div": [p["p"], p["q"]]}]}, {"lt": ["x", {"div": [p["r"], p["s"]]}]}]},
        "answers": assign_priors(_dedupe(weighted, "number")),
    }


# abs_ineq ---------------------------------------------------------------------


def _abs_params():
    return [{"a": a, "b": b} for a in range(-5, 13) if a != 0 for b in range(3, 7)]


def _abs_ineq(p):
    a, b = p["a"], p["b"]
    weighted = [(_ans(str(a)), 35)]
    for d in range(1, b):
        w = 12 * 0.55 ** (d - 1)
        if d == b - 1:
            w = min(w, 2)  # next to the endpoints: rare
        weighted += [(_ans(str(a + d)), w), (_ans(str(a - d)), w * 0.8)]
    for v in (Fraction(1, 2), Fraction(-1, 2), Fraction(3, 2), Fraction(-3, 2), Fraction(1, 4), Fraction(1, 3)):
        weighted.append((_ans(_num(a + v)), 0.8))
    weighted.append((_ans(_num(a + b - Fraction(1, 10))), 0.3))
    inner = f"x − {a}" if a > 0 else f"x + {-a}"
    return {
        "text": f"Name a value of x where |{inner}| < {b}",
        "kind": "number",
        "format": ["int", "decimal", "fraction"],
        "rule": {"lt": [{"abs": {"sub": ["x", a]} if a > 0 else {"add": ["x", -a]}}, b]},
        "answers": assign_priors(weighted),
    }


# solve_ineq -------------------------------------------------------------------


def _solve_params():
    out = []
    for m in (2, 3, 4, 5):
        for c in (-7, -5, -3, 1, 3, 5, 7):
            for lo in (-2, 0, 1, 2):
                for n in (3, 4, 5):
                    out.append({"m": m, "c": c, "a": m * lo + c - 1, "b": m * (lo + n - 1) + c + 1})
    return out


def _solve_ineq(p):
    m, c, a, b = p["m"], p["c"], p["a"], p["b"]
    lo, hi = Fraction(a - c, m), Fraction(b - c, m)
    ints = [x for x in range(math.floor(lo), math.ceil(hi) + 1) if lo < x < hi]
    weighted = []
    for i, x in enumerate(ints):
        weighted.append((_ans(str(x)), 30 if i == 0 else 18 * 0.7 ** (i - 1)))
    for x in ints[:-1]:
        weighted.append((_ans(_num(Fraction(2 * x + 1, 2))), 1.2))
    for x in ints:
        for v in (Fraction(4 * x + 1, 4), Fraction(10 * x + 1, 10)):
            if lo < v < hi:
                weighted.append((_ans(_num(v)), 0.3))
    for v in (lo + Fraction(1, 100), hi - Fraction(1, 100), (lo + hi) / 2):
        key = engine.key_number(v)
        weighted.append((_ans(key), 0.4))
    return {
        "text": f"Name a value of x where {_minus(str(a))} < {m}x{_term(c)} < {_minus(str(b))}",
        "kind": "number",
        "format": ["int", "decimal", "fraction"],
        "rule": {"all": [{"gt": [{"add": [{"mul": [m, "x"]}, c]}, a]}, {"lt": [{"add": [{"mul": [m, "x"]}, c]}, b]}]},
        "answers": assign_priors(_dedupe(weighted, "number")),
    }


# perfect_square_between -------------------------------------------------------


def _squares(a, b):
    return [k * k for k in range(0, math.isqrt(max(b, 0)) + 1) if a < k * k < b]


def _square_params():
    out = []
    for a in range(5, 200, 5):
        for b in range(a + 100, 700, 50):
            if 10 <= len(_squares(a, b)) <= 14:
                out.append({"a": a, "b": b})
    return out


def _perfect_square_between(p):
    sq = _squares(p["a"], p["b"])
    weighted = []
    for i, n in enumerate(sq):
        w = 34 if i == 0 else 14 if n == 100 else 10 * 0.75 ** (i - 1)
        weighted.append((_ans(str(n)), w))
    return {
        "text": f"Name a perfect square between {p['a']} and {p['b']}",
        "kind": "number",
        "format": ["int"],
        "rule": {"all": [{"sq": "x"}, {"gt": ["x", p["a"]]}, {"lt": ["x", p["b"]]}]},
        "answers": assign_priors(weighted),
    }


# angle_sin_pos ----------------------------------------------------------------

ANGLE_RULES = {
    ("sin", "positive"): {"all": [{"gt": [{"mod": ["x", 360]}, 0]}, {"lt": [{"mod": ["x", 360]}, 180]}]},
    ("sin", "negative"): {"all": [{"gt": [{"mod": ["x", 360]}, 180]}, {"lt": [{"mod": ["x", 360]}, 360]}]},
    ("cos", "positive"): {"any": [{"lt": [{"mod": ["x", 360]}, 90]}, {"gt": [{"mod": ["x", 360]}, 270]}]},
    ("cos", "negative"): {"all": [{"gt": [{"mod": ["x", 360]}, 90]}, {"lt": [{"mod": ["x", 360]}, 270]}]},
    ("tan", "positive"): {"all": [{"gt": [{"mod": ["x", 180]}, 0]}, {"lt": [{"mod": ["x", 180]}, 90]}]},
    ("tan", "negative"): {"all": [{"gt": [{"mod": ["x", 180]}, 90]}, {"lt": [{"mod": ["x", 180]}, 180]}]},
}
ANGLE_POPULAR = {
    ("sin", "positive"): [30, 90, 45, 60, 120, 150, 135, 10, 1, 179, 390, -270],
    ("sin", "negative"): [270, 210, 225, 300, 330, 315, -30, -90, -45, 181, 359, 200],
    ("cos", "positive"): [0, 30, 45, 60, 360, 300, 330, 315, -30, -60, 10, 89],
    ("cos", "negative"): [180, 120, 135, 150, 210, 225, 240, 91, 269, 100, -180, 540],
    ("tan", "positive"): [45, 30, 60, 225, 10, 89, 210, 240, 1, 405, -135, 200],
    ("tan", "negative"): [135, 120, 150, 315, 300, 330, -45, 91, 179, 100, -30, 170],
}
TRIG_NAME = {"sin": "sine", "cos": "cosine", "tan": "tangent"}


def _angle_params():
    return [{"fn": fn, "sign": sign} for fn, sign in ANGLE_RULES]


def _angle_sin_pos(p):
    key = (p["fn"], p["sign"])
    popular = ANGLE_POPULAR[key]
    weighted = [(_ans(str(x)), 30 * 0.72**i) for i, x in enumerate(popular)]
    return {
        "text": f"Name an angle in degrees with a {p['sign']} {TRIG_NAME[p['fn']]}",
        "kind": "number",
        "format": ["int", "decimal"],
        "rule": ANGLE_RULES[key],
        "answers": assign_priors(weighted),
    }


# factor_of --------------------------------------------------------------------


def _divisors(n):
    return [d for d in range(2, n) if n % d == 0]


def _factor_params():
    return [{"n": n} for n in range(48, 400) if 10 <= len(_divisors(n)) <= 22]


def _factor_of(p):
    n = p["n"]
    ds = _divisors(n)
    weighted = []
    for i, d in enumerate(ds):
        if d == 2:
            w = 30
        elif d == n // 2:
            w = 12
        elif d in (3, 5, 10):
            w = 10
        else:
            w = 6 * 0.8**i
        weighted.append((_ans(str(d)), w))
    return {
        "text": f"Name a factor of {n} other than 1 and {n}",
        "kind": "number",
        "format": ["int"],
        "rule": {"all": [{"int": "x"}, {"gt": ["x", 1]}, {"lt": ["x", n]}, {"mult": ["x", n]}]},
        "answers": assign_priors(weighted),
    }


# slope_parallel ---------------------------------------------------------------


def _slope_params():
    return [{"m": m, "c": c} for m in (-5, -4, -3, -2, 2, 3, 4, 5, 6) for c in range(-7, 8) if c != 0]


def _slope_parallel(p):
    m, c = p["m"], p["c"]
    weighted = [(_line(m, 0), 40)]
    others = [b for b in (1, 2, -1, 3, 5, -2, 10, 4, -3, -5, 100) if b != c]
    for i, b in enumerate(others):
        weighted.append((_line(m, b), 14 * 0.7**i))
    weighted.append((_line(m, Fraction(1, 2)), 0.4))
    return {
        "text": f"Name the equation of a line parallel to {_line_text(m, c)}",
        "kind": "expr",
        "rule": {"all": [{"eq": ["m", m]}, {"ne": ["b", c]}]},
        "answers": assign_priors(weighted),
    }


def _line(m, b):
    m, b = Fraction(m), Fraction(b)
    return _ans(engine.line_key(m, b), engine.line_shown(m, b))


# --------------------------------------------------------------------------

TEMPLATES: dict[str, TemplateDef] = {
    t.id: t
    for t in [
        TemplateDef("frac_equal", "number", 1, lambda: [{"d": d} for d in FRAC_DECIMALS], _frac_equal),
        TemplateDef("prime_between", "number", 2, _prime_params, _prime_between,
                    lambda p: [str(n) for n in _primes(p["a"], p["b"])]),
        TemplateDef("multiple_between", "number", 1, _multiple_params, _multiple_between,
                    lambda p: [str(n) for n in _multiples(p["k"], p["a"], p["b"])]),
        TemplateDef("point_on_line", "point", 2, _line_params, _point_on_line),
        TemplateDef("int_square_gt", "number", 3, _int_square_params, _int_square_gt),
        TemplateDef("between_fracs", "number", 3, _between_params, _between_fracs),
        TemplateDef("abs_ineq", "number", 2, _abs_params, _abs_ineq),
        TemplateDef("solve_ineq", "number", 3, _solve_params, _solve_ineq),
        TemplateDef("perfect_square_between", "number", 1, _square_params, _perfect_square_between,
                    lambda p: [str(n) for n in _squares(p["a"], p["b"])]),
        TemplateDef("angle_sin_pos", "number", 2, _angle_params, _angle_sin_pos),
        TemplateDef("factor_of", "number", 2, _factor_params, _factor_of,
                    lambda p: [str(n) for n in _divisors(p["n"])]),
        TemplateDef("slope_parallel", "expr", 3, _slope_params, _slope_parallel),
    ]
}


def build(template_id: str, params: dict) -> dict:
    """Prompt data for the loader (create_prompt), ready to save."""
    t = TEMPLATES[template_id]
    data = t.build(params)
    data.update(
        section="Math",
        template=template_id,
        params=params,
        source="template",
        difficulty=t.difficulty,
        wrong=[],
    )
    return data


def recent_params(template_id: str, day: dt.date, days: int = REUSE_DAYS) -> list[dict]:
    """Parameters this template used on puzzles within `days` of `day` (either side)."""
    from .models import Prompt

    lo, hi = day - dt.timedelta(days=days), day + dt.timedelta(days=days)
    qs = Prompt.objects.filter(
        template_id=template_id, slots__puzzle__date__gte=lo, slots__puzzle__date__lte=hi
    ).values_list("params", flat=True)
    return [p for p in qs if p]


def make_prompt(template_id: str, day: dt.date, rng: random.Random, avoid: list[dict] | None = None,
                allow_reuse: bool = False):
    """Create an approved template prompt whose parameters weren't used in the last 120 days.

    Returns None if every parameter set is taken.
    """
    from .loader import create_prompt
    from .models import Prompt

    used = recent_params(template_id, day) + list(avoid or [])
    every = TEMPLATES[template_id].params()
    choices = [p for p in every if p not in used] or (every if allow_reuse else [])
    if not choices:
        return None
    params = rng.choice(choices)
    # Code-built math prompts are checked by tests and by the loader, so they go live without review.
    return create_prompt(build(template_id, params), status=Prompt.Status.APPROVED, created_by="template")


def day_rng(day: dt.date, salt: str = "") -> random.Random:
    return random.Random(f"actillion:{day.isoformat()}:{salt}")


def pick_math_templates(n: int, rng: random.Random, exclude: set[str] = frozenset(),
                        week_counts: dict[str, int] | None = None) -> list[str]:
    """n different templates with a difficulty spread, each used at most twice a week."""
    week_counts = week_counts or {}
    allowed = [t for t in TEMPLATES.values() if t.id not in exclude and week_counts.get(t.id, 0) < 2]
    if len(allowed) < n:  # relax the weekly cap before failing
        allowed = [t for t in TEMPLATES.values() if t.id not in exclude]
    by_level = {lvl: [t.id for t in allowed if t.difficulty == lvl] for lvl in (1, 2, 3)}
    for ids in by_level.values():
        rng.shuffle(ids)
    # 4 math slots: one easy, two medium-ish, one hard; English and Science fill the rest of the spread.
    wanted = [1, 2, 3, 2, 1, 3, 2][:n]
    picks = []
    for lvl in wanted:
        pool = by_level[lvl] or [i for ids in by_level.values() for i in ids]
        pool = [i for i in pool if i not in picks]
        if not pool:
            pool = [t.id for t in allowed if t.id not in picks]
        pick = pool[0]
        picks.append(pick)
        for ids in by_level.values():
            if pick in ids:
                ids.remove(pick)
    return picks


def emergency_math_prompts(day: dt.date) -> list:
    """Last resort (SPEC §8): seven template prompts so the game is never down."""
    rng = day_rng(day, "emergency")
    ids = list(TEMPLATES)
    rng.shuffle(ids)
    prompts = []
    for tid in ids:
        p = make_prompt(tid, day, rng)
        if p is None:
            p = make_prompt(tid, day, rng, allow_reuse=True)  # everything used recently: still never go down
        if p is not None:
            prompts.append(p)
        if len(prompts) == 7:
            break
    return prompts
