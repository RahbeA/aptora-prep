# Aptora course system

The single reference for anyone (or any job) that writes course content. Content is data: adding a
lesson, check or question never needs new code. If a shape below can't express what you need, that is a
new kind, and a kind is code (see "Adding a kind").

Status key: **live** works today · **graded** the server grades it, the student player comes in a later
phase · **planned** shape agreed, not built yet.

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

### Planned step kinds (phase 3)
```
video      {provider: youtube|cloudflare|mux, video_id, title, minutes, chapters: [{t: seconds, label}],
            captions_url?, practice: [question slugs]}       empty video_id shows "video coming soon"
sim        {engine, config, prompt, tasks?: [str]}           engines: graph first; later unit_circle,
                                                              geometry, sentence_builder, passage_annotator, data_explorer
cheatsheet {title, sections: [{heading, items: [Box | str]}]} also collected into a printable unit page
cards      {deck: deck slug}
trap       {code, title, body, fix: [str], examples?: [question slugs]}   no examples → 2 bank questions using that trap code
mastery    {skills: [slugs], count, pass_pct}                 runs a practice session in "mastery" mode
```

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
  in the vendored ACT/SAT diagnostic JSON files). Unknown codes are errors.
- All indices are **0-based**. Labels shown to students are 1-based (Step 1) or letters (A).

Grading lives in `backend/learning/graders.py`: one grader per kind with `validate`, `is_correct`,
`response_label`, `answer_label` and `public_data`. A malformed response is graded wrong, never an error.

| kind | status | `data` (public) | `key` (server only) | student response |
| --- | --- | --- | --- | --- |
| `mcq` | live | — (uses `choices`, `answer`) | — | `{"choice": 2}` |
| `spr` | live | — (uses `spr_answers`) | — | `{"text": "7/3"}` |
| `spot_mistake` | graded | `{"setup": Box, "steps": [{"t", "m"}]}` | `{"wrong_step": 1, "fix": "x = 4"}` | `{"step": 1}` |
| `highlight` | graded | `{"prompt", "sentences": [str]}` | `{"sentences": [2]}` (any listed is right) | `{"sentence": 2}` |
| `tap_fix` | graded | `{"segments": [str], "fixable": [1], "options": {"1": [str]}}` | `{"segment": 1, "option": 0}` | `{"segment": 1, "option": 0}` |
| `order` | graded | `{"items": [str]}` | `{"order": [2, 0, 1]}` | `{"order": [2, 0, 1]}` |
| `graph` | graded | `{"mode", "grid": {xmin, xmax, ymin, ymax, step}, "prompt", "graphs"?}` | see below | see below |
| `match` | graded | `{"left": [str], "right": [str]}` | `{"pairs": [[0, 1], [1, 0]]}` | `{"pairs": [[0, 1], [1, 0]]}` |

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
