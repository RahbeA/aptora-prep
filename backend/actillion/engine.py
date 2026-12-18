"""The Actillion engine: answer normalization, validators, keys and tier math.

Pure Python with no database access, so it can be unit tested on its own. The
models hand it a `PromptSpec`. Every number is an exact `fractions.Fraction`;
rules are a small JSON AST that is walked here, never `eval`.

Messages are ported from the design's `check()` in
design/actillion/Actillion.dc.html, which is the reference behavior.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import Any

# --------------------------------------------------------------------------
# Tiers and scoring (SPEC §4)

K = 400
METRES_PER_POINT = 150
ROUND_SECONDS = 25
COUNTDOWN_SECONDS = 3
GRACE_SECONDS = 1.5


@dataclass(frozen=True)
class Tier:
    key: str
    name: str
    points: int
    min_share: float  # percent, inclusive
    emoji: str
    line: str


TIERS = [
    Tier("common", "Common", 10, 25, "☁️", "Half the room said it too."),
    Tier("over", "Overthought", 15, 12, "🧠", "Felt clever. So did the rest of the class."),
    Tier("sharp", "Sharp", 30, 4, "⚡", "Solid. Right there with the pack."),
    Tier("rare", "Rare", 60, 1, "✈️", "Not many people got there. Nice pull."),
    Tier("curve", "Curve Breaker", 85, 0.1, "🚀", "That one wrecks the curve."),
    Tier("ace", "Ace Level", 100, 0, "👑", "Ace has barely seen that answer. Unreal."),
]
TIER_BY_KEY = {t.key: t for t in TIERS}
NO_ANSWER_EMOJI = "⬛"


def tier_for_share(share_pct: float) -> Tier:
    for tier in TIERS:
        if share_pct >= tier.min_share:
            return tier
    return TIERS[-1]


def share_at_submit(count_before: int, answered_before: int, prior: float, k: int = K) -> float:
    """Estimated % of players giving this answer, blending the prior with live counts."""
    return (count_before + k * prior) / (answered_before + k) * 100


def altitude_km(score: int) -> float:
    return score * METRES_PER_POINT / 1000


# --------------------------------------------------------------------------
# Normalization (SPEC §3)

_ARTICLE = re.compile(r"^(a|an|the)\s+")


def normalize(raw: Any, strip_articles: bool = False) -> str:
    s = str(raw or "")
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    s = " ".join(s.split()).lower()
    s = s.rstrip(".").strip()
    if strip_articles:
        s = _ARTICLE.sub("", s)
    return s


def levenshtein(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# --------------------------------------------------------------------------
# Numbers

_INT = re.compile(r"^-?\d+$")
_DEC = re.compile(r"^-?\d*\.\d+$")
_FRAC = re.compile(r"^(-?\d+)\s*/\s*(-?\d+)$")
MAX_DIGITS = 40  # refuse absurdly long inputs before doing any arithmetic


@dataclass
class Num:
    value: Fraction | None
    form: str  # int | decimal | fraction | zero_div | none
    a: int = 0  # numerator and denominator as typed, for fractions
    b: int = 1


def parse_number(s: str) -> Num:
    s = s.strip()
    if len(s) > MAX_DIGITS:
        return Num(None, "none")
    if _INT.match(s):
        return Num(Fraction(int(s)), "int")
    if _DEC.match(s):
        return Num(Fraction(s), "decimal")
    m = _FRAC.match(s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        if b == 0:
            return Num(None, "zero_div", a, b)
        return Num(Fraction(a, b), "fraction", a, b)
    return Num(None, "none")


def fmt(v: Fraction | int) -> str:
    """Display a number like the design: at most 3 decimals, a real minus sign."""
    v = Fraction(v)
    if v.denominator == 1:
        text = str(v.numerator)
    else:
        text = f"{float(v):.3f}".rstrip("0").rstrip(".")
    return text.replace("-", "−")


def key_number(v: Fraction) -> str:
    """Canonical counting key: an integer, a terminating decimal, or p/q."""
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d == 1:
        with localcontext() as ctx:
            ctx.prec = 60
            text = format(Decimal(v.numerator) / Decimal(v.denominator), "f")
        return text.rstrip("0").rstrip(".")
    return f"{v.numerator}/{v.denominator}"


def pretty_key(key: str) -> str:
    return key.replace("-", "−")


# --------------------------------------------------------------------------
# Rule AST (SPEC §3): all any not gt ge lt le eq ne prime int mult sq,
# arithmetic add sub mul div pow abs mod over variables and constants.

COMPARE = {"gt", "ge", "lt", "le", "eq", "ne"}
ARITH = {"add", "sub", "mul", "div", "pow", "abs", "mod"}
LOGIC = {"all", "any", "not"}
PREDICATES = {"prime", "int", "mult", "sq"}
MAX_POW = 64


class RuleError(ValueError):
    pass


def _node(rule):
    if not isinstance(rule, dict) or len(rule) != 1:
        raise RuleError(f"bad rule node: {rule!r}")
    return next(iter(rule.items()))


def evaluate(expr, env: dict[str, Fraction]) -> Fraction:
    if isinstance(expr, bool):
        raise RuleError("booleans are not numbers")
    if isinstance(expr, (int, float)):
        return Fraction(str(expr)) if isinstance(expr, float) else Fraction(expr)
    if isinstance(expr, str):
        if expr in env:
            return env[expr]
        try:
            return Fraction(expr)
        except ValueError:
            raise RuleError(f"unknown variable {expr!r}")
    op, args = _node(expr)
    if op == "abs":
        return abs(evaluate(args, env))
    if op not in ARITH:
        raise RuleError(f"{op} is not arithmetic")
    a, b = (evaluate(x, env) for x in args)
    if op == "add":
        return a + b
    if op == "sub":
        return a - b
    if op == "mul":
        return a * b
    if op == "div":
        if b == 0:
            raise ZeroDivisionError
        return a / b
    if op == "mod":
        if b == 0:
            raise ZeroDivisionError
        return a % b
    if op == "pow":
        if b.denominator != 1 or abs(b) > MAX_POW:
            raise RuleError("only small whole-number powers")
        if a == 0 and b < 0:
            raise ZeroDivisionError
        return a ** int(b)
    raise RuleError(op)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    p = 3
    while p * p <= n:
        if n % p == 0:
            return False
        p += 2
    return True


def smallest_factor(n: int) -> int:
    p = 2
    while p * p <= n:
        if n % p == 0:
            return p
        p += 1
    return n


def holds(rule, env) -> bool:
    try:
        return _holds(rule, env)
    except (ZeroDivisionError, OverflowError):
        return False


def _holds(rule, env) -> bool:
    op, args = _node(rule)
    if op == "all":
        return all(_holds(r, env) for r in args)
    if op == "any":
        return any(_holds(r, env) for r in args)
    if op == "not":
        return not _holds(args, env)
    if op in COMPARE:
        a, b = (evaluate(x, env) for x in args)
        return {"gt": a > b, "ge": a >= b, "lt": a < b, "le": a <= b, "eq": a == b, "ne": a != b}[op]
    if op == "prime":
        v = evaluate(args, env)
        return v.denominator == 1 and is_prime(v.numerator)
    if op == "int":
        return evaluate(args, env).denominator == 1
    if op == "mult":
        k, x = (evaluate(a, env) for a in args)
        return k != 0 and x.denominator == 1 and (x / k).denominator == 1
    if op == "sq":
        v = evaluate(args, env)
        if v.denominator != 1 or v < 0:
            return False
        r = int(v.numerator ** 0.5)
        return any((r + d) ** 2 == v.numerator for d in (-1, 0, 1) if r + d >= 0)
    raise RuleError(f"unknown rule node {op!r}")


def validate_rule(rule, variables) -> None:
    """Raise RuleError if a stored rule uses anything outside the AST."""
    env = {v: Fraction(1) for v in variables}
    _check_shape(rule, env, logical=True)


def _check_shape(rule, env, logical):
    if logical:
        op, args = _node(rule)
        if op in ("all", "any"):
            if not isinstance(args, list) or not args:
                raise RuleError(f"{op} needs a list")
            for r in args:
                _check_shape(r, env, True)
        elif op == "not":
            _check_shape(args, env, True)
        elif op in COMPARE or op == "mult":
            if not isinstance(args, list) or len(args) != 2:
                raise RuleError(f"{op} needs two arguments")
            for a in args:
                _check_shape(a, env, False)
        elif op in ("prime", "int", "sq"):
            _check_shape(args, env, False)
        else:
            raise RuleError(f"unknown rule node {op!r}")
        return
    if isinstance(rule, bool):
        raise RuleError("booleans are not numbers")
    if isinstance(rule, (int, float)):
        return
    if isinstance(rule, str):
        if rule not in env:
            try:
                Fraction(rule)
            except ValueError:
                raise RuleError(f"unknown variable {rule!r}")
        return
    op, args = _node(rule)
    if op == "abs":
        return _check_shape(args, env, False)
    if op not in ARITH or not isinstance(args, list) or len(args) != 2:
        raise RuleError(f"bad arithmetic node {op!r}")
    for a in args:
        _check_shape(a, env, False)


# --- explaining a failed rule in plain words ---------------------------------

_SUPER = {2: "²", 3: "³"}


def render(expr, env, parent=None) -> str:
    """Write an expression with the player's values substituted, like 2(2) + 1."""
    if isinstance(expr, (int, float)) and not isinstance(expr, bool):
        return fmt(Fraction(str(expr)) if isinstance(expr, float) else expr)
    if isinstance(expr, str):
        v = env[expr] if expr in env else Fraction(expr)
        text = fmt(v)
        if expr in env and parent in ("mul", "pow") and v < 0:
            return f"({text})"
        if expr in env and parent == "mul":
            return f"({text})"
        return text
    op, args = _node(expr)
    if op == "abs":
        return f"|{render(args, env)}|"
    a, b = args
    if op == "mul":
        left = render(a, env, "mul_left")
        right = render(b, env, "mul")
        if isinstance(b, str) and b in env:
            return f"{left}{right}"
        return f"{left} × {right}"
    if op == "pow":
        base = render(a, env, "pow")
        exp = evaluate(b, env)
        if exp.denominator == 1 and int(exp) in _SUPER:
            return f"{base}{_SUPER[int(exp)]}"
        return f"{base}^{fmt(exp)}"
    if op == "add":
        if not isinstance(b, (dict, str)) and Fraction(b) < 0:
            return f"{render(a, env)} − {fmt(-Fraction(b))}"
        return f"{render(a, env)} + {render(b, env)}"
    if op == "sub":
        return f"{render(a, env)} − {render(b, env)}"
    if op == "div":
        return f"{render(a, env)}/{render(b, env)}"
    if op == "mod":
        return f"{render(a, env)} mod {render(b, env)}"
    raise RuleError(op)


