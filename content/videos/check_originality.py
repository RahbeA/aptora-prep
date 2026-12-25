"""Flag spec text that copies the repo's existing question content (practice forms, diagnostics, banks).

Two scans of every file under content/videos/specs/ (or the paths given, such as draft lesson JSON) against
backend/learning/content, leaving out our own new content: Lane 5's drafts in backend/learning/content/course_drafts
and the SAT practice forms in backend/learning/content/sat/forms. --deep also scans the forms themselves, on their
passages, stems and choices only, with stock SAT question wording (FORM_STOCK_STEMS) cut out and equations under
FORM_MATH_MIN characters skipped; lessons and specs are scanned as before:
  1. Math: each equation, inequality or expression (and each side of one) that also appears in the corpus,
     after normalizing spaces, minus signs, superscripts (x² = x^2) and sqrt. Words in a sentence split the math
     runs, so "Solve 3(x - 4) = 2x + 5." still yields 3(x-4)=2x+5.
  2. 8-grams: each run of 8 words that also appears in the corpus, after skipping stock test wording
     (question stems like "which choice is best") that every test-prep item shares.

Stdlib only:  python3 -I content/videos/check_originality.py [paths...]
Exit code 1 when anything new is found. A hit is a lead to check by eye, not proof of copying. Hits that a
person checked and judged fine (stock question stems, very common functions) go in originality_reviewed.csv
(`file,match,reason`, where `match` is the equation or 8-gram) and are then reported as reviewed, not as errors.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CORPUS = REPO / "backend/learning/content"
SPECS = REPO / "content/videos/specs"
DRAFTS = CORPUS / "course_drafts"  # our own new lessons: scanned, never the corpus
SAT_FORMS = CORPUS / "sat/forms"  # our own SAT practice forms: scanned with --deep, never the corpus
OWN = (DRAFTS, SAT_FORMS)
REVIEWED = Path(__file__).resolve().parent / "originality_reviewed.csv"
N = 8
# 8-grams made only of these stock words are test wording, not content
STOCK = set("""which choice is best for the underlined portion no change of following most a an to in on and or
what value if then x y is are be that this it as by with from at answer choices question questions passage
paragraph sentence writer would should could want wants does do not of one two three four""".split())
WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
ABS = "\u01c0"  # stands in for abs( while words are split, then becomes "abs"
SEP = "\x00"  # splits math runs; can never appear in math
MATH_RUN = re.compile(r"[0-9a-z()^*/+\-.=<>\u2264\u2265\u2260\u221a\u01c0\u2212\u2013\u00d7\u00b7\[\] ]+")
SUPERSCRIPTS = str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079", "0123456789")
SUP_RUN = re.compile("[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+")
ABS_BARS = re.compile(r"\|(?=\S)([^|\n]{1,40}?)(?<=\S)\|")  # |2x - 8| but not a table cell like "| x |"
RELATION = re.compile(r"<=|>=|!=|=|<|>")
# Course IDs in prose and code comments (ACT-MATH-U01-S01, BOTH-ENG-U02, U03-S03, ACT-ENG-U01-S01-EXP-01, slugs
# like act-math-u01-s01-check-radio). Lowercased; once the words are split off, "-u01-s01" would look like math.
# Never next to math: no operator, = or word character on either side (x=u01-s02+3 stays math). Brackets are
# separators unless math lies beyond them: "(u01-s02)" in prose goes, 2(u01-s02) and (u01-s02)+3 stay. A "/" counts
# only beside a digit or bracket, unless an ID ends right at it, so paths like act-eng-u01/act-eng-u01-s03.json
# still go. The tail is at most 4 segments, each starting with a letter (check, mastery, exp, q27) or all digits
# (01, 5), so it never takes a term like -2x from act-math-u01-s01-2x+5=11.
_OP = "=<>+*^\u2212\u00d7\u00b7\u2264\u2265\u2260"
COURSE_ID = re.compile(r"(?:(?:act|sat|both)-[a-z]+-u\d{2}(?:-s\d{2})?|u\d{2}-s\d{2})(?:-(?:[a-z]+\d*|\d{1,3})){0,4}"
                       rf"(?![\w{_OP}(])(?!/[0-9(])(?!\)[\w{_OP}(])")
_MATH_SIDE = re.compile(rf"[\w{_OP})-]")  # a character that makes the ID's left neighbour part of math


def _left_ok(t, i, prev_end):
    """Whether an ID starting at t[i] is clear of math on its left (prev_end: where the last dropped ID ended)."""
    if i == 0:
        return True
    c = t[i - 1]
    if c == "(":
        return i < 2 or not _MATH_SIDE.match(t[i - 2])
    if c == "/":
        return i - 1 == prev_end or i < 2 or t[i - 2] not in "0123456789)"
    return not _MATH_SIDE.match(c)


def drop_course_ids(t):
    """Course IDs replaced by SEP, in one pass."""
    out, last, prev_end = [], 0, -1
    for m in COURSE_ID.finditer(t):
        if _left_ok(t, m.start(), prev_end):
            out += [t[last:m.start()], SEP]
            last = prev_end = m.end()
    return "".join(out) + t[last:]


# short words that sit between math in a sentence ("x is 3", "f of x"); longer words split runs anyway
GLUE = re.compile(r"\b(?:is|of|to|at|by|or|if|an|as|in|on|be|so|it|we|do|no|up|and|the|for|its|are|has)\b")
UNICODE = {"\u2212": "-", "\u2013": "-", "\u00d7": "*", "\u00b7": "*", "\u2264": "<=", "\u2265": ">=",
           "\u2260": "!=", "\u221a": "sqrt", ABS: "abs", "[": "(", "]": ")"}


def norm_math(s):
    s = SUP_RUN.sub(lambda m: "^" + m.group(0).translate(SUPERSCRIPTS), s.lower())
    for a, b in UNICODE.items():
        s = s.replace(a, b)
    return re.sub(r"\s+", "", s)


# Keys whose values are IDs, slugs, codes or enums, never text a reader sees. Skipped in scanned files and in the
# corpus: lesson JSON cross-references questions ("question": "act-math-u01-s01-check-...") and a spec that
# names lesson ACT-MATH-U01-S01 would otherwise "copy" the fragment -u01-s01. `passage` and `items` stay: they
# hold IDs in some files and reader text in others.
ID_KEYS = frozenset("""trap_codes trap code kind test_format status slug lesson_slug question id item chapter
diagnostic template engine skill skills skill_id skill_ids secondary_skill_ids unit_id video_id videos
interactives behaviors""".split())
# The SAT forms are scanned on what a student reads as content: passages (paragraphs, paired texts, notes,
# tables), stems, choices and question tables. Titles, directions, sources, explanations, solver work and the
# score tables are the same boilerplate or worked reasoning on every form and are not compared.
FORM_PASSAGE_TEXT = ("paragraphs", "notes")
# Stock SAT question wording that every form shares (lowercased words, as WORD splits them). A match is cut out
# of the string before the 8-gram scan, so the rest of the stem (its own content) is still compared.
_WHO = r"[a-z0-9']+(?: [a-z0-9']+){0,2}"  # a name or short noun group: okafor's, the researchers'
_NTH = r"(?:first|second|third|fourth|fifth|sixth|last|final|underlined|[a-z0-9']+(?: [a-z0-9']+){0,6})"
FORM_STOCK_STEMS = tuple(re.compile(p) for p in (
    r"which choice completes the text with the most logical and precise word or phrase",
    r"which choice completes the text with the most (?:logical|precise) (?:word|transition)(?: or phrase)?",
    r"which choice completes the text so that it conforms to the conventions of standard english",
    r"which choice most logically completes the text",
    r"which choice best states the main (?:idea|purpose) of the text",
    r"which choice best describes the (?:main purpose|overall structure|function) of the text",
    rf"which choice best describes the function of the {_NTH} sentence(?: in the overall structure of the text| in the text as a whole)?",
    r"which choice best describes the overall structure of the text",
    rf"which choice most effectively uses data from the (?:table|graph|chart) to (?:complete the (?:text|example|statement)|support {_WHO} (?:claim|conclusion|hypothesis|argument|suggestion))",
    r"which choice most effectively uses relevant information from the notes to accomplish (?:this goal|these goals)",
    r"while researching a topic a student has taken the (?:following )?notes(?: above)?",
    r"a student researching this topic took the notes above",
    r"the student wants to",
    rf"which finding if true would most directly (?:support|weaken|undermine) {_WHO} (?:claim|hypothesis|conclusion|argument)",
    r"which quotation from the (?:poem|text|story|play|novel|essay) most effectively illustrates (?:the|this) claim",
    r"based on the texts? how would",
    r"which choice most logically follows from the text",
    r"which conclusion is best supported by the (?:study|data|table|results)",
    r"the function [a-z] is defined by",
    r"in the xy plane the graph of",
    r"where [a-z](?: and [a-z])? (?:is a|are) (?:positive |nonzero )?constants?",
    r"(?:if|when) one of the [a-z ]{1,40} is (?:chosen|selected) at random what is the probability that",
    r"is (?:chosen|selected) at random what is the probability that",
    r"what is the value of",
    r"for what value of [a-z] does",
))
FORM_MATH_MIN = 12  # shorter equations and expressions (y=3x-1, f(x)=x^2+1, abs(2x-5)) are too common to mean a copy
CHOICE = re.compile(r"\d+")
TOKEN = re.compile(r"[\w.:-]{1,80}")  # one ID, slug or code: no spaces


def _is_token(x):
    return isinstance(x, str) and TOKEN.fullmatch(x) is not None


def _is_ids(v):
    """An ID value: a token, a list of tokens, or a choice-to-code map like a lesson's trap_codes {"0": "too_narrow"}.
    Anything else under an ID key is reader text and gets scanned: prose ("question": "Solve 2x + 5 = 11"), a
    code-to-explanation map like the diagnostics' trap_codes, or a future "question": {"stem": ...}."""
    if isinstance(v, list):
        return all(_is_token(x) for x in v)
    if isinstance(v, dict):
        return all(CHOICE.fullmatch(k) and _is_token(x) for k, x in v.items())
    return _is_token(v)


