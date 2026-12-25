"""The S99 fixture copied out to full module length (27 and 22 questions), for tests and a local sample form.

The fixture has two original questions a module. Copies repeat them in turn, with each multiple-choice copy's
choices rotated so the keys spread over A to D (the validator caps any letter at 40% of a module). Stdlib only.
"""
from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures" / "S99"
SECTIONS = ("reading_writing", "math")
COUNT = {"reading_writing": 27, "math": 22}


def item_id(form, module, num):
    return f"{form}-{module}-{num:02d}"


def rotate(it, k):
    """A copy of a multiple-choice item whose key sits at choice k (choices and trap codes move with it)."""
    it = copy.deepcopy(it)
    if it["type"] != "mcq":
        return it
    shift = (k - it["answer"]) % 4
    it["choices"] = [it["choices"][(i - shift) % 4] for i in range(4)]
    it["trap_codes"] = {str((int(c) + shift) % 4): code for c, code in it["trap_codes"].items()}
    it["answer"] = k
    return it


def expand(data, form="S99"):
    """One section file with its modules copied out to full length."""
    data = copy.deepcopy(data)
    for m in data["modules"]:
        base = m["items"]
        items, mcq = [], 0
        for n in range(1, COUNT[data["section"]] + 1):
            src = base[(n - 1) % len(base)]
            it = rotate(src, mcq % 4)
            mcq += src["type"] == "mcq"
            it["id"], it["num"] = item_id(form, m["id"], n), n
            items.append(it)
        m["items"] = items
    return data


def solutions_for(data, form="S99"):
    """Two-solver records that agree with every key (the fixture's own solutions cover only its two questions)."""
    qs = []
    for m in data["modules"]:
        for it in m["items"]:
            key = it["spr_answers"] if it["type"] == "spr" else it["answer"]
            ans = key[0] if it["type"] == "spr" else key
            qs.append({"id": it["id"], "key": key, "solver_a": {"answer": ans, "work": "Checked against the fixture key."},
                       "solver_b": {"answer": ans, "work": "Solved again from the stem."}, "agree": True, "notes": ""})
    return {"form": form, "section": data["section"], "questions": qs}


def write(dest, status=None):
    """Write the full-length S99 to dest/S99 and return that folder. `status` overrides the section files' status."""
    folder = Path(dest) / "S99"
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "solutions").mkdir(parents=True)
    for s in SECTIONS:
        data = expand(json.loads((FIXTURE / f"{s}.json").read_text(encoding="utf-8")))
        if status:
            data["status"] = status
        (folder / f"{s}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        (folder / "solutions" / f"{s}.json").write_text(json.dumps(solutions_for(data), indent=1), encoding="utf-8")
    shutil.copy(FIXTURE / "scoring.json", folder / "scoring.json")
    return folder
