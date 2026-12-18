"""Load the official ACT diagnostic (ACT-DX1).

Layout:
    learning/content/act/diagnostic/act_diagnostic_dx1.json
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from django.db import transaction

from learning.act_diagnostic_scoring import Diagnostic, category_of
from learning.content.act_forms import (
    DIFFICULTY_MAP,
    SKILL_MAP_PATH,
    seed_trap_codes,
    trap_catalog,
)
from learning.content.act_skill_map import CATEGORY_DOMAIN, DOMAIN_CHECK_EXEMPT, SKILL_MAP
from learning.models import (
    DiagnosticForm,
    DiagnosticModule,
    Exam,
    Passage,
    PracticeForm,
    Question,
    ScoreTable,
    Section,
    Skill,
)

DIAGNOSTIC_DIR = Path(__file__).resolve().parent / "act" / "diagnostic"
DIAGNOSTIC_JSON = DIAGNOSTIC_DIR / "act_diagnostic_dx1.json"
SECTION_SLUG = {
    "english": "act-english",
    "math": "act-math",
    "reading": "act-reading",
    "science": "act-science",
}
ITEM_COMPARE_FIELDS = (
    "stem", "prompt", "choices", "answer", "explanation", "boxed", "tags", "origin",
    "num", "table", "distractors", "subskill_code", "reporting_category", "difficulty",
)


def content_hash():
    h = hashlib.sha256()
    h.update(SKILL_MAP_PATH.read_bytes())
    h.update(DIAGNOSTIC_JSON.read_bytes())
    return h.hexdigest()


def load_json():
    return json.loads(DIAGNOSTIC_JSON.read_text(encoding="utf-8"))


def _source_id(dx_code, module_code, num):
    return f"{dx_code.lower()}-{module_code.lower()}-{num}"


def _passage_body(passage):
    if passage.get("parts"):
        return {"parts": passage["parts"]}
    return {"paragraphs": list(passage.get("paragraphs") or [])}


def _passage_table(passage):
    if "tables" in passage:
        return passage["tables"]
    return passage.get("table")


def _stage_for(code, routing):
    for step, rule in (routing or {}).items():
        if rule.get("hard") == code or rule.get("easy") == code:
            return step
    return code


def _ref_from_db():
    a01 = PracticeForm.objects.filter(code="A01").first()
    if a01 is None:
        return None, ["reference form A01 is not loaded"]
    sections = {}
    errors = []
    for fs in a01.form_sections.select_related("section"):
        key = fs.section.slug.split("-")[-1]
        table = ScoreTable.objects.filter(form_section=fs, is_active=True).first()
        if table is None:
            errors.append(f"A01 {key}: no active ScoreTable")
            continue
        qs = list(Question.objects.filter(form_section=fs, archived=False).order_by("num"))
        sections[key] = {
            "items": [(category_of(q.subskill_code), {"easy": 1, "medium": 2, "hard": 3}[q.difficulty]) for q in qs],
            "table": list(table.raw_to_scale),
        }
    return {"form": "A01", "sections": sections}, errors


def validate_diagnostic(data, skills_by_slug, trap_codes):
    errors = []
    for m in data.get("modules") or []:
        key = m.get("section")
        for it in m.get("items") or []:
            iid = it.get("id")
            skill_code = it.get("skill")
            if skill_code not in SKILL_MAP:
                errors.append(f"{iid}: unmapped skill code {skill_code!r}")
            else:
                slug, category = SKILL_MAP[skill_code]
                skill = skills_by_slug.get(slug)
                if skill is None:
                    errors.append(f"{iid}: catalog Skill {slug!r} does not exist")
                else:
                    expected_domain = CATEGORY_DOMAIN.get(category)
                    if (
                        expected_domain
                        and skill_code not in DOMAIN_CHECK_EXEMPT
                        and skill.domain.slug != expected_domain
                    ):
                        errors.append(
                            f"{iid}: skill {skill_code} maps to {slug} under {skill.domain.slug}, "
                            f"expected domain {expected_domain}"
                        )
            for tag in (it.get("distractors") or {}).values():
                if tag not in trap_codes:
                    errors.append(f"{iid}: unknown trap code {tag}")
        slug = SECTION_SLUG.get(key)
        if slug and not Section.objects.filter(slug=slug).exists():
            errors.append(f"{m.get('id')}: section {slug} is missing")

    ref, ref_errors = _ref_from_db()
    errors.extend(ref_errors)
    if ref:
        errors.extend(Diagnostic(data, ref).validate())
    return errors


def _item_defaults(item, skill, category, module, form_passage, source_id):
    stem = item.get("stem")
    return {
        "skill": skill,
        "difficulty": DIFFICULTY_MAP[item["difficulty"]],
        "prompt": stem or "",
        "choices": item["choices"],
        "answer": item["answer"],
        "explanation": item.get("explanation") or "",
        "table": item.get("table"),
        "form_section": None,
        "diagnostic_module": module,
        "form_passage": form_passage,
        "subskill_code": item["skill"],
        "reporting_category": category,
        "stem": stem,
        "boxed": bool(item.get("boxed")),
        "tags": list(item.get("tags") or []),
        "origin": item["id"],
        "num": item["num"],
        "order": item["num"],
        "distractors": item.get("distractors") or {},
        "archived": False,
        "diagnostic": True,
        "passage": "",
        "slug": source_id,
    }


def _snapshot(question):
    return {k: getattr(question, k) for k in ITEM_COMPARE_FIELDS}


def apply_diagnostic(data, digest, skills_by_slug, stdout=None):
    warnings = []
    code = data["diagnostic"]
    routing = data.get("routing") or {}
    config = {
        "flow": data.get("flow", []),
        "optional_modules": data.get("optional_modules", []),
        "routing": routing,
        "categories": data.get("categories", {}),
        "times": {
            "core": data.get("time_minutes_core"),
            "optional": data.get("time_minutes_optional"),
        },
    }
    DiagnosticForm.objects.filter(exam=Exam.ACT, is_active=True).exclude(code=code).update(is_active=False)
    form, _ = DiagnosticForm.objects.update_or_create(
        code=code,
        defaults={
            "exam": Exam.ACT,
            "version": data.get("version") or 1,
            "config": config,
            "content_hash": digest,
            "is_active": True,
        },
    )
    keep_source_ids = set()
    for order, m in enumerate(data["modules"], start=1):
        section = Section.objects.get(slug=SECTION_SLUG[m["section"]])
        module, _ = DiagnosticModule.objects.update_or_create(
            diagnostic=form,
            code=m["id"],
            defaults={
                "section": section,
                "stage": _stage_for(m["id"], routing),
                "route": m.get("route") or "",
                "optional": bool(m.get("optional")),
                "order": order,
                "time_minutes": m["time_minutes"],
                "target_seconds_per_item": m.get("target_seconds_per_item"),
                "directions": m.get("directions") or "",
            },
        )
        passage_rows = {}
        for position, passage in enumerate(m.get("passages") or [], start=1):
            row, _ = Passage.objects.update_or_create(
                diagnostic_module=module,
                ref=passage["id"],
                defaults={
                    "form_section": None,
                    "position": position,
                    "label": passage.get("label") or "",
                    "title": passage.get("title") or "",
                    "genre": passage.get("genre") or "",
                    "source": passage.get("source") or "",
                    "body": _passage_body(passage),
                    "table": _passage_table(passage),
                },
            )
            passage_rows[passage["id"]] = row
        for item in m["items"]:
            slug_cat = SKILL_MAP[item["skill"]]
            skill = skills_by_slug[slug_cat[0]]
            source_id = _source_id(code, m["id"], item["num"])
            keep_source_ids.add(source_id)
            form_passage = passage_rows.get(item.get("passage")) if item.get("passage") else None
            defaults = _item_defaults(item, skill, slug_cat[1], module, form_passage, source_id)
            obj = Question.all_objects.filter(source_id=source_id).first()
            if obj is None:
                Question.all_objects.create(source_id=source_id, **defaults)
                continue
            if obj.console_edited:
                seed = {k: defaults.get(k) for k in ITEM_COMPARE_FIELDS}
                if _snapshot(obj) != seed:
                    warnings.append(f"{source_id}: console_edited; seed content differs, left unchanged")
                continue
            for k, v in defaults.items():
                setattr(obj, k, v)
            obj.save()
    stale = Question.all_objects.filter(diagnostic_module__diagnostic=form).exclude(source_id__in=keep_source_ids)
    from learning.publishing import archivable

    for q in archivable(stale.filter(archived=False), stdout):
        if not q.archived:
            q.archived = True
            q.save(update_fields=["archived"])
            if stdout:
                stdout.write(f"  archived {q.source_id or q.slug}")
    return warnings


def import_diagnostic(dry_run=False, stdout=None):
    if not DIAGNOSTIC_JSON.exists():
        return {"errors": {"ACT-DX1": [f"missing {DIAGNOSTIC_JSON}"]}, "loaded": False, "skipped": False, "warnings": []}
    if not dry_run:
        seed_trap_codes()
    data = load_json()
    skills_by_slug = {s.slug: s for s in Skill.objects.select_related("domain")}
    errors = validate_diagnostic(data, skills_by_slug, trap_catalog())
    result = {"errors": {}, "loaded": False, "skipped": False, "warnings": []}
    if errors:
        result["errors"] = {data.get("diagnostic", "ACT-DX1"): errors}
        return result
    if dry_run:
        result["loaded"] = True
        return result
    digest = content_hash()
    existing = DiagnosticForm.objects.filter(code=data["diagnostic"]).first()
    if existing and existing.content_hash == digest:
        result["skipped"] = True
        if stdout:
            stdout.write(f"{data['diagnostic']} skipped (unchanged hash)")
        return result
    with transaction.atomic():
        warnings = apply_diagnostic(data, digest, skills_by_slug, stdout=stdout)
    result["loaded"] = True
    result["warnings"] = warnings
    if stdout:
        stdout.write(f"{data['diagnostic']} loaded")
        for w in warnings:
            stdout.write(f"  warning: {w}")
    return result
