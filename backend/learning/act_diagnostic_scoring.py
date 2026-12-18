"""
Aptora ACT diagnostic scoring (ACT-DX1).

Standard library only, so it can sit inside a Django app as a plain module.

    from diagnostic_scoring import Diagnostic

    dx = Diagnostic("act_diagnostic_dx1.json", reference={
        "scoring": "A01/scoring.json",
        "english": "A01/english.json",
        "math": "A01/math.json",
        "reading": "A01/reading.json",
        # "science": "A01/science.json",  # add once a form has a science table
    })

    dx.next_module(completed=["E", "M1"], responses=responses)   # -> "M2H" or "M2E"
    result = dx.score(responses)                                   # -> dict, JSON-ready

A response is {"item": "M1-3", "choice": 2, "time_ms": 51000, "guessed": False}.
choice is None for a question left blank. Questions in a served module that have
no response at all are treated as blank.

How the score works
-------------------
Each section gets an ability estimate (theta) from a simple 3-parameter logistic
model: chance of a right answer = 0.25 + 0.75 * logistic(SLOPE * (theta - b)),
where b comes from the question's difficulty level. The posterior over theta
(normal prior, grid search) is pushed through the reference form: for each theta,
the expected raw score on A01 is looked up in A01's raw-to-scale table. That gives
a distribution of scale scores per section, and the composite distribution is
built from those. The range reported is the 8th to 92nd percentile, which held the
true score about 80% of the time in simulation (see simulate_diagnostic.py).

Category status: strong, on_track, watch (offset at or below -WATCH_CUTOFF) or
focus (at or below -STATUS_CUTOFF). Priorities only ever list watch or focus
categories, so a category is never "on track" and a priority at the same time.
With 1 to 4 questions per category these calls are tentative; in simulation a
focus flag points at a truly weak category about 6 times in 10.

Every constant marked PROVISIONAL is a starting guess. Replace them with fitted
values once real students have taken both the diagnostic and a full form.
"""

import json
import math
import re
from collections import defaultdict

# ---------------------------------------------------------------------------
# Model constants
# ---------------------------------------------------------------------------

SCORER_VERSION = "dx1-scorer-1.2"  # store with each result so old results stay explainable

GUESS = 0.25                      # 4 answer choices
SLOPE = 1.0                       # PROVISIONAL: item discrimination
LEVEL_B = {1: -0.5, 2: 0.7, 3: 1.9}    # PROVISIONAL: difficulty level -> b, tuned so theta 0
                                        # gives about a 19 composite on A01 (near the national average)
PRIOR_MEAN, PRIOR_SD = 0.0, 1.0   # theta 0 is roughly an average ACT taker
GRID = [i / 20 for i in range(-80, 81)]          # theta from -4 to 4
DELTA_GRID = [i / 10 for i in range(-25, 26)]    # category offset from section theta
DELTA_PRIOR_SD = 0.8
GUESSED_CORRECT_CREDIT = 0.5      # a right answer the student marked as a guess
RANGE_PCT = (0.08, 0.92)        # covers the true score about 80% of the time in simulation

STATUS_CUTOFF = 0.35              # category offset needed to call it strong or focus
WATCH_CUTOFF = 0.15               # below-section offset that is worth watching, not yet focus
TARGET_LIFT = 0.75                # "fixing" a category = bringing it to section theta + this
RUSHED_FRACTION = 0.35            # under 35% of target time and wrong = rushed

# PROVISIONAL: how quickly a category usually improves with focused practice.
# Used only to rank priorities. Rule-based English categories move fastest.
FIX_SPEED = {
    "english": {"usage": 1.0, "punct": 1.0, "sent": 0.9, "trans": 0.8, "lang": 0.7, "rhet": 0.6},
    "math": {"nq": 0.9, "ies": 0.8, "alg": 0.8, "sp": 0.8, "fun": 0.7, "geo": 0.7},
    "reading": {"iki": 0.7, "kid": 0.5, "cs": 0.5},
    "science": {"iod": 0.8, "sin": 0.6, "emi": 0.5},
}

COMPOSITE_SECTIONS = ("english", "math", "reading")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def p_correct(theta, level):
    z = SLOPE * (theta - LEVEL_B[level])
    return GUESS + (1 - GUESS) / (1 + math.exp(-z))


def round_half_up(x):
    return int(math.floor(x + 0.5))


def category_of(skill):
    return skill.split(".", 1)[0]