def _is_var(x, env):
    return isinstance(x, str) and x in env


def _is_const(x, env):
    """True when an expression uses no variables, e.g. 50 or {"div": [3, 4]}."""
    if isinstance(x, bool):
        return False
    if isinstance(x, (int, float)):
        return True
    if isinstance(x, str):
        return x not in env
    if isinstance(x, dict) and len(x) == 1:
        op, args = next(iter(x.items()))
        if op == "abs":
            return _is_const(args, env)
        return op in ARITH and isinstance(args, list) and all(_is_const(a, env) for a in args)
    return False


def _bound(rule, env):
    """(op, var, const) when rule is a plain bound like x > 50."""
    try:
        op, args = _node(rule)
    except RuleError:
        return None
    if op in ("gt", "ge", "lt", "le") and isinstance(args, list) and len(args) == 2:
        a, b = args
        if _is_var(a, env) and _is_const(b, env):
            return op, a, evaluate(b, env)
    return None


_NOT_WORD = {"gt": "more than", "ge": "at least", "lt": "less than", "le": "at most"}
_HAS_TO = {"gt": "more than", "ge": "at least", "lt": "less than", "le": "at most"}


def explain(rule, env, ctx) -> str | None:
    """Return None if the rule holds, else a one-line reason in the design's voice."""
    try:
        if _holds(rule, env):
            return None
    except (ZeroDivisionError, OverflowError):
        return "that divides by 0"
    try:
        return _explain(rule, env, ctx) or "that doesn’t fit the rule"
    except (ZeroDivisionError, OverflowError):
        return "that divides by 0"


