"""Test tools shared by the ACT runner and ACT-DX1: time and a half, the answer eliminator and the passage
highlighter. The tools never change an answer; they only keep what the student marked so it survives a reload."""
from rest_framework.exceptions import ValidationError

EXTENDED = 1.5
MAX_HIGHLIGHTS = 300  # per passage
MAX_PARAGRAPHS = 500
MAX_OFFSET = 100_000


def extended_pref(user):
    from accounts.prefs import get as pref

    try:
        return bool(pref(user, "extended_time"))
    except Exception:  # no profile (a staff account): standard time
        return False


def seconds(attempt, minutes):
    """A section's or module's time limit for this sitting."""
    base = minutes * 60
    return int(base * EXTENDED) if attempt.extended_time else base


def payload(attempt, unit, question_ids):
    """The tools for the open section or module `unit`: highlights keyed by passage ref, and eliminations for
    `question_ids` (the open unit's questions) keyed by question id. Other sections' marks stay stored but aren't sent."""
    tools = attempt.tools or {}
    prefix = f"{unit}:"
    own = {str(q) for q in question_ids}
    return {
        "highlights": {k[len(prefix):]: v for k, v in (tools.get("highlights") or {}).items() if k.startswith(prefix)},
        "eliminated": {k: v for k, v in (tools.get("eliminated") or {}).items() if k in own},
    }


def _ints(v):
    return isinstance(v, list) and all(isinstance(x, int) and not isinstance(x, bool) for x in v)


def apply(attempt, unit, data, questions, passage_refs):
    """Validate one tool update for the open section or module and merge it into the (already locked) attempt.
    `questions` maps question id to its number of choices; `passage_refs` are the open unit's passages.
    data is {"tool": "eliminated", "question": id, "choices": [k]} or
    {"tool": "highlights", "passage": ref, "ranges": [[paragraph, start, end]]}."""
    if not isinstance(data, dict):
        raise ValidationError("Send a tool update.")
    tools = dict(attempt.tools or {})
    tool = data.get("tool")
    if tool == "eliminated":
        qid, choices = data.get("question"), data.get("choices")
        if not isinstance(qid, int) or isinstance(qid, bool) or qid not in questions:
            raise ValidationError("That question isn't in this section.")
        if not _ints(choices) or any(not 0 <= k < questions[qid] for k in choices):
            raise ValidationError("Those answer choices don't exist.")
        out = dict(tools.get("eliminated") or {})
        if choices:
            out[str(qid)] = sorted(set(choices))
        else:
            out.pop(str(qid), None)
        tools["eliminated"] = out
    elif tool == "highlights":
        ref, ranges = data.get("passage"), data.get("ranges")
        if not isinstance(ref, str) or ref not in passage_refs:
            raise ValidationError("That passage isn't in this section.")
        if not isinstance(ranges, list) or len(ranges) > MAX_HIGHLIGHTS:
            raise ValidationError("Too many highlights on this passage.")
        clean = set()
        for r in ranges:
            if not (_ints(r) and len(r) == 3 and 0 <= r[0] < MAX_PARAGRAPHS and 0 <= r[1] < r[2] <= MAX_OFFSET):
                raise ValidationError("That highlight isn't valid.")
            clean.add(tuple(r))
        out = dict(tools.get("highlights") or {})
        key = f"{unit}:{ref}"
        if clean:
            out[key] = [list(r) for r in sorted(clean)]
        else:
            out.pop(key, None)
        tools["highlights"] = out
    else:
        raise ValidationError("Unknown tool.")
    attempt.tools = tools
    attempt.save(update_fields=["tools"])
    return payload(attempt, unit, questions)
