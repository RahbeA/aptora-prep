# SAT practice forms (S01 to S20)

Full-length, adaptive SAT practice tests, one folder per form. The format follows SAT-DX1 (`../diagnostic/sat_diagnostic_dx1.json`): modules with a stage, routing to an easier or harder module 2, short passages, and student-produced responses in Math. Every question also carries the CONTENT_PLAN section 8 tags.

Check the forms with `python3 -I backend/learning/content/sat/forms/validate_forms.py` (stdlib only, no database). Pass form codes to check only those: `validate_forms.py S01 S02`. The tests are in `test_validate_forms.py`, and they run in the Django suite, so CI fails on a broken form. `manage.py load_sat_forms` loads every form that passes (`--form S01`, `--dry-run`, `--force`); deploy/start.sh runs it. A form is offered to students only once both section files say `status: published`; a draft form loads but stays hidden. For local development, `load_sat_forms --sample` (DEBUG only) loads S99, the fixture copied out to full length, as a published form.

Everything here is original. Never use official College Board questions or passages, or close paraphrases. Questions in these forms must not repeat SAT-DX1's, the ACT forms', `practice.py`'s, the course drafts' or another form's. `python3 -I content/videos/check_originality.py --deep` scans every form's passages, stems and choices against the rest of `backend/learning/content` (the forms themselves are left out of what it compares against). Stock SAT question wording ("Which choice best states the main idea of the text?", the notes stem and the like) and equations under 12 characters don't count; the rest of a stem, every passage and every choice do.

## Files
```
sat/forms/S01/reading_writing.json
sat/forms/S01/math.json
sat/forms/S01/scoring.json
sat/forms/S01/solutions/reading_writing.json
sat/forms/S01/solutions/math.json
```
Form folders are `S01` to `S20`; the validator rejects any other code. `fixtures/S99/` is a tiny example form for the tests only (two questions a module), so it shows every field. It is not a real form; only `load_sat_forms --sample` loads it, as a local sample. `validate_forms.py --root .../fixtures --fixture` accepts its form code, but it still fails on module length; the tests copy it out to full length first.

## Test shape (content/videos/facts.md)
| Section | Modules | Questions a module | Minutes a module |
|---|---|---|---|
| Reading and Writing | `RW1`, then `RW2E` (easier) or `RW2H` (harder) | 27 | 32 |
| Math | `M1`, then `M2E` (easier) or `M2H` (harder) | 22 | 35 |

