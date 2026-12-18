# Aptora course system

The single reference for anyone (or any job) that writes course content. Content is data: adding a
lesson, check or question never needs new code. If a shape below can't express what you need, that is a
new kind, and a kind is code (see "Adding a kind").

Status key: **live** works today, on the server and in the student player · **planned** shape agreed, not
built yet. Every step kind and question kind below is live.

See every kind, block and simulator rendered from fixtures at `/dev/course-kit` (dev builds only).

## 1. How content is organised

```
Section (course, e.g. sat-math) → Domain (unit, e.g. sat-algebra) → Chapter → Skill → Question
                                                                   ↘ Lesson (steps, tagged with skills)
```

Courses, units and skills live in `backend/learning/content/catalog.py` (`SECTIONS`). Each skill has one
chapter, `ch-<skill slug>`. Lessons and their questions live in **course files**:

```
backend/learning/content/course/<exam>/<course>/<unit>/<lesson-slug>.json
  e.g. course/sat/sat-math/sat-algebra/sat-linear-one-var-balance.json
```

- `<exam>` is `sat` or `act`, `<course>` a section slug, `<unit>` a domain slug. They must match where
  the lesson's `chapter` skill sits in the catalog.
- One file is one lesson plus the questions it introduces (its bank). Questions are shared: a check in any
  lesson may point at any question slug from any course file, or from the older practice bank.
- **Why JSON, not Python:** a generator can write JSON without producing code; it loads without executing
  anything; and it can be checked against a schema. Every lesson is a course file; the older practice bank in
  `learning/content/practice.py` is still Python (multiple choice and typed answers only).

### Commands

```bash
cd backend
DJANGO_DEBUG=1 .venv/bin/python manage.py validate_course   # check every file; writes nothing; non-zero exit on problems
DJANGO_DEBUG=1 .venv/bin/python manage.py load_content      # upsert everything by slug (refuses if validate_course would fail)
```

### Rules every file must follow

- **Slugs are permanent ids**: lowercase letters, digits and hyphens. Change wording freely; never rename
  or reuse a slug once students have answered it. Question slugs are unique across all content.
- The file name is the lesson slug.
- Unknown fields are errors (catches typos like `explantion`).
- Text supports `**bold**` and `[[highlight]]`. A fill-in blank is `______` (3+ underscores).
- Content edited in the admin console (`console_edited`) is never overwritten by `load_content`.
- All content is original Aptora material.

## 2. Lesson file

```json
{
  "slug": "sat-linear-one-var-balance",
  "title": "Keep the equation balanced",
  "minutes": 8,
  "chapter": "sat-linear-equations",
  "skills": ["sat-linear-equations"],
  "steps": [ ...step objects, section 3... ],
  "questions": [ ...question objects, section 4... ]
}
```

| field | rule |
| --- | --- |
| `minutes` | whole number 1–60, the "about N min" shown to students |
| `chapter` | the catalog skill whose chapter holds the lesson; decides the folder |
| `skills` | skills the lesson teaches (drives "up next" and mastery) |
| `steps` | at least one; played in order |
| `questions` | optional; the lesson's own question bank |

Every step has `kind` and `label` (the small caption above the step, e.g. "Worked example"). Steps with a
title need `title`.

## 3. Step kinds (lesson delivery templates)

Registered once on each side: `backend/learning/blocks.py` (validator, whether it has a title, whether it
gates) and `frontend/src/components/learn/blocks/registry.ts` (Player, Editor, Preview).

A **Box** is one of `{"lines": [str]}` (monospace math), `{"quote": str}` (a passage),
`{"table": Table}` or `{"text": str}`. A **Table** is `{"headers": [str], "rows": [[str]], "caption"?: str}`.

### idea (live)
```json
{"kind": "idea", "label": "The idea", "title": "Keep it balanced.",
 "body": ["paragraph", "..."], "example": Box, "aside": "callout text", "after": ["paragraph"]}
```
`body` needs at least one non-empty paragraph. `example`, `aside`, `after` are optional.

### worked (live) — step reveal
```json
{"kind": "worked", "label": "Worked example", "title": "Spot the shortcut.",
 "setup": Box, "steps": [{"t": "what to do", "m": "the math or text"}]}
```
Shows the first two lines, then "Show next step" reveals one at a time.