def _explain(rule, env, ctx):
    op, args = _node(rule)
    if op == "all":
        bounds = [r for r in args if _bound(r, env)]
        others = [r for r in args if not _bound(r, env)]
        for r in bounds:
            if not _holds(r, env):
                lo = [b for b in map(lambda x: _bound(x, env), bounds) if b[0] in ("gt", "ge")]
                hi = [b for b in map(lambda x: _bound(x, env), bounds) if b[0] in ("lt", "le")]
                if lo and hi:
                    return f"it has to be between {fmt(lo[0][2])} and {fmt(hi[0][2])}"
                return _explain(r, env, ctx)
        for r in others:
            if not _holds(r, env):
                return _explain(r, env, ctx)
        return None
    if op == "any":
        return _explain(args[0], env, ctx)
    if op == "not":
        return "that one is ruled out"
    if op == "prime":
        v = evaluate(args, env)
        if v.denominator != 1:
            return "it has to be a whole number"
        n = v.numerator
        if n < 2:
            return f"{fmt(n)} isn’t prime"
        p = smallest_factor(n)
        return f"{n} = {p} × {n // p}, so it isn’t prime"
    if op == "int":
        return "it has to be an integer"
    if op == "mult":
        k, x = (evaluate(a, env) for a in args)
        return f"{fmt(x)} isn’t a multiple of {fmt(k)}"
    if op == "sq":
        return f"{fmt(evaluate(args, env))} isn’t a perfect square"
    if op in COMPARE:
        a, b = args
        av, bv = evaluate(a, env), evaluate(b, env)
        if ctx.get("kind") == "expr":
            if op == "eq" and a == "m":
                return f"that line has slope {fmt(av)}, not {fmt(bv)}"
            if op == "ne" and a == "b":
                return "that’s the same line. change the y-intercept"
        if op == "eq":
            if _is_var(a, env) and _is_const(b, env):
                shown = ctx.get("raw", {}).get(a, fmt(av))
                return f"{shown} = {fmt(av)}, not {fmt(bv)}"
            if _is_var(a, env) and not _is_const(b, env):
                return f"{render(b, env)} = {fmt(bv)}, not {fmt(av)}"
            return f"{render(a, env)} = {fmt(av)}, not {fmt(bv)}"
        if op == "ne":
            return f"it can’t be {fmt(bv)}"
        if _is_var(a, env) and _is_const(b, env):
            return f"it has to be {_HAS_TO[op]} {fmt(bv)}"
        return f"{render(a, env)} = {fmt(av)}, not {_NOT_WORD[op]} {fmt(bv)}"
    return None