def _table_text(t):
    if not isinstance(t, dict):
        return []
    cells = [*(t.get("headers") or []), *(c for r in t.get("rows") or [] if isinstance(r, list) for c in r)]
    return [" ".join(str(c) for c in cells), *([t["caption"]] if isinstance(t.get("caption"), str) else [])]


def form_texts(path, data):
    """The strings a student reads as content in an SAT form file, one per passage paragraph, note, table,
    stem and choice. Solutions and scoring files give none."""
    if Path(path).parent.name == "solutions" or not isinstance(data, dict) or not isinstance(data.get("modules"), list):
        return []
    out = []
    for m in data["modules"]:
        if not isinstance(m, dict):
            continue
        for p in m.get("passages") or []:
            if not isinstance(p, dict):
                continue
            for k in FORM_PASSAGE_TEXT:
                out += [x for x in p.get(k) or [] if isinstance(x, str)]
            for part in p.get("parts") or []:
                if isinstance(part, dict):
                    out += [x for x in part.get("paragraphs") or [] if isinstance(x, str)]
            out += _table_text(p.get("table"))
        for it in m.get("items") or []:
            if not isinstance(it, dict):
                continue
            out += [x for x in (it.get("stem"), *(it.get("choices") or [])) if isinstance(x, str)]
            out += _table_text(it.get("table"))
    return out


