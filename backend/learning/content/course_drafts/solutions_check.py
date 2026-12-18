"""Check the two-solver work files in course_drafts/<unit_id>/solutions/<skill_id>.json.

Stdlib only:  python3 -I backend/learning/content/course_drafts/solutions_check.py

Each solutions file must parse, name a lesson that exists, and list exactly that lesson's
questions (same slugs, same order) with the lesson's current key:
  mcq -> `answer` (choice index), spr -> `spr_answers` (list), other kinds -> `key` (object).
`agree: true` is only allowed when both solvers' answers match the key (for highlight, every sentence
a solver picks must be one the key accepts). A disagreement needs notes.
A disagreement may carry an optional `resolved: {"by": ..., "note": ...}` once a reviewer has
adjudicated it (for example, the key is right and a solver slipped); `agree` stays false.
Prints a per-unit summary: questions, agreed, disagreed, resolved, and how many questions have identical
solver_a and solver_b work text (a sign the solves weren't independent; reported, not an error).
"""
import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = {"unit_id", "skill_id", "lesson_slug", "questions"}
QFIELDS = {"slug", "key", "solver_a", "solver_b", "agree", "notes"}
OPTIONAL = {"resolved"}


def lesson_key(q):
    kind = q.get("kind")
    if kind == "mcq":
        return q.get("answer")
    if kind == "spr":
        return q.get("spr_answers")
    return q.get("key")


def _num(x):
    try:
        return Fraction(str(x).strip().replace(",", ""))
    except (ValueError, ZeroDivisionError):
        return None


def matches(kind, ans, key):
    """True when a solver's answer is the same as the lesson key for this kind."""
    if kind == "mcq":
        return isinstance(ans, int) and not isinstance(ans, bool) and ans == key
    if kind == "spr":
        a = str(ans).strip()
        if a in key:
            return True
        n = _num(a)
        return n is not None and any(_num(k) == n for k in key)
    if not isinstance(ans, dict) or not isinstance(key, dict):
        return False
    try:
        if kind == "match":
            return sorted(map(tuple, ans.get("pairs") or [])) == sorted(map(tuple, key["pairs"]))
        if kind == "order":
            return list(ans.get("order") or []) == list(key["order"])
        if kind == "spot_mistake":
            return ans.get("wrong_step") == key["wrong_step"]
        if kind == "highlight":
            # The grader takes one tapped sentence and accepts any listed in the key.
            picked = ans.get("sentences") or []
            return bool(picked) and all(i in key["sentences"] for i in picked)
        if kind == "tap_fix":
            return ans.get("segment") == key["segment"] and ans.get("option") == key["option"]
    except (KeyError, TypeError):
        return False
    return ans == key


class Check:
    def __init__(self, root):
        self.root = Path(root)
        self.errors = []
        self.summary = {}

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def check_file(self, path):
        where = str(path.relative_to(self.root))
        unit = path.parent.parent.name
        try:
            sol = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as e:
            self.err(where, f"can't read: {e}")
            return
        if not isinstance(sol, dict) or set(sol) != TOP:
            self.err(where, f"top-level fields must be exactly {sorted(TOP)}")
            return
        skill = path.stem
        if sol["unit_id"] != unit or sol["skill_id"] != skill:
            self.err(where, "unit_id and skill_id must match the folder and file name")
        lesson_path = self.root / unit / f"{skill}.json"
        if not lesson_path.is_file():
            self.err(where, f"no lesson file {unit}/{skill}.json")
            return
        lesson = json.loads(lesson_path.read_text(encoding="utf-8"))
        if sol["lesson_slug"] != lesson.get("slug"):
            self.err(where, f"lesson_slug {sol['lesson_slug']!r} is not the lesson's slug {lesson.get('slug')!r}")
        lqs = lesson.get("questions") or []
        sqs = sol["questions"] if isinstance(sol["questions"], list) else []
        want = [q.get("slug") for q in lqs]
        have = [q.get("slug") if isinstance(q, dict) else None for q in sqs]
        if want != have:
            missing = sorted(set(want) - set(have))
            extra = sorted(set(have) - set(want), key=str)
            self.err(where, f"questions don't match the lesson (missing {missing}, extra {extra}, or out of order)")
        by_slug = {q.get("slug"): q for q in lqs}
        tally = self.summary.setdefault(unit, [0, 0, 0, 0, 0])
        for sq in sqs:
            if not isinstance(sq, dict):
                self.err(where, "every question entry must be an object")
                continue
            slug = sq.get("slug")
            qw = f"{where} {slug}"
            if not QFIELDS <= set(sq) <= QFIELDS | OPTIONAL:
                self.err(qw, f"fields must be {sorted(QFIELDS)}, plus optionally {sorted(OPTIONAL)}")
                continue
            lq = by_slug.get(slug)
            if lq is None:
                continue
            key = lesson_key(lq)
            if sq["key"] != key:
                self.err(qw, f"key {sq['key']!r} is not the lesson's current key {key!r}")
            for s in ("solver_a", "solver_b"):
                v = sq[s]
                if not isinstance(v, dict) or set(v) != {"answer", "work"}:
                    self.err(qw, f"{s} must be {{answer, work}}")
                elif not isinstance(v["work"], str) or not v["work"].strip():
                    self.err(qw, f"{s} has no work")
            if not isinstance(sq["agree"], bool) or not isinstance(sq["notes"], str):
                self.err(qw, "agree must be true or false and notes a string")
                continue
            tally[0] += 1
            wa, wb = (sq[s].get("work") if isinstance(sq[s], dict) else None for s in ("solver_a", "solver_b"))
            if isinstance(wa, str) and wa.strip() and " ".join(wa.split()) == " ".join(str(wb).split()):
                tally[3] += 1
            if sq["agree"]:
                tally[1] += 1
                ok = all(isinstance(sq[s], dict) and matches(lq.get("kind"), sq[s].get("answer"), key)
                         for s in ("solver_a", "solver_b"))
                if not ok:
                    self.err(qw, "agree is true but a solver's answer doesn't match the key")
            else:
                tally[2] += 1
                if not sq["notes"].strip():
                    self.err(qw, "a disagreement needs notes")
            if "resolved" in sq:
                r = sq["resolved"]
                if sq["agree"]:
                    self.err(qw, "resolved is only for disagreements (agree: false)")
                elif (not isinstance(r, dict) or set(r) != {"by", "note"}
                      or not all(isinstance(r[k], str) and r[k].strip() for k in ("by", "note"))):
                    self.err(qw, "resolved must be {by, note} with non-empty text")
                else:
                    tally[4] += 1

    def run(self):
        files = sorted(self.root.glob("*/solutions/*.json"))
        for path in files:
            self.check_file(path)
        return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(HERE))
    a = ap.parse_args(argv)
    c = Check(a.root)
    files = c.run()
    print(f"{'unit':<16}{'questions':>10}{'agreed':>8}{'disagreed':>11}{'resolved':>10}{'same work':>11}")
    for unit, (n, ok, bad, same, res) in sorted(c.summary.items()):
        print(f"{unit:<16}{n:>10}{ok:>8}{bad:>11}{res:>10}{same:>11}")
    if c.errors:
        print("\n".join(c.errors))
        print(f"{len(c.errors)} problem(s) in {len(files)} solutions file(s)")
        return 1
    total = [sum(v[i] for v in c.summary.values()) for i in range(5)]
    print(f"OK: {len(files)} solutions files, {total[0]} questions, {total[1]} agreed, {total[2]} disagreed, "
          f"{total[4]} resolved, {total[3]} with identical solver work")
    return 0


if __name__ == "__main__":
    sys.exit(main())