# --------------------------------------------------------------------------
# Lines for `expr` prompts: a tiny recursive-descent parser over Fractions.

_TOKEN = re.compile(r"\s*(\d+\.\d*|\.\d+|\d+|[xy=+\-*/()^])")


class ExprError(ValueError):
    pass


def _tokens(s):
    pos, out = 0, []
    s = s.strip()
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m:
            raise ExprError(s[pos:])
        out.append(m.group(1))
        pos = m.end()
    return out


class _Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expr(self):
        node = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            node = ("add" if op == "+" else "sub", node, self.term())
        return node

    def term(self):
        node = self.unary()
        while True:
            tok = self.peek()
            if tok in ("*", "/"):
                self.take()
                node = ("mul" if tok == "*" else "div", node, self.unary())
            elif tok is not None and (tok == "x" or tok == "(" or tok[0].isdigit() or tok[0] == "."):
                node = ("mul", node, self.unary())  # implicit: 3x, 2(x + 1)
            else:
                return node

    def unary(self):
        if self.peek() == "-":
            self.take()
            return ("neg", self.unary())
        if self.peek() == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        node = self.atom()
        if self.peek() == "^":
            self.take()
            node = ("pow", node, self.unary())
        return node

    def atom(self):
        tok = self.take()
        if tok is None:
            raise ExprError("unexpected end")
        if tok == "x":
            return ("x",)
        if tok == "(":
            node = self.expr()
            if self.take() != ")":
                raise ExprError("missing )")
            return node
        if tok[0].isdigit() or tok[0] == ".":
            return ("num", Fraction(tok))
        raise ExprError(tok)


