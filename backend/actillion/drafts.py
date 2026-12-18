"""English and Science drafts from Claude (SPEC §2b).

Claude drafts, code checks, a human approves. Nothing here goes live: every draft
is saved with status=draft and waits for someone to click Approve in the admin.

Only this module talks to the Anthropic API, and only when ANTHROPIC_API_KEY is set.
"""

import json
import re
from dataclasses import dataclass, field

from django.conf import settings

from . import engine

DRAFT_MODEL = "claude-opus-5-5"
COVERAGE_MODEL = "claude-haiku-5-5"  # the cheaper second opinion
JACCARD_LIMIT = 0.6
RECENT_DAYS = 180
MIN_ANSWERS = 10
TOP_PRIOR_RANGE = (15, 55)  # percent

SECTION_GUIDE = {
    "English": (
        "ACT/SAT English: vocabulary synonyms (\"Name one word that means very happy\"), transitions "
        "(\"Name a transition that shows contrast\"), and grammar categories (\"Name a coordinating "
        "conjunction\", \"Name a word that's a preposition\")."
    ),
    "Science": (
        "ACT Science flavored categories: \"Name an element that's a gas at room temperature\", "
        "\"Name an SI base unit\", \"Name an organelle found in plant cells\"."
    ),
}

SYSTEM_PROMPT = """You write prompts for Actillion, a daily game for students preparing for the ACT and SAT.

Each prompt asks the player to name ONE thing in a category, in 25 seconds. Players score more for answers few other players give, so a good prompt has:
- at least 10 right answers, ideally 25 or more
- one obvious answer most people will say (its expected share of players is 20 to 50 percent)
- rare answers a strong ACT/SAT student can still reach in 25 seconds
- one unambiguous rule: if two careful people could disagree whether an answer counts, don't write that prompt
- something worth learning for the test

For each prompt return:
- text: starts with "Name", under 70 characters, no trailing punctuation
- every accepted answer you can find (aim for 25+), each with a display form and aliases (spelling variants, symbols, common abbreviations). An alias must never also be another answer.
- prior: the percent of players you expect to give that answer. The priors must add up to 100 or less.
- 5 to 10 common WRONG answers, each with a one-line message that teaches why it's wrong (under 60 characters, plain words, no em dashes)
- difficulty: 1 (easy to answer, hard to be rare), 2 (medium) or 3 (hard)
- difficulty_note: one sentence on what makes it easy or hard

Write in plain American English. Never use em dashes."""

DRAFT_SCHEMA = {
    "type": "object",
    "properties": {
        "prompts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "section": {"type": "string", "enum": ["English", "Science"]},
                    "difficulty": {"type": "integer", "enum": [1, 2, 3]},
                    "difficulty_note": {"type": "string"},
                    "answers": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "display": {"type": "string"},
                                "aliases": {"type": "array", "items": {"type": "string"}},
                                "prior": {"type": "number"},
                            },
                            "required": ["display", "aliases", "prior"],
                            "additionalProperties": False,
                        },
                    },
                    "wrong": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {"text": {"type": "string"}, "message": {"type": "string"}},
                            "required": ["text", "message"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["text", "section", "difficulty", "difficulty_note", "answers", "wrong"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["prompts"],
    "additionalProperties": False,
}

COVERAGE_SCHEMA = {
    "type": "object",
    "properties": {"answers": {"type": "array", "items": {"type": "string"}}},
    "required": ["answers"],
    "additionalProperties": False,
}


class DraftError(Exception):
    pass


def available() -> bool:
    return bool(settings.ANTHROPIC_API_KEY)


def make_client():
    import anthropic

    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _text_of(response) -> str:
    if getattr(response, "stop_reason", None) == "refusal":
        raise DraftError("Claude declined this request")
    for block in response.content:
        if block.type == "text":
            return block.text
    raise DraftError("Claude returned no text")


def request_drafts(client, section: str, count: int, avoid: list[str]) -> list[dict]:
    """Ask Claude for `count` new prompts in a section. Returns the raw JSON prompts."""
    avoid_lines = "\n".join(f"- {t}" for t in avoid[:80]) or "- (none yet)"
    user = (
        f"Write {count} new {section} prompts.\n\n{SECTION_GUIDE[section]}\n\n"
        f"Don't repeat or closely reword any of these existing prompts:\n{avoid_lines}"
    )
    response = client.beta.messages.create(
        model=DRAFT_MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": DRAFT_SCHEMA}},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    try:
        data = json.loads(_text_of(response))
    except json.JSONDecodeError as e:
        raise DraftError(f"Claude returned invalid JSON: {e}")
    prompts = data.get("prompts") if isinstance(data, dict) else None
    if not isinstance(prompts, list):
        raise DraftError("Claude's JSON has no prompts list")
    return prompts


def coverage_check(client, text: str) -> list[str]:
    """A second, cheaper call: list 15 answers. The reviewer sees any the draft missed."""
    response = client.messages.create(
        model=COVERAGE_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": f"List 15 different correct answers to this prompt: {text}"}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": COVERAGE_SCHEMA}},
    )
    data = json.loads(_text_of(response))
    return [a for a in data.get("answers", []) if isinstance(a, str)]


# --------------------------------------------------------------------------
# Checks (all code, no AI)


def _clean(s: str) -> str:
    return re.sub(r"\s*—\s*", ", ", str(s)).strip()


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9']+", engine.normalize(text)))