def form_segments(text):
    """A form string's words with stock SAT wording cut out: the runs of words left, each scanned on its own."""
    words = " ".join(WORD.findall(norm_math_words(text)))
    for pat in FORM_STOCK_STEMS:
        words = pat.sub(" | ", words)
    return [seg.split() for seg in words.split("|")]


def json_strings(o, skip=ID_KEYS):
    """The text a reader sees in a JSON file: string values only, no field names, IDs or trap-code maps."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in skip or not _is_ids(v):
                yield from json_strings(v, skip)
    elif isinstance(o, list):
        for v in o:
            yield from json_strings(v, skip)
    elif isinstance(o, str):
        yield o


def corpus_text():
    """Every string in the content folder's JSON and Python files, one per line."""
    parts = []
    for f in sorted(CORPUS.rglob("*")):
        if any(d in f.parents for d in OWN):
            continue
        if f.suffix == ".json":
            try:
                parts.extend(json_strings(json.loads(f.read_text(encoding="utf-8"))))
            except ValueError:
                parts.append(f.read_text(encoding="utf-8", errors="ignore"))
        elif f.suffix == ".py":
            t = f.read_text(encoding="utf-8", errors="ignore")
            # practice.py writes math with \\u escapes (\\u2212 for minus); decode them so they compare
            t = re.sub(r"\\\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), t)
            t = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), t)
            # and writes line breaks inside prompts as \n; decode them so "\n2x" doesn't glue an n onto the math
            parts.append(t.replace("\\n", "\n").replace("\\t", " "))
    return "\n".join(parts)


