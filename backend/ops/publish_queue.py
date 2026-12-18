"""Publish queue: Rahbe approves course-map drafts one unit at a time.

Queue order (computed, never a hand-made list). Units that still have draft lessons (ACT Science never: it
isn't loaded), sorted by:
1. group: U90 whole-test strategy, then U99 Test Week, then each section's U00 strategy unit (the
   BOTH-MATH-U00 Desmos Playbook included), then every other unit;
2. the recommender's cold-start value (knowledge.recommender.cold_start_values: predicted ACT composite points
   if mastered, for a student with no data, with a weak hard prerequisite carrying its dependent's value), best
   skill in the unit, highest first;
3. how many skills depend on the unit's skills through hard prerequisites (prerequisites first);
4. the course map's priority (work order), then the unit ID.
Without an ACT reference form, step 2 is a tie and steps 3-4 decide.

Solver work comes from learning/content/course_drafts/<unit_id>/solutions/<skill_id>.json (Lane 5), matched
by question slug. A unit can't be published while any of its draft questions is missing solver work, has a
disagreement no reviewer has resolved, or has a stored key that no longer matches the question.

Publishing only flips status (through learning.publishing.set_lesson_status, lesson by lesson, in one
transaction): it never rewrites content and never sets or clears `console_edited`, so console edits survive and
load_content keeps skipping those rows.
"""
import hashlib
import json
import math
import random
from fractions import Fraction
from pathlib import Path

from django.db import transaction
from rest_framework.response import Response

from learning.course_drafts import DRAFTS_DIR, EXCLUDED_UNIT_PREFIXES
from learning.models import ContentStatus, Domain, FlashDeck, Lesson, Question
from learning.publishing import _decks, set_lesson_status, unpublishable

from .audit import record
from .core import OpsView, OwnerView, need_reason

PUBLISHED, DRAFT = ContentStatus.PUBLISHED, ContentStatus.DRAFT
SOLUTIONS_ROOT = DRAFTS_DIR  # tests point this at a temporary folder
SAMPLE_SHARE = 0.10
GROUPS = {"U90": 0, "U99": 1, "U00": 2}
RULE = ("U90 whole-test strategy, then U99 Test Week, then each section's U00 strategy unit (Desmos Playbook "
        "included), then every other unit by the recommender's cold-start value (predicted ACT points for a new "
        "student, prerequisites carrying their dependents' value), then prerequisite depth, then course-map priority.")


# ---------- Which units, in what order ----------


def _draft_lessons():
    qs = Lesson.all_objects.filter(status=DRAFT, archived=False, chapter__domain__code__isnull=False)
    for prefix in EXCLUDED_UNIT_PREFIXES:
        qs = qs.exclude(chapter__domain__code__startswith=prefix)
    return qs


def _group(code):
    return GROUPS.get(code.rsplit("-", 1)[-1], 3)


def _dependents():
    """{code: number of skills that need it, directly or not, through hard prerequisites}."""
    from knowledge import content

    needed_by = {}
    for code in content.skills():
        for p in content.hard_prerequisites(code):
            needed_by.setdefault(p, set()).add(code)
    out = {}
    for code in needed_by:
        seen, stack = set(), list(needed_by[code])
        while stack:
            c = stack.pop()
            if c not in seen:
                seen.add(c)
                stack += needed_by.get(c, ())
        out[code] = len(seen)
    return out


def ordered_units():
    """[(Domain, sort facts)] for every unit with a draft lesson, in publish order."""
    from knowledge.recommender import cold_start_values

    units = list(Domain.objects.filter(id__in=_draft_lessons().values("chapter__domain_id")))
    basis, values = cold_start_values("ACT")
    deps = _dependents()
    skills = {}
    # The unit's skills still waiting: those its draft lessons teach.
    for dom, code, priority in _draft_lessons().filter(skills__code__isnull=False).values_list(
            "chapter__domain_id", "skills__code", "skills__priority"):
        skills.setdefault(dom, []).append({"code": code, "priority": priority})
    rows = []
    for u in units:
        codes = skills.get(u.id, [])
        points = max((values.get(s["code"], 0.0) for s in codes), default=0.0) if basis == "predicted_points" else 0.0
        facts = {"group": _group(u.code), "points": round(points, 3),
                 "dependents": max((deps.get(s["code"], 0) for s in codes), default=0),
                 "priority": min((s["priority"] for s in codes if s["priority"] is not None), default=None)}
        rows.append((u, facts))
    rows.sort(key=lambda r: (r[1]["group"], -r[1]["points"], -r[1]["dependents"],
                             r[1]["priority"] if r[1]["priority"] is not None else 10**6, r[0].code))
    return rows, basis