def jaccard(a: str, b: str) -> float:
    x, y = tokens(a), tokens(b)
    return len(x & y) / len(x | y) if x | y else 0.0


@dataclass
class Checked:
    data: dict  # loader prompt data, priors as fractions
    errors: list[str] = field(default_factory=list)


def check_draft(raw: dict, section: str, recent_texts: list[str]) -> Checked:
    """Turn one raw Claude prompt into loader data and list everything wrong with it."""
    errors = []
    text = _clean(raw.get("text", ""))[:200]
    if not text:
        errors.append("no prompt text")
    if raw.get("section") != section:
        errors.append(f"section is {raw.get('section')!r}, wanted {section}")

    answers, seen = [], {}
    for a in raw.get("answers") or []:
        display = _clean(a.get("display", ""))[:120]
        canonical = engine.normalize(display, strip_articles=True)[:120]
        if not canonical:
            continue
        aliases = []
        for alias in a.get("aliases") or []:
            n = engine.normalize(alias, strip_articles=True)[:120]
            if n and n != canonical and n not in aliases:
                aliases.append(n)
        for key in [canonical, *aliases]:
            if key in seen:
                errors.append(f"{key!r} appears twice ({seen[key]} and {display})")
            seen[key] = display
        try:
            prior = float(a.get("prior", 0))
        except (TypeError, ValueError):
            prior = -1
        if not 0 <= prior <= 100:
            errors.append(f"{display}: prior {a.get('prior')!r} isn't a percent")
            prior = 0
        answers.append({"canonical": canonical, "display": display, "aliases": aliases, "prior": prior})

    if len(answers) < MIN_ANSWERS:
        errors.append(f"only {len(answers)} answers (need {MIN_ANSWERS})")
    total = sum(a["prior"] for a in answers)
    if total > 100.5:
        errors.append(f"priors add up to {total:.0f}, more than 100")
    top = max((a["prior"] for a in answers), default=0)
    if not TOP_PRIOR_RANGE[0] <= top <= TOP_PRIOR_RANGE[1]:
        errors.append(f"top prior is {top:.0f}, needs to be {TOP_PRIOR_RANGE[0]} to {TOP_PRIOR_RANGE[1]}")

    wrong = []
    for w in raw.get("wrong") or []:
        wt = engine.normalize(w.get("text", ""), strip_articles=True)[:120]
        msg = _clean(w.get("message", ""))[:200]
        if not wt or not msg:
            continue
        if wt in seen:
            errors.append(f"{wt!r} is listed as both right and wrong")
            continue
        wrong.append({"text": wt, "message": msg})

    for old in recent_texts:
        if jaccard(text, old) >= JACCARD_LIMIT:
            errors.append(f"too close to a recent prompt: {old!r}")
            break

    for a in answers:
        a["prior"] = round(a["prior"] / 100, 4)
    answers.sort(key=lambda a: -a["prior"])
    difficulty = raw.get("difficulty") if raw.get("difficulty") in (1, 2, 3) else 2
    data = {
        "section": section,
        "text": text,
        "kind": "set",
        "source": "claude",
        "difficulty": difficulty,
        "answers": answers,
        "wrong": wrong,
        "notes": _clean(raw.get("difficulty_note", "")),
    }
    return Checked(data, errors)


def recent_texts(section: str | None = None) -> list[str]:
    """Prompt texts to stay away from: used in the last 180 days, or waiting in the pool."""
    import datetime as dt

    from .daily import et_date
    from .models import Prompt

    since = et_date() - dt.timedelta(days=RECENT_DAYS)
    used = Prompt.objects.filter(slots__puzzle__date__gte=since)
    pool = Prompt.objects.exclude(status=Prompt.Status.RETIRED).filter(source=Prompt.Source.CLAUDE)
    qs = (used | pool).distinct()
    if section:
        qs = qs.filter(section=section)
    return list(qs.values_list("text", flat=True))


def draft_section(section: str, count: int, client=None, log=print) -> tuple[int, int]:
    """Draft, check and save up to `count` prompts as drafts. Returns (saved, rejected)."""
    from .loader import create_prompt
    from .models import Prompt

    client = client or make_client()
    recent = recent_texts()
    raws = request_drafts(client, section, count, recent)
    saved = rejected = 0
    for raw in raws:
        checked = check_draft(raw, section, recent)
        if checked.errors:
            rejected += 1
            log(f"  rejected draft {checked.data['text']!r}: {'; '.join(checked.errors)}")
            continue
        keys = {a["canonical"] for a in checked.data["answers"]} | {
            al for a in checked.data["answers"] for al in a["aliases"]
        }
        try:
            extra = [s for s in coverage_check(client, checked.data["text"])
                     if engine.normalize(s, strip_articles=True) not in keys]
        except Exception as e:  # the coverage check is advice only
            extra = []
            log(f"  coverage check failed for {checked.data['text']!r}: {e}")
        if extra:
            checked.data["notes"] += "\nCoverage check: Claude also suggested " + ", ".join(extra) + " (not on the key)."
        try:
            create_prompt(checked.data, status=Prompt.Status.DRAFT, created_by="claude")
        except ValueError as e:
            rejected += 1
            log(f"  rejected draft {checked.data['text']!r}: {e}")
            continue
        recent.append(checked.data["text"])
        saved += 1
        log(f"  drafted {checked.data['text']!r} ({len(checked.data['answers'])} answers)")
    return saved, rejected
