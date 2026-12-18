# Knowledge model (v1)

The knowledge model estimates, for each student and each course-map skill, the probability that the student knows the skill (`p_known`). Later PRs use that estimate for the score predictor, the "next up" recommender and plan v1. This page covers the core: evidence, BKT, prerequisites, the content contract and how the model switches to Lane 2's K0 tables.

Code: `backend/knowledge/`. Tests: `backend/knowledge/tests.py`.

## 1. Skills and keying

- Every skill is a course-map `skill_id`, for example `BOTH-MATH-U05-S02`. The model tracks exactly the 271 skills in `content/course-map/course-map.csv` and nothing else.
- **Keying decision:** `SkillKnowledge.skill`, `SkillEvent.skill` and `SkillParams.skill` are `CharField(max_length=32)` holding the `skill_id`. They are not foreign keys to `learning.Skill`.
  - Course-map IDs never change once committed (see `map_data.py`). `learning.Skill` rows are being re-imported and crosswalked by K0, so their primary keys are the unstable part.
  - With a string key, K0 merging needs **no data migration**: every stored row already holds the code K0 writes to `Skill.code`.
  - If we later want database-level integrity, add `ForeignKey(learning.Skill, to_field="code", db_column="skill", db_constraint=...)` on the same column. That is a schema-only change: the column and its values stay the same.
  - Codes are validated against the provider when written (the events API rejects unknown codes).
- **BOTH skills** have one knowledge row. The ACT view and the SAT view both read it, so an answer on a BOTH skill moves both together.
- **Whole-test skills** (units `ACT-ENG-U90`, `ACT-ENG-U99`, `SAT-RW-U90`, `SAT-RW-U99`) carry section ENG/RW in the map but are strategy and test-week lessons. They have knowledge rows like any skill, but they are left out of section mastery and will be left out of the predictor. Games can't report them.
- Section on each test: ACT uses the course-map section. SAT folds `ENG` and `READ` into `RW`.

## 2. Evidence

| Source | Where it lives | How it reaches the model |
|---|---|---|
| Answers (diagnostic, practice, lesson checks, full-length, section sittings) | `learning.Answer` (Lane 2) | A `post_save` signal in `knowledge/signals.py` calls `services.apply_answer`. `learning` is never modified. A knowledge failure is logged and never loses the answer. |
| Game results | `knowledge.SkillEvent` (`source="game"`), grouped by `knowledge.EventRound` | `POST /api/knowledge/events/` |

`SkillEvent` holds evidence that is not an `Answer`. Answers stay in `learning.Answer`, so the later backfill command replays both logs in time order.

### `POST /api/knowledge/events/`

```json
{"game": "a-or-b", "round_id": "<uuid made by the client>",
 "results": [{"skill": "BOTH-ENG-U02-S05", "correct": true, "seconds": 4, "choices": 2}]}
```

- **Permissions:** `IsAuthenticated` plus student-only (parents get 403), set explicitly on the view. Session auth with CSRF.
- **Throttle:** 30 rounds a minute per user.
- **Validation:**
  - `game` must be in the game catalog.
  - Every `skill` must be a course-map skill and not a whole-test skill.
  - Once `interactives.csv` lists the game, every `skill` must be mapped to it.
  - `correct` must be a boolean.
  - `seconds` must be a number of 0 or more; it is capped at 600.
  - `choices` must be 0 (typed) or 2 to 6. It defaults to 2.
  - Any bad result rejects the whole round.
- **Caps:**
  - At most 60 results per round.
  - Only the first 10 results per skill in a round update BKT. The rest are logged with `applied=false`.
  - A repeated `round_id` returns the existing round (200) and changes nothing.
- **Response:** `201 {"round", "events", "created": true}`.

`GET /api/knowledge/state/?test=ACT|SAT` returns every skill on that test's course with `p_known`, `n_obs` and the display level, plus section averages without whole-test skills. Progress and the recommender will build on it.

## 3. BKT v1 (`knowledge/bkt.py`)

**Parameters.** Each skill has `p_init`, `p_learn`, `p_slip` and `p_guess`, stored in `SkillParams`. A skill without a row uses the defaults:

| Parameter | Default |
|---|---|
| `p_init` | 0.3 |
| `p_learn` | 0.15 |
| `p_slip` | 0.1 |
| `p_guess` | 1 / number of choices; 0.05 for typed answers |

**Difficulty.** Difficulty runs from 1 to 5, and 3 is a typical test item. Each level above 3 adds 25% to slip and takes 15% off guess. Each level below 3 does the opposite.
- Slip is clamped to 0.02-0.3.
- Guess is clamped to 0.01-0.6.

**One update.**
1. Posterior.
   - After a correct answer: `p(1-s) / (p(1-s) + (1-p)g)`.
   - After a wrong answer: `p·s / (p·s + (1-p)(1-g))`.
2. Learning: `p += (1-p)·p_learn`.
3. Weight. The primary skill gets the full update. Each secondary skill (at most 2) moves half way from its old value to the full update.
4. Clamp to 0.001-0.999.

**Knowledge goes down.** From the default 0.3, three wrong answers on a 4-choice item give 0.196, 0.177 and 0.174. From 0.9, one wrong answer gives 0.614.

**Concurrency.** The row is locked (`select_for_update`) for each update.

**Game items.** They use difficulty 3. A or B has 2 choices, so its guess is 0.5. That makes a single game answer weaker evidence than a 4-choice test item.

