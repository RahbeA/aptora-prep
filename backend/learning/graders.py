"""One grader per Question.kind: the only place answers are judged.

A grader answers four questions about a question `q` (a Question, or anything with the same attributes:
kind, choices, answer, spr_answers, data, key):

- validate(q)               -> [problem, ...]   content check, used by validate_course and loaders
- is_correct(q, response)   -> bool             never raises; malformed responses are simply wrong
- response_label(q, resp)   -> str              the student's answer in words, for review screens
- answer_label(q)           -> str              the right answer in words (only shown after answering)

and public_data(q, seed) -> dict, what the student may see (never the key).

Response shapes, by kind (indices are 0-based everywhere):
    mcq {choice}  spr {text}  spot_mistake {step}  highlight {sentence}  tap_fix {segment, option}
    order {order: [item index]}  graph {points: [[x, y]]} or {choice}  match {pairs: [[left, right]]}
See docs/course-system.md for the data and key shapes.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

LETTERS = "ABCDEFGH"
NO_ANSWER = "No answer"


# ---------- small helpers ----------


def shuffled(q, seed, tag, n, avoid=()):
    """A layout of n items for one student: a permutation of range(n). Seeded through SECRET_KEY, so the order
    can't be recomputed from the public question id and seed and walked back to the key. A layout that comes out
    as one of `avoid` (the original order, or the solved one) is rolled once more; a single re-roll isn't a
    derangement, so it never forces the answer (with two items either layout can still come up)."""
    from django.utils.crypto import salted_hmac

    order = list(range(n))
    rng = random.Random(salted_hmac("aptora.graders.shuffle", f"{tag}:{getattr(q, 'pk', '')}:{seed}").hexdigest())
    rng.shuffle(order)
    if n >= 2 and any(order == list(a) for a in avoid):
        rng.shuffle(order)
    return order


def opaque_ids(q, n, tag):
    """Ids for a question's movable items that say nothing about their position in the key: a keyed hash
    (SECRET_KEY) of the question and index. The same for every student and seed, so the server can map them
    back without knowing which shuffle the student saw. Always 10000 or more, so a raw index never matches.

    Keyed by question, not by student (orchestrator decision): the shuffle is secret, so ids say nothing about
    the key on their own, and a solution one student copies out of a reveal is no worse than that student
    sharing their answers."""
    from django.utils.crypto import salted_hmac

    ids, seen = [], set()
    for i in range(n):
        salt = 0
        while True:
            h = salted_hmac("aptora.graders.ids", f"{tag}:{getattr(q, 'pk', '')}:{i}:{salt}").hexdigest()
            v = 10_000 + int(h[:8], 16) % 2_000_000_000
            if v not in seen:
                break
            salt += 1
        seen.add(v)
        ids.append(v)
    return ids


def _decode(ids, v):
    """An opaque id back to its index (None if it isn't one of `ids`)."""
    try:
        return ids.index(v) if isinstance(v, int) and not isinstance(v, bool) else None
    except ValueError:
        return None


def _int(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def _point(p):
    if not isinstance(p, (list, tuple)) or len(p) != 2:
        return None
    x, y = _num(p[0]), _num(p[1])
    return None if x is None or y is None else (x, y)


def _points(v):
    if not isinstance(v, (list, tuple)):
        return None
    pts = [_point(p) for p in v]
    return None if any(p is None for p in pts) else pts


def _in(i, seq):
    return i is not None and isinstance(seq, (list, tuple)) and 0 <= i < len(seq)


def _get(r, field):
    return r.get(field) if isinstance(r, dict) else None


def number(text):
    """A typed answer as an exact number: handles 7/2, 3.5, -4, the − sign and thousands commas."""
    t = (text or "").strip().replace("−", "-").replace(",", "").replace(" ", "")
    if not t:
        return None
    try:
        return Fraction(t)
    except (ValueError, ZeroDivisionError):
        return None


# Bluebook's answer box (content/videos/facts.md): 5 characters for a positive answer, 6 for a negative one.
SPR_BOX_POSITIVE, SPR_BOX_NEGATIVE = 5, 6


def box_decimals(value):
    """The entries Bluebook accepts for an exact value whose decimal doesn't fit the box: the value truncated or
    rounded at the last digit that fits, with or without a leading 0 (2/3: .6666, .6667, 0.666, 0.667; -2/3:
    -.6666, -.6667, -0.666, -0.667). Empty when the exact decimal fits. Same rule as sat/forms/validate_forms.py."""
    neg, a = value < 0, abs(value)
    width = SPR_BOX_NEGATIVE - 1 if neg else SPR_BOX_POSITIVE  # characters left for digits and the point
    whole = math.floor(a)
    out = set()
    for lead in (("", "0") if whole == 0 else (str(whole),)):
        places = width - len(lead) - 1
        if places < 1:
            continue
        for n in {math.floor(a * 10**places), math.floor(a * 10**places + Fraction(1, 2))}:
            w, f = divmod(n, 10**places)
            if Fraction(n, 10**places) == a or (str(w) if w else lead) != lead:
                continue  # exact (so not cut short), or rounding carried into the whole number
            out.add(f"{'-' if neg else ''}{lead}.{str(f).rjust(places, '0')}")
    return out


def _fmt(x):
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


def _pt(p):
    return f"({_fmt(p[0])}, {_fmt(p[1])})"


def _data(q):
    return q.data if isinstance(q.data, dict) else {}


def _key(q):
    return q.key if isinstance(q.key, dict) else {}


# ---------- graders ----------


class Grader:
    kind = ""

    def validate(self, q):
        return []

    def is_correct(self, q, response):
        return False

    def response_label(self, q, response):
        return NO_ANSWER

    def answer_label(self, q):
        return ""

    def public_data(self, q, seed=""):
        return _data(q)


class Mcq(Grader):
    kind = "mcq"

    def validate(self, q):
        errs = []
        ch = q.choices if isinstance(q.choices, list) else []
        if len(ch) < 2 or any(not str(c).strip() for c in ch):
            errs.append("needs at least two filled-in choices.")
        if not _in(_int(q.answer), ch):
            errs.append("answer must be the index of one of its choices.")
        if len({str(c).strip() for c in ch}) != len(ch):
            errs.append("has two identical choices.")
        return errs

    def is_correct(self, q, response):
        c = _int(_get(response, "choice"))
        return c is not None and c == q.answer

    def response_label(self, q, response):
        c = _int(_get(response, "choice"))
        return f"{LETTERS[c]}) {q.choices[c]}" if _in(c, q.choices) else NO_ANSWER

    def answer_label(self, q):
        return f"{LETTERS[q.answer]}) {q.choices[q.answer]}" if _in(q.answer, q.choices) else ""

    def public_data(self, q, seed=""):
        return {}


class Spr(Grader):
    kind = "spr"

    def validate(self, q):
        ok = [a for a in q.spr_answers or [] if str(a).strip()]
        return [] if ok else ["needs at least one accepted answer."]

    def is_correct(self, q, response):
        text = _get(response, "text")
        if not isinstance(text, str) or not text.strip():
            return False
        given = number(text)
        typed = text.strip().replace("\u2212", "-").replace(" ", "")
        for ok in q.spr_answers or []:
            want = number(str(ok))
            if given is not None and want is not None and given == want:
                return True
            if want is not None and typed in box_decimals(want):
                return True  # a long decimal cut short to fill the box, as Bluebook allows
            if text.strip().lower() == str(ok).strip().lower():
                return True
        return False

    def response_label(self, q, response):
        text = _get(response, "text")
        return text.strip() if isinstance(text, str) and text.strip() else NO_ANSWER

    def answer_label(self, q):
        return str((q.spr_answers or [""])[0])

    def public_data(self, q, seed=""):
        return {}


class SpotMistake(Grader):
    """data {setup: Box, steps: [{t, m}]}; key {wrong_step, fix}; response {step}"""

    kind = "spot_mistake"

    def validate(self, q):
        steps, key = _data(q).get("steps"), _key(q)
        errs = []
        if not isinstance(steps, list) or len(steps) < 2 or any(not isinstance(s, dict) or not str(s.get("t") or s.get("m") or "").strip() for s in steps):
            errs.append("data.steps needs at least two steps, each with t or m.")
        elif not _in(_int(key.get("wrong_step")), steps):
            errs.append("key.wrong_step must be the index of one of data.steps.")
        if not str(key.get("fix") or "").strip():
            errs.append("key.fix is empty.")
        return errs

    def is_correct(self, q, response):
        s = _int(_get(response, "step"))
        return s is not None and s == _int(_key(q).get("wrong_step"))

    def response_label(self, q, response):
        s = _int(_get(response, "step"))
        return f"Step {s + 1}" if _in(s, _data(q).get("steps")) else NO_ANSWER

    def answer_label(self, q):
        k = _key(q)
        n = _int(k.get("wrong_step"))
        return f"Step {n + 1}: {k.get('fix', '')}".strip() if n is not None else ""


class Highlight(Grader):
    """data {prompt, sentences: [str]}; key {sentences: [int]}; response {sentence}"""

    kind = "highlight"

    def validate(self, q):
        sents, ok = _data(q).get("sentences"), _key(q).get("sentences")
        if not isinstance(sents, list) or len(sents) < 2 or any(not str(s).strip() for s in sents):
            return ["data.sentences needs at least two sentences."]
        if not isinstance(ok, list) or not ok or any(not _in(_int(i), sents) for i in ok):
            return ["key.sentences must list indexes of data.sentences."]
        return []

    def is_correct(self, q, response):
        s = _int(_get(response, "sentence"))
        ok = _key(q).get("sentences")
        return s is not None and isinstance(ok, list) and s in ok

    def response_label(self, q, response):
        s = _int(_get(response, "sentence"))
        sents = _data(q).get("sentences")
        return f"“{sents[s]}”" if _in(s, sents) else NO_ANSWER

    def answer_label(self, q):
        sents = _data(q).get("sentences") or []
        return " ".join(f"“{sents[i]}”" for i in _key(q).get("sentences") or [] if _in(i, sents))


class TapFix(Grader):
    """data {segments: [str], fixable: [int], options: {"<segment>": [str]}}; key {segment, option};
    response {segment, option}"""

    kind = "tap_fix"

    def _options(self, q, seg):
        opts = (_data(q).get("options") or {}) if isinstance(_data(q).get("options"), dict) else {}
        return opts.get(str(seg)) if seg is not None else None

    def validate(self, q):
        d, k = _data(q), _key(q)
        segs, fixable = d.get("segments"), d.get("fixable")
        if not isinstance(segs, list) or not segs:
            return ["data.segments is empty."]
        if not isinstance(fixable, list) or not fixable or any(not _in(_int(i), segs) for i in fixable):
            return ["data.fixable must list indexes of data.segments."]
        errs = []
        for i in fixable:
            opts = self._options(q, i)
            if not isinstance(opts, list) or len(opts) < 2:
                errs.append(f"data.options needs at least two options for segment {i}.")
        seg, opt = _int(k.get("segment")), _int(k.get("option"))
        if seg not in fixable:
            errs.append("key.segment must be one of data.fixable.")
        elif not _in(opt, self._options(q, seg)):
            errs.append("key.option must be the index of one of that segment's options.")
        return errs

    def is_correct(self, q, response):
        k = _key(q)
        seg, opt = _int(_get(response, "segment")), _int(_get(response, "option"))
        return seg is not None and opt is not None and seg == k.get("segment") and opt == k.get("option")

    def _label(self, q, seg, opt):
        segs, opts = _data(q).get("segments"), self._options(q, seg)
        if not _in(seg, segs) or not _in(opt, opts):
            return NO_ANSWER
        return f"“{str(segs[seg]).strip()}” → “{opts[opt]}”"

    def response_label(self, q, response):
        return self._label(q, _int(_get(response, "segment")), _int(_get(response, "option")))

    def answer_label(self, q):
        k = _key(q)
        return self._label(q, _int(k.get("segment")), _int(k.get("option")))


class Order(Grader):
    """data {items: [str]}; key {order: [item index]}; response {order: [item id]}.
    Students see the items shuffled (stable per seed) with opaque ids (opaque_ids), never their index; the
    response uses those ids and is mapped back to indexes here. Stored answers from before the ids still label."""

    kind = "order"

    def _perm(self, v, n):
        if not isinstance(v, list) or len(v) != n:
            return None
        ints = [_int(x) for x in v]
        return ints if sorted(i for i in ints if i is not None) == list(range(n)) and None not in ints else None

    def validate(self, q):
        items = _data(q).get("items")
        # Three or more: with two, the one re-roll of a solved layout (see shuffled) would skew the odds.
        if not isinstance(items, list) or len(items) < 3 or any(not str(x).strip() for x in items):
            return ["data.items needs at least three items."]
        if self._perm(_key(q).get("order"), len(items)) is None:
            return ["key.order must be an ordering of every data.items index."]
        return []

    def _ids(self, q):
        return opaque_ids(q, len(_data(q).get("items") or []), "order")

    def _decoded(self, q, v):
        ids = self._ids(q)
        return [_decode(ids, x) for x in v] if isinstance(v, list) else None

    def is_correct(self, q, response):
        items = _data(q).get("items") or []
        got = self._perm(self._decoded(q, _get(response, "order")), len(items))
        return got is not None and got == _key(q).get("order")

    def public_solution(self, q):
        ids, order = self._ids(q), self._perm(_key(q).get("order"), len(_data(q).get("items") or []))
        return {"order": [ids[i] for i in order]} if order else None

    def _label(self, q, order):
        items = _data(q).get("items") or []
        got = self._perm(order, len(items))
        return " → ".join(str(items[i]) for i in got) if got else NO_ANSWER

    def response_label(self, q, response):
        v = _get(response, "order")
        n = len(_data(q).get("items") or [])
        got = self._decoded(q, v)
        return self._label(q, got if self._perm(got, n) else v)  # else: an answer stored before the ids

    def answer_label(self, q):
        return self._label(q, _key(q).get("order"))

    def public_data(self, q, seed=""):
        ids, items = self._ids(q), _data(q).get("items") or []
        solved = _key(q).get("order") or []
        layout = shuffled(q, seed, "order", len(items), avoid=(range(len(items)), solved))
        return {**_data(q), "items": [{"id": ids[i], "text": items[i]} for i in layout]}


class Graph(Grader):
    """data {mode: point | line | pick_graph, grid: {xmin, xmax, ymin, ymax, step}, prompt, graphs?: [...]}
    key: point {points: [[x, y]], tolerance}; line {points: [[x1, y1], [x2, y2]], tolerance}; pick_graph {choice}
    response {points: [[x, y]]} (point, line) or {choice} (pick_graph)"""

    kind = "graph"
    MODES = ("point", "line", "pick_graph")

    def validate(self, q):
        d, k = _data(q), _key(q)
        mode, grid = d.get("mode"), d.get("grid")
        errs = []
        if mode not in self.MODES:
            return [f"data.mode must be one of {', '.join(self.MODES)}."]
        if not isinstance(grid, dict) or any(_num(grid.get(f)) is None for f in ("xmin", "xmax", "ymin", "ymax", "step")):
            errs.append("data.grid needs numeric xmin, xmax, ymin, ymax and step.")
        elif grid["xmin"] >= grid["xmax"] or grid["ymin"] >= grid["ymax"] or grid["step"] <= 0:
            errs.append("data.grid has an empty range or a step that isn't positive.")
        if mode == "pick_graph":
            graphs = d.get("graphs")
            if not isinstance(graphs, list) or len(graphs) < 2:
                errs.append("data.graphs needs at least two graphs to pick from.")
            elif not _in(_int(k.get("choice")), graphs):
                errs.append("key.choice must be the index of one of data.graphs.")
            return errs
        pts = _points(k.get("points"))
        if not pts or (mode == "line" and (len(pts) != 2 or pts[0] == pts[1])):
            errs.append("key.points needs the answer point(s); a line needs two different points.")
        tol = k.get("tolerance", 0)
        if _num(tol) is None or tol < 0:
            errs.append("key.tolerance must be a number ≥ 0.")
        return errs

    def _tol(self, q):
        t = _num(_key(q).get("tolerance", 0))
        return (t or 0) + 1e-9

    def is_correct(self, q, response):
        mode, k = _data(q).get("mode"), _key(q)
        if mode == "pick_graph":
            c = _int(_get(response, "choice"))
            return c is not None and c == k.get("choice")
        got, want, tol = _points(_get(response, "points")), _points(k.get("points")), self._tol(q)
        if not got or not want:
            return False
        if mode == "point":
            if len(got) != len(want):
                return False
            free = list(got)
            for w in want:
                hit = next((p for p in free if math.dist(p, w) <= tol), None)
                if hit is None:
                    return False
                free.remove(hit)
            return True
        if mode == "line":
            if len(got) != 2 or math.dist(got[0], got[1]) < 1e-9 or len(want) != 2:
                return False
            (x1, y1), (x2, y2) = want
            length = math.dist(want[0], want[1])
            return all(abs((y2 - y1) * px - (x2 - x1) * py + x2 * y1 - y2 * x1) / length <= tol for px, py in got)
        return False

    def _label(self, q, r):
        mode = _data(q).get("mode")
        if mode == "pick_graph":
            c = _int(_get(r, "choice"))
            return f"Graph {LETTERS[c]}" if _in(c, _data(q).get("graphs")) else NO_ANSWER
        pts = _points(_get(r, "points"))
        if not pts:
            return NO_ANSWER
        if mode == "line" and len(pts) == 2:
            return f"The line through {_pt(pts[0])} and {_pt(pts[1])}"
        return ", ".join(_pt(p) for p in pts)

    def response_label(self, q, response):
        return self._label(q, response)

    def answer_label(self, q):
        return self._label(q, _key(q))


class Match(Grader):
    """data {left: [str], right: [str]}; key {pairs: [[l, r]]}; response {pairs: [[l, r]]}.
    Students see the right column shuffled (stable per seed, so a reload doesn't reshuffle) as {id, text} with an
    opaque id (opaque_ids), never its index. Responses pair left indexes with those ids and are mapped back here;
    the key uses indexes. Stored answers from before the ids still label."""

    kind = "match"

    def _pairs(self, q, v):
        d = _data(q)
        if not isinstance(v, list):
            return None
        out = set()
        for p in v:
            if not isinstance(p, (list, tuple)) or len(p) != 2:
                return None
            l, r = _int(p[0]), _int(p[1])
            if not _in(l, d.get("left")) or not _in(r, d.get("right")):
                return None
            out.add((l, r))
        return out if len(out) == len(v) else None

    def validate(self, q):
        d = _data(q)
        for side in ("left", "right"):
            # Three or more, as for order questions.
            if not isinstance(d.get(side), list) or len(d[side]) < 3 or any(not str(x).strip() for x in d[side]):
                return [f"data.{side} needs at least three items."]
        pairs = self._pairs(q, _key(q).get("pairs"))
        if not pairs:
            return ["key.pairs must pair indexes of data.left with indexes of data.right."]
        if len({l for l, _ in pairs}) != len(pairs) or {l for l, _ in pairs} != set(range(len(d["left"]))):
            return ["key.pairs must pair every left item exactly once."]
        return []

    def _ids(self, q):
        return opaque_ids(q, len(_data(q).get("right") or []), "match")

    def _decoded(self, q, v):
        if not isinstance(v, list):
            return None
        ids = self._ids(q)
        return [[p[0], _decode(ids, p[1])] if isinstance(p, (list, tuple)) and len(p) == 2 else p for p in v]

    def is_correct(self, q, response):
        got = self._pairs(q, self._decoded(q, _get(response, "pairs")))
        want = self._pairs(q, _key(q).get("pairs"))
        return got is not None and want is not None and got == want

    def public_solution(self, q):
        ids, want = self._ids(q), self._pairs(q, _key(q).get("pairs"))
        return {"pairs": [[l, ids[r]] for l, r in sorted(want)]} if want else None

    def _label(self, q, v):
        d, pairs = _data(q), self._pairs(q, v)
        if not pairs:
            return NO_ANSWER
        # The right column is shuffled per student, so name items by their text, never a position letter.
        # A right side of "y = …" lines is drawn as graphs, so call those "the graph of …".
        graphs = all(re.match(r"\s*y\s*=", str(x), re.I) for x in d["right"])
        name = (lambda r: f"the graph of {d['right'][r]}") if graphs else (lambda r: d["right"][r])
        return "; ".join(f"{d['left'][l]} → {name(r)}" for l, r in sorted(pairs))

    def public_data(self, q, seed=""):
        d = _data(q)
        ids, right = self._ids(q), d.get("right") or []
        layout = shuffled(q, seed, "match", len(right), avoid=(range(len(right)),))
        return {**d, "right": [{"id": ids[i], "text": right[i]} for i in layout]}

    def response_label(self, q, response):
        v = _get(response, "pairs")
        got = self._decoded(q, v)
        return self._label(q, got if self._pairs(q, got) else v)  # else: an answer stored before the ids

    def answer_label(self, q):
        return self._label(q, _key(q).get("pairs"))


GRADERS = {g.kind: g for g in (Mcq(), Spr(), SpotMistake(), Highlight(), TapFix(), Order(), Graph(), Match())}
KINDS = tuple(GRADERS)


def grader(q):
    return GRADERS.get(q.kind) or GRADERS["mcq"]


def legacy_response(q, choice=None, text=""):
    """The structured response for callers that still pass (choice, text)."""
    return {"text": text or ""} if q.kind == "spr" else {"choice": choice}


def public_solution(q):
    """The key as the student's player reads it (after answering): opaque ids where the kind uses them."""
    g = grader(q)
    return g.public_solution(q) if hasattr(g, "public_solution") else q.key


def is_correct(q, response):
    try:
        return bool(grader(q).is_correct(q, response))
    except Exception:  # a grader must never take a request down; a broken response is a wrong one
        return False


def response_label(q, response):
    try:
        return grader(q).response_label(q, response)
    except Exception:
        return NO_ANSWER


def answer_label(q):
    return grader(q).answer_label(q)


def public_data(q, seed=""):
    return grader(q).public_data(q, seed)


def validate(q):
    """Problems with a question's content. Unknown kinds are a problem too."""
    if q.kind not in GRADERS:
        return [f"unknown kind {q.kind!r}."]
    return grader(q).validate(q)
