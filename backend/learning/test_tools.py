"""Test tools shared by the ACT runner and ACT-DX1: time and a half, the answer eliminator and the passage
highlighter. The tools never change an answer; they only keep what the student marked so it survives a reload."""
import re

from rest_framework.exceptions import ValidationError

EXTENDED = 1.5
MAX_HIGHLIGHTS = 300  # per passage
MAX_PARAGRAPHS = 500
MAX_OFFSET = 100_000
MAX_SEQ = 2**53  # a tab's counter is a JS number
TAB = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
MAX_TABS = 4  # per key: the tabs whose highest seq is remembered (least recently written dropped first)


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


def order(data):
    """(tab, seq) from an update, or None for a client that sends neither. Both or neither."""
    tab, seq = data.get("tab"), data.get("seq")
    if tab is None and seq is None:
        return None
    if not isinstance(tab, str) or not TAB.match(tab):
        raise ValidationError("That update's tab id isn't valid.")
    if not isinstance(seq, int) or isinstance(seq, bool) or not 0 <= seq < MAX_SEQ:
        raise ValidationError("That update's sequence number isn't valid.")
    return tab, seq


def _tabs(entry):
    """The stored [[tab, highest seq], ...] for a key, least recently written first. Also reads the older
    single-pair form [tab, seq]."""
    if isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], str):
        entry = [entry]
    if not isinstance(entry, list):
        return []
    return [[t, n] for t, n in (e for e in entry if isinstance(e, list) and len(e) == 2) if isinstance(t, str) and isinstance(n, int)]


def stale(tools, key, ordering):
    """True when this write is at or below the highest seq *this tab* has written for `key`; otherwise records it
    (in the `tools` dict passed in, which the caller saves).

    Ordering is per tab (a random id and a counter that only goes up), never by clock, so a tab with a wrong
    clock can't lock others out. Each key remembers its last MAX_TABS tabs, so one tab's late save is ignored
    even after other tabs have written since; a write from another tab always applies (last writer wins)."""
    if ordering is None:
        return False
    tab, seq = ordering
    seqs = dict(tools.get("seq") or {})
    tabs = _tabs(seqs.get(key))
    mine = next((n for t, n in tabs if t == tab), None)
    if mine is not None and seq <= mine:
        return True
    tabs = [e for e in tabs if e[0] != tab] + [[tab, seq]]
    seqs[key] = tabs[-MAX_TABS:]
    tools["seq"] = seqs
    return False


def _ints(v):
    return isinstance(v, list) and all(isinstance(x, int) and not isinstance(x, bool) for x in v)


def apply(attempt, unit, data, questions, passage_refs):
    """Validate one tool update for the open section or module and merge it into the (already locked) attempt.
    `questions` maps question id to its number of choices; `passage_refs` are the open unit's passages.
    data is {"tool": "eliminated", "question": id, "choices": [k]} or
    {"tool": "highlights", "passage": ref, "ranges": [[paragraph, start, end]]}, plus optional "tab" and "seq".

    "tab" (a random id per browser tab) and "seq" (that tab's counter) order one tab's writes per question or
    passage: each update carries the whole list, so a slow request the browser gave up on could land after a
    newer one from the same tab and undo it. Such a write is ignored (the current tools are returned). Writes
    from other tabs, and from clients that send neither field, always apply."""
    if not isinstance(data, dict):
        raise ValidationError("Send a tool update.")
    tools = dict(attempt.tools or {})
    tool = data.get("tool")
    ordering = order(data)
    if tool == "eliminated":
        qid, choices = data.get("question"), data.get("choices")
        if not isinstance(qid, int) or isinstance(qid, bool) or qid not in questions:
            raise ValidationError("That question isn't in this section.")
        if not _ints(choices) or any(not 0 <= k < questions[qid] for k in choices):
            raise ValidationError("Those answer choices don't exist.")
        if stale(tools, f"e:{qid}", ordering):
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
        if not isinstance(ranges, list) or len(ranges) > MAX_HIGHLIGHTS:
            raise ValidationError("Too many highlights on this passage.")
        clean = set()
        for r in ranges:
            if not (_ints(r) and len(r) == 3 and 0 <= r[0] < MAX_PARAGRAPHS and 0 <= r[1] < r[2] <= MAX_OFFSET):
                raise ValidationError("That highlight isn't valid.")
            clean.add(tuple(r))
        if stale(tools, f"h:{unit}:{ref}", ordering):
            return payload(attempt, unit, questions)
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