def grams(words):
    return {" ".join(words[i:i + N]) for i in range(len(words) - N + 1)}


def _is_math(e):
    """Long enough, with a variable (or a root), a number and an operator: not a date, price or word."""
    return (len(e) >= 7 and re.search(r"\d", e) and re.search(r"[a-z]", e.replace("sqrt", "")) is not None
            or "sqrt" in e and len(e) >= 7 and re.search(r"\d", e)) and re.search(r"[-+*/^=<>]|sqrt", e)


def math_runs(text):
    """The text's math runs, normalized. Short glue words and words of 3+ letters split runs, so prose
    never sticks to an equation ("equivalent to x^2-5x-24" gives x^2-5x-24)."""
    t = SUP_RUN.sub(lambda m: "^" + m.group(0).translate(SUPERSCRIPTS), text.lower())
    t = drop_course_ids(t)
    t = ABS_BARS.sub(ABS + r"(\1)", t)
    t = t.replace("abs(", ABS + "(").replace("sqrt", "\u221a")
    t = GLUE.sub(SEP, t)
    t = re.sub(r"[a-z]{3,}", SEP, t)
    return [norm_math(m.group(0)) for m in MATH_RUN.finditer(t)]


def corpus_math(raw):
    """All corpus math runs joined by SEP, the same way equations() reads a scanned file."""
    return SEP.join(r.strip(".") for r in math_runs(raw) if r.strip("."))


def equations(text):
    """Every equation, inequality and expression in the text, plus each side of a relation."""
    out = set()
    for run in math_runs(text):
        e = run.strip(".")
        e = re.sub(r"^[=<>!+*/^]+|[=<>!+*/^-]+$", "", e)
        if not e or not _is_math(e):
            continue
        if e.count("(") != e.count(")"):
            e = e.strip("()")
            if e.count("(") != e.count(")"):
                continue
        if RELATION.search(e) or len(e) >= 8:  # a bare term like (x+2)^2 is too common to mean anything
            out.add(e)
        if RELATION.search(e):
            for side in RELATION.split(e):
                side = side.strip(".")
                if (side and len(side) >= 8 and side.count("(") == side.count(")") and _is_math(side)
                        and re.search(r"[-+*/^]|sqrt", side)):
                    out.add(side)
    return out


def in_corpus(e, c_math):
    """e appears as a whole term: x^2-2x-1 must not match inside x^2-2x-15 or 3x^2-2x-1."""
    if e not in c_math:
        return False
    return re.search(r"(?<![0-9a-z.^*/+-])" + re.escape(e) + r"(?![0-9a-z.^(*/+-])", c_math) is not None


def deep_terms(text):
    """Looser than equations(): every relation of 6+ characters and every expression of 8+ characters,
    each with at least two digits and a variable. Used by --deep, which compares canonical forms."""
    out = set()
    for run in math_runs(text):
        e = re.sub(r"^[=<>!+*/^]+|[=<>!+*/^-]+$", "", run.strip("."))
        if e.count("(") != e.count(")") or sum(c.isdigit() for c in e) < 2:
            continue
        if not re.search(r"[a-z]", e.replace("sqrt", "").replace("abs", "")):
            continue
        if not re.search(r"[-+]", e[1:]):  # f(3)=11 or r^2=64: too bare to mean anything after renaming
            continue
        if (RELATION.search(e) and len(e) >= 6) or len(e) >= 8:
            out.add(e)
    return out


def _terms(side):
    """Top-level signed terms: a sign splits only outside brackets and not right after ^ or another sign."""
    terms, depth, cur = [], 0, ""
    for ch in side:
        depth += ch == "("
        depth -= ch == ")"
        if ch in "+-" and depth == 0 and cur and cur[-1] not in "^+-":
            terms.append(cur)
            cur = ch
        else:
            cur += ch
    terms.append(cur)
    return [t if t[:1] in "+-" else "+" + t for t in terms if t]


def _group(s, i):
    """(inside of the bracket that opens at s[i], index after its closing bracket)."""
    depth = 0
    for j in range(i, len(s)):
        depth += s[j] == "("
        depth -= s[j] == ")"
        if depth == 0:
            return s[i + 1:j], j + 1
    return s[i + 1:], len(s)


