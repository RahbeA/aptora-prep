"""Simulator steps (`kind: "sim"`): the config shape each engine accepts.

A sim step is `{kind, label, title, engine, prompt, config}`. `config` holds the modes to show, the starting
values (`start`), optional content the engine needs (a passage, a table, equations), an optional `win`
message, and `goals: [{"text": "...", "when": {...}}]`. `when` names values the engine reports; a goal is
met when every one matches. A number matches exactly or as `{"min": n, "max": n}`. Goals are checked in
the browser and never graded, and a simulator never gates a lesson.

Everything here refuses unknown fields so a typo shows up when the course is validated, not as a goal
that can never be met. The engines live in frontend/src/components/learn/sims/; docs/course-system.md
lists every engine's keys.
"""
from __future__ import annotations

NUM, BOOL, POINT, INT = "num", "bool", "point", "int"
OPS = ["<", "<=", ">", ">="]
TAGS = ["claim", "evidence", "transition"]
TOKENS = ["A", "B", "S", "c", ",", ";", "."]
VERDICTS = ["complete", "fragment", "run_on", "comma_splice"]
PATTERNS = ["simple", "dependent_first", "dependent_last", "semicolon", "comma_conjunction", "two_sentences"]


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _is_point(v):
    return isinstance(v, list) and len(v) == 2 and all(_is_num(x) for x in v)


def _str_list(v, n_min=1):
    return isinstance(v, list) and len(v) >= n_min and all(isinstance(x, str) and x.strip() for x in v)


def _segments(v):
    if not isinstance(v, list) or len(v) < 2:
        return ["config.segments needs at least two pieces of the passage."]
    errs = []
    for i, s in enumerate(v, 1):
        if not isinstance(s, dict) or not isinstance(s.get("t"), str) or not s["t"].strip():
            errs.append(f"config.segments {i} needs text t.")
            continue
        if set(s) - {"t", "tag", "note"}:
            errs.append(f"config.segments {i} has fields it doesn't use: {', '.join(sorted(set(s) - {'t', 'tag', 'note'}))}.")
        if s.get("tag") is not None and s["tag"] not in TAGS:
            errs.append(f"config.segments {i} tag must be one of {', '.join(TAGS)}, or left out.")
    if not errs and not any(isinstance(s, dict) and s.get("tag") for s in v):
        errs.append("config.segments needs at least one tagged piece.")
    return errs


def _values(v):
    if not isinstance(v, list) or not 3 <= len(v) <= 9 or not all(_is_int(x) and 0 <= x <= 100 for x in v):
        return ["config.values needs 3 to 9 whole numbers from 0 to 100."]
    return []


def _problems(v):
    if not isinstance(v, list) or not 1 <= len(v) <= 4:
        return ["config.problems needs 1 to 4 equations."]
    errs = []
    for i, p in enumerate(v, 1):
        ok = isinstance(p, dict) and set(p) == {"left", "right"} and all(
            isinstance(p[s], list) and len(p[s]) == 2 and all(_is_int(x) for x in p[s]) for s in ("left", "right"))
        if not ok:
            errs.append(f"config.problems {i} must be {{\"left\": [x boxes, ones], \"right\": [x boxes, ones]}}.")
            continue
        (la, ln), (ra, rn) = p["left"], p["right"]
        if not (0 <= la <= 6 and 0 <= ra <= 6 and abs(ln) <= 12 and abs(rn) <= 12):
            errs.append(f"config.problems {i} needs 0 to 6 boxes and at most 12 ones a side.")
        elif la == ra or (rn - ln) % (la - ra) or (rn - ln) // (la - ra) <= 0:
            errs.append(f"config.problems {i} must have one positive whole-number answer.")
    return errs


def _secret(v):
    return [] if isinstance(v, list) and len(v) == 2 and all(_is_int(x) for x in v) and v[0] != 0 else \
        ["config.secret must be [multiply by, then add], whole numbers, and multiply by can't be 0."]


def _points(v):
    ok = isinstance(v, list) and len(v) == 3 and all(_is_point(p) and 40 <= p[0] <= 560 and 40 <= p[1] <= 400 for p in v)
    return [] if ok else ["config.start.points needs three [x, y] corners, x from 40 to 560 and y from 40 to 400."]


def _sentence_extra(c):
    errs = []
    if "clauses" in c and not (_str_list(c["clauses"], 2) and len(c["clauses"]) == 2):
        errs.append("config.clauses needs two complete clauses.")
    for k in ("joiner", "conjunction"):
        if k in c and not (isinstance(c[k], str) and c[k].strip()):
            errs.append(f"config.{k} must be a word.")
    return errs


