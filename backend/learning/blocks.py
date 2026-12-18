"""Lesson step kinds: the one place a step kind is registered on the server.

Every kind has a validator that returns human-readable problems (never raises), so the same check serves
`load_content`, `manage.py validate_course` and the admin console. To add a kind: write a validator,
add a `Block` to BLOCKS, and register its Player/Editor/Preview in
frontend/src/components/learn/blocks/registry.ts. See docs/course-system.md.
"""
from __future__ import annotations

import re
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


def _slugs(step, field, ctx, what="question"):
    v = step.get(field)
    if v is None:
        return []
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        return [f"{field} must be a list of {what} slugs."]
    return [f"{field} points to a {what} that doesn't exist: {x}." for x in v if not ctx.question_exists(x)]


def _extra(step, allowed):
    extra = sorted(set(step) - set(allowed) - {"kind", "label", "title"})
    return [f"has fields it doesn't use: {', '.join(extra)}."] if extra else []


VIDEO_PROVIDERS = ("youtube", "cloudflare", "mux")


def _is_manifest_id(vid):
    """A course video's manifest ID (e.g. ACT-MATH-U04-S02-EXP-01). The lesson shows it once the Video
    table has its Mux playback ID; until then it's "coming soon"."""
    from .models import Video

    return Video.is_manifest_id(vid)


def _video(step, ctx):
    errs = _extra(step, ("provider", "video_id", "minutes", "chapters", "captions_url", "practice", "steps"))
    if step.get("provider") not in VIDEO_PROVIDERS:
        errs.append(f"needs provider: {', '.join(VIDEO_PROVIDERS)}.")
    vid = step.get("video_id", "")
    if not isinstance(vid, str) or (vid and not re.fullmatch(r"[A-Za-z0-9_-]{4,64}", vid)):
        errs.append("has a video_id with characters a video id can't have (leave it empty for coming soon).")
    elif _is_manifest_id(vid) and step.get("provider") != "mux":
        errs.append("points to a manifest video (content/videos/manifest.csv), which plays through Mux: set provider to mux.")
    if not isinstance(step.get("minutes"), int) or not 1 <= step["minutes"] <= 60:
        errs.append("needs minutes from 1 to 60.")
    ch = step.get("chapters", [])
    if not isinstance(ch, list) or any(not isinstance(c, dict) or not isinstance(c.get("t"), int) or c["t"] < 0 or not _text(c.get("label")) for c in ch):
        errs.append("chapters need a start time t in seconds and a label.")
    elif [c["t"] for c in ch] != sorted(c["t"] for c in ch):
        errs.append("chapters must be in time order.")
    cap = step.get("captions_url")
    if cap is not None and not (isinstance(cap, str) and cap.startswith("https://")):
        errs.append("captions_url must be an https link.")
    if "steps" in step and (not isinstance(step["steps"], list) or not all(_text(x) for x in step["steps"])):
        errs.append("steps must be a list of written steps (shown while the video is coming soon).")
    return errs + _slugs(step, "practice", ctx)


def _lines(v):
    return isinstance(v, list) and v and all(isinstance(x, dict) and _text(x.get("m")) for x in v)


def _trap(step, ctx):
    errs = _extra(step, ("code", "body", "wrong", "right", "bad", "fix", "examples"))
    if not ctx.trap_exists(step.get("code")):
        errs.append("needs a known trap code.")
    if not _text(step.get("body")):
        errs.append("has no body.")
    for side in ("wrong", "right"):
        if side in step and not _lines(step[side]):
            errs.append(f"{side} must be lines like {{\"m\": \"5x = 6\", \"note\": \"...\"}}.")
    bad = step.get("bad")
    if bad is not None and not (isinstance(bad, int) and _lines(step.get("wrong")) and 0 <= bad < len(step["wrong"])):
        errs.append("bad must index a line in wrong.")
    fix = step.get("fix")
    if not isinstance(fix, list) or not fix or any(not (_text(f) if isinstance(f, str) else isinstance(f, dict) and _text(f.get("t"))) for f in fix):
        errs.append("needs a fix checklist: strings, or {\"t\": lead, \"d\": detail}.")
    return errs + _slugs(step, "examples", ctx)


def _sheet_item(it):
    if isinstance(it, str):
        return bool(_text(it))
    if not isinstance(it, dict):
        return False
    if _text(it.get("t")):
        return True
    return any(k in it for k in ("lines", "quote", "text", "table"))


def _cheatsheet(step, ctx):
    errs = _extra(step, ("sections",))
    secs = step.get("sections")
    if not isinstance(secs, list) or not secs:
        return errs + ["needs at least one section."]
    for i, sec in enumerate(secs, 1):
        if not isinstance(sec, dict) or not isinstance(sec.get("items"), list) or not sec["items"]:
            errs.append(f"section {i} has no items.")
        elif not all(_sheet_item(x) for x in sec["items"]):
            errs.append(f"section {i} has an item that is empty or not text, a box, or {{\"t\", \"d\", \"ex\"}}.")
    return errs


