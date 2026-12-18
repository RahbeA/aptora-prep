"""Load vendored ACT practice forms (A01–A20) into PracticeForm / Passage / Question / ScoreTable.

Layout (per form, source files from aptora-act tests/form-AXX):
    learning/content/act/A01/english.json
    learning/content/act/A01/math.json
    learning/content/act/A01/reading.json
    learning/content/act/A01/scoring.json
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from django.db import transaction

from learning.content.act_skill_map import CATEGORY_DOMAIN, DOMAIN_CHECK_EXEMPT, SKILL_MAP
from learning.models import (
    Difficulty,
    Exam,
    Passage,
    PracticeForm,
    PracticeFormSection,
    Question,
    ScoreTable,
    Section,
    Skill,
    TrapCode,
)

FORMS_DIR = Path(__file__).resolve().parent / "act"
SKILL_MAP_PATH = Path(__file__).resolve().parent / "act_skill_map.py"
DIAGNOSTIC_JSON = FORMS_DIR / "diagnostic" / "act_diagnostic_dx1.json"
SECTION_KEYS = ("english", "math", "reading")
SECTION_SLUG = {
    "english": "act-english",
    "math": "act-math",
    "reading": "act-reading",
}
DIFFICULTY_MAP = {1: Difficulty.EASY, 2: Difficulty.MEDIUM, 3: Difficulty.HARD}
MARKER_RE = re.compile(r"\{\{(\d+)(?:\|[^}]*)?\}\}")
ITEM_COMPARE_FIELDS = (
    "stem",
    "prompt",
    "choices",
    "answer",
    "explanation",
    "boxed",
    "tags",
    "origin",
    "num",
    "table",
    "distractors",
    "subskill_code",
    "reporting_category",
    "difficulty",
)


def trap_catalog():
    """Trap codes from the DB, or from the vendored diagnostic JSON if none are loaded yet."""
    codes = set(TrapCode.objects.values_list("pk", flat=True))
    if codes:
        return codes
    if DIAGNOSTIC_JSON.exists():
        return set(json.loads(DIAGNOSTIC_JSON.read_text(encoding="utf-8")).get("trap_codes", {}))
    return set()


def seed_trap_codes():
    if not DIAGNOSTIC_JSON.exists():
        return
    for code, description in json.loads(DIAGNOSTIC_JSON.read_text(encoding="utf-8")).get("trap_codes", {}).items():
        TrapCode.objects.update_or_create(pk=code, defaults={"description": description})


def list_form_codes():
    if not FORMS_DIR.is_dir():
        return []
    return sorted(p.name for p in FORMS_DIR.iterdir() if p.is_dir() and (p / "scoring.json").exists())


def form_dir(code):
    return FORMS_DIR / code


def form_content_hash(code):
    h = hashlib.sha256()
    h.update(SKILL_MAP_PATH.read_bytes())
    d = form_dir(code)
    for name in ("english.json", "math.json", "reading.json", "scoring.json"):
        h.update(name.encode())
        h.update((d / name).read_bytes())
    return h.hexdigest()


def _load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def parse_form(code):
    d = form_dir(code)
    scoring = _load_json(d / "scoring.json")
    sections = {}
    for key in SECTION_KEYS:
        sections[key] = _load_json(d / f"{key}.json")
    return {"code": code, "scoring": scoring, "sections": sections, "hash": form_content_hash(code)}


def _section_items(section_data):
    if section_data.get("items"):
        return list(section_data["items"])
    items = []
    for passage in section_data.get("passages") or []:
        for item in passage.get("items") or []:
            row = dict(item)
            row.setdefault("passage", passage.get("id"))
            items.append(row)
    return items


def _passage_body(passage):
    if passage.get("parts"):
        return {"parts": passage["parts"]}
    return {"paragraphs": list(passage.get("paragraphs") or [])}


def _collect_markers(text):
    return [int(n) for n in MARKER_RE.findall(text or "")]


def _passage_marker_nums(passage):
    nums = []
    if passage.get("parts"):
        for part in passage["parts"]:
            for para in part.get("paragraphs") or []:
                nums.extend(_collect_markers(para))
    for para in passage.get("paragraphs") or []:
        nums.extend(_collect_markers(para))
    return nums


def validate_form(parsed, skills_by_slug, trap_codes=None):
    """Return a list of error strings. Empty means the form is loadable."""
    errors = []
    code = parsed["code"]
    trap_codes = trap_codes if trap_codes is not None else trap_catalog()
    scoring = parsed["scoring"]
    if scoring.get("form") and scoring["form"] != code:
        errors.append(f"scoring.form is {scoring['form']!r}, expected {code}")

    for order, key in enumerate(SECTION_KEYS, start=1):
        section_data = parsed["sections"][key]
        score = (scoring.get("sections") or {}).get(key)
        if not score:
            errors.append(f"{key}: missing scoring.sections.{key}")
            continue
        max_raw = score.get("max_raw")
        items = _section_items(section_data)
        nums = [it.get("num") for it in items]
        if nums != list(range(1, len(items) + 1)):
            errors.append(f"{key}: item nums must run 1..N (got {nums[:5]}… n={len(items)})")
        if max_raw is not None and len(items) != max_raw:
            errors.append(f"{key}: item count {len(items)} != max_raw {max_raw}")

        rts = score.get("raw_to_scale")
        if not isinstance(rts, list):
            errors.append(f"{key}: raw_to_scale missing")
        else:
            if max_raw is not None and len(rts) != max_raw + 1:
                errors.append(f"{key}: raw_to_scale length {len(rts)} != max_raw+1 ({max_raw + 1})")
            prev = None
            for i, v in enumerate(rts):
                if not isinstance(v, int) or v < 1 or v > 36:
                    errors.append(f"{key}: raw_to_scale[{i}]={v} not in 1..36")
                if prev is not None and v < prev:
                    errors.append(f"{key}: raw_to_scale not non-decreasing at index {i} ({prev} -> {v})")
                prev = v if isinstance(v, int) else prev

        passages = {p["id"]: p for p in section_data.get("passages") or []}
        items_by_passage = defaultdict(list)
        for it in items:
            n = it.get("num")
            choices = it.get("choices") or []
            ans = it.get("answer")
            if not isinstance(ans, int) or ans < 0 or ans >= len(choices):
                errors.append(f"{key} #{n}: answer {ans} out of range for {len(choices)} choices")
            distractors = it.get("distractors") or {}
            if not isinstance(distractors, dict):
                errors.append(f"{key} #{n}: distractors must be a dict")
            else:
                for k in distractors:
                    try:
                        ki = int(k)
                    except (TypeError, ValueError):
                        errors.append(f"{key} #{n}: distractor key {k!r} is not an index")
                        continue
                    if ki == ans:
                        errors.append(f"{key} #{n}: distractor key {k} equals the correct answer")
                    tag = distractors[k]
                    if trap_codes is not None and tag not in trap_codes:
                        errors.append(f"{key} #{n}: unknown trap code {tag}")
            skill_code = it.get("skill")
            if skill_code not in SKILL_MAP:
                errors.append(f"{key} #{n}: unmapped skill code {skill_code!r}")
            else:
                slug, category = SKILL_MAP[skill_code]
                skill = skills_by_slug.get(slug)
                if skill is None:
                    errors.append(f"{key} #{n}: catalog Skill {slug!r} does not exist")
                else:
                    expected_domain = CATEGORY_DOMAIN.get(category)
                    if (
                        expected_domain
                        and skill_code not in DOMAIN_CHECK_EXEMPT
                        and skill.domain.slug != expected_domain
                    ):
                        errors.append(
                            f"{key} #{n}: skill {skill_code} maps to {slug} under {skill.domain.slug}, "
                            f"expected domain {expected_domain}"
                        )
            diff = it.get("difficulty")
            if diff not in DIFFICULTY_MAP:
                errors.append(f"{key} #{n}: difficulty {diff!r} is not 1/2/3")
            pref = it.get("passage")
            if pref:
                if pref not in passages:
                    errors.append(f"{key} #{n}: passage ref {pref!r} does not exist")
                items_by_passage[pref].append(n)

        if key == "english":
            for pref, passage in passages.items():
                item_nums = set(items_by_passage.get(pref) or [])
                for marker in _passage_marker_nums(passage):
                    if marker not in item_nums:
                        errors.append(f"{key} {pref}: marker {{{{{marker}}}}} has no item on that passage")

        if section_data.get("form") and section_data["form"] != code:
            errors.append(f"{key}: form field is {section_data['form']!r}, expected {code}")

    return errors


def _source_id(code, key, num):
    letter = {"english": "e", "math": "m", "reading": "r"}[key]
    return f"{code.lower()}-{letter}-{num:02d}"


def _item_payload(item, skill, category, form_section, form_passage):
    stem = item.get("stem")
    return {
        "skill": skill,
        "difficulty": DIFFICULTY_MAP[item["difficulty"]],
        "prompt": stem or "",
        "choices": item["choices"],
        "answer": item["answer"],
        "explanation": item.get("explanation") or "",
        "table": item.get("table"),
        "form_section": form_section,
        "form_passage": form_passage,
        "subskill_code": item["skill"],
        "reporting_category": category,
        "stem": stem,
        "boxed": bool(item.get("boxed")),
        "tags": list(item.get("tags") or []),
        "origin": item.get("origin") or "",
        "num": item["num"],
        "order": item["num"],
        "distractors": item.get("distractors") or {},
        "archived": False,
        "passage": "",
    }


def _snapshot(question):
    return {
        "stem": question.stem,
        "prompt": question.prompt,
        "choices": question.choices,
        "answer": question.answer,
        "explanation": question.explanation,
        "boxed": question.boxed,
        "tags": question.tags,
        "origin": question.origin,
        "num": question.num,
        "table": question.table,
        "distractors": question.distractors,
        "subskill_code": question.subskill_code,
        "reporting_category": question.reporting_category,
        "difficulty": question.difficulty,
    }


def _seed_snapshot(defaults):
    return {k: defaults.get(k) for k in ITEM_COMPARE_FIELDS}


def apply_form(parsed, skills_by_slug, stdout=None):
    """Write one form. Caller wraps in a transaction. Returns warnings list."""
    warnings = []
    code = parsed["code"]
    form, _ = PracticeForm.objects.update_or_create(
        code=code,
        defaults={"exam": Exam.ACT, "content_hash": parsed["hash"]},
    )
    scoring = parsed["scoring"]
    keep_source_ids = set()

    for order, key in enumerate(SECTION_KEYS, start=1):
        section = Section.objects.get(slug=SECTION_SLUG[key])
        section_data = parsed["sections"][key]
        score = scoring["sections"][key]
        form_section, _ = PracticeFormSection.objects.update_or_create(
            form=form,
            section=section,
            defaults={
                "order": order,
                "time_minutes": section_data.get("time_minutes") or 0,
                "directions": section_data.get("directions") or "",
                "max_raw": score["max_raw"],
            },
        )

        passage_rows = {}
        for position, passage in enumerate(section_data.get("passages") or [], start=1):
            row, _ = Passage.objects.update_or_create(
                form_section=form_section,
                ref=passage["id"],
                defaults={
                    "position": position,
                    "label": passage.get("label") or "",
                    "title": passage.get("title") or "",
                    "genre": passage.get("genre") or "",
                    "source": passage.get("source") or "",
                    "body": _passage_body(passage),
                    "table": passage.get("table"),
                },
            )
            passage_rows[passage["id"]] = row

        rts = list(score["raw_to_scale"])
        active = ScoreTable.objects.filter(form_section=form_section, is_active=True).first()
        if active is None:
            ScoreTable.objects.create(
                form_section=form_section,
                version=1,
                is_active=True,
                is_estimated=bool(scoring.get("estimated", True)),
                method=scoring.get("method") or "",
                raw_to_scale=rts,
                mean_difficulty=score.get("mean_difficulty"),
                curve_shift=score.get("curve_shift"),
            )
        elif active.raw_to_scale != rts:
            active.is_active = False
            active.save(update_fields=["is_active"])
            ScoreTable.objects.create(
                form_section=form_section,
                version=active.version + 1,
                is_active=True,
                is_estimated=bool(scoring.get("estimated", True)),
                method=scoring.get("method") or "",
                raw_to_scale=rts,
                mean_difficulty=score.get("mean_difficulty"),
                curve_shift=score.get("curve_shift"),
            )
        else:
            active.is_estimated = bool(scoring.get("estimated", True))
            active.method = scoring.get("method") or ""
            active.mean_difficulty = score.get("mean_difficulty")
            active.curve_shift = score.get("curve_shift")
            active.save()

        for item in _section_items(section_data):
            slug_cat = SKILL_MAP[item["skill"]]
            skill = skills_by_slug[slug_cat[0]]
            source_id = _source_id(code, key, item["num"])
            keep_source_ids.add(source_id)
            form_passage = passage_rows.get(item.get("passage")) if item.get("passage") else None
            defaults = _item_payload(item, skill, slug_cat[1], form_section, form_passage)
            defaults["slug"] = source_id
            obj = Question.all_objects.filter(source_id=source_id).first()
            if obj is None:
                Question.all_objects.create(source_id=source_id, **defaults)
                continue
            if obj.console_edited:
                if _snapshot(obj) != _seed_snapshot(defaults):
                    warnings.append(f"{source_id}: console_edited; seed content differs, left unchanged")
                continue
            for k, v in defaults.items():
                setattr(obj, k, v)
            obj.save()

    stale = Question.all_objects.filter(form_section__form=form).exclude(source_id__in=keep_source_ids)
    from learning.publishing import archivable

    for q in archivable(stale.filter(archived=False), stdout):
        if not q.archived:
            q.archived = True
            q.save(update_fields=["archived"])
            if stdout:
                stdout.write(f"  archived {q.source_id or q.slug}")
    return warnings


def import_forms(form=None, dry_run=False, force=False, stdout=None):
    codes = [form] if form else list_form_codes()
    if form and form not in list_form_codes() and not (form_dir(form) / "scoring.json").exists():
        return {"errors": {form: [f"no vendored files at {form_dir(form)}"]}, "loaded": [], "skipped": [], "warnings": []}

    if not dry_run:
        seed_trap_codes()
    skills_by_slug = {s.slug: s for s in Skill.objects.select_related("domain")}
    traps = trap_catalog()
    parsed_forms = []
    errors = {}
    for code in codes:
        try:
            parsed = parse_form(code)
        except FileNotFoundError as exc:
            errors[code] = [str(exc)]
            continue
        except json.JSONDecodeError as exc:
            errors[code] = [f"invalid JSON: {exc}"]
            continue
        form_errors = validate_form(parsed, skills_by_slug, traps)
        if form_errors:
            errors[code] = form_errors
        else:
            parsed_forms.append(parsed)

    result = {"errors": errors, "loaded": [], "skipped": [], "warnings": []}
    if errors:
        return result
    if dry_run:
        result["loaded"] = [p["code"] for p in parsed_forms]
        return result

    for parsed in parsed_forms:
        existing = PracticeForm.objects.filter(code=parsed["code"]).first()
        if existing and existing.content_hash == parsed["hash"] and not force:
            result["skipped"].append(parsed["code"])
            if stdout:
                stdout.write(f"{parsed['code']} skipped (unchanged hash)")
            continue
        with transaction.atomic():
            warnings = apply_form(parsed, skills_by_slug, stdout=stdout)
        result["loaded"].append(parsed["code"])
        result["warnings"].extend(warnings)
        if stdout:
            stdout.write(f"{parsed['code']} loaded")
            for w in warnings:
                stdout.write(f"  warning: {w}")
    return result
