"""Load prompts and puzzles from the stored JSON format (docs/actillion/sample-puzzle.json)."""

import datetime as dt
import json
from pathlib import Path

from django.db import transaction

from . import engine
from .models import Answer, Prompt, Puzzle, PuzzlePrompt, PuzzlePromptStat, Template, WrongAnswer

FIXTURE = Path(__file__).parent / "fixtures" / "puzzle-142.json"
VARIABLES = {"number": ["x"], "point": ["x", "y"], "expr": ["m", "b"], "set": []}


def check_prompt_data(p: dict) -> None:
    """Raise ValueError if a stored prompt can't be played safely."""
    kind = p["kind"]
    if kind not in VARIABLES:
        raise ValueError(f"unknown kind {kind}")
    if kind != "set":
        if not p.get("rule"):
            raise ValueError("number, point and expr prompts need a rule")
        engine.validate_rule(p["rule"], VARIABLES[kind])
    spec = spec_from_data(p)
    seen = set()
    for a in spec.answers:
        key = engine.key_of_listed(spec, a.canonical)
        if key is None:
            raise ValueError(f"answer {a.canonical!r} can't be read")
        if key in seen:
            raise ValueError(f"duplicate answer {a.canonical!r}")
        seen.add(key)
        if kind != "set":
            res = engine.check(spec, a.canonical)
            if res.result != "ok":
                raise ValueError(f"listed answer {a.canonical!r} fails the rule: {res.message}")


def spec_from_data(p: dict) -> engine.PromptSpec:
    strip = p["kind"] == "set"
    return engine.PromptSpec(
        kind=p["kind"],
        answers=[
            engine.AnswerSpec(a["canonical"], a["display"], a.get("aliases", []), float(a.get("prior", 0)))
            for a in p.get("answers", [])
        ],
        rule=p.get("rule"),
        format=p.get("format"),
        wrong={engine.normalize(w["text"], strip_articles=strip): w["message"] for w in p.get("wrong", [])},
        template=p.get("template"),
    )


@transaction.atomic
def create_prompt(p: dict, status=Prompt.Status.APPROVED, created_by="loader") -> Prompt:
    check_prompt_data(p)
    template = None
    if p.get("template"):
        template, _ = Template.objects.get_or_create(
            id=p["template"], defaults={"section": p["section"], "kind": p["kind"]}
        )
    prompt = Prompt.objects.create(
        section=p["section"],
        text=p["text"],
        kind=p["kind"],
        rule=p.get("rule"),
        format=p.get("format"),
        template=template,
        params=p.get("params"),
        status=status,
        source=p.get("source", "manual"),
        difficulty=p.get("difficulty", 2),
        created_by=created_by,
        notes=p.get("notes", ""),
    )
    Answer.objects.bulk_create(
        Answer(
            prompt=prompt,
            canonical=a["canonical"],
            display=a["display"],
            aliases=a.get("aliases", []),
            prior=float(a.get("prior", 0)),
        )
        for a in p.get("answers", [])
    )
    WrongAnswer.objects.bulk_create(
        WrongAnswer(prompt=prompt, text=w["text"], message=w["message"]) for w in p.get("wrong", [])
    )
    return prompt


@transaction.atomic
def schedule(prompts: list[Prompt], date: dt.date, number: int) -> Puzzle:
    puzzle = Puzzle.objects.create(number=number, date=date)
    for order, prompt in enumerate(prompts, 1):
        slot = PuzzlePrompt.objects.create(puzzle=puzzle, prompt=prompt, order=order)
        PuzzlePromptStat.objects.create(puzzle_prompt=slot)
    return puzzle


def load_puzzle(data: dict | None = None, date: dt.date | None = None, number: int | None = None) -> Puzzle:
    data = data or json.loads(FIXTURE.read_text())
    date = date or dt.date.fromisoformat(data["date"])
    prompts = [create_prompt(p) for p in sorted(data["prompts"], key=lambda p: p["order"])]
    return schedule(prompts, date, number or data["number"])


def prompt_data(prompt: Prompt) -> dict:
    """The stored JSON shape of a saved prompt (for re-checking after admin edits)."""
    return {
        "section": prompt.section,
        "text": prompt.text,
        "kind": prompt.kind,
        "rule": prompt.rule,
        "format": prompt.format,
        "template": prompt.template_id,
        "answers": [
            {"canonical": a.canonical, "display": a.display, "aliases": a.aliases or [], "prior": a.prior}
            for a in prompt.answers.all()
        ],
        "wrong": [{"text": w.text, "message": w.message} for w in prompt.wrong_answers.all()],
    }