ENGINES = {
    "graph": {
        "modes": ["line", "parabola"],
        "values": {"m": NUM, "b": NUM, "a": NUM, "h": NUM, "k": NUM},
        "when": {"through": POINT},
    },
    "unit_circle": {
        "modes": ["circle", "triangle"],
        "values": {"angle": INT},
        "when": {"sin": NUM, "cos": NUM, "tan": NUM, "sin_eq_cos": BOOL},
    },
    "geometry": {
        "start": {"points": _points},
        "when": {"right_angle": BOOL, "two_equal": BOOL},
    },
    "sentence_builder": {
        "start": {"tiles": lambda v: [] if isinstance(v, list) and all(t in TOKENS for t in v) else
                  [f"config.start.tiles must be tiles from {' '.join(TOKENS)}."]},
        "when": {"verdict": VERDICTS, "pattern": PATTERNS},
        "extra": {"clauses": None, "joiner": None, "conjunction": None},
        "check": _sentence_extra,
    },
    "passage_annotator": {
        "when": {"claim": BOOL, "evidence": BOOL, "transition": BOOL, "all": BOOL},
        "extra": {"segments": _segments},
    },
    "data_explorer": {
        "modes": ["bar", "scatter"],
        "when": {"mean": NUM, "median": NUM, "gap": NUM},
        "extra": {"values": _values, "x": None, "label": None, "x_label": None, "y_label": None},
        "check": lambda c: [] if "x" not in c or (isinstance(c["x"], list) and all(_is_num(x) for x in c["x"])
                                                and len(c["x"]) == len(c.get("values") or [0] * 5)) else
        ["config.x needs one number per value."],
    },
    "number_line": {
        "modes": ["add", "inequality", "absolute"],
        "values": {"start": INT, "move": INT, "op": OPS, "edge": INT, "test": INT, "center": INT, "distance": INT},
        "when": {"end": INT, "test_in": BOOL},
    },
    "balance": {
        "start": {"problem": lambda v: [] if _is_int(v) and v >= 0 else ["config.start.problem must be an equation number from 0."]},
        "when": {"isolated": BOOL, "solved": BOOL, "problem": INT},
        "extra": {"problems": _problems},
    },
    "percent_bar": {
        "modes": ["percent", "change", "ratio"],
        "values": {"p": INT, "whole": INT, "up": INT, "down": INT, "blue": INT, "yellow": INT, "total": INT},
        "when": {"part": NUM, "final": NUM},
    },
    "function_machine": {
        "modes": ["run", "crack"],
        "values": {"x": INT, "a": INT, "b": INT},
        "when": {"fed": INT, "cracked": BOOL, "f": POINT},
        "extra": {"secret": _secret},
    },
    "shape": {
        "modes": ["rectangle", "triangle", "circle", "box"],
        "values": {"w": INT, "h": INT, "r": INT, "l": INT, "d": INT, "t": INT},
        "when": {"area": NUM, "perimeter": NUM, "area_pi": NUM, "volume": NUM, "surface": NUM, "doubled": BOOL},
    },
}


def _type_ok(kind, v, in_when):
    if isinstance(kind, list):
        return v in kind
    if kind == BOOL:
        return isinstance(v, bool)
    if kind == POINT:
        return _is_point(v)
    if kind in (NUM, INT):
        if in_when and isinstance(v, dict):
            return bool(v) and set(v) <= {"min", "max"} and all(_is_num(x) for x in v.values())
        return _is_num(v) if kind == NUM else _is_int(v)
    return False


def _kind_words(kind):
    if isinstance(kind, list):
        return "one of " + ", ".join(kind)
    return {BOOL: "true or false", POINT: "[x, y]", NUM: "a number", INT: "a whole number"}[kind]


def validate_sim(step):
    """Problems with a sim step's engine and config, worded for authors."""
    spec = ENGINES.get(step.get("engine"))
    if spec is None:
        return [f"needs engine: {', '.join(ENGINES)}."]
    c = step.get("config")
    if c is None:
        c = {}
    if not isinstance(c, dict):
        return ["config must be an object."]
    errs = []
    modes = spec.get("modes")
    allowed = {"modes", "start", "goals", "win", *spec.get("extra", {})} - (set() if modes else {"modes"})
    if set(c) - allowed:
        errs.append(f"config has fields this engine doesn't use: {', '.join(sorted(set(c) - allowed))}.")
    if "modes" in c and modes and not (isinstance(c["modes"], list) and c["modes"] and all(m in modes for m in c["modes"])):
        errs.append(f"config.modes must be some of {', '.join(modes)}.")
    shown = c["modes"] if modes and isinstance(c.get("modes"), list) and c["modes"] else modes

    values = dict(spec.get("values", {}))
    start_spec = {**values, **({"mode": shown} if modes else {}), **spec.get("start", {})}
    start = c.get("start", {})
    if not isinstance(start, dict):
        errs.append("config.start must be an object.")
    else:
        if set(start) - set(start_spec):
            errs.append(f"config.start has fields this engine doesn't use: {', '.join(sorted(set(start) - set(start_spec)))}.")
        for k, v in start.items():
            kind = start_spec.get(k)
            if callable(kind):
                errs += kind(v)
            elif kind is not None and not _type_ok(kind, v, False):
                errs.append(f"config.start.{k} must be {_kind_words(kind)}.")

    for k, check in spec.get("extra", {}).items():
        if k in c and check:
            errs += check(c[k])
    if "check" in spec:
        errs += spec["check"](c)

    when_spec = {**values, **({"mode": modes} if modes else {}), **spec["when"]}
    goals = c.get("goals", [])
    if not isinstance(goals, list) or len(goals) > 6:
        errs.append("config.goals must be a list of up to 6 goals.")
        goals = []
    for i, g in enumerate(goals, 1):
        if not isinstance(g, dict) or set(g) != {"text", "when"} or not isinstance(g["text"], str) or not g["text"].strip():
            errs.append(f"goal {i} must be {{\"text\": \"...\", \"when\": {{...}}}}.")
            continue
        w = g["when"]
        if not isinstance(w, dict) or not w:
            errs.append(f"goal {i} needs a when with at least one value.")
            continue
        for k, v in w.items():
            kind = when_spec.get(k)
            if kind is None:
                errs.append(f"goal {i} checks {k}, which this engine doesn't report. It reports {', '.join(when_spec)}.")
            elif not _type_ok(kind, v, True):
                errs.append(f"goal {i} {k} must be {_kind_words(kind)}{' or {min, max}' if kind in (NUM, INT) else ''}.")
    if "win" in c and not (isinstance(c["win"], str) and c["win"].strip()):
        errs.append("config.win must be a sentence.")
    return errs