def _eval_line(node, x: Fraction) -> Fraction:
    kind = node[0]
    if kind == "x":
        return x
    if kind == "num":
        return node[1]
    if kind == "neg":
        return -_eval_line(node[1], x)
    a, b = _eval_line(node[1], x), _eval_line(node[2], x)
    if kind == "add":
        return a + b
    if kind == "sub":
        return a - b
    if kind == "mul":
        return a * b
    if kind == "div":
        if b == 0:
            raise ZeroDivisionError
        return a / b
    if kind == "pow":
        if b.denominator != 1 or abs(b) > 8:
            raise ExprError("power")
        return a ** int(b)
    raise ExprError(kind)


SAMPLE_XS = [Fraction(n) for n in (-3, 0, 1, 2, 7)]


def parse_line(s: str) -> tuple[Fraction, Fraction] | None:
    """Return (slope, intercept) for a line typed as `y = 3x + 2` or `3x + 2`."""
    s = s.replace(" ", "")
    if len(s) > 60:
        return None
    if s.startswith("y="):
        s = s[2:]
    elif s.endswith("=y"):
        s = s[:-2]
    if "=" in s or "y" in s or not s:
        return None
    try:
        p = _Parser(_tokens(s))
        tree = p.expr()
        if p.peek() is not None:
            return None
        b = _eval_line(tree, Fraction(0))
        m = _eval_line(tree, Fraction(1)) - b
        # Numeric equivalence on sample points: it has to be a straight line.
        if any(_eval_line(tree, x) != m * x + b for x in SAMPLE_XS):
            return None
        return m, b
    except (ExprError, ZeroDivisionError, OverflowError, ValueError):
        return None


def line_key(m: Fraction, b: Fraction) -> str:
    slope = key_number(m)
    if b == 0:
        return f"y={slope}x"
    sign = "+" if b > 0 else "-"
    return f"y={slope}x{sign}{key_number(abs(b))}"


def line_shown(m: Fraction, b: Fraction) -> str:
    slope = "" if m == 1 else "−" if m == -1 else fmt(m)
    if b == 0:
        return f"y = {slope}x"
    return f"y = {slope}x {'+' if b > 0 else chr(0x2212)} {fmt(abs(b))}"


# --------------------------------------------------------------------------
# Prompts and checking


@dataclass
class AnswerSpec:
    canonical: str
    display: str
    aliases: list[str] = field(default_factory=list)
    prior: float = 0.0
    id: Any = None


@dataclass
class PromptSpec:
    kind: str  # set | number | point | expr
    answers: list[AnswerSpec]
    rule: Any = None
    format: list[str] | None = None
    wrong: dict[str, str] = field(default_factory=dict)  # normalized text -> message
    template: str | None = None

    @property
    def keeps_written_form(self) -> bool:
        """frac_equal counts 6/8 and 3/4 apart: writing it differently is the point."""
        return self.kind == "number" and (self.format or []) == ["fraction"]

    def answer_for_key(self, key: str) -> AnswerSpec | None:
        return self._index().get(key)

    def _index(self):
        if not hasattr(self, "_idx"):
            idx = {}
            for a in self.answers:
                k = key_of_listed(self, a.canonical)
                if k is not None:
                    idx.setdefault(k, a)
            self._idx = idx
        return self._idx