### try (live) — ungraded
```json
{"kind": "try", "label": "Try it", "title": "...", "setup": Box, "prompt": "Pick an answer...",
 "choices": [{"label": "...", "correct": true, "feedback": "...", "lines": [str], "result": str}]}
```
At least two choices, exactly one `correct`. If any choice has `lines`, the step becomes a "demo": picking
a choice writes its `lines`/`result` under `setup.lines` (`setup.pending` / `setup.pending_result` are
shown before a pick).

### check (live) — graded, gates the lesson
```json
{"kind": "check", "label": "Knowledge check", "question": "question-slug"}
```
The student must answer it correctly to finish the lesson. Only the first attempt is recorded; retries are
for learning. Any question kind may be used.

**Per-step passes.** Each right check adds its step index to `LessonProgress.passed_steps`; the check
response returns the list as `passed`. A lesson finishes only when every gating step (every `check`) is in
it. Video, trap and sim steps never gate. Practice questions inside a video or trap step are graded the same
way (`item` in the check request) but never pass a step.

### video (live)
```json
{"kind": "video", "label": "Video", "title": "...", "provider": "youtube | cloudflare | mux",
 "video_id": "", "minutes": 4, "chapters": [{"t": 0, "label": "..."}], "captions_url": "https://...",
 "steps": ["written walkthrough line", "..."], "practice": ["question-slug"]}
```
The embed loads only on play. Chapters seek (`t` in seconds, ascending). An empty `video_id` shows "video
coming soon" with the written `steps`. `practice` questions show under the video and never gate.

### trap (live) — trap spotlight
```json
{"kind": "trap", "label": "Trap spotlight", "title": "...", "code": "sign_error", "body": "...",
 "wrong": [{"m": "line", "note": "optional"}], "right": [{"m": "line", "note": "optional"}], "bad": 2,
 "fix": ["checklist line", {"t": "line", "d": "detail"}], "examples": ["question-slug"]}
```
`code` must be a known trap code. `bad` is the index of the wrong line to highlight. With no `examples`, it
practises up to two bank multiple-choice questions whose wrong choices carry `code`, never the lesson's own
checks.

### cheatsheet (live)
```json
{"kind": "cheatsheet", "label": "Cheat sheet", "title": "...",
 "sections": [{"heading": "optional", "items": [{"t": "rule", "d": "detail", "ex": "example"} | Box]}]}
```
Also collected into the printable unit page `/app/units/:unit/cheatsheet`.

### cards (live)
```json
{"kind": "cards", "label": "Quick cards", "deck": "deck-slug"}
```
Ratings feed the normal flashcard schedule.

### mastery (live)
```json
{"kind": "mastery", "label": "Mastery check", "title": "...", "skills": ["skill-slug"], "count": 5, "pass_pct": 60}
```
`count` 3 to 30, `pass_pct` 50 to 100. Runs a practice session in `mastery` mode: no feedback until the
end, then pass or not yet by skill. Mastery levels still come from `update_mastery`. It never gates.

### sim (live) — simulator
```json
{"kind": "sim", "label": "Graphs", "title": "...", "engine": "graph", "prompt": "...",
 "config": {"modes": ["line"], "start": {...}, "goals": [{"text": "Pass through (0, 2)", "when": {...}}],
            "win": "optional message when every goal is met", ...engine extras}}
```
Shapes are checked by `backend/learning/sims.py`, which refuses unknown fields. `modes` picks which modes
show (default: all). `start` sets starting values. A goal is met when every key in `when` matches a value
the engine reports. Numbers match exactly or as `{"min": n, "max": n}`. Goals are sticky (once met, they
stay met), checked in the browser, never graded, and a simulator never gates the lesson.