# ---------- Solver work ----------


def _norm(v):
    return " ".join(str(v).split()).lower()


def key_matches(q, value):
    """Does a solutions file's stored `key` still match the question's current key? None = can't tell.
    Lane 5 stores the lesson's own form (mcq: the choice index; spr: the spr_answers list; other kinds: the key
    object); a letter, a digit string or the choice text are also read for mcq."""
    if value is None or value == "":
        return None
    if q.kind == Question.Kind.MCQ:
        choices = [_norm(c) for c in q.choices or []]
        if isinstance(value, bool):
            return None
        if isinstance(value, int):
            return value == q.answer
        v = str(value).strip()
        if len(v) == 1 and v.upper() in "ABCD":
            return "ABCD".index(v.upper()) == q.answer
        if v.isdigit():
            return int(v) == q.answer
        return (choices.index(_norm(v)) == q.answer) if _norm(v) in choices else None
    if q.kind == Question.Kind.SPR:
        accepted = {_norm(a) for a in q.spr_answers or []}
        if isinstance(value, list):
            return {_norm(a) for a in value} == accepted
        return _norm(value) in accepted
    strip = lambda d: {k: v for k, v in d.items() if k != "trap"} if isinstance(d, dict) else d  # noqa: E731
    return strip(value) == strip(q.key or {})


def _num(x):
    try:
        return Fraction(str(x).strip().replace(",", ""))
    except (ValueError, ZeroDivisionError):
        return None


def answer_matches(q, ans):
    """Is a solver's answer the question's key? Same rules as course_drafts/solutions_check.py (the highlight
    grader accepts any listed sentence; spr compares as numbers where it can). None = no answer to compare."""
    if ans is None or ans == "":
        return None
    if q.kind in (Question.Kind.MCQ, Question.Kind.SPR):
        if q.kind == Question.Kind.SPR and not isinstance(ans, list):
            n = _num(ans)
            if n is not None and any(_num(k) == n for k in q.spr_answers or []):
                return True
        return key_matches(q, ans)
    key = q.key or {}
    if not isinstance(ans, dict):
        return False
    try:
        if q.kind == Question.Kind.MATCH:
            return sorted(map(tuple, ans.get("pairs") or [])) == sorted(map(tuple, key["pairs"]))
        if q.kind == Question.Kind.ORDER:
            return list(ans.get("order") or []) == list(key["order"])
        if q.kind == Question.Kind.SPOT_MISTAKE:
            return ans.get("wrong_step") == key["wrong_step"]  # the fix is free text
        if q.kind == Question.Kind.HIGHLIGHT:
            picked = ans.get("sentences") or []
            return bool(picked) and all(i in key["sentences"] for i in picked)
        if q.kind == Question.Kind.TAP_FIX:
            return ans.get("segment") == key["segment"] and ans.get("option") == key["option"]
    except (KeyError, TypeError):
        return False
    return strip_trap(ans) == strip_trap(key)


def key_text(q):
    if q.kind == Question.Kind.MCQ:
        ch = q.choices or []
        return f"{'ABCD'[q.answer] if q.answer < 4 else q.answer}. {ch[q.answer] if q.answer < len(ch) else '?'}"
    if q.kind == Question.Kind.SPR:
        return " or ".join(str(a) for a in q.spr_answers or [])
    return json.dumps(strip_trap(q.key or {}), ensure_ascii=False)


def strip_trap(key):
    return {k: v for k, v in key.items() if k != "trap"} if isinstance(key, dict) else key