def _cards(step, ctx):
    return _extra(step, ("deck",)) + ([] if ctx.deck_exists(step.get("deck")) else ["points to a flashcard deck that doesn't exist."])


def _mastery(step, ctx):
    errs = _extra(step, ("skills", "count", "pass_pct"))
    sk = step.get("skills")
    if not isinstance(sk, list) or not sk or not all(isinstance(x, str) for x in sk):
        errs.append("needs a list of skill slugs.")
    else:
        errs += [f"points to a skill that doesn't exist: {x}." for x in sk if not ctx.skill_exists(x)]
    if not isinstance(step.get("count"), int) or not 3 <= step["count"] <= 30:
        errs.append("needs count from 3 to 30.")
    if not isinstance(step.get("pass_pct"), int) or not 50 <= step["pass_pct"] <= 100:
        errs.append("needs pass_pct from 50 to 100.")
    return errs


def _sim(step, ctx):
    from .sims import validate_sim

    errs = _extra(step, ("engine", "prompt", "config"))
    if "prompt" in step and not isinstance(step["prompt"], str):
        errs.append("prompt must be text.")
    return errs + validate_sim(step)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _desmos(step, ctx):
    """A guided Desmos activity: preset expressions and viewport, steps to follow, and a check the calculator
    grades (a point, a value, or an expression). It doesn't gate the lesson, like a simulator."""
    errs = _extra(step, ("prompt", "expressions", "viewport", "steps", "check", "when_faster"))
    if not _text(step.get("prompt")):
        errs.append("needs a prompt.")
    ex = step.get("expressions", [])
    if not isinstance(ex, list) or any(not isinstance(e, dict) or not _text(e.get("latex")) for e in ex):
        errs.append("expressions must be a list of {\"latex\": ...} (it may be empty).")
    vp = step.get("viewport")
    if vp is not None and not (isinstance(vp, dict) and all(_num(vp.get(k)) for k in ("xmin", "xmax", "ymin", "ymax"))
                               and vp["xmin"] < vp["xmax"] and vp["ymin"] < vp["ymax"]):
        errs.append("viewport needs numbers xmin < xmax and ymin < ymax.")
    if not isinstance(step.get("steps"), list) or not step["steps"] or not all(_text(s) for s in step["steps"]):
        errs.append("needs guided steps (a list of text).")
    ck = step.get("check")
    if not isinstance(ck, dict) or ck.get("type") not in ("point", "value", "expression") or "answer" not in ck:
        errs.append("needs a check: {\"type\": point | value | expression, \"answer\": ...}.")
    elif ck["type"] == "point" and not (isinstance(ck["answer"], list) and len(ck["answer"]) == 2 and all(_num(v) for v in ck["answer"])):
        errs.append("a point check's answer is [x, y].")
    elif ck["type"] == "value" and not _num(ck["answer"]):
        errs.append("a value check's answer is a number.")
    elif ck["type"] == "expression" and not _text(ck["answer"]):
        errs.append("an expression check's answer is the expression.")
    if isinstance(ck, dict) and "tol" in ck and not (_num(ck["tol"]) and ck["tol"] >= 0):
        errs.append("check tol must be a number 0 or more.")
    return errs


@dataclass(frozen=True)
class Block:
    kind: str
    label: str  # how problems name the step, e.g. "worked example"
    validate: Callable  # (step, ctx) -> [problem, ...]
    titled: bool = True  # needs a title
    gates: bool = False  # the student must pass it before moving on
    refs: Callable = lambda step: []  # question slugs the step points at
    rendered: bool = True  # the student app can show it; a lesson with an unrendered step can't be published


BLOCKS = {b.kind: b for b in (
    Block("idea", "idea", _idea),
    Block("worked", "worked example", _worked),
    Block("try", "try it", _try),
    Block("check", "check", _check, titled=False, gates=True, refs=lambda s: [s.get("question")]),
    Block("video", "video", _video, refs=lambda s: list(s.get("practice") or [])),
    Block("trap", "trap spotlight", _trap, refs=lambda s: list(s.get("examples") or [])),
    Block("cheatsheet", "cheat sheet", _cheatsheet),
    Block("cards", "flashcards", _cards, titled=False),
    Block("mastery", "mastery check", _mastery),
    Block("sim", "simulator", _sim),
    Block("desmos", "Desmos", _desmos, rendered=False),  # the app can't show it yet, so such a lesson can't be published
)}
STEP_KINDS = tuple(BLOCKS)


def _anything(_):
    return True


@dataclass
class Context:
    """What validators may look up. `question_exists(slug)` decides whether a check's question is real.
    The others default to accepting anything, for callers that can't look them up."""

    question_exists: Callable[[str], bool]
    trap_exists: Callable[[str], bool] = _anything
    deck_exists: Callable[[str], bool] = _anything
    skill_exists: Callable[[str], bool] = _anything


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
