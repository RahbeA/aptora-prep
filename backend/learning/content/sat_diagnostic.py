"""Load the official SAT diagnostic (SAT-DX1) and retire the old 16-question catalog diagnostic.

Layout:
    learning/content/sat/diagnostic/sat_diagnostic_dx1.json

Each item keeps its own short text in Question.passage (the SAT runner shows one text per question):
paired texts become "Text 1" / "Text 2" blocks and student notes become "•" lines.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from django.db import transaction

from learning.models import (
    Answer,
    DiagnosticForm,
    DiagnosticModule,
    Difficulty,
    Exam,
    Question,
    Section,
    Skill,
    TrapCode,
)

DIAGNOSTIC_JSON = Path(__file__).resolve().parent / "sat" / "diagnostic" / "sat_diagnostic_dx1.json"
SECTION_SLUG = {"reading_writing": "sat-rw", "math": "sat-math"}
DIFFICULTY_MAP = {1: Difficulty.EASY, 2: Difficulty.MEDIUM, 3: Difficulty.HARD}

# Content skill codes → catalog Skill slugs.
SKILL_MAP = {
    "craft.words_in_context": "sat-words-in-context",
    "craft.text_structure": "sat-text-structure-purpose",
    "craft.cross_text": "sat-cross-text",
    "info.central_ideas": "sat-central-ideas",
    "info.inferences": "sat-inferences",
    "info.textual_evidence": "sat-command-of-evidence",
    "info.quantitative_evidence": "sat-quant-evidence",
    "conv.boundaries": "sat-boundaries",
    "conv.form_structure": "sat-form-structure-sense",
    "expr.transitions": "sat-transitions",
    "expr.rhetorical_synthesis": "sat-rhetorical-synthesis",
    "lin.one_var": "sat-linear-equations",
    "lin.two_var": "sat-linear-two-var",
    "lin.functions": "sat-linear-functions",
    "lin.systems": "sat-systems",
    "lin.inequalities": "sat-linear-inequalities",
    "adv.equivalent_expressions": "sat-equivalent-expressions",
    "adv.nonlinear_equations": "sat-quadratics",
    "adv.nonlinear_functions": "sat-nonlinear-functions",
    "data.ratios_rates": "sat-ratios-rates",
    "data.percentages": "sat-percentages",
    "data.one_var_data": "sat-one-var-data",
    "data.two_var_data": "sat-two-var-data",
    "data.probability": "sat-probability",
    "data.inference": "sat-inference",
    "data.evaluating_claims": "sat-stat-claims",
    "geom.area_volume": "sat-area-volume",
    "geom.lines_angles_triangles": "sat-lines-angles",
    "geom.right_triangles": "sat-right-triangles",
    "geom.trigonometry": "sat-trigonometry",
    "geom.circles": "sat-circles",
}


def content_hash():
    return hashlib.sha256(DIAGNOSTIC_JSON.read_bytes() + json.dumps(SKILL_MAP, sort_keys=True).encode()).hexdigest()


def load_json():
    return json.loads(DIAGNOSTIC_JSON.read_text(encoding="utf-8"))


def passage_text(p):
    """One passage as the plain text the SAT runner's Prose component renders."""
    if not p:
        return ""
    if p.get("parts"):
        blocks = []
        for part in p["parts"]:
            blocks.append(part.get("label") or "")
            blocks.extend(part.get("paragraphs") or [])
        return "\n".join(b for b in blocks if b)
    if p.get("notes"):
        return "While researching a topic, a student has taken the following notes:\n" + "\n".join(
            f"• {n}" for n in p["notes"]
        )
    return "\n".join(p.get("paragraphs") or [])


def passage_table(p):
    t = (p or {}).get("table")
    if not t:
        return None
    return {"headers": t["headers"], "rows": t["rows"], **({"caption": t["caption"]} if t.get("caption") else {})}