def _atom(s, i):
    ch = s[i]
    if ch in "+-":
        a, j = _atom(s, i + 1) if i + 1 < len(s) else ("", i + 1)
        return ch + a, j
    if ch == "(":
        inner, j = _group(s, i)
        return "(" + _canon_sum(inner) + ")", j
    if ch in (ABS, "\u221a"):  # abs(...) and sqrt(...): sort inside, keep the function
        if i + 1 < len(s):
            a, j = _atom(s, i + 1)
            return ch + a, j
        return ch, i + 1
    m = re.match(r"\d+(?:\.\d+)?|\.\d+", s[i:])
    if m:
        return m.group(0), i + len(m.group(0))
    return ch, i + 1


def _canon_term(t):
    """One product: every factor (number, variable, bracket, abs, sqrt, with its power) sorted, so
    5(n-2), (n-2)5 and (x+2)(x-4) against (x-4)(x+2) all come out the same."""
    factors, i = [], 0
    while i < len(t):
        op = ""
        if t[i] in "*/":
            op, i = ("/" if t[i] == "/" else ""), i + 1
            if i >= len(t):
                break
        a, i = _atom(t, i)
        while i < len(t) and t[i] == "^" and i + 1 < len(t):
            p, i = _atom(t, i + 1)
            a += "^" + p
        factors.append(op + a)
    return "*".join(sorted(factors))


def _canon_sum(e):
    return "".join(sorted(t[0] + _canon_term(t[1:]) for t in _terms(e)))


def _canon_form(e):
    m = re.search(r"<=|>=|!=|=|<|>", e)
    if not m:
        return _canon_sum(e)
    rel, left, right = m.group(0), e[:m.start()], e[m.end():]
    a, b = _canon_sum(left), _canon_sum(right)
    if rel in ("=", "!="):
        a, b = sorted((a, b))
    elif rel in (">", ">="):  # write every inequality as <
        a, b, rel = b, a, rel.replace(">", "<")
    return a + rel + b


def canon(e):
    """The same equation after reordering terms, swapping sides, renaming variables (x/y swaps too) and
    writing products the same way, at every bracket depth (inside abs and sqrt too, and factors in any order):
    x^2-6x+y^2+4y=12, 12=y^2+4y+x^2-6x and a^2+b^2-6a+4b=12 all match, and so do 5(-2+n) and 5(n-2).
    Variables get the names that give the smallest form, so the naming never depends on order."""
    e = e.replace("*", "").replace("sqrt", "\u221a").replace("abs", ABS)
    letters = sorted(set(re.findall(r"[a-z]", e)))
    if len(letters) > 4:
        return _canon_form(e)
    best = None
    for perm in itertools.permutations("abcd"[:len(letters)]):
        names = dict(zip(letters, perm))
        form = _canon_form(re.sub(r"[a-z]", lambda m: names[m.group(0)], e))
        best = form if best is None or form < best else best
    return best


def corpus_canon(raw):
    """{canonical form: corpus text} for every deep term in the corpus."""
    out = {}
    for e in deep_terms(raw):
        out.setdefault(canon(e), e)
    return out


# Exact official wording that must never appear in our content, reviewed or not.
BANNED = ("which choice completes the text so that it conforms to the conventions of standard english",
          "which choice completes the text with the most logical transition")


BANNED_SUFFIXES = (".json", ".py", ".md", ".csv", ".txt")
# The closing quote of one literal, then whitespace or line continuations, then the opening quote
# (with any prefix) of the next. Removing it joins "a " "b" into "a b".
ADJACENT_LITERALS = re.compile(r"""["'](?:\s|\\\n)*[rRbBfFuU]{0,2}["']""")


def banned(paths):
    """[(file name, phrase)] for every official phrase in BANNED found in a scanned file or in any .json,
    .py, .md, .csv or .txt file under backend/learning/content (case and spacing ignored). In .py files,
    adjacent string literals ("..." "...") are joined first, as Python joins them."""
    out, seen = [], set()
    for p in list(paths) + sorted(str(f) for f in CORPUS.rglob("*") if f.suffix in BANNED_SUFFIXES):
        if p in seen:
            continue
        seen.add(p)
        text = Path(p).read_text(encoding="utf-8", errors="ignore")
        if p.endswith(".json"):
            try:
                text = "\n".join(json_strings(json.loads(text)))
            except ValueError:
                pass
        elif p.endswith(".py"):
            text = ADJACENT_LITERALS.sub("", text)
        text = " ".join(text.replace("\\n", " ").lower().split())
        out += [(Path(p).name, b) for b in BANNED if b in text]
    return out


