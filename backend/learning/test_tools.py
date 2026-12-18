"""Test tools shared by the ACT runner and ACT-DX1: time and a half, the answer eliminator and the passage
highlighter. The tools never change an answer; they only keep what the student marked so it survives a reload."""
from rest_framework.exceptions import ValidationError

EXTENDED = 1.5
MAX_HIGHLIGHTS = 300  # per passage
MAX_PARAGRAPHS = 500
MAX_OFFSET = 100_000
MAX_SEQ = 2**53  # the client's per-key sequence numbers are JS numbers (milliseconds-based)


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


def _stale(tools, key, seq):
    """True when `seq` is older than (or equal to) the last write for `key`; otherwise records it."""
    if seq is None:
        return False
    seqs = dict(tools.get("seq") or {})
    if seq <= seqs.get(key, -1):
        return True
    seqs[key] = seq
    tools["seq"] = seqs
    return False


def _ints(v):
    return isinstance(v, list) and all(isinstance(x, int) and not isinstance(x, bool) for x in v)


def apply(attempt, unit, data, questions, passage_refs):
    """Validate one tool update for the open section or module and merge it into the (already locked) attempt.
    `questions` maps question id to its number of choices; `passage_refs` are the open unit's passages.
    data is {"tool": "eliminated", "question": id, "choices": [k]} or
    {"tool": "highlights", "passage": ref, "ranges": [[paragraph, start, end]]}, plus an optional "seq".

    `seq` orders writes per question or passage: each update carries the whole list, so a slow request the
    browser gave up on could land after a newer one and undo it. A write whose seq isn't above the last one
    stored for its key is ignored (the current tools are returned). Old clients send no seq: always applied."""
    if not isinstance(data, dict):
        raise ValidationError("Send a tool update.")
    tools = dict(attempt.tools or {})
    tool = data.get("tool")
    seq = data.get("seq")
    if seq is not None and (not isinstance(seq, int) or isinstance(seq, bool) or not 0 <= seq < MAX_SEQ):
        raise ValidationError("That update's sequence number isn't valid.")
    if tool == "eliminated":
        qid, choices = data.get("question"), data.get("choices")
        if not isinstance(qid, int) or isinstance(qid, bool) or qid not in questions:
            raise ValidationError("That question isn't in this section.")
        if not _ints(choices) or any(not 0 <= k < questions[qid] for k in choices):
            raise ValidationError("Those answer choices don't exist.")
        if _stale(tools, f"e:{qid}", seq):
            return payload(attempt, unit, questions)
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
        if _stale(tools, f"h:{unit}:{ref}", seq):
            return payload(attempt, unit, questions)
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