**Question tags.** These come from the provider:
- Difficulty maps from today's `easy`/`medium`/`hard` to 2/3/4.
- An item counts as typed if it is not an MCQ, or if it has no choices.

### Display levels (the existing 0-3 levels in `learning/mastery.py`)

| p_known | Level |
|---|---|
| < 0.4 | 0 Not started |
| 0.4 to 0.7 | 1 Familiar |
| 0.7 to 0.95 | 2 Proficient |
| ≥ 0.95 | 3 Mastered, unless a `hard` prerequisite is below 0.4, in which case 2 |

The existing `SkillMastery` levels are not changed by this PR. Progress switches to these levels in a later PR.

## 4. Prerequisites

`services.prerequisite_first(user, skill)` decides what to study first:
- If the skill is weak (below 0.4) and at least one of its `hard` prerequisites is also weak, it returns the weakest such prerequisite.
- Otherwise it returns the skill itself.

Other rules:
- `soft` edges are ignored.
- It walks one step only. The recommender decides how far down the graph to go.
- An unseen skill sits at its `p_init` (0.3), so it counts as weak until there is evidence.

Example, from the real edge `BOTH-MATH-U05-S01 → BOTH-MATH-U04-S03 (hard)`: a student weak on both solving quadratics by factoring and factoring is sent to factoring first.

## 5. Content provider (`knowledge/content.py`)

All access to skills, prerequisites, question tags and game mappings goes through this module:

| Function | Returns |
|---|---|
| `skills()` | `{code: SkillInfo(code, test, section, unit_id, title)}`. `SkillInfo` also has `.whole_test`, `.on_test(test)` and `.section_on(test)`. |
| `skill(code)`, `is_skill(code)` | One skill, or whether a code is a course-map skill |
| `skills_for_test("ACT"\|"SAT")` | That test's own skills plus every BOTH skill |
| `prerequisites(code)` | Every edge as `Prerequisite(skill, prerequisite, strength)` |
| `hard_prerequisites(code)` | The codes of the hard prerequisites |
| `question_tags(question)` | `QuestionTags(primary, secondary, difficulty 1-5, choices, trap_codes, desmos_able, est_seconds, test_format)`, or `None` if the question has no course-map skill yet |
| `game_skills(game)` | The set of skills a game is mapped to, or `None` if it isn't mapped yet |
| `clear_cache()` | Drops cached content |

**Today (`SOURCE = "fixtures"`).** `FixtureProvider` reads exact copies of `course-map.csv`, `prerequisites.csv` and `question-skill-map.csv` in `backend/knowledge/fixtures/`.
- `content/` is not in the Docker image, which is why the copies exist.
- `manage.py sync_knowledge_fixtures` refreshes them, and a test fails if they drift from `content/course-map/`.
- Question tags join `question-skill-map.csv` (by `Question.slug`) with fields `learning.Question` already has: `difficulty`, `kind`, `choices` and `distractors` (the trap codes).
- `desmos_able` and `est_seconds` are `None` until K0.
- `test_format` is the primary skill's `test`.
- Game mappings come from `interactives.csv` once Lane 5 adds it. Until then any non-whole-test course-map skill is accepted.

**After K0 (`SOURCE = "db"`).** `DatabaseProvider` reads the K0 tables and exposes the same attributes. It is a stub today, because it will be written against K0's merged field names. Switching needs no data migration, because rows are keyed on the same codes.

### What K0 must provide (Lane 2)

| Need | Table and field |
|---|---|
| Skill code | `learning_skill.code`: the course-map `skill_id`, unique, not null for course-map skills |
| Test | `learning_skill.test`: `ACT`, `SAT` or `BOTH` |
| Course-map section | `ENG`, `MATH`, `READ`, `SCI` or `RW`, as in the CSV, on the skill or its unit |
| Unit | The skill's course-map `unit_id` (for example `ACT-ENG-U90`), on the skill or a unit row with a `code`. Needed to tell whole-test skills apart. |
| Title | `learning_skill.name` |
| Prerequisites | A through table with `skill_id`, `prerequisite_id` (both FK to `learning_skill`) and `strength` in `hard` / `soft` |
| Primary skill | `learning_question.skill_id`, retagged to the course-map skill by `apply_skill_crosswalk` |
| Secondary skills | `Question.secondary_skills` (M2M to `Skill`), 0 to 2 |
| Difficulty | 1 to 5. If K0 keeps `easy`/`medium`/`hard`, the provider keeps mapping them to 2/3/4. |
| Trap codes | `Question.distractors`: `{"<choice index>": trap code}`, as today |
| Other tags | `Question.desmos_able` (bool), `Question.est_seconds` (int), `Question.test_format` (`ACT`/`SAT`/`BOTH`) |

`question_tags` does not need anything new for `kind` and `choices`: they exist today.

## 6. Not now

- **Seeding `p_init` from ACT-DX1.** A later PR writes each student's starting `p_known` from their diagnostic, by skill.
- **Fitting parameters per skill with pyBKT.** This waits until there is enough answer data. The fitted values go into `SkillParams`.
- **Calibrating the score predictor against official scores.** Students' spring 2027 Kentucky ACT results are the first real labels.
- **Half-life regression** for review timing.
- **IRT item calibration.** Until then, difficulty stays the authored 1-5 tag.
- **Later PRs in this lane:**
  - behavior signals
  - the score predictor
  - the recommender
  - plan v1 (`plan_v1` flag)
  - the content feedback job
  - the backfill command
  - `game_played` / `daily_goal_hit` events
  - the Progress page switching to these levels
