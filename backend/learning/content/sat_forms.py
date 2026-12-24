"""Load the SAT practice forms (S01-S20) from learning/content/sat/forms into PracticeForm, PracticeFormSection,
FormModule, Passage, Question and ScoreTable. The file format is sat/forms/README.md; sat/forms/validate_forms.py
checks it, and nothing loads unless every form named passes.

Guards, as in the other loaders:
- Idempotent: a form whose files haven't changed (content hash) is skipped; reloading changes nothing else.
- Archivable: a question no longer in the files is archived, never deleted, so answers to it keep their history.
  A question edited in the admin console (`console_edited`) is left alone.
- Drafts: a form is published only when both section files say `status: published`. Its questions carry the
  same status, so a draft form is kept out of the test catalog, the practice bank, search and the tutor.
"""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

from django.db import transaction

from learning.course_drafts import difficulty as map_difficulty
from learning.content.sat.forms import sample, validate_forms
from learning.content.sat_diagnostic import SKILL_MAP
from learning.models import (
    ContentStatus,
    Exam,
    FormModule,
    Passage,
    PracticeForm,
    PracticeFormSection,
    Question,
    ScoreTable,
    Section,
    Skill,
)

FORMS_DIR = validate_forms.HERE
SECTION_SLUG = {"reading_writing": "sat-rw", "math": "sat-math"}
NOTES_INTRO = "While researching a topic, a student has taken the following notes:"


def form_codes(root=FORMS_DIR):
    return validate_forms.Forms(root).forms()


def _read(folder, name):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def content_hash(folder):
    h = hashlib.sha256()
    for name in (*validate_forms.SECTIONS, "scoring"):
        h.update((folder / f"{name}.json").read_bytes())
    h.update(json.dumps(SKILL_MAP, sort_keys=True).encode())
    return h.hexdigest()


def passage_ref(module, n):
    """The Passage row's ref: the module and the passage's place in it, e.g. RW2H-P03 (fits Passage.ref)."""
    return f"{module}-P{n:02d}"


def _passage_body(p):
    if p.get("parts"):
        return {"parts": [{"label": x.get("label") or "", "paragraphs": list(x.get("paragraphs") or [])} for x in p["parts"]]}
    if p.get("notes"):
        return {"intro": NOTES_INTRO, "notes": list(p["notes"])}
    return {"paragraphs": list(p.get("paragraphs") or [])}


def _table(t):
    if not t:
        return None
    return {"headers": t["headers"], "rows": t["rows"], **({"caption": t["caption"]} if t.get("caption") else {})}


def source_id(form, module, num):
    return f"{form}-{module}-{num:02d}".lower()


def check(root, codes, fixture=False):
    """Contract errors from validate_forms, plus what only the database knows: the catalog skills exist."""
    v = validate_forms.Forms(root, fixture=fixture)
    v.run(codes)
    errors = {}
    for e in v.errors:
        code = e.split("/", 1)[0].split(" ", 1)[0].split(":", 1)[0]
        errors.setdefault(code, []).append(e)
    slugs = set(Skill.objects.values_list("slug", flat=True))
    missing = sorted({slug for slug in SKILL_MAP.values()} - slugs)
    if missing:
        for code in codes:
            errors.setdefault(code, []).append(f"{code}: catalog skills missing (run load_content first): {missing[:5]}")
    for slug in SECTION_SLUG.values():
        if not Section.objects.filter(slug=slug).exists():
            for code in codes:
                errors.setdefault(code, []).append(f"{code}: no {slug} section (run load_content first)")
    return errors


def _score_table(fs, tables, scoring):
    active = ScoreTable.objects.filter(form_section=fs, is_active=True).first()
    meta = {"is_estimated": bool(scoring["is_estimated"]), "method": scoring.get("method") or ""}
    if active is None:
        return ScoreTable.objects.create(form_section=fs, version=1, is_active=True, raw_to_scale=tables, **meta)
    if active.raw_to_scale != tables:
        # A new version: sittings already scored keep the table they were scored on.
        active.is_active = False
        active.save(update_fields=["is_active"])
        return ScoreTable.objects.create(form_section=fs, version=active.version + 1, is_active=True, raw_to_scale=tables, **meta)
    for k, v in meta.items():
        setattr(active, k, v)
    active.save(update_fields=list(meta))
    return active