def validate(data, skills_by_slug):
    errors = []
    traps = set(data.get("trap_codes") or {}) | set(TrapCode.objects.values_list("pk", flat=True))
    codes = {m["id"] for m in data.get("modules") or []}
    for step in data.get("flow") or []:
        rule = (data.get("routing") or {}).get(step)
        needed = [rule["hard"], rule["easy"], rule["after"]] if rule else [step]
        errors += [f"flow {step}: module {c} is missing" for c in needed if c not in codes]
    for m in data.get("modules") or []:
        if m.get("section") not in SECTION_SLUG:
            errors.append(f"{m.get('id')}: unknown section {m.get('section')!r}")
        passages = {p["id"]: p for p in m.get("passages") or []}
        nums = [it.get("num") for it in m.get("items") or []]
        if len(nums) != len(set(nums)):
            errors.append(f"{m['id']}: duplicate item numbers")
        for it in m.get("items") or []:
            iid = it.get("id")
            slug = SKILL_MAP.get(it.get("skill"))
            if not slug:
                errors.append(f"{iid}: unmapped skill {it.get('skill')!r}")
            elif slug not in skills_by_slug:
                errors.append(f"{iid}: catalog skill {slug} does not exist")
            if it.get("difficulty") not in DIFFICULTY_MAP:
                errors.append(f"{iid}: bad difficulty {it.get('difficulty')!r}")
            if it.get("passage") and it["passage"] not in passages:
                errors.append(f"{iid}: passage {it['passage']} is not in module {m['id']}")
            if it.get("type") == "spr":
                if not it.get("spr_answers"):
                    errors.append(f"{iid}: typed-answer item has no spr_answers")
                tags = (it.get("common_wrong") or {}).values()
            else:
                ch = it.get("choices") or []
                if len(ch) != 4 or not isinstance(it.get("answer"), int) or not 0 <= it["answer"] < 4:
                    errors.append(f"{iid}: needs 4 choices and an answer index")
                tags = (it.get("distractors") or {}).values()
            errors += [f"{iid}: unknown trap code {t}" for t in tags if t not in traps]
    return errors


def retire_catalog_diagnostic(stdout=None):
    """Remove the old catalog SAT diagnostic (sat-dx-* questions). Rows that students already answered
    are archived instead, so their answer history stays intact."""
    # Unfinished sittings of the old 16-question test can't continue; drop them so students start SAT-DX1.
    from learning.models import Attempt

    Attempt.objects.filter(kind=Attempt.Kind.DIAGNOSTIC, exam=Exam.SAT, status=Attempt.Status.IN_PROGRESS,
                           current_module="", served_modules=[]).delete()
    old = Question.all_objects.filter(diagnostic=True, diagnostic_module__isnull=True, skill__domain__section__exam=Exam.SAT)
    answered = set(Answer.objects.filter(question__in=old).values_list("question_id", flat=True))
    from learning.publishing import archivable

    deleted = archivable(old.exclude(id__in=answered), stdout, verb="deleted")  # never one a published lesson uses
    n_deleted = deleted.count()
    deleted.delete()

    n_archived = archivable(old.filter(id__in=answered).exclude(archived=True), stdout).update(archived=True)
    if stdout and (n_deleted or n_archived):
        stdout.write(f"  old SAT diagnostic: {n_deleted} deleted, {n_archived} archived (already answered)")