| engine | modes | `start` values | `when` keys | extras |
| --- | --- | --- | --- | --- |
| `graph` | line, parabola | m, b, a, h, k | mode, m, b, a, h, k, `through: [x, y]` | |
| `unit_circle` | circle, triangle | angle (whole degrees) | mode, angle, sin, cos, tan, sin_eq_cos | |
| `geometry` | | `points: [[x, y] × 3]` (x 40 to 560, y 40 to 400) | right_angle, two_equal | |
| `sentence_builder` | | `tiles` from A B S c , ; . | verdict (complete, fragment, run_on, comma_splice), pattern (simple, dependent_first, dependent_last, semicolon, comma_conjunction, two_sentences) | clauses (two), joiner, conjunction |
| `passage_annotator` | | | claim, evidence, transition, all | `segments: [{t, tag?: claim/evidence/transition, note?}]` |
| `data_explorer` | bar, scatter | | mean, median, gap (mean below median) | values (3 to 9, 0 to 100), x, label, x_label, y_label |
| `number_line` | add, inequality, absolute | start, move, op (< <= > >=), edge, test, center, distance | mode and those values, end, test_in | |
| `balance` | | problem (index) | isolated, solved, problem | `problems: [{"left": [x boxes, ones], "right": [...]}]` (1 to 4) |
| `percent_bar` | percent, change, ratio | p, whole, up, down, blue, yellow, total | mode and those values, part, final | |
| `function_machine` | run, crack | x, a (multiply), b (add) | mode, fed, cracked, `f: [x, f(x)]` | `secret: [multiply, add]` |
| `shape` | rectangle, triangle, circle, box | w, h, r, l, d, t | mode and those values, area, perimeter, area_pi, volume, surface, doubled | |

`docs/examples/course/sat/sat-math/sat-algebra/course-kit-sims.json` has one working step per engine.

### desmos (live) — guided Desmos activity
```json
{"kind": "desmos", "label": "Desmos", "title": "...", "prompt": "Where do the lines cross?",
 "expressions": [{"latex": "y=4(x-3)"}], "viewport": {"xmin": -5, "xmax": 15, "ymin": -5, "ymax": 25},
 "steps": ["Type y=x+9 on line 2.", "Click where the lines cross."],
 "check": {"type": "point", "answer": [7, 16], "tol": 0.01}, "when_faster": "..."}
```
The step shows the prompt, the numbered steps and the graphing calculator inline, with `expressions` and
`viewport` preset. "Check my graph" reads only what the student added (never the preset lines):
- `point`: a point they typed is at the answer, or two of their equations both pass through it.
- `value`: one of their expressions evaluates to the answer (for example `g(-3)`).
- `expression`: one of their lines is the same function (`y = ...`), or, for an equation answer such as a
  circle, the same equation up to a constant factor. Checked at sample points, so any equivalent form passes.

For `point` and `value` the student can also type what they found instead. `tol` defaults to 0.01.
Practice only: nothing is recorded and it never gates, so the answer is sent to the browser. Without a Desmos
key the calculator is hidden and the typed answer (for `point` and `value`) still works. `when_faster` shows
after the first check.

## 4. Questions (knowledge-check templates)

Every graded thing is a `Question`, so practice, the mistake review queue, mastery and games work for every
kind without extra code.

```json
{
  "slug": "sat-lin1-spot-divide",
  "kind": "spot_mistake",
  "skill": "sat-linear-equations",
  "difficulty": "easy | medium | hard",
  "prompt": "what the student is asked",
  "passage": "optional text shown above",
  "table": Table,
  "explanation": "why the answer is right (shown after answering)",
  "data": { ...what the student sees, by kind... },
  "key": { ...the answer key, by kind; never sent before answering... },
  "distractors": {"<choice index>": "trap_code"},
  "feedback": {"<choice index>": "why this wrong choice is tempting"},
  "tags": ["MOD"]
}
```

- `kind` defaults to `mcq`, or `spr` when `spr_answers` is given.
- `distractors` names the slip behind each wrong choice using the shared trap codes (the `trap_codes` list
  in the vendored ACT/SAT diagnostic JSON files, plus `backend/learning/content/trap_codes.json`, which adds
  `partial_division` and `comma_splice`). Unknown codes are errors.
- **The `trap` key.** Structured kinds (everything but `mcq` and `spr`) name their one slip as `key.trap`,
  e.g. `{"wrong_step": 3, "fix": "2x = 16", "trap": "sign_error"}`. Multiple choice uses `distractors`
  instead, so `key.trap` on an `mcq` is an error. A wrong answer's reveal carries `trap: {code, text}`;
  nothing about the trap is sent before answering.
- All indices are **0-based**. Labels shown to students are 1-based (Step 1) or letters (A).

Grading lives in `backend/learning/graders.py`: one grader per kind with `validate`, `is_correct`,
`response_label`, `answer_label` and `public_data`. A malformed response is graded wrong, never an error.