def reviewed():
    if not REVIEWED.exists():
        return set()
    with open(REVIEWED, encoding="utf-8", newline="") as f:
        return {(r["file"], r["match"]) for r in csv.DictReader(f) if r.get("reason", "").strip()}


def scan(paths, deep=False):
    """[(file name, kind, match)] for every equation or 8-gram shared with the corpus. With deep, also every
    equation whose canonical form (terms reordered, variables renamed) matches a corpus one, including short
    ones like y=2x-1 that the exact scan leaves out."""
    raw = corpus_text()
    c_math = corpus_math(raw)
    c_canon = corpus_canon(raw) if deep else {}
    c_grams = grams(WORD.findall(norm_math_words(raw)))
    hits = []
    for p in paths:
        name = Path(p).name
        text = Path(p).read_text(encoding="utf-8")
        if name.endswith(".json"):
            data = json.loads(text)
            if SAT_FORMS in Path(p).resolve().parents:
                hits += scan_form(name, form_texts(p, data), c_math, c_canon, c_grams, deep)
                continue
            text = "\n".join(json_strings(data))
        exact = {e for e in equations(text) if in_corpus(e, c_math)}
        hits += [(name, "math", e) for e in sorted(exact)]
        if deep:
            for e in sorted(deep_terms(text) - exact):
                if canon(e) in c_canon:
                    hits.append((name, f"deep (corpus: {c_canon[canon(e)]})", e))
        for g in sorted(grams(WORD.findall(norm_math_words(text))) & c_grams):
            if not set(g.split()) <= STOCK:
                hits.append((name, "8-gram", g))
    return hits


def scan_form(name, texts, c_math, c_canon, c_grams, deep):
    """scan() for one SAT form file: each content string on its own, stock wording cut out, short math skipped."""
    hits = set()
    for t in texts:
        exact = {e for e in equations(t) if len(e) >= FORM_MATH_MIN and in_corpus(e, c_math)}
        hits |= {(name, "math", e) for e in exact}
        if deep:
            hits |= {(name, f"deep (corpus: {c_canon[canon(e)]})", e) for e in deep_terms(t) - exact
                     if len(e) >= FORM_MATH_MIN and canon(e) in c_canon}
        for seg in form_segments(t):
            hits |= {(name, "8-gram", g) for g in grams(seg) & c_grams if not set(g.split()) <= STOCK}
    return sorted(hits)


def norm_math_words(s):
    s = SUP_RUN.sub(lambda m: "^" + m.group(0).translate(SUPERSCRIPTS), s.lower())
    for a, b in UNICODE.items():
        s = s.replace(a, b)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--deep", action="store_true",
                    help="also match equations with reordered terms, swapped sides or renamed variables")
    a = ap.parse_args(argv)
    paths = []
    for p in a.paths or [str(SPECS), *([str(SAT_FORMS)] if a.deep else [])]:
        q = Path(p)
        if q.is_dir():
            paths += sorted(str(f) for f in q.rglob("*") if f.suffix in (".md", ".json") and f.is_file() and f.name != "README.md")
        elif q.is_file():
            paths.append(p)
        else:
            ap.error(f"no such file or folder: {p}")
    if not paths:
        ap.error("no .md or .json files to scan")
    bad = banned(paths)
    for name, phrase in bad:
        print(f"{name}: uses the official College Board wording {phrase!r}; write our own (\"Which choice "
              f"correctly completes the text?\" or \"Which transition fits best here?\"). This can't be reviewed away.")
    hits = scan(paths, deep=a.deep)
    ok = {r for r in reviewed() if not any(b in r[1] for b in BANNED)}
    new = [h for h in hits if (h[0], h[2]) not in ok]
    for name, kind, m in new:
        print(f"{name}: {kind} {m!r} also appears in backend/learning/content")
    if new or bad:
        print(f"{len(new)} possible copy(ies) in {len(paths)} file(s) ({len(hits) - len(new)} already reviewed); "
              f"rewrite them, or add a row with a reason to {REVIEWED.name}")
        return 1
    print(f"OK: {len(paths)} file(s), no unreviewed equation or 8-gram matches with backend/learning/content "
          f"({len(hits)} reviewed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