@dataclass
class CheckResult:
    result: str  # ok | reject | fix
    key: str | None = None
    shown: str = ""
    message: str = ""
    suggestion: str = ""
    answer: AnswerSpec | None = None

    @property
    def prior(self) -> float:
        return self.answer.prior if self.answer else 0.0


def key_of_listed(spec: PromptSpec, canonical: str) -> str | None:
    """The counting key of an answer stored on the key (no validation)."""
    if spec.kind == "set":
        return normalize(canonical, strip_articles=True)
    if spec.kind == "number":
        n = parse_number(normalize(canonical))
        if n.value is None:
            return None
        if spec.keeps_written_form and n.form == "fraction":
            return _frac_key(n)
        return key_number(n.value)
    if spec.kind == "point":
        p = parse_point(normalize(canonical))
        return point_key(*p) if p else None
    if spec.kind == "expr":
        line = parse_line(normalize(canonical))
        return line_key(*line) if line else None
    return None


def _frac_key(n: Num) -> str:
    a, b = n.a, n.b
    if b < 0:
        a, b = -a, -b
    return f"{a}/{b}"


_POINT = re.compile(r"^\(?\s*([^,()]+?)\s*,\s*([^,()]+?)\s*\)?$")


def parse_point(s: str) -> tuple[Fraction, Fraction] | None:
    m = _POINT.match(s.strip())
    if not m:
        return None
    x, y = parse_number(m.group(1)), parse_number(m.group(2))
    if x.value is None or y.value is None:
        return None
    return x.value, y.value


def point_key(x: Fraction, y: Fraction) -> str:
    return f"({key_number(x)},{key_number(y)})"


def point_shown(x: Fraction, y: Fraction) -> str:
    return f"({fmt(x)}, {fmt(y)})"


def check(spec: PromptSpec, raw: str) -> CheckResult:
    """Decide one submission. Rejects and did-you-mean fixes can repeat until the deadline."""
    text = normalize(raw, strip_articles=spec.kind == "set")
    if not text:
        return CheckResult("reject", message="type one answer first")
    if len(text) > 120:
        return CheckResult("reject", message="that’s too long. type one answer")
    return {"set": _check_set, "number": _check_number, "point": _check_point, "expr": _check_expr}[spec.kind](
        spec, raw, text
    )


def _found(spec, key, unlisted_shown):
    ans = spec.answer_for_key(key)
    if ans:
        return CheckResult("ok", key=key, shown=ans.display, answer=ans)
    return CheckResult("ok", key=key, shown=unlisted_shown)


def _check_set(spec, raw, text):
    ans = spec.answer_for_key(text)
    if not ans:
        for a in spec.answers:
            if text in (normalize(x, strip_articles=True) for x in a.aliases):
                ans = a
                break
    if ans:
        return CheckResult("ok", key=key_of_listed(spec, ans.canonical), shown=ans.display, answer=ans)
    if text in spec.wrong:
        return CheckResult("reject", message=spec.wrong[text])
    if len(text) > 3:
        best, best_d = None, 3
        for a in spec.answers:
            for cand in [a.canonical, a.display, *a.aliases]:
                d = levenshtein(text, normalize(cand, strip_articles=True))
                if d < best_d:
                    best, best_d = a, d
        if best is not None:
            return CheckResult("fix", suggestion=best.display)
    return CheckResult("reject", message="not on the answer key")


def _var_ctx(spec):
    return {"kind": spec.kind}


