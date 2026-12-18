"""Content feedback (CONTENT_PLAN section 8, "What the model gives back to content").

A weekly job (`manage.py knowledge_item_stats`) computes, per question, over the window's answers:
share correct, median time, blanks, how often each choice and each trap code is picked, and how strong
and weak students did on it. Questions that look wrong are flagged for review:

- `everyone_misses`: share correct under EVERYONE_MISSES_BELOW (below chance on a 4-choice item);
- `strong_miss_more`: students in the top third by their other answers get it right less often than the
  bottom third (each group at least MIN_GROUP students): the classic sign of a mis-keyed or ambiguous item;
- `wrong_choice_beats_key`: a wrong choice is picked more often than the key.

Per lesson: students who completed it and then answered questions on its skills; if they still score under
LESSON_WEAK_BELOW, the lesson is flagged `lesson_needs_work`.

Only each student's first answer to a question in the window counts (retries would inflate share correct).
Items need MIN_ANSWERS non-blank answers before any flag. Every run is stored as a `ContentReport` (the ops
console reads the latest); the newest KEEP_REPORTS runs are kept and older ones pruned. CSVs are written only
when the command is given `--out`: nothing is written to disk at runtime on Railway, and the DB has it all.

Memory: answers are read as plain values (`values()`, streamed in chunks) and Questions are loaded once per id,
so 100k answers hold small tuples, not 100k model instances with their joined rows.
"""
import csv
import statistics
from collections import Counter, defaultdict, namedtuple
from datetime import timedelta
from pathlib import Path

from django.utils import timezone

from . import content

WINDOW_DAYS = 7
MIN_ANSWERS = 20
MIN_GROUP = 5  # students per strong/weak group
MIN_REST = 5  # a student's other answers needed to place them in a group
EVERYONE_MISSES_BELOW = 0.2
LESSON_MIN_STUDENTS = 5
LESSON_MIN_ANSWERS = 20
LESSON_WEAK_BELOW = 0.5
KEEP_REPORTS = 12  # ContentReport runs kept; older ones are pruned after each run
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")  # cells a spreadsheet would run as formulas

ITEM_COLUMNS = ["question_slug", "question_id", "skill_id", "test", "difficulty", "answers", "correct",
                "share_correct", "blanks", "median_seconds", "est_seconds", "key", "choice_counts",
                "top_wrong_choice", "top_wrong_share", "trap_picks", "strong_n", "strong_share", "weak_n",
                "weak_share", "flags"]
LESSON_COLUMNS = ["lesson_slug", "title", "skill_ids", "completers", "answers_after", "share_correct_after", "flags"]


def _blank(a):
    return a.blank


def _share(right, n):
    return round(right / n, 3) if n else None


# One answer, as the stats need it. `blank` is computed in SQL so the text and response never leave the DB.
Row = namedtuple("Row", "user_id question_id question choice correct time_ms created_at blank")


def _first_answers(start, end):
    """Each student's first answer to each question in [start, end), as Rows sharing one Question per id."""
    from django.db.models import BooleanField, Case, Q, Value, When

    from learning.models import Answer, Question

    # No choice, no text, and a response that is missing or empty: SQL NULL, or JSON null, {}, [], "", 0 or false.
    empty = (Q(response__isnull=True) | Q(response=None) | Q(response={}) | Q(response=[])
             | Q(response="") | Q(response=0) | Q(response=False))
    blank = Q(choice__isnull=True) & Q(text="") & empty
    rows = (Answer.objects.filter(created_at__gte=start, created_at__lt=end)
            .annotate(is_blank=Case(When(blank, then=Value(True)), default=Value(False), output_field=BooleanField()))
            .order_by("created_at", "id")
            .values_list("user_id", "question_id", "choice", "correct", "time_ms", "created_at", "is_blank"))
    seen, firsts = set(), []
    for user_id, qid, choice, correct, time_ms, created_at, is_blank in rows.iterator(chunk_size=2000):
        if (user_id, qid) in seen:
            continue
        seen.add((user_id, qid))
        firsts.append((user_id, qid, choice, correct, time_ms, created_at, is_blank))
    questions = {}
    ids = sorted({r[1] for r in firsts})
    for i in range(0, len(ids), 1000):
        for q in (Question.objects.filter(id__in=ids[i:i + 1000])
                  .select_related("skill__domain__section", "form_section__form", "diagnostic_module__diagnostic")):
            questions[q.id] = q
    return [Row(u, qid, questions[qid], c, ok, t, at, b) for u, qid, c, ok, t, at, b in firsts]