def apply_form(folder, digest, stdout=None):
    """Write one validated form. Caller wraps it in a transaction. Returns warnings."""
    code = folder.name
    sections = {s: _read(folder, s) for s in validate_forms.SECTIONS}
    scoring = _read(folder, "scoring")
    published = all(d["status"] == "published" for d in sections.values())
    status = ContentStatus.PUBLISHED if published else ContentStatus.DRAFT
    form, _ = PracticeForm.objects.update_or_create(code=code, defaults={"exam": Exam.SAT, "content_hash": digest, "status": status})
    skills = {s.slug: s for s in Skill.objects.all()}
    map_skills = {s.code: s for s in Skill.objects.exclude(code=None)}
    warnings, keep = [], set()
    for order, (key, data) in enumerate(sections.items(), start=1):
        fs, _ = PracticeFormSection.objects.update_or_create(
            form=form, section=Section.objects.get(slug=SECTION_SLUG[key]),
            defaults={"order": order, "time_minutes": validate_forms.MINUTES[key], "directions": "",
                      "max_raw": validate_forms.MAX_RAW[key], "routing": data["routing"]},
        )
        _score_table(fs, scoring["sections"][key]["raw_to_scale"], scoring)
        for m_order, m in enumerate(data["modules"], start=1):
            module, _ = FormModule.objects.update_or_create(
                form_section=fs, code=m["id"],
                defaults={"stage": m["stage"], "tier": m["tier"] or "", "order": m_order, "time_minutes": m["time_minutes"],
                          "title": m["title"], "directions": m["directions"]},
            )
            rows = {}
            for n, p in enumerate(m["passages"], start=1):
                rows[p["id"]], _ = Passage.objects.update_or_create(
                    form_section=fs, ref=passage_ref(m["id"], n),
                    defaults={"position": (m_order - 1) * 100 + n, "label": "", "title": "", "genre": p.get("genre") or "",
                              "source": p.get("source") or "", "body": _passage_body(p), "table": _table(p.get("table"))},
                )
            for it in m["items"]:
                spr = it["type"] == "spr"
                sid = source_id(code, m["id"], it["num"])
                keep.add(sid)
                defaults = {
                    "skill": skills[SKILL_MAP[it["skill"]]],
                    "map_skill": map_skills.get(it["skill_id"]),
                    "difficulty": map_difficulty(it["difficulty"]),
                    "prompt": it["stem"], "stem": it["stem"],
                    "choices": [] if spr else it["choices"],
                    "answer": 0 if spr else it["answer"],
                    "spr_answers": it["spr_answers"] if spr else None,
                    "explanation": it["explanation"],
                    # Wrong typed answers are tagged by the value; wrong choices by their index (as in SAT-DX1).
                    "distractors": (it.get("common_wrong") if spr else it["trap_codes"]) or {},
                    "subskill_code": it["skill"], "reporting_category": it["skill"].split(".")[0],
                    "tags": list(it.get("tags") or []), "origin": it["id"],
                    "num": it["num"], "order": it["num"],
                    "table": _table(it.get("table")),
                    "form_section": fs, "form_module": module, "form_passage": rows.get(it.get("passage")),
                    "diagnostic": False, "diagnostic_module": None, "passage": "",
                    "desmos_able": it["desmos_able"], "est_seconds": it["est_seconds"], "test_format": "SAT",
                    "status": status, "archived": False,
                }
                obj = Question.all_objects.filter(source_id=sid).first()
                if obj is None:
                    obj = Question.all_objects.create(source_id=sid, slug=sid, **defaults)
                elif obj.console_edited:
                    warnings.append(f"{sid}: edited in the console, left unchanged")
                    continue
                else:
                    for k, v in defaults.items():
                        setattr(obj, k, v)
                    obj.save()
                obj.secondary_skills.set([map_skills[s] for s in it["secondary_skill_ids"] if s in map_skills])
    stale = Question.all_objects.filter(form_section__form=form, archived=False).exclude(source_id__in=keep)
    for q in stale:
        q.archived = True
        q.save(update_fields=["archived"])
        if stdout:
            stdout.write(f"  archived {q.source_id}")
    return warnings


def import_forms(form=None, dry_run=False, force=False, root=FORMS_DIR, stdout=None, fixture=False):
    """Validate, then load. Returns {"errors": {code: [...]}, "loaded": [...], "skipped": [...], "warnings": [...]}."""
    root = Path(root)
    codes = form_codes(root)
    if form:
        if form not in codes:
            return {"errors": {form: [f"no form folder at {root / form}"]}, "loaded": [], "skipped": [], "warnings": []}
        codes = [form]
    result = {"errors": check(root, codes, fixture) if codes else {}, "loaded": [], "skipped": [], "warnings": []}
    if result["errors"]:
        return result
    if dry_run:
        result["loaded"] = codes
        return result
    for code in codes:
        folder = root / code
        digest = content_hash(folder)
        existing = PracticeForm.objects.filter(code=code).first()
        if existing and existing.content_hash == digest and not force:
            result["skipped"].append(code)
            continue
        with transaction.atomic():
            result["warnings"] += apply_form(folder, digest, stdout)
        result["loaded"].append(code)
    return result


def load_sample(stdout=None, force=False):
    """The full-length S99 sample (the test fixture copied out), published, for local development and e2e runs."""
    with tempfile.TemporaryDirectory() as tmp:
        sample.write(tmp, status="published")
        return import_forms(form="S99", force=force, root=tmp, stdout=stdout, fixture=True)