def _check_number(spec, raw, text):
    fmts = spec.format or ["int", "decimal", "fraction"]
    n = parse_number(text)
    uses_prime = '"prime"' in _json(spec.rule)
    if n.form == "zero_div":
        return CheckResult("reject", message="you can’t divide by 0")
    if n.value is None:
        if fmts == ["fraction"]:
            return CheckResult("reject", message="write it as a fraction, like a/b")
        if fmts == ["int"]:
            return CheckResult("reject", message="it has to be a whole number" if uses_prime else "it has to be an integer")
        return CheckResult("reject", message="type a number")
    if fmts == ["fraction"] and n.form != "fraction":
        if n.form == "decimal":
            return CheckResult("reject", message="that’s a decimal. write it as a/b")
        return CheckResult("reject", message="write it as a fraction, like a/b")
    if fmts == ["int"] and n.value.denominator != 1:
        return CheckResult("reject", message="it has to be a whole number" if uses_prime else "it has to be an integer")
    if "decimal" not in fmts and "fraction" not in fmts and n.form != "int" and n.value.denominator != 1:
        return CheckResult("reject", message="it has to be an integer")
    if n.form == "decimal" and "decimal" not in fmts and "int" not in fmts:
        return CheckResult("reject", message="that’s a decimal. write it as a/b")
    if n.form == "fraction" and "fraction" not in fmts and n.value.denominator != 1:
        return CheckResult("reject", message="write it as a decimal")
    env = {"x": n.value}
    msg = explain(spec.rule, env, {**_var_ctx(spec), "raw": {"x": raw.strip()}}) if spec.rule else None
    if msg:
        return CheckResult("reject", message=msg)
    if spec.keeps_written_form:
        key = _frac_key(n)
        return _found(spec, key, pretty_key(key))
    key = key_number(n.value)
    return _found(spec, key, fmt(n.value) if n.value.denominator == 1 else pretty_key(key))


def _check_point(spec, raw, text):
    p = parse_point(text)
    if not p:
        if re.search(r"\d\s*/\s*0(?!\d)", text):
            return CheckResult("reject", message="you can’t divide by 0")
        return CheckResult("reject", message="type it like (2, 5)")
    x, y = p
    msg = explain(spec.rule, {"x": x, "y": y}, _var_ctx(spec)) if spec.rule else None
    if msg:
        return CheckResult("reject", message=msg)
    return _found(spec, point_key(x, y), point_shown(x, y))


def _check_expr(spec, raw, text):
    line = parse_line(text)
    if not line:
        return CheckResult("reject", message="type a line like y = 3x + 1")
    m, b = line
    msg = explain(spec.rule, {"m": m, "b": b}, _var_ctx(spec)) if spec.rule else None
    if msg:
        return CheckResult("reject", message=msg)
    return _found(spec, line_key(m, b), line_shown(m, b))


def _json(rule):
    import json

    return json.dumps(rule or {})


# --------------------------------------------------------------------------
# Input help shown with the prompt (no answers in here)


def input_hint(spec: PromptSpec) -> str:
    if spec.kind == "point":
        return "type it like (2, 5)"
    if spec.kind == "expr":
        return "type it like y = 3x + 1"
    if spec.kind == "number" and (spec.format or []) == ["fraction"]:
        return "type it like a/b"
    return "type one answer…"


def input_symbols(spec: PromptSpec) -> list[str]:
    if spec.kind == "point":
        return ["(", ",", ")", "−", "."]
    if spec.kind == "expr":
        return ["x", "+", "−", "/", "="]
    if spec.kind == "number":
        f = spec.format or ["int", "decimal", "fraction"]
        out = []
        if "fraction" in f:
            out.append("/")
        out.append("−")
        if "decimal" in f:
            out.append(".")
        return out
    return []


def share_text(number: int, score: int, tiers: list[str | None]) -> str:
    emo = "".join(TIER_BY_KEY[t].emoji if t else NO_ANSWER_EMOJI for t in tiers)
    return f"Actillion #{number} \U0001f680\n{score}\n{emo}\naptoraprep.com/actillion"