def posterior(observations, grid, prior_mean, prior_sd, shift=0.0):
    """observations: list of (level, y). Returns normalized weights over grid."""
    logs = []
    for t in grid:
        lp = -0.5 * ((t - prior_mean) / prior_sd) ** 2
        for level, y in observations:
            p = p_correct(t + shift, level)
            lp += y * math.log(p) + (1 - y) * math.log(1 - p)
        logs.append(lp)
    top = max(logs)
    w = [math.exp(v - top) for v in logs]
    s = sum(w)
    return [v / s for v in w]


def mean_of(grid, weights):
    return sum(g * w for g, w in zip(grid, weights))


def percentile(dist, q):
    """dist: dict value -> prob."""
    run = 0.0
    for v in sorted(dist):
        run += dist[v]
        if run >= q - 1e-12:
            return v
    return max(dist)


def interp_scale(table, raw):
    raw = max(0.0, min(float(len(table) - 1), raw))
    lo = int(math.floor(raw))
    hi = min(lo + 1, len(table) - 1)
    return table[lo] + (table[hi] - table[lo]) * (raw - lo)


# ---------------------------------------------------------------------------
# Diagnostic
# ---------------------------------------------------------------------------

class Diagnostic:
    def __init__(self, dx, reference):
        """dx is the diagnostic JSON dict. reference is {form, sections: {name: {items, table}}}."""
        self.dx = dx
        self.modules = {m["id"]: m for m in self.dx["modules"]}
        self.items = {}
        for m in self.dx["modules"]:
            for it in m["items"]:
                self.items[it["id"]] = dict(it, module=m["id"], section=m["section"],
                                            target_s=m.get("target_seconds_per_item"))
        self.routing = self.dx.get("routing", {})
        self.ref_form = reference.get("form")
        self.ref = dict(reference.get("sections") or {})

    @classmethod
    def from_files(cls, diagnostic_path, reference):
        with open(diagnostic_path, encoding="utf-8") as f:
            dx = json.load(f)
        with open(reference["scoring"], encoding="utf-8") as f:
            scoring = json.load(f)
        sections = {}
        for section in ("english", "math", "reading", "science"):
            if section not in reference or section not in scoring["sections"]:
                continue
            with open(reference[section], encoding="utf-8") as f:
                form = json.load(f)
            sections[section] = {
                "items": [(category_of(it["skill"]), it["difficulty"]) for it in form["items"]],
                "table": scoring["sections"][section]["raw_to_scale"],
            }
        return cls(dx, {"form": scoring.get("form"), "sections": sections})

    @classmethod
    def from_db(cls, diagnostic_form=None):
        """Build a Diagnostic from the active DiagnosticForm and A01's active ScoreTables."""
        from learning.models import DiagnosticForm, PracticeForm, Question, ScoreTable, TrapCode

        if diagnostic_form is None:
            diagnostic_form = DiagnosticForm.objects.filter(exam="act", is_active=True).select_related().get()
        traps = {t.code: t.description for t in TrapCode.objects.all()}
        modules = []
        for mod in diagnostic_form.modules.select_related("section").prefetch_related("passages", "questions").order_by("order"):
            passages = []
            for p in mod.passages.all():
                row = {
                    "id": p.ref,
                    "label": p.label,
                    "title": p.title,
                    "genre": p.genre,
                    "source": p.source,
                    **p.body,
                }
                if p.table is not None:
                    if isinstance(p.table, list):
                        row["tables"] = p.table
                    else:
                        row["table"] = p.table
                passages.append(row)
            items = []
            for q in mod.questions.filter(archived=False).order_by("num"):
                items.append({
                    "id": q.origin or q.source_id,
                    "num": q.num,
                    "passage": q.form_passage.ref if q.form_passage_id else None,
                    "skill": q.subskill_code,
                    "difficulty": {"easy": 1, "medium": 2, "hard": 3}[q.difficulty],
                    "stem": q.stem,
                    "choices": q.choices,
                    "answer": q.answer,
                    "explanation": q.explanation,
                    "distractors": q.distractors or {},
                    "boxed": q.boxed,
                    "tags": q.tags or [],
                    "table": q.table,
                })
            modules.append({
                "id": mod.code,
                "section": mod.section.slug.split("-")[-1],
                "title": "",
                "time_minutes": mod.time_minutes,
                "target_seconds_per_item": mod.target_seconds_per_item,
                "directions": mod.directions,
                "optional": mod.optional,
                "route": mod.route or None,
                "passages": passages,
                "items": items,
            })
            if not modules[-1]["route"]:
                modules[-1].pop("route")
            if not modules[-1]["optional"]:
                modules[-1].pop("optional")
        from learning.content.act_diagnostic import DIAGNOSTIC_JSON

        raw = json.loads(DIAGNOSTIC_JSON.read_text(encoding="utf-8"))
        dx = dict(raw)
        dx["trap_codes"] = traps or raw.get("trap_codes", {})
        dx["modules"] = modules
        a01 = PracticeForm.objects.get(code="A01")
        sections = {}
        for fs in a01.form_sections.select_related("section"):
            key = fs.section.slug.split("-")[-1]
            table = ScoreTable.objects.filter(form_section=fs, is_active=True).first()
            if table is None:
                continue
            qs = Question.objects.filter(form_section=fs, archived=False).order_by("num")
            sections[key] = {
                "items": [(category_of(q.subskill_code), {"easy": 1, "medium": 2, "hard": 3}[q.difficulty]) for q in qs],
                "table": list(table.raw_to_scale),
            }
        return cls(dx, {"form": a01.code, "sections": sections})

    # ------------------------------------------------------------- validation
    def validate(self):
        problems = []
        codes = self.dx.get("trap_codes", {})
        cats = self.dx.get("categories", {})
        for iid, it in self.items.items():
            n = len(it["choices"])
            if not 0 <= it["answer"] < n:
                problems.append(f"{iid}: answer index out of range")
            if len(set(it["choices"])) != n:
                problems.append(f"{iid}: duplicate choices")
            if it.get("difficulty") not in LEVEL_B:
                problems.append(f"{iid}: difficulty must be 1, 2 or 3")
            if category_of(it["skill"]) not in cats.get(it["section"], {}):
                problems.append(f"{iid}: unknown category in skill {it['skill']}")
            d = it.get("distractors", {})
            for k, code in d.items():
                if int(k) == it["answer"]:
                    problems.append(f"{iid}: trap code on the correct answer")
                if code not in codes:
                    problems.append(f"{iid}: unknown trap code {code}")
            for i in range(n):
                if i != it["answer"] and str(i) not in d:
                    problems.append(f"{iid}: wrong choice {i} has no trap code")
        for m in self.dx["modules"]:
            for p in m.get("passages", []):
                text = " ".join(p.get("paragraphs", []))
                for it in m["items"]:
                    if m["section"] == "english" and not re.search(r"\{\{%d[|}]" % it["num"], text):
                        problems.append(f"{it['id']}: no {{{{{it['num']}}}}} marker in passage")
        for step, rule in self.routing.items():
            for key in ("after", "hard", "easy"):
                if rule[key] not in self.modules:
                    problems.append(f"routing {step}: unknown module {rule[key]}")
        for section, ref in self.ref.items():
            t = ref["table"]
            if len(t) != len(ref["items"]) + 1:
                problems.append(f"reference {section}: table length does not match item count")
            if any(a > b for a, b in zip(t, t[1:])):
                problems.append(f"reference {section}: raw-to-scale table goes down")
        return problems

    # ---------------------------------------------------------------- routing
    def _y(self, item, resp):
        if resp is None or resp.get("choice") is None or resp["choice"] != item["answer"]:
            return 0.0
        return GUESSED_CORRECT_CREDIT if resp.get("guessed") else 1.0

    def resolve(self, step, responses):
        """Turn a flow step like "M2" into a concrete module id."""
        if step in self.modules:
            return step
        rule = self.routing[step]
        by_item = {r["item"]: r for r in responses}
        score = sum(self._y(it, by_item.get(it["id"])) for it in self.modules[rule["after"]]["items"])
        return rule["hard"] if score >= rule["hard_if_score_at_least"] else rule["easy"]

    def next_module(self, completed, responses, include_science=False):
        """completed: module ids already finished. Returns the next module id or None."""
        optional = set(self.dx.get("optional_modules", []))
        for step in self.dx["flow"]:
            if step in optional and not include_science:
                continue
            if step in self.routing and self.routing[step]["after"] not in completed:
                return self.routing[step]["after"]
            mid = self.resolve(step, responses)
            if mid not in completed:
                return mid
        return None

    def served_modules(self, responses, include_science=None):
        answered_modules = {self.items[r["item"]]["module"] for r in responses if r["item"] in self.items}
        if include_science is None:
            include_science = any(self.modules[m].get("optional") for m in answered_modules)
        optional = set(self.dx.get("optional_modules", []))
        out = []
        for step in self.dx["flow"]:
            if step in optional and not include_science:
                continue
            out.append(self.resolve(step, responses))
        return out

    # ---------------------------------------------------------------- scoring
    def score(self, responses, include_science=None, time_multiplier=1):
        """`time_multiplier` is the sitting's time allowance (1.5 with extended time), for pacing's seconds_allowed."""
        by_item = {r["item"]: r for r in responses if r["item"] in self.items}
        served = self.served_modules(responses, include_science)

        obs = defaultdict(list)            # section -> [(level, y)]
        cat_obs = defaultdict(list)        # (section, cat) -> [(level, y)]
        records = []
        for mid in served:
            for it in self.modules[mid]["items"]:
                it = self.items[it["id"]]
                r = by_item.get(it["id"])
                y = self._y(it, r)
                obs[it["section"]].append((it["difficulty"], y))
                cat_obs[(it["section"], category_of(it["skill"]))].append((it["difficulty"], y))
                records.append((it, r, y))

        # ---- section ability
        theta, theta_w = {}, {}
        for section, o in obs.items():
            w = posterior(o, GRID, PRIOR_MEAN, PRIOR_SD)
            theta_w[section] = w
            theta[section] = mean_of(GRID, w)

        # ---- category offsets
        delta = {}
        for (section, cat), o in cat_obs.items():
            w = posterior(o, DELTA_GRID, 0.0, DELTA_PRIOR_SD, shift=theta[section])
            delta[(section, cat)] = mean_of(DELTA_GRID, w)

        # ---- scale score distributions on the reference form
        sections_out, scale_dist = {}, {}
        for section in obs:
            right = sum(1 for it, r, y in records if it["section"] == section and y > 0)
            n = sum(1 for it, r, y in records if it["section"] == section)
            entry = {"questions": n, "correct": right, "theta": round(theta[section], 2)}
            ref = self.ref.get(section)
            if ref:
                dist = defaultdict(float)
                for t, w in zip(GRID, theta_w[section]):
                    raw = sum(p_correct(t, lvl) for _, lvl in ref["items"])
                    dist[ref["table"][round_half_up(raw)]] += w
                scale_dist[section] = dist
                entry.update(estimate=percentile(dist, 0.5),
                             range=[percentile(dist, RANGE_PCT[0]), percentile(dist, RANGE_PCT[1])])
            else:
                t = theta[section]
                entry["band"] = "strong" if t > 0.5 else "developing" if t < -0.5 else "on track"
                entry["note"] = "No scale score yet: the reference form has no table for this section."
            sections_out[section] = entry

        composite = None
        if all(s in scale_dist for s in COMPOSITE_SECTIONS):
            sums = {0: 1.0}
            for s in COMPOSITE_SECTIONS:
                nxt = defaultdict(float)
                for a, pa in sums.items():
                    for b, pb in scale_dist[s].items():
                        nxt[a + b] += pa * pb
                sums = nxt
            comp = defaultdict(float)
            for total, p in sums.items():
                comp[round_half_up(total / 3)] += p
            # Point estimate matches practice tests: round_half_up of the three
            # shown section scores. The range still comes from the posterior.
            shown = [sections_out[s]["estimate"] for s in COMPOSITE_SECTIONS]
            composite = {"estimate": round_half_up(sum(shown) / 3),
                         "range": [percentile(comp, RANGE_PCT[0]), percentile(comp, RANGE_PCT[1])],
                         "reference_form": self.ref_form}

        # ---- categories and point gains
        categories = []
        for section, cats in self.dx["categories"].items():
            if section not in obs:
                continue
            for cat, meta in cats.items():
                o = cat_obs.get((section, cat), [])
                d = delta.get((section, cat), 0.0)
                if not o:
                    status = "not_tested"
                elif d <= -STATUS_CUTOFF:
                    status = "focus"
                elif d <= -WATCH_CUTOFF:
                    status = "watch"
                elif d >= STATUS_CUTOFF:
                    status = "strong"
                else:
                    status = "on_track"
                categories.append({
                    "section": section, "category": cat, "label": meta["label"],
                    "act_category": meta.get("act_category"),
                    "questions": len(o), "correct": sum(1 for _, y in o if y > 0),
                    "offset": round(d, 2), "status": status,
                    "confidence": "low" if len(o) <= 2 else "medium",
                    "est_composite_gain": round(self._gain(section, theta, delta, [cat]), 2),
                    "est_section_gain": round(self._gain(section, theta, delta, [cat]) * 3, 1),
                })

        ranked = sorted(
            (c for c in categories if c["section"] in COMPOSITE_SECTIONS
             and c["status"] in ("focus", "watch") and c["est_composite_gain"] > 0.05),
            key=lambda c: c["est_composite_gain"] * FIX_SPEED[c["section"]].get(c["category"], 0.5),
            reverse=True,
        )[:3]
        combined = 0.0
        for section in COMPOSITE_SECTIONS:
            chosen = [c["category"] for c in ranked if c["section"] == section]
            if chosen:
                combined += self._gain(section, theta, delta, chosen)
        priorities = {
            "focus_first": [{"section": c["section"], "category": c["category"], "label": c["label"],
                             "status": c["status"], "est_composite_gain": c["est_composite_gain"],
                             "est_section_gain": c["est_section_gain"]} for c in ranked],
            "combined_est_composite_gain": round(combined, 1),
        }

        return {
            "diagnostic": self.dx["diagnostic"],
            "version": self.dx.get("version"),
            "scorer_version": SCORER_VERSION,
            "route": {mid: self.modules[mid].get("route") for mid in served if self.modules[mid].get("route")},
            "composite": composite,
            "sections": sections_out,
            "categories": categories,
            "priorities": priorities,
            "traps": self._traps(records),
            "pacing": self._pacing(served, by_item, time_multiplier),
        }

    def _gain(self, section, theta, delta, cats):
        """Expected composite points from lifting the given categories to theta + TARGET_LIFT."""
        ref = self.ref.get(section)
        if not ref or section not in COMPOSITE_SECTIONS:
            return 0.0
        t = theta[section]
        base = lifted = 0.0
        for cat, lvl in ref["items"]:
            p_now = p_correct(t + delta.get((section, cat), 0.0), lvl)
            base += p_now
            lifted += max(p_now, p_correct(t + TARGET_LIFT, lvl)) if cat in cats else p_now
        return (interp_scale(ref["table"], lifted) - interp_scale(ref["table"], base)) / 3

    def _traps(self, records):
        counts = defaultdict(lambda: {"count": 0, "skills": set(), "items": []})
        wrong = 0
        for it, r, y in records:
            if r is None or r.get("choice") is None or r["choice"] == it["answer"]:
                continue
            wrong += 1
            code = it.get("distractors", {}).get(str(r["choice"]))
            if code:
                c = counts[code]
                c["count"] += 1
                c["skills"].add(it["skill"])
                c["items"].append(it["id"])
        names = self.dx.get("trap_codes", {})
        out = [{"code": k, "description": names.get(k, k), "count": v["count"],
                "skills": sorted(v["skills"]), "items": v["items"]}
               for k, v in sorted(counts.items(), key=lambda kv: -kv[1]["count"])]
        habits = [t for t in out if t["count"] >= 2 and len(t["skills"]) >= 2]
        return {"wrong_answers": wrong, "habits": habits, "all": out}

    def _pacing(self, served, by_item, time_multiplier=1):
        modules, rushed_total = [], 0
        for mid in served:
            m = self.modules[mid]
            target = m.get("target_seconds_per_item") or 60
            used = blanks = rushed = 0
            for it in m["items"]:
                r = by_item.get(it["id"])
                if r is None or r.get("choice") is None:
                    blanks += 1
                    continue
                secs = (r.get("time_ms") or 0) / 1000
                used += secs
                if r["choice"] != it["answer"] and 0 < secs < RUSHED_FRACTION * target:
                    rushed += 1
            rushed_total += rushed
            flags = []
            if blanks:
                flags.append("ran_out_of_time")
            if rushed >= 2:
                flags.append("rushing")
            modules.append({"module": mid, "section": m["section"], "seconds_used": round(used),
                            "seconds_allowed": int(m["time_minutes"] * 60 * time_multiplier), "blank": blanks,
                            "rushed_wrong": rushed, "flags": flags})
        if rushed_total >= 3 or any("rushing" in m["flags"] for m in modules):
            summary = "rushing"
        elif any("ran_out_of_time" in m["flags"] for m in modules):
            summary = "running_out"
        else:
            summary = "ok"
        return {"modules": modules, "summary": summary}
