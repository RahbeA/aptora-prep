"""Flag spec text that copies the repo's existing question content (practice forms, diagnostics, banks).

Two scans of every file under content/videos/specs/ (or the paths given, such as draft lesson JSON) against
backend/learning/content, leaving out Lane 5's own drafts in backend/learning/content/course_drafts:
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
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CORPUS = REPO / "backend/learning/content"
SPECS = REPO / "content/videos/specs"
DRAFTS = CORPUS / "course_drafts"  # our own new lessons: scanned, never the corpus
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
# short words that sit between math in a sentence ("x is 3", "f of x"); longer words split runs anyway
GLUE = re.compile(r"\b(?:is|of|to|at|by|or|if|an|as|in|on|be|so|it|we|do|no|up|and|the|for|its|are|has)\b")
UNICODE = {"\u2212": "-", "\u2013": "-", "\u00d7": "*", "\u00b7": "*", "\u2264": "<=", "\u2265": ">=",
           "\u2260": "!=", "\u221a": "sqrt", ABS: "abs", "[": "(", "]": ")"}


def norm_math(s):
    s = SUP_RUN.sub(lambda m: "^" + m.group(0).translate(SUPERSCRIPTS), s.lower())
    for a, b in UNICODE.items():
        s = s.replace(a, b)
    return re.sub(r"\s+", "", s)


def json_strings(o, skip=("trap_codes", "trap", "kind", "slug", "skill_id", "secondary_skill_ids", "test_format")):
    """The text a reader sees in a JSON file: string values only, no field names or trap-code maps."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in skip:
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
        if DRAFTS in f.parents:
            continue
        if f.suffix == ".json":
            try:
                parts.extend(json_strings(json.loads(f.read_text(encoding="utf-8")), skip=()))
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


def reviewed():
    if not REVIEWED.exists():
        return set()
    with open(REVIEWED, encoding="utf-8", newline="") as f:
        return {(r["file"], r["match"]) for r in csv.DictReader(f) if r.get("reason", "").strip()}


def scan(paths):
    """[(file name, kind, match)] for every equation or 8-gram shared with the corpus."""
    raw = corpus_text()
    c_math = corpus_math(raw)
    c_grams = grams(WORD.findall(norm_math_words(raw)))
    hits = []
    for p in paths:
        name = Path(p).name
        text = Path(p).read_text(encoding="utf-8")
        if name.endswith(".json"):
            text = "\n".join(json_strings(json.loads(text)))
        for e in sorted(equations(text)):
            if in_corpus(e, c_math):
                hits.append((name, "math", e))
        for g in sorted(grams(WORD.findall(norm_math_words(text))) & c_grams):
            if not set(g.split()) <= STOCK:
                hits.append((name, "8-gram", g))
    return hits


def norm_math_words(s):
    s = SUP_RUN.sub(lambda m: "^" + m.group(0).translate(SUPERSCRIPTS), s.lower())
    for a, b in UNICODE.items():
        s = s.replace(a, b)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args(argv)
    paths = []
    for p in a.paths or [str(SPECS)]:
        q = Path(p)
        if q.is_dir():
            paths += sorted(str(f) for f in q.rglob("*") if f.suffix in (".md", ".json") and f.is_file() and f.name != "README.md")
        elif q.is_file():
            paths.append(p)
        else:
            ap.error(f"no such file or folder: {p}")
    if not paths:
        ap.error("no .md or .json files to scan")
    hits = scan(paths)
    ok = reviewed()
    new = [h for h in hits if (h[0], h[2]) not in ok]
    for name, kind, m in new:
        print(f"{name}: {kind} {m!r} also appears in backend/learning/content")
    if new:
        print(f"{len(new)} possible copy(ies) in {len(paths)} file(s) ({len(hits) - len(new)} already reviewed); "
              f"rewrite them, or add a row with a reason to {REVIEWED.name}")
        return 1
    print(f"OK: {len(paths)} file(s), no unreviewed equation or 8-gram matches with backend/learning/content "
          f"({len(hits)} reviewed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
