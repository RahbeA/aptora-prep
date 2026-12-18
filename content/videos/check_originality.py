"""Flag spec text that copies the repo's existing question content (practice forms, diagnostics, banks).

Two scans of every file under content/videos/specs/ (or the paths given, such as draft lesson JSON) against
backend/learning/content, leaving out Lane 5's own drafts in backend/learning/content/course_drafts:
  1. Equations: each math expression with "=" (spaces and minus signs normalized) that also appears in the corpus.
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
EQ = re.compile(r"[0-9a-z()^*/+\-. ]*=[0-9a-z()^*/+\-. ]*", re.I)
WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")


def norm_math(s):
    s = s.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*")
    return re.sub(r"\s+", "", s.lower())


def corpus_text():
    """Every string in the content folder's JSON and Python files (unicode escapes decoded)."""
    parts = []
    for f in sorted(CORPUS.rglob("*")):
        if DRAFTS in f.parents:
            continue
        if f.suffix == ".json":
            try:
                parts.append(json.dumps(json.loads(f.read_text(encoding="utf-8")), ensure_ascii=False))
            except ValueError:
                parts.append(f.read_text(encoding="utf-8", errors="ignore"))
        elif f.suffix == ".py":
            parts.append(f.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(parts)


def grams(words):
    return {" ".join(words[i:i + N]) for i in range(len(words) - N + 1)}


def equations(text):
    out = set()
    for m in EQ.finditer(text):
        e = norm_math(m.group(0)).strip(".")
        # needs a variable and a number on some side, and some length, to mean anything
        # (runs of 3+ letters are words, not math)
        if (len(e) >= 7 and re.search(r"[a-z]", e) and re.search(r"\d", e) and e.count("=") == 1
                and not e.startswith("=") and not re.search(r"[a-z]{3,}", e)):
            out.add(e)
    return out


def reviewed():
    if not REVIEWED.exists():
        return set()
    with open(REVIEWED, encoding="utf-8", newline="") as f:
        return {(r["file"], r["match"]) for r in csv.DictReader(f) if r.get("reason", "").strip()}


def scan(paths):
    """[(file name, kind, match)] for every equation or 8-gram shared with the corpus."""
    raw = corpus_text()
    c_math = norm_math(raw)
    c_grams = grams(WORD.findall(norm_math_words(raw)))
    hits = []
    for p in paths:
        name = Path(p).name
        text = Path(p).read_text(encoding="utf-8")
        if name.endswith(".json"):
            text = "\n".join(json_strings(json.loads(text)))
        for e in sorted(equations(text)):
            if e in c_math:
                hits.append((name, "equation", e))
        for g in sorted(grams(WORD.findall(norm_math_words(text))) & c_grams):
            if not set(g.split()) <= STOCK:
                hits.append((name, "8-gram", g))
    return hits


def json_strings(o):
    """The text a student reads in a lesson file: string values only, no field names or trap-code maps."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in ("trap_codes", "trap", "kind", "slug", "skill_id", "secondary_skill_ids", "test_format"):
                yield from json_strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from json_strings(v)
    elif isinstance(o, str):
        yield o


def norm_math_words(s):
    return s.lower().replace("\u00b2", "^2").replace("\u00b3", "^3").replace("\u2212", "-")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    a = ap.parse_args(argv)
    paths = a.paths or sorted(str(p) for p in SPECS.glob("*.md"))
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