def item_stats(answers):
    """[row dict] per question answered in the window, flagged first."""
    by_q = defaultdict(list)
    totals = Counter()  # user -> non-blank answers
    rights = Counter()
    for a in answers:
        by_q[a.question_id].append(a)
        if not _blank(a):
            totals[a.user_id] += 1
            rights[a.user_id] += bool(a.correct)
    rows = []
    for qid, rows_q in by_q.items():
        q = rows_q[0].question
        tags = content.question_tags(q)
        given = [a for a in rows_q if not _blank(a)]
        n, right = len(given), sum(bool(a.correct) for a in given)
        times = [a.time_ms / 1000 for a in given if a.time_ms]
        choices = Counter(a.choice for a in given if a.choice is not None)
        wrong = {c: k for c, k in choices.items() if c != q.answer}
        top_wrong = max(wrong.items(), key=lambda kv: (kv[1], -kv[0]), default=(None, 0))
        traps = Counter()
        for a in given:
            code = (tags.trap_codes or {}).get(str(a.choice)) if tags and not a.correct else None
            if code:
                traps[code] += 1
        # Strong vs weak: each student's share correct on their *other* answers in the window.
        placed = []
        for a in given:
            rest_n = totals[a.user_id] - 1
            if rest_n >= MIN_REST:
                placed.append(((rights[a.user_id] - bool(a.correct)) / rest_n, bool(a.correct)))
        placed.sort(key=lambda t: t[0])
        third = len(placed) // 3
        weak, strong = placed[:third], placed[len(placed) - third:] if third else []
        strong_share = _share(sum(c for _, c in strong), len(strong))
        weak_share = _share(sum(c for _, c in weak), len(weak))
        mcq = q.kind == "mcq" and bool(q.choices)
        flags = []
        if n >= MIN_ANSWERS:
            if right / n < EVERYONE_MISSES_BELOW:
                flags.append("everyone_misses")
            if len(strong) >= MIN_GROUP and len(weak) >= MIN_GROUP and strong_share < weak_share:
                flags.append("strong_miss_more")
            if mcq and top_wrong[1] > choices.get(q.answer, 0):
                flags.append("wrong_choice_beats_key")
        test = content.question_exam(q)
        info = content.skill(tags.primary) if tags else None
        rows.append({
            "question_slug": q.slug, "question_id": q.id, "skill_id": tags.primary if tags else "",
            "test": test or "", "difficulty": q.difficulty, "answers": n, "correct": right,
            "share_correct": _share(right, n), "blanks": len(rows_q) - n,
            "median_seconds": round(statistics.median(times), 1) if times else None,
            "est_seconds": content.est_seconds(tags, test, info.section_on(test) if info and test else None),
            "key": q.answer if mcq else None,
            "choice_counts": ";".join(f"{c}:{k}" for c, k in sorted(choices.items())) if mcq else "",
            "top_wrong_choice": top_wrong[0] if mcq else None,
            "top_wrong_share": _share(top_wrong[1], n) if mcq else None,
            "trap_picks": ";".join(f"{c}:{k}" for c, k in traps.most_common()),
            "strong_n": len(strong), "strong_share": strong_share, "weak_n": len(weak), "weak_share": weak_share,
            "flags": ";".join(flags),
        })
    rows.sort(key=lambda r: (not r["flags"], -r["answers"], r["question_slug"]))
    return rows


def _lesson_codes(lesson, legacy_to_code):
    codes = {code for code, info in content.skills().items() if info.lesson_slug == lesson.slug}
    for s in lesson.skills.all():
        if getattr(s, "code", None):
            codes.add(s.code)
        codes.update(legacy_to_code.get(s.slug, ()))
    return codes


def lesson_stats(answers):
    """[row dict] per lesson with completers who answered its skills afterwards, flagged first."""
    from learning.models import Lesson, LessonProgress

    legacy_to_code = defaultdict(set)
    for code in content.skills():
        for slug in content.legacy_skills(code):
            legacy_to_code[slug].add(code)
    done = defaultdict(dict)  # lesson id -> {user: completed_at}
    for lp in LessonProgress.objects.filter(completed_at__isnull=False).values("lesson_id", "user_id", "completed_at"):
        done[lp["lesson_id"]][lp["user_id"]] = lp["completed_at"]
    by_user_code = defaultdict(list)  # (user, code) -> [(created_at, correct)]
    for a in answers:
        if _blank(a):
            continue
        tags = content.question_tags(a.question)
        if tags:
            by_user_code[(a.user_id, tags.primary)].append((a.created_at, bool(a.correct)))
    rows = []
    for lesson in Lesson.objects.filter(id__in=list(done)).prefetch_related("skills"):
        codes = _lesson_codes(lesson, legacy_to_code)
        n = right = 0
        students = set()
        for user, finished in done[lesson.id].items():
            for code in codes:
                after = [c for t, c in by_user_code.get((user, code), []) if t >= finished]
                if after:
                    students.add(user)
                    n += len(after)
                    right += sum(after)
        if not students:
            continue
        flag = (len(students) >= LESSON_MIN_STUDENTS and n >= LESSON_MIN_ANSWERS and right / n < LESSON_WEAK_BELOW)
        rows.append({"lesson_slug": lesson.slug, "title": lesson.title, "skill_ids": ";".join(sorted(codes)),
                     "completers": len(students), "answers_after": n, "share_correct_after": _share(right, n),
                     "flags": "lesson_needs_work" if flag else ""})
    rows.sort(key=lambda r: (not r["flags"], -r["answers_after"], r["lesson_slug"]))
    return rows


def write_csv(rows, columns, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in rows:
            w.writerow({k: csv_cell(r.get(k)) for k in columns})


def csv_cell(value):
    """A CSV cell that a spreadsheet won't run as a formula: text starting with = + - @ gets a leading '."""
    if value is None:
        return ""
    if isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
        return "'" + value
    return value


def run(days=WINDOW_DAYS, now=None, out_dir=None):
    """Compute the week's stats, store a ContentReport (pruning to the newest KEEP_REPORTS), and write the CSVs
    into `out_dir` only if given."""
    from .models import ContentReport

    end = now or timezone.now()
    start = end - timedelta(days=days)
    answers = _first_answers(start, end)
    items, lessons = item_stats(answers), lesson_stats(answers)
    report = ContentReport.objects.create(
        window_start=start, window_end=end, items=items, lessons=lessons,
        flagged_items=sum(1 for r in items if r["flags"]), flagged_lessons=sum(1 for r in lessons if r["flags"]))
    old = list(ContentReport.objects.order_by("-created_at", "-id").values_list("id", flat=True)[KEEP_REPORTS:])
    ContentReport.objects.filter(id__in=old).delete()
    if out_dir:
        write_csv(items, ITEM_COLUMNS, Path(out_dir) / "item-stats.csv")
        write_csv(lessons, LESSON_COLUMNS, Path(out_dir) / "lesson-stats.csv")
    return report