A student takes module 1 and one module 2 of each section: 54 Reading and Writing and 44 Math questions. Every question is scored: all 27 (Reading and Writing) and all 22 (Math) questions of each module count toward the score. Our forms have no unscored pretest questions. (The real SAT has 2 pretest questions a module, per facts.md, but never says which; we don't copy that.) Don't state other test facts (breaks, tools, entry rules) unless facts.md backs them.

## Section file (`reading_writing.json`, `math.json`)
| Field | Rule |
|---|---|
| `form` | The folder name, `S01` to `S20` |
| `test` | `SAT` |
| `section` | `reading_writing` or `math` (the file name) |
| `version` | Whole number from 1; raise it when you change questions |
| `status` | `draft` until Rahbe publishes (`published`) |
| `notes` | Free text for reviewers, no dashes |
| `routing` | `{"after": "RW1", "easy": "RW2E", "hard": "RW2H", "hard_if_score_at_least": N}` (Math: `M1`, `M2E`, `M2H`). N is the number of module 1 questions right that sends a student to the harder module: 11 to 21 for Reading and Writing, 9 to 17 for Math. That is 40% to 80% of module 1, our own rule (College Board doesn't publish its routing) |
| `modules` | The three modules, in the order above |

## Module
| Field | Rule |
|---|---|
| `id` | `RW1`, `RW2E`, `RW2H`, `M1`, `M2E` or `M2H` |
| `section` | Same as the file |
| `stage` | `1` for module 1, `2` for both module 2 tiers |
| `tier` | `null` on module 1; `easier` or `harder` on module 2 |
| `title`, `directions` | Text the student sees |
| `time_minutes` | 32 (Reading and Writing) or 35 (Math) |
| `passages` | This module's passages (Math: usually `[]`) |
| `items` | Exactly 27 (Reading and Writing) or 22 (Math) questions, numbered 1 up |

## Passage
`{"id", "genre", "source", ...}` plus at least one of:
- `paragraphs`: a list of paragraphs. A blank to fill is `______`.
- `parts`: paired texts, `[{"label": "Text 1", "paragraphs": [...]}, {"label": "Text 2", ...}]`.
- `notes`: a student's notes, one string a bullet.

Optional `table`: `{"headers": [...], "rows": [[...], ...]}` (SAT-DX1 also uses `after_paragraph` and `caption`).

Passage IDs are `<form>-<module>-P<nn>` in module order, for example `S01-RW1-P01`. Every passage is used by a question in its module. `genre` and `source` are never empty. `source` says the text was written for Aptora; if it names invented people, places or studies as fact, say they're fictional, as SAT-DX1 does.

## Question
| Field | Rule |
|---|---|
| `id`, `num` | `<form>-<module>-<nn>` and its number, for example `S01-M2H-07` and `7` |
| `type` | `mcq`, or `spr` (student-produced response, Math only) |
| `passage` | One passage ID (a string) from the same module. Required on Reading and Writing |
| `table` | Optional, on Math questions: `{"headers", "rows"}` |
| `stem` | The question |
| `choices`, `answer` | `mcq`: exactly 4 different choices and the right choice's index, 0 to 3. `spr`: both `null` |
| `spr_answers` | `spr` only: the exact answer as strings, such as `["17.5", "35/2"]` (integers, decimals, fractions, optional minus). See "Student-produced responses" below |
| `common_wrong` | `spr` only, optional: `{"<wrong answer>": "<trap code>"}`. A wrong answer is never one the runner grades right (equal to the key as a number, or the key cut short to fit the box) |
| `explanation` | Why the key is right and why the tempting wrong answers are wrong |
| `skill` | The SAT category code SAT-DX1 uses (`craft.words_in_context`, `lin.systems`, ...; the list is `SKILL_MAP` in `learning/content/sat_diagnostic.py`). The score report groups by it. Its prefix matches the section: `craft`, `info`, `conv` and `expr` are Reading and Writing; `lin`, `adv`, `data` and `geom` are Math |
| `skill_id` | Exactly one primary course-map skill: an `SAT` or `BOTH` skill of the section (Reading and Writing: `SAT-RW`, `BOTH-ENG` or `BOTH-READ`; Math: `SAT-MATH` or `BOTH-MATH`), never a strategy unit (U00, U90, U99) |
| `secondary_skill_ids` | 0 to 2 other course-map skills the question also needs, each `SAT` or `BOTH` (never ACT only) |
| `difficulty` | 1 to 5, where 3 is a typical test question |
| `trap_codes` | `mcq`: `{"<wrong choice index>": "<trap code>"}` for every wrong choice. `spr`: `{}` |
| `desmos_able` | `true` or `false`: whether Desmos is a real shortcut. Always `false` on Reading and Writing (no calculator there) |
| `est_seconds` | Expected time at test pace, 10 to 600 |
| `test_format` | `SAT` |
| `tags` | Optional free tags, as in SAT-DX1 |

Trap codes come from `content/course-map/traps.csv` and must fit the question's section: the trap's row lists the skill, or another skill of the same section on SAT or BOTH (the same rule as `validate_drafts.py`).

No letter may be the key for more than 40% of a module's multiple-choice questions. (The check skips a module with fewer than 8 multiple-choice questions, such as the fixture.)

### Student-produced responses
These follow the Bluebook entry rules in facts.md:
- An answer has at most 5 characters when positive and 6 when negative (the minus sign is the 6th). Every string in `spr_answers` must fit, so the student can enter it. Pick numbers whose exact answer fits as a fraction or a decimal, such as `35/2` or `17.5`.
- No zero denominators.
- List the exact value only: the fraction, its exact decimal when that fits, or both. Never a rounded or truncated copy such as `.6667` for `2/3`.
- The runner grades any entry equal to a listed answer as a number right (`24/2`, `12.0` and `12` all match `12`). For a decimal that doesn't fit the box, it also accepts the value truncated or rounded at the last digit that fits, with or without a leading 0: for `2/3`, `.6666`, `.6667`, `0.666` and `0.667`. You don't list those.

Dashes: em dashes may appear only in the text a student reads as test content (passages, stems, choices, a passage's notes), for example in a punctuation question. Never in explanations, directions, titles, the section's `notes`, solutions or the scoring `method`. En dashes and `--` never.

## Scoring (`scoring.json`)
```json
{
  "form": "S01",
  "test": "SAT",
  "is_estimated": true,
  "method": "How the tables were made",
  "total": {"min": 400, "max": 1600, "rule": "sum of the two section scores"},
  "sections": {
    "reading_writing": {"max_raw": 54, "raw_to_scale": {"easier": [55 scores], "harder": [55 scores]}},
    "math": {"max_raw": 44, "raw_to_scale": {"easier": [45 scores], "harder": [45 scores]}}
  }
}
```
- The raw score is the questions right in module 1 plus the module 2 the student took. The table is picked by that module 2's tier, and entry `r` is the scale score for raw `r`.
- Scale scores are multiples of 10 from 200 to 800 that never go down as raw goes up. Raw 0 scores 200, and a perfect raw on the harder tier scores 800.
- At the same raw score, the harder tier never scores below the easier one.
- Our own rule for these tables (not a College Board figure): the easier tier's top score is below 800, and the two tiers' tables are never the same.
- `is_estimated` stays `true` until the tables are equated against real student results. The score report labels these scores as estimates.

## Solutions (`solutions/<section>.json`)
The two-solver work, in the same shape as `course_drafts/*/solutions/`:
```json
{"form": "S01", "section": "math", "questions": [
  {"id": "S01-M1-01", "key": 0, "solver_a": {"answer": 0, "work": "..."}, "solver_b": {"answer": 0, "work": "..."},
   "agree": true, "notes": ""}
]}
```
- List every question of the section, in module order (`RW1`, `RW2E`, `RW2H`).
- `key` is the question's current key: `answer` for `mcq`, `spr_answers` for `spr`.
- `agree: true` only when both solvers' answers match the key. `spr` answers compare as numbers, so `12.0` matches `12`.
- A disagreement has `agree: false` and notes, and may carry `resolved: {"by": ..., "note": ...}` once a reviewer settles it.
- The two solvers work independently, and each writes up their own `work`: solver A's and solver B's `work` may not be identical (compared after normalising whitespace, as `solutions_check.py` does for lessons). Similar write-ups are fine.
