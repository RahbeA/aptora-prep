# Draft lessons (course-map contract)

Lesson drafts written against CONTENT_PLAN sections 4 and 8, keyed by **course-map skill IDs**. `load_content` doesn't read this folder, so nothing here reaches students. Only Rahbe publishes. These files load once Lane 2's loader accepts course-map IDs; that dependency is tracked in `docs/BUILD_STATUS.md`.

Check them with `python3 -I backend/learning/content/course_drafts/validate_drafts.py` (stdlib only, no database). The tests are in `test_validate_drafts.py`.

## Files
`course_drafts/<unit_id>/<skill_id>.json`, one lesson per course-map skill. `ACT-ENG-U90/ACT-ENG-U90-S01.json` is the reference example.

## Lesson
| Field | Rule |
|---|---|
| `slug` | The course map's `lesson_slug` for the first skill |
| `title`, `minutes` | Text; 1 to 60. The loader ignores `minutes` and works out its own (see "What the loader changes") |
| `status` | Always `draft` |
| `unit_id`, `skill_ids` | Course-map IDs. Every skill is in the unit; the file is named after the first skill |
| `behaviors` | From `pacing_too_slow, pacing_too_fast, blanks_left, careless_errors, trap_prone, desmos_underused, desmos_overused, passage_time_overrun`. Required on strategy units (U00, U90, U99) |
| `interactives` | `interactive_id`s from `content/course-map/interactives.csv` mapped to these skills (any status, including `new_needed`) |
| `videos` | Exactly the `video_id`s of the lesson's video steps |
| `steps` | The existing step kinds (`docs/course-system.md`), plus the draft `desmos` step below |
| `questions` | The lesson's own questions (below) |
| `flashcards` | 3 to 10 `{front, back, example?}`. The loader makes a deck named after the slug and adds a cards step |

**Step order (section 4):**
1. Trap spotlight: a `trap` step, or an `idea` step labeled `Trap spotlight` when no trap code fits.
2. Concept (`idea`).
3. Two `worked` steps (easy, then test level).
4. Desmos Playbook only: a `desmos` step.
5. 3 to 5 `check` steps, mixing at least two question kinds.
6. One `mastery` step: count 5 or more, over the lesson's skills.
7. One `cheatsheet`.

`video`, `try` and `sim` steps can go anywhere.

**What the loader changes** (`backend/learning/course_drafts.py`; write the draft in the order above, the validator still checks that order):
- **Step order students see.** The checks are spread through the teaching: opener, the idea, a check, worked example 1, a check, worked example 2, a check, any remaining checks, the mastery check, flashcards, cheat sheet. Checks go easiest first by `difficulty` (ties keep the draft's order). Two videos are never back to back while a check is left to put between them, and there are never more than two steps in a row with nothing to answer while a check is left; when checks are short, the second worked example gives up its check first. A video placed before the idea moves to just after the idea's check. No step's content changes.
- **`minutes`.** Reading at 180 words a minute (step text and flashcards), plus the `target_minutes` of each video that is playable now (published with a Mux ID), plus 45 seconds for each check, each mastery question and each `sim` / `desmos` / `try` activity; rounded to the nearest minute, never under 3. A video that isn't playable yet shows its written `steps`, so those count as reading and its minutes don't; the number goes up at the next load after the video is published. Trap spotlight "try two" questions aren't counted (they come from the bank at run time and may be none).
- **Students part-way through.** When a reload moves a lesson's steps, each student's passed checks and watched videos move with their step, and they resume at the first step they haven't been shown.

**Videos:**
- Every EXP, WALK and DESMOS manifest row in the lesson's unit for its skills needs a `video` step: `{"kind": "video", "provider": "mux", "video_id": <manifest id>, "minutes": <target_minutes>, "steps": [...]}`.
- A unit's STRAT video goes in its S01 lesson.
- The written `steps` are shown until the video is published.

**Mastery pool:** the questions that no step points to. There must be at least `count` of them, all at difficulty 3 or more.

## Question (section 8 tags)
- `slug`: lowercase-hyphen and unique, including against the live course.
- `kind`: any grader kind (`mcq`, `spr`, `spot_mistake`, `highlight`, `tap_fix`, `order`, `match`, `graph`).
- `prompt`, `passage`, `table`, `choices`, `answer`, `spr_answers`, `data`, `key`, `explanation`, `feedback`: same as `docs/course-system.md`.
- `skill_id`: one of the lesson's `skill_ids`.
- `secondary_skill_ids`: 0 to 2 other course-map skills.
- `difficulty`: 1 to 5, where 3 is a typical test question. Lane 2 maps it to the app's easy (1, 2), medium (3) and hard (4, 5).
- `test_format`: `ACT`, `SAT` or `BOTH`.
- `desmos_able`: `true` or `false`.
- `est_seconds`: seconds at test pace.
- `trap_codes`: `{"<wrong choice index>": "<code from traps.csv>"}`. In content units every wrong multiple-choice choice needs one; strategy units tag only where a code fits. Structured kinds use `key.trap`.

## Draft `desmos` step (waits on Lane 2 T3, the Desmos lesson block)
```json
{"kind": "desmos", "label": "Desmos", "title": "...", "prompt": "...",
 "expressions": [{"latex": "y=2x+1"}], "viewport": {"xmin": -10, "xmax": 10, "ymin": -10, "ymax": 10},
 "steps": ["Type ...", "Click ..."], "check": {"type": "point | value | expression", "answer": [3, 7]},
 "when_faster": "One sentence on when Desmos beats hand work and when it doesn't."}
```
`expressions` is the preset state (it may be empty when the student types everything). `check` is what the block reads from the calculator to grade the student: a point `[x, y]`, a number, or an expression.

## Two-solver work (`<unit_id>/solutions/<skill_id>.json`)
For the ops-console publish queue. One file per lesson; the loader never reads `solutions/`.
Each question records `key` (the lesson's current key: `answer` for mcq, `spr_answers` for spr, `key` for the other kinds), two independent solvers' `answer` and `work`, `agree` (true only when both solvers match the key) and `notes`.
A disagreement a reviewer has adjudicated (for example, the key is right and a solver slipped) keeps `agree: false` and adds `"resolved": {"by": "reviewer", "note": "<why the key is right>"}`; the note must be non-empty, and `resolved` is refused on agreed entries. The check reports "N disagreed, M resolved".
Check with `python3 -I backend/learning/content/course_drafts/solutions_check.py`; tests in `test_solutions_check.py`. If you change a lesson's key, re-solve that question and update its solutions entry.