def load_solutions(unit_code):
    """({question slug: entry}, {skill_id: file name}) from the unit's solutions folder."""
    folder = Path(SOLUTIONS_ROOT) / unit_code / "solutions"
    entries, files = {}, {}
    if not folder.is_dir():
        return entries, files
    for path in sorted(folder.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            files[path.stem] = "unreadable"
            continue
        files[path.stem] = "ok"
        for e in data.get("questions") or []:
            if isinstance(e, dict) and e.get("slug"):
                entries[e["slug"]] = e
    return entries, files


PUBLISHABLE = ("ok", "resolved")


def _resolution(entry):
    """Lane 5's optional {"by", "note"}: a reviewer confirmed the key after the solvers disagreed."""
    r = entry.get("resolved")
    if isinstance(r, dict) and str(r.get("by") or "").strip() and str(r.get("note") or "").strip():
        return {"by": str(r["by"]).strip(), "note": str(r["note"]).strip()}
    return None


def solver_check(q, entry, file_state):
    """{state, problems, a, b, agree, notes, stored_key, resolved}. Publishing may go ahead on "ok" (both solvers
    agree with the key) and "resolved" (they disagreed, a reviewer confirmed the key); "missing", "disagree" and
    "key_changed" block."""
    problems = []
    if entry is None:
        problems.append("No solver entry for this question." if file_state == "ok" else
                        "Solutions file is missing." if file_state is None else "Solutions file isn't valid JSON.")
        return {"state": "missing", "problems": problems, "a": None, "b": None, "agree": None, "notes": "", "stored_key": None,
                "resolved": None, "warnings": []}
    out = {"a": entry.get("solver_a"), "b": entry.get("solver_b"), "agree": entry.get("agree"),
           "notes": str(entry.get("notes") or ""), "stored_key": entry.get("key"), "resolved": _resolution(entry)}
    state = "ok"
    for name, s in (("A", out["a"]), ("B", out["b"])):
        if not isinstance(s, dict) or s.get("answer") in (None, "") or not str(s.get("work") or "").strip():
            problems.append(f"Solver {name}'s answer or work is missing.")
            state = "missing"
    match = key_matches(q, out["stored_key"])
    if match is not True:  # a resolution is about the key as solved, so a changed key always blocks
        problems.append("The solved key no longer matches the question's key." if match is False
                        else "The solved key is missing or in a format this page can't read.")
        if state == "ok":
            state = "key_changed"
    if state == "ok" and out["agree"] is not True:
        if out["resolved"]:
            state = "resolved"
        else:
            problems.append("The solvers disagree (agree isn't true) and no reviewer has resolved it.")
            state = "disagree"
    warnings = []
    for name, s in (("A", out["a"]), ("B", out["b"])):
        if isinstance(s, dict) and answer_matches(q, s.get("answer")) is False:
            warnings.append(f"Solver {name}'s answer doesn't match the key.")
    return {**out, "state": state, "problems": problems, "warnings": warnings}


# ---------- Unit payload ----------


def _lines(value, prefix=""):
    if isinstance(value, str):
        return [prefix + value] if value.strip() else []
    if isinstance(value, (int, float, bool)):
        return [f"{prefix}{value}"]
    out = []
    if isinstance(value, list):
        for v in value:
            out += _lines(v, prefix)
    elif isinstance(value, dict):
        for k, v in value.items():
            out += _lines(v, f"{prefix}{k}: " if not isinstance(v, (dict, list)) else f"{prefix}{k} › ")
    return out


def step_text(step):
    """A lesson step as readable text: its kind, label, title and every other field as lines."""
    if not isinstance(step, dict):
        return {"kind": "?", "label": "", "title": "", "fields": [{"name": "raw", "lines": _lines(step)}]}
    fields = [{"name": k, "lines": _lines(v)} for k, v in step.items() if k not in ("kind", "label", "title")]
    return {"kind": step.get("kind", ""), "label": str(step.get("label") or ""), "title": str(step.get("title") or ""),
            "fields": [f for f in fields if f["lines"]]}


def _question(q, entry, file_state):
    return {"slug": q.slug, "kind": q.kind, "difficulty": q.difficulty, "skill": q.skill.code or q.skill.slug,
            "status": q.status, "console_edited": q.console_edited, "passage": q.passage, "prompt": q.prompt,
            "table": q.table, "choices": list(q.choices or []), "answer": q.answer, "spr_answers": q.spr_answers,
            "data": q.data or None, "key": strip_trap(q.key) or None, "key_text": key_text(q), "explanation": q.explanation,
            "feedback": q.choice_feedback or {}, "trap_codes": q.distractors or (q.key or {}).get("trap") or {},
            "solver": solver_check(q, entry, file_state)}


def _lessons(unit):
    return list(Lesson.all_objects.filter(chapter__domain=unit, archived=False).select_related("chapter").prefetch_related("skills__domain")
                .order_by("chapter__order", "chapter__slug", "order", "slug"))


def sample_for(unit_code, question_slugs, lesson_slugs):
    """A stable random sample per unit: 10% of the questions (at least 1) and one whole lesson."""
    rng = random.Random(f"publish-queue:{unit_code}")
    qs, ls = sorted(question_slugs), sorted(lesson_slugs)
    n = max(1, math.ceil(SAMPLE_SHARE * len(qs))) if qs else 0
    return {"questions": sorted(rng.sample(qs, n)) if qs else [], "lesson": rng.choice(ls) if ls else None,
            "percent": round(SAMPLE_SHARE * 100)}


def content_hash(lessons, raw_steps):
    """A fingerprint of everything the unit page shows (lessons, steps, cards, questions, keys, solver work), so a
    publish confirmed on a page that's out of date is refused."""
    blob = json.dumps({"lessons": lessons, "steps": raw_steps}, sort_keys=True, default=str, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def unit_payload(unit):
    entries, files = load_solutions(unit.code)
    lessons, blockers, raw = [], [], []
    draft_q, draft_l = 0, 0
    for lesson in _lessons(unit):
        codes = sorted(s.code or s.slug for s in lesson.skills.all())
        first = lesson.chapter.slug.upper()  # the loader names the chapter after the lesson's first skill (its file name)
        file_state = files.get(first)
        qs = list(Question.all_objects.filter(skill__in=lesson.skills.all(), archived=False).select_related("skill")
                  .order_by("order", "slug"))
        is_draft = lesson.status == DRAFT
        questions = [_question(q, entries.get(q.slug), file_state) for q in qs]
        problems = unpublishable(lesson) if is_draft else []
        if is_draft:  # shown before the owner confirms; _apply re-checks after the change as a safety net
            problems += [f"Skill {s.code or s.slug} belongs to another unit ({s.domain.code or s.domain.slug})."
                         for s in lesson.skills.all() if s.domain_id != unit.id]
        if is_draft:
            draft_l += 1
            blockers += [f"{lesson.title}: {p}" for p in problems]
            for item in questions:
                if item["status"] == DRAFT:
                    draft_q += 1
                    if item["solver"]["state"] not in PUBLISHABLE:
                        blockers.append(f"{item['slug']}: {' '.join(item['solver']['problems'])}")
        raw.append(lesson.steps)
        cards = [{"front": c.front, "back": c.back, "example": c.example}
                 for d in FlashDeck.all_objects.filter(slug__in=_decks(lesson)).order_by("order", "slug")
                 for c in d.cards.order_by("order", "key")]
        lessons.append({"slug": lesson.slug, "title": lesson.title, "minutes": lesson.minutes, "status": lesson.status,
                        "console_edited": lesson.console_edited, "skills": codes,
                        "solutions_file": {"path": f"{unit.code}/solutions/{first}.json", "state": file_state or "missing"},
                        "problems": problems, "steps": [step_text(s) for s in lesson.steps or []],
                        "flashcards": cards, "questions": questions})
    drafts = [l for l in lessons if l["status"] == DRAFT]
    sample = sample_for(unit.code, [q["slug"] for l in drafts for q in l["questions"] if q["status"] == DRAFT],
                        [l["slug"] for l in drafts])
    return {"unit": {"code": unit.code, "name": unit.name, "test": unit.test, "section": unit.section_code,
                     "strategy": unit.is_strategy, "whole_test": unit.is_whole_test},
            "counts": {"lessons": draft_l, "questions": draft_q,
                       "published_lessons": sum(1 for l in lessons if l["status"] == PUBLISHED)},
            "sample": sample, "lessons": lessons, "blockers": blockers, "content_hash": content_hash(lessons, raw),
            "can_publish": draft_l > 0 and not blockers,
            "can_unpublish": any(l["status"] == PUBLISHED for l in lessons)}


def _summary(unit, facts):
    p = unit_payload(unit)
    states = [q["solver"]["state"] for l in p["lessons"] if l["status"] == DRAFT for q in l["questions"] if q["status"] == DRAFT]
    return {"code": unit.code, "name": unit.name, "test": unit.test, "section": unit.section_code, **facts,
            "lessons": p["counts"]["lessons"], "questions": p["counts"]["questions"],
            "solver": {"ok": states.count("ok"), "resolved": states.count("resolved"), "missing": states.count("missing"), "disagree": states.count("disagree"),
                       "key_changed": states.count("key_changed"), "total": len(states)},
            "blockers": len(p["blockers"]), "ready": p["can_publish"]}


def queue_payload():
    rows, basis = ordered_units()
    units = [_summary(u, facts) for u, facts in rows]
    return {"rule": RULE, "basis": basis, "current": units[0] if units else None, "upcoming": units[1:]}


def _unit(code):
    if not code or code.startswith(EXCLUDED_UNIT_PREFIXES):
        return None
    return Domain.objects.filter(code=code).first()


# ---------- Views ----------


class QueueView(OpsView):
    def get(self, request):
        return Response(queue_payload())


class UnitView(OpsView):
    def get(self, request, unit):
        u = _unit(unit)
        return Response(unit_payload(u)) if u else Response({"detail": "Unit not found."}, status=404)


class UnitActionView(OwnerView):
    """Publish or unpublish a whole unit (owner only): typed unit ID, a reason, the counts and content hash the
    page showed."""

    throttle_scope = "ops_publish"

    def post(self, request, unit, action):
        if action not in ("publish", "unpublish"):
            return Response({"detail": "Unknown action."}, status=404)
        u = _unit(unit)
        if not u:
            return Response({"detail": "Unit not found."}, status=404)
        if str(request.data.get("confirm") or "").strip().upper() != u.code:
            return Response({"confirm": [f"Type {u.code} to confirm."]}, status=400)
        reason, err = need_reason(request)
        if err:
            return err
        try:
            with transaction.atomic():
                Domain.objects.select_for_update().filter(pk=u.pk).order_by().first()  # one publish per unit at a time
                result = _publish(u, request) if action == "publish" else _unpublish(u)
                if result["lessons"]:
                    record(request, f"content.unit_{action}ed", "unit", u.code, u.name, reason,
                           before={"status": DRAFT if action == "publish" else PUBLISHED},
                           after={"status": PUBLISHED if action == "publish" else DRAFT, "lessons": result["lessons"],
                                  "questions": len(result["questions"]), "decks": result["decks"]})
        except Conflict as e:
            return Response({"detail": str(e)}, status=409)
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        return Response({**unit_payload(u), "changed": {"lessons": len(result["lessons"]), "questions": len(result["questions"]),
                                                        "decks": len(result["decks"])}})


class Conflict(Exception):
    pass


def _apply(unit, lessons, status):
    out = {"lessons": [], "questions": [], "decks": []}
    for lesson in lessons:
        changed = set_lesson_status(lesson, status)
        out["lessons"].append(lesson.slug)
        out["questions"] += changed["questions"]
        out["decks"] += changed["decks"]
    if Question.all_objects.filter(slug__in=out["questions"]).exclude(skill__domain=unit).exists():
        raise ValueError("That would change questions in another unit, so nothing was changed.")
    return out


def _publish(unit, request):
    p = unit_payload(unit)
    if p["counts"]["lessons"] == 0:
        return {"lessons": [], "questions": [], "decks": []}  # already published: nothing to do
    expected = request.data.get("lessons"), request.data.get("questions")
    if expected != (p["counts"]["lessons"], p["counts"]["questions"]) or request.data.get("content_hash") != p["content_hash"]:
        raise Conflict("This unit changed since the page loaded. Reload and check it again.")
    if p["blockers"]:
        raise ValueError("Can't publish yet: " + " ".join(p["blockers"][:5]))
    return _apply(unit, Lesson.all_objects.filter(chapter__domain=unit, status=DRAFT, archived=False), PUBLISHED)


def _unpublish(unit):
    return _apply(unit, Lesson.all_objects.filter(chapter__domain=unit, status=PUBLISHED, archived=False), DRAFT)
