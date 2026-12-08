"""Lesson step kinds: the one place a step kind is registered on the server.

Every kind has a validator that returns human-readable problems (never raises), so the same check serves
`load_content`, `manage.py validate_course` and the admin console. To add a kind: write a validator,
add a `Block` to BLOCKS, and register its Player/Editor/Preview in
frontend/src/components/learn/blocks/registry.ts. See docs/course-system.md.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable


def _text(v):
    return str(v or "").strip()


def _idea(step, ctx):
    return [] if [b for b in step.get("body") or [] if _text(b)] else ["has no text."]


def _worked(step, ctx):
    if not isinstance(step.get("steps"), list) or not [x for x in step["steps"] if isinstance(x, dict) and _text(x.get("t"))]:
        return ["has no steps."]
    return []


def _try(step, ctx):
    ch = step.get("choices") if isinstance(step.get("choices"), list) else []
    errs = []
    if len(ch) < 2 or any(not isinstance(c, dict) or not _text(c.get("label")) for c in ch):
        errs.append("needs at least two filled-in choices.")
    if sum(1 for c in ch if isinstance(c, dict) and c.get("correct")) != 1:
        errs.append("needs exactly one correct choice.")
    return errs


def _check(step, ctx):
    return [] if ctx.question_exists(step.get("question")) else ["points to a question that doesn't exist."]


@dataclass(frozen=True)
class Block:
    kind: str
    label: str  # how problems name the step, e.g. "worked example"
    validate: Callable  # (step, ctx) -> [problem, ...]
    titled: bool = True  # needs a title
    gates: bool = False  # the student must pass it before moving on
    refs: Callable = lambda step: []  # question slugs the step points at


BLOCKS = {b.kind: b for b in (
    Block("idea", "idea", _idea),
    Block("worked", "worked example", _worked),
    Block("try", "try it", _try),
    Block("check", "check", _check, titled=False, gates=True, refs=lambda s: [s.get("question")]),
)}
STEP_KINDS = tuple(BLOCKS)


@dataclass
class Context:
    """What validators may look up. `question_exists(slug)` decides whether a check's question is real."""

    question_exists: Callable[[str], bool]


def validate_steps(steps: Iterable, ctx: Context) -> list[str]:
    """Problems with a lesson's steps, worded for authors: "Step 2 (worked example) has no steps." """
    errs = []
    for i, st in enumerate(steps or [], 1):
        block = BLOCKS.get(st.get("kind")) if isinstance(st, dict) else None
        if block is None:
            errs.append(f"Step {i} has no type.")
            continue
        if block.titled and not _text(st.get("title")):
            errs.append(f"Step {i} ({block.label}) has no title.")
        errs += [f"Step {i} ({block.label}) {p}" for p in block.validate(st, ctx)]
    return errs


def gating_steps(steps) -> list[int]:
    """Indexes of the steps the student must pass before finishing the lesson."""
    return [i for i, s in enumerate(steps or []) if isinstance(s, dict) and s.get("kind") in BLOCKS and BLOCKS[s["kind"]].gates]


def gated(steps) -> bool:
    """Whether the student must pass a step before finishing the lesson."""
    return bool(gating_steps(steps))


def question_refs(steps) -> list[str]:
    return [slug for s in steps if s.get("kind") in BLOCKS for slug in BLOCKS[s["kind"]].refs(s) if slug]