| kind | status | `data` (public) | `key` (server only) | student response |
| --- | --- | --- | --- | --- |
| `mcq` | live | — (uses `choices`, `answer`) | — | `{"choice": 2}` |
| `spr` | live | — (uses `spr_answers`) | — | `{"text": "7/3"}` |
| `spot_mistake` | live | `{"setup": Box, "steps": [{"t", "m"}]}` | `{"wrong_step": 1, "fix": "x = 4"}` | `{"step": 1}` |
| `highlight` | live | `{"prompt", "sentences": [str]}` | `{"sentences": [2]}` (any listed is right) | `{"sentence": 2}` |
| `tap_fix` | live | `{"segments": [str], "fixable": [1], "options": {"1": [str]}}` | `{"segment": 1, "option": 0}` | `{"segment": 1, "option": 0}` |
| `order` | live | `{"items": [str]}` | `{"order": [2, 0, 1]}` | `{"order": [2, 0, 1]}` |
| `graph` | live | `{"mode", "grid": {xmin, xmax, ymin, ymax, step}, "prompt", "graphs"?}` | see below | see below |
| `match` | live | `{"left": [str], "right": [str]}` | `{"pairs": [[0, 1], [1, 0]]}` | `{"pairs": [[0, 1], [1, 0]]}` |

Details:

- **mcq**: 2+ distinct choices; `answer` is the right index.
- **spr**: `spr_answers` lists accepted answers. Numbers compare by exact value, so `14/6` matches `7/3`,
  but a rounded decimal like `2.333` only matches if it is listed too. `−`, spaces and thousands commas
  are ignored.
- **spot_mistake**: 2+ steps; `wrong_step` indexes `steps`; `fix` is the corrected line, shown after.
- **highlight**: 2+ sentences; `key.sentences` lists every acceptable sentence index.
- **tap_fix**: `segments` joined in order make the sentence. `fixable` lists tappable segment indices, each
  with 2+ `options` (one usually repeats the original). The key's segment must be fixable.
- **order**: `items` are written in any order; `key.order` is the right order as item indices. Students see
  the items shuffled (stable per student and attempt, never already solved) as `{"id", "text"}`, and answer
  with ids.
- **match**: every left item is paired exactly once; right items may be decoys.
- **graph**: `grid` needs `xmin < xmax`, `ymin < ymax`, `step > 0`.
  - `"mode": "point"`: key `{"points": [[x, y], ...], "tolerance": 0.25}`; response `{"points": [[x, y], ...]}`,
    same count, each within the tolerance (any order).
  - `"mode": "line"`: key `{"points": [[x1, y1], [x2, y2]], "tolerance": 0.1}` (two different points on the
    line); response two different points, each within the tolerance of that line.
  - `"mode": "pick_graph"`: `data.graphs` lists 2+ graphs (shape set by the player, e.g. `{"fn": "2*x+1"}`);
    key `{"choice": 1}`; response `{"choice": 1}`.

### What is stored

- `Answer`: `correct`, `choice` (mcq), `text` (spr, 40 chars), `response` (the full structured response,
  every kind) and `confidence` (1 guess, 2 unsure, 3 sure, optional).
- `ReviewItem.last_response` keeps the last wrong structured response for the review screen.

Games never use practice questions. Game answers live in the browser, and a practice question's answer must not
reach the browser before the student answers it, so every game keeps its own content.

### The grading path (one path, everywhere)

`practice.record(user, question, …, response, confidence)` →
`graders.is_correct` → `mastery.record_answer` (writes `Answer`) → `practice.update_review` →
`mastery.update_mastery`. Practice sessions and lesson checks both use it.
`practice.public(q, seed)` is what the student sees before answering; `practice.reveal(...)` (answer,
explanation, the student's answer in words, and `solution` = the key for structured kinds) is only sent
after answering.

## 5. Adding a kind

A step kind: add a validator and a `Block` in `backend/learning/blocks.py`, and a `BlockDef` (Player,
Editor, Preview, template, `titled`, `gates`) in `frontend/src/components/learn/blocks/`, listed in
`registry.ts`. A question kind: add a `Grader` subclass to `backend/learning/graders.py` and the value to
`Question.Kind` (a migration). Then document the shape here. Nothing else should need to change.

## 6. Rules for the students' experience

Light theme only; Tailwind tokens only; server-side grading; answer keys never sent before answering.
Accessibility: choices are radio groups; anything draggable has a click and keyboard alternative;
feedback is announced (`aria-live`); motion respects reduce-motion; sounds go through `playSound`.