def apply(data, digest, skills_by_slug, stdout=None):
    code = data["diagnostic"]
    routing = data.get("routing") or {}
    for trap, description in (data.get("trap_codes") or {}).items():
        TrapCode.objects.get_or_create(pk=trap, defaults={"description": description})
    DiagnosticForm.objects.filter(exam=Exam.SAT, is_active=True).exclude(code=code).update(is_active=False)
    form, _ = DiagnosticForm.objects.update_or_create(
        code=code,
        defaults={
            "exam": Exam.SAT,
            "version": data.get("version") or 1,
            "config": {
                "flow": data.get("flow", []),
                "routing": routing,
                "categories": data.get("categories", {}),
                "times": {"core": data.get("time_minutes_core")},
            },
            "content_hash": digest,
            "is_active": True,
        },
    )
    keep = set()
    for order, m in enumerate(data["modules"], start=1):
        stage = next((step for step, r in routing.items() if m["id"] in (r.get("hard"), r.get("easy"))), m["id"])
        module, _ = DiagnosticModule.objects.update_or_create(
            diagnostic=form,
            code=m["id"],
            defaults={
                "section": Section.objects.get(slug=SECTION_SLUG[m["section"]]),
                "stage": stage,
                "route": m.get("route") or "",
                "optional": False,
                "order": order,
                "time_minutes": m["time_minutes"],
                "target_seconds_per_item": m.get("target_seconds_per_item"),
                "directions": m.get("directions") or "",
            },
        )
        passages = {p["id"]: p for p in m.get("passages") or []}
        for it in m["items"]:
            spr = it.get("type") == "spr"
            source_id = f"{code}-{m['id']}-{it['num']}".lower()
            keep.add(source_id)
            p = passages.get(it.get("passage"))
            defaults = {
                "skill": skills_by_slug[SKILL_MAP[it["skill"]]],
                "slug": source_id,
                "difficulty": DIFFICULTY_MAP[it["difficulty"]],
                "passage": passage_text(p),
                "table": passage_table(p),
                "prompt": it["stem"],
                "stem": it["stem"],
                "choices": [] if spr else it["choices"],
                "answer": 0 if spr else it["answer"],
                "spr_answers": it["spr_answers"] if spr else None,
                "explanation": it.get("explanation") or "",
                # Wrong typed answers are tagged by the value; wrong choices by their index.
                "distractors": (it.get("common_wrong") if spr else it.get("distractors")) or {},
                "subskill_code": it["skill"],
                "reporting_category": it["skill"].split(".")[0],
                "tags": list(it.get("tags") or []),
                "origin": it["id"],
                "num": it["num"],
                "order": it["num"],
                "diagnostic": True,
                "diagnostic_module": module,
                "form_section": None,
                "form_passage": None,
                "archived": False,
            }
            obj = Question.all_objects.filter(source_id=source_id).first()
            if obj and obj.console_edited:
                if stdout:
                    stdout.write(f"  {source_id}: edited in the console, left unchanged")
                continue
            if obj is None:
                Question.all_objects.create(source_id=source_id, **defaults)
            else:
                for k, v in defaults.items():
                    setattr(obj, k, v)
                obj.save()
    stale = Question.all_objects.filter(diagnostic_module__diagnostic=form).exclude(source_id__in=keep)
    from learning.publishing import archivable

    archivable(stale.exclude(archived=True), stdout).update(archived=True)
    retire_catalog_diagnostic(stdout)
    return form


def import_diagnostic(dry_run=False, force=False, stdout=None):
    if not DIAGNOSTIC_JSON.exists():
        return {"errors": [f"missing {DIAGNOSTIC_JSON}"], "loaded": False, "skipped": False}
    data = load_json()
    skills_by_slug = {s.slug: s for s in Skill.objects.all()}
    errors = validate(data, skills_by_slug)
    if errors or dry_run:
        return {"errors": errors, "loaded": not errors, "skipped": False}
    digest = content_hash()
    existing = DiagnosticForm.objects.filter(code=data["diagnostic"]).first()
    if existing and existing.content_hash == digest and not force:
        # Still make sure the old catalog diagnostic is gone (load_content may have run since).
        retire_catalog_diagnostic(stdout)
        return {"errors": [], "loaded": False, "skipped": True}
    with transaction.atomic():
        apply(data, digest, skills_by_slug, stdout)
    return {"errors": [], "loaded": True, "skipped": False}
