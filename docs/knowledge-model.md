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

What reaches the model **today**, and what waits for Lane 2:

| Source | Where it lives | Reaches the model today? |
|---|---|---|
| Practice answers and lesson checks (`learning.mastery.record_answer`, `Answer.objects.create` with no attempt) | `learning.Answer` | **Yes.** A `post_save` signal (`knowledge/signals.py`) applies new answers once, through the `AppliedAnswer` ledger. |
| ACT-DX1 | `learning.Answer` with `attempt` set. Autosaved by `act_dx.save_answer` with `correct=False`; `act_dx.finish` then sets `correct` with `.update()` (no signal). | **No, until Lane 2 calls `apply_attempt`.** `post_save` skips every answer that belongs to an attempt, because at save time it isn't graded yet. |
| SAT-DX1 and legacy diagnostics | `learning.Answer` written by `Answer.objects.bulk_create` in `services.grade` (no signal) | **No, until Lane 2 calls `apply_attempt`.** |
| Full-length and section sittings (T1) | `learning.Answer` with `source` `full_length` / `section` | **No, until Lane 2 calls `apply_attempt`** when a sitting is scored. |
| Game results | `knowledge.SkillEvent` (`source="game"`), grouped by `knowledge.EventRound` | **Yes**, via `POST /api/knowledge/events/`. |

**Sitting answers.** An answer counts as a sitting answer if `attempt_id` is set or its source is `diagnostic`, `full_length` or `section`. Sitting answers are never applied from `post_save`. They are applied once, after grading, by `knowledge.services.apply_attempt(attempt)`:
- It applies every answer of the attempt that is not yet in the `AppliedAnswer` ledger, oldest first, and records each one there.
- Calling it again does nothing.
- **Contract: grading is final only when the attempt is `submitted`.** `apply_attempt` locks the attempt row, re-reads its status, and does nothing (returns 0, writes no ledger rows) unless it is `submitted`. Before that, rows can still be ACT-DX1 autosaves (`correct=False` on every pick) or per-section grades in the T1 runner that the final submit can still change.
  - SAT-DX1 is graded only once, by `services.grade()` after the last module, so it has no per-module case to handle.
  - An abandoned attempt never updates knowledge.
- Once #29 (T1) lands, Lane 2 calls it through `learning/hooks.py` `attempt_graded`, on commit, after `services.grade()`, `act_dx.finish()` and the T1 runner's `finish()`. Until then, sitting answers don't update knowledge. Each of these sets `status = submitted` in the same transaction first, so those call sites need no change.
- Until then, sitting answers simply don't update knowledge. That is safe; counting them before grading would be wrong.

**The ledger.** `AppliedAnswer(answer unique)` records every `learning.Answer` that has been applied, on both paths. It makes the following idempotent:
- re-saves
- `update_or_create` on an existing row
- a retried hook

The backfill reconciles against it. A rolled-back answer rolls back its knowledge update and its ledger row with it. A knowledge failure inside the signal runs in a savepoint: it is logged, and the answer and the caller's transaction survive.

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
  - `seconds` must be a finite number of 0 or more (JSON `1e400`, `Infinity` and `NaN` are rejected); it is capped at 600.
  - `choices` is optional and must be 0 (typed) or 2 to 6. The server decides the value used (`services.GAME_CHOICES`), because fewer options means a bigger guess and weaker evidence, and a client must not inflate it:
    - games with a fixed option count use that count (A or B: 2), whatever the client sends;
    - games whose items have up to n options (duplicates removed) use the smaller of the client's value and n, or 3 when the client sends nothing;
    - a game missing from the map counts as 2;
    - 0 (typed) is refused for games without typed answers, which today is all of them.
  - Any bad result rejects the whole round.
- **Caps:**
  - At most 60 results per round.
  - Game evidence is applied at **weight 0.5**, the same blend as a secondary skill.
  - Per skill, at most **3** results per round and **10** per local day update BKT. Results beyond either cap are still logged, with `applied=false`.
  - A repeated `round_id` returns the existing round (200) and changes nothing.
  - **Games alone never produce Mastered** (orchestrator decision, Dec 18). Game evidence can't raise `p_known` above `GAME_CEILING = 0.90`; Mastered starts at 0.95.
    - Without it, 10 correct game results a day took a fresh skill from 0.30 to 0.943, and two days reached Mastered.
    - A wrong game result still lowers `p_known`.
    - A correct game result never lowers a value already above 0.90.
    - Only practice, test and diagnostic answers can cross into Mastered.
  - Effect per round: one full round takes a fresh skill (0.3) to at most 0.886 (typed items). With A or B it reaches 0.613.
- **Throttle rate** is set on the view class (`EventsThrottle.rate`), so `config/settings.py` (Lane 1) is not touched.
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

**Knowledge goes down, down to a floor.** From 0.9, one wrong answer gives 0.614. From the default 0.3, three wrong answers on a 4-choice item give 0.196, 0.177 and 0.174.

This is standard BKT, which we keep. The learning step adds `(1-p)·p_learn` after every item, so repeated wrong answers settle at a fixed point `p*`, where `update(p*, wrong) = p*`:
- Above `p*`, a wrong answer always lowers `p`. A property test checks this over every difficulty, choice count and weight.
- Below `p*`, a wrong answer raises `p` slightly.

`bkt.wrong_fixed_point()` computes it. With the default parameters:

| Item | Difficulty 1 | Difficulty 3 | Difficulty 5 |
|---|---|---|---|
| Typed (guess 0.05) | 0.158 | 0.168 | 0.178 |
| 2 choices | 0.171 | 0.188 | 0.195 |
| 4 choices | 0.162 | 0.173 | 0.183 |
| 5 choices | 0.161 | 0.171 | 0.182 |

At weight 0.5 the fixed points are the same. So the lowest `p_known` a struggling student shows is about 0.16-0.20, which is level 0 either way.

**Seeds should not go below the floor.** The ACT-DX1 seeding PR should not set any `p_init` (or starting `p_known`) below the item's fixed point; keep seeds at 0.2 or higher. Otherwise the first wrong answer would *raise* knowledge. `bkt.Params` doesn't enforce this, because the fixed point depends on the item. The seeding PR should check it.

**Validation.** `bkt.Params` raises on out-of-range parameters instead of clamping them:
- `p_init` must be 0.001-0.999.
- `p_learn` must be 0-1.
- `p_slip` must be 0.02-0.3.
- `p_guess` must be 0.01-0.6, or null.

`SkillParams` has matching database `CheckConstraint`s. The clamps above apply only to the difficulty-adjusted slip and guess.

**Writes.** A batch of observations (one answer with its secondary skills, an attempt, a game round) locks each skill's row once, in code order. It folds the updates in memory and writes them back with one `bulk_update`. The number of queries does not grow with the number of results.

**Concurrency.** The row is locked (`select_for_update`) for each update.

**Game items.** They use difficulty 3 and weight 0.5. A or B has 2 choices, so its guess is 0.5. That makes a single game answer weaker evidence than a 4-choice test item.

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
- An unseen skill sits at its prior: `p_init` (0.3), or its diagnostic seed when seeding is on (section 4a). With either one, it counts as weak until there is evidence, unless the seed is above 0.4.

Example, from the real edge `BOTH-MATH-U05-S01 → BOTH-MATH-U04-S03 (hard)`: a student weak on both solving quadratics by factoring and factoring is sent to factoring first.

## 4a. Starting levels from the ACT diagnostic (`knowledge/seed.py`)

When `KNOWLEDGE_SEED_SINCE` is set, a skill's starting `p_known` can come from the student's ACT diagnostic instead of `p_init`:
- **Seed.** For each composite section of the diagnostic (English, Math, Reading), the seed is the one `p_known` that makes the predictor's expected section score on the reference form equal the diagnostic's section score. It's clamped to 0.2-0.9, above the wrong-answer fixed point.
- **Which diagnostic.** A skill's start is decided once, when its `SkillKnowledge` row is created. It uses the latest ACT diagnostic submitted by then, and at or after `KNOWLEDGE_SEED_SINCE`.
- **Which skills.**
  - Skills that diagnostic tested start at `p_init` and learn from its answers, so its evidence is never counted twice.
  - Every other ACT English, Math or Reading skill starts at the section seed.
  - Science, whole-test skills and SAT-only skills keep `p_init`.
  - Existing rows are never changed.
- **Storage.** Seeds and the tested skills are stored in the diagnostic's `results["knowledge_seed"]`. `rebuild_user` (`knowledge_backfill`) recomputes them for every eligible diagnostic of the student, from today's mapping and parameters. It also uses each skill's first-observation time. So a rebuild equals live, both now and for rows created after it.
- **The setting.** `KNOWLEDGE_SEED_SINCE` is an ISO date and time with an offset, for example `2026-12-28T09:00:00-05:00`. When it's unset or unparseable, seeding is off; a bad value logs a warning and never raises.
- **Shared rows.** Knowledge rows are shared across tests, so a BOTH student's SAT view shows the ACT seed on BOTH skills.

## 5. Content provider (`knowledge/content.py`)

All access to skills, prerequisites, question tags and game mappings goes through this module:

| Function | Returns |
|---|---|
| `skills()` | `{code: SkillInfo(code, test, section, unit_id, title)}`. `SkillInfo` also has `.whole_test`, `.on_test(test)` and `.section_on(test)`. |
| `skill(code)`, `is_skill(code)` | One skill, or whether a code is a course-map skill |
| `skills_for_test("ACT"\|"SAT")` | That test's own skills plus every BOTH skill |
| `prerequisites(code)` | Every edge as `Prerequisite(skill, prerequisite, strength)` |
| `hard_prerequisites(code)` | The codes of the hard prerequisites |
| `question_tags(question)` | `QuestionTags(primary, secondary, difficulty 1-5, choices, trap_codes, desmos_able, est_seconds, test_format)`, or `None` if the question has no course-map skill yet. `test_format` is the exam the question was written for, `ACT` or `SAT`, never `BOTH`. That is the same rule K0 uses (`question_exam`). |
| `est_seconds(tags, test, section)` | The tag, else the section's official pace (`DEFAULT_SECONDS`) |
| `game_skills(game)` | The set of skills a game is mapped to, or `None` if it isn't mapped yet |
| `clear_cache()` | Drops cached content |

**Fixtures.** `FixtureProvider` reads exact copies of `course-map.csv`, `prerequisites.csv` and `question-skill-map.csv` in `backend/knowledge/fixtures/`.
- `content/` is not in the Docker image, which is why the copies exist.
- `manage.py sync_knowledge_fixtures` refreshes them, and a test fails if they drift from `content/course-map/`.
- Question tags join `question-skill-map.csv` (by `Question.slug`) with fields `learning.Question` already has: `difficulty`, `kind`, `choices` and `distractors` (the trap codes).
- `desmos_able` and `est_seconds` are `None` until K0.
- Game mappings come from `interactives.csv` once Lane 5 adds it. Until then any non-whole-test course-map skill is accepted.

**Source selection (`SOURCE = "db"`, the default).** `provider()` returns `DatabaseProvider` when K0's schema exists, `import_course_map` has loaded course-map skills, **and** `apply_skill_crosswalk` has tagged the questions: no question that `question-skill-map.csv` maps may have a null `map_skill`. Between the two importers, or if the crosswalk failed, the database would tag nothing (the reviewer saw a composite of 17 instead of 32). So the fixtures stay the source, and the log says how many questions are untagged. Otherwise it falls back to `FixtureProvider`, which covers a fresh database, the test database and a branch without K0. `SOURCE = "fixtures"` forces the CSVs.
- Secondary skills come from one bulk map built with the provider. A caller that `prefetch_related("secondary_skills")` (the predictor and behavior collection do) is read from its prefetch instead, so questions newer than the cache cost no extra query each.
- Deploy order: the loaders (`load_act_diagnostic` and others) run before `apply_skill_crosswalk` on every boot, so questions they recreate get tagged again. #34's `deploy/start.sh` already runs loaders, then `import_course_map`, then `apply_skill_crosswalk`. A `map_skill` id the provider hasn't seen is looked up once and remembered, a miss included.
- The choice and the data are cached per process for `CACHE_SECONDS` (300). The importers run in their own process, so web workers pick up a new import within five minutes without a restart. `content.clear_cache()` drops the cache at once in the current process (tests use it).
- A rebuild reads every table inside the rebuild lock (`provider.load()`) before any thread can see the new provider, so no request builds one lazily.
- Each HTTP request reads one snapshot: the first `provider()` call in a request pins that provider until `request_finished` (signals connected in `KnowledgeConfig.ready`), so a refresh mid-request can't mix two versions of the course map.
- Knowledge tests that build questions from CSV slugs force fixtures in `setUpModule`.
- `tests_db_provider.py` runs only when K0's fields exist. It imports the course map and the A01 crosswalk and checks that the DB provider matches the fixtures exactly:
  - 271 skills and whole-test flags;
  - 214 prerequisite edges, with legacy edges ignored;
  - tags for all 131 A01 questions;
  - the same prediction.

**`DatabaseProvider` (K0, as merged in #20):**

| Data | Where it comes from |
|---|---|
| Skills | `Skill` rows with `code` not null (62 legacy rows have none). Section from `Skill.section_code`, unit from `Skill.domain.code`, whole-test from `Skill.is_whole_test` or `Domain.is_whole_test`. |
| Prerequisites | `SkillPrerequisite.skill` / `.prerequisite` / `.strength` (DB columns `from_skill_id` / `to_skill_id`), where both ends have a code. The table also holds 41 legacy edges. |
| Question skill | `Question.map_skill.code`, not `Question.skill` (that stays the legacy app skill) |
| Secondary skills | `Question.secondary_skills` with a code |
| Other question tags | `desmos_able`, `est_seconds` (null until Lane 5 tags them; see `est_seconds()`), `test_format` (ACT or SAT, filled from the exam; the fixtures now follow the same rule) |
| Trap codes | `Question.distractors` |
| Difficulty | easy/medium/hard, mapped to 2/3/4 |
| Game mappings | No table exists for `interactives.csv`, so they still come from the fixture copy |

For the recommender, two things still to note:
- The skill-to-lesson link is `Skill.lesson_slug`.
- Only videos with `status == "published"` count as available.

### What K0 must provide (Lane 2)

The original request:

| Need | Table and field |
|---|---|
| Skill code | `learning_skill.code`: the course-map `skill_id`, unique |
| Test | `learning_skill.test`: `ACT`, `SAT` or `BOTH` |
| Course-map section and unit | Needed to exclude U90/U99 |
| Prerequisites | A through table with `strength` `hard` / `soft` |
| Secondary skills | `Question.secondary_skills` (M2M), 0 to 2 |
| Other tags | `Question.desmos_able`, `Question.est_seconds`, `Question.test_format` |
| Trap codes | Stay in `Question.distractors` (`{"<choice index>": code}`) |
| Difficulty | 1-5, or keep `easy`/`medium`/`hard` |

What K0 (#20, merged) provides, and what `DatabaseProvider` reads:
- **Question skill:** K0 keeps `Question.skill_id` as it is and adds `Question.map_skill_id` (FK to the course-map `Skill`). The provider reads `map_skill_id`, not `skill_id`.
- **Prerequisites:** `SkillPrerequisite(skill, prerequisite, strength)`, filtered on `skill__code__isnull=False`.
- **Units:** `Domain.code` is the unit. `Domain.is_whole_test` marks U90/U99.
- **Difficulty:** stays `easy`/`medium`/`hard`, mapped to 2/3/4.
- **Legacy rows:** skills need `code__isnull=False`, because 62 legacy rows have no code. `SkillPrerequisite` also holds 41 legacy edges, so filter on both ends having a code. The attributes are `skill`/`prerequisite`/`strength`; the DB columns are `from_skill_id`/`to_skill_id`.
- **Sections and whole-test:** section is `Skill.section_code`. Whole-test is `Skill.is_whole_test` or `Domain.is_whole_test`.
- **`test_format`:** K0 fills it from the exam, so it is ACT or SAT, never BOTH. The fixture provider now does the same (`question_exam`).
- **Tags still null:** `desmos_able` and `est_seconds` stay null until Lane 5 tags them. Pacing uses the section's official pace instead, and the Desmos flags skip untagged items.
- **Recommender inputs:** the lesson for a skill is `Skill.lesson_slug`. Only `Video.status == "published"` counts as available.
- **Game mappings:** no DB table exists for `interactives.csv`, so the CSV fixture stays.
- **Where the provider lives:** `DatabaseProvider` (with `SOURCE = "db"` and fallback to the fixtures) shipped in [KM-db] after K0 merged.

## 6. Behavior signals (`knowledge/behavior.py`)

`GET /api/knowledge/behaviors/?test=ACT|SAT` returns the flags per section, with the evidence behind each one. The flags are the fixed list from CONTENT_PLAN section 8.

**Evidence.** The student's most recent 200 answers on that test:
- **Sittings:** any answer with an `attempt`, or source `diagnostic`, `full_length` or `section`.
- **Timed practice:** practice answers that carry `time_ms`.
- **Excluded:** untimed practice, other tests' questions (by `test_format`), and whole-test skills.
- **Blanks in ACT-DX1:** ACT-DX1 writes an answer row only when a choice is picked. So in a submitted diagnostic, questions from served modules that have no row count as blanks.

**Expected time.** A question's `est_seconds`. Until Lane 5 tags it (null everywhere today), the section's official pace from `content.DEFAULT_SECONDS` is used instead:

| Test | Section | Format | Seconds per question |
|---|---|---|---|
| ACT | English | 50 questions in 35 min | 42 |
| ACT | Math | 45 questions in 50 min | 67 |
| ACT | Reading | 36 questions in 40 min | 67 |
| ACT | Science | 40 questions in 40 min | 60 |
| SAT | RW | 54 questions in 64 min | 71 |
| SAT | Math | 44 questions in 70 min | 95 |

| Flag | Rule (per section) |
|---|---|
| `pacing_too_slow` | At least 10 timed answers, and Σ actual / Σ expected ≥ 1.25, with each item's time capped at 3× its expected time |
| `pacing_too_fast` | At least 10 timed answers, ratio ≤ 0.6, and accuracy under 70% |
| `blanks_left` | 2 or more blanks (neither test penalizes a guess) that are at least 5% of the section's items |
| `careless_errors` | At least 8 "should get it" items, where the item's skill has `p_known` ≥ 0.7 (an easy miss on a weak skill is weakness, not carelessness); at least 3 misses; miss rate ≥ 20% |
| `trap_prone` | The same trap code (from `Question.distractors`) picked 3 or more times |
| `desmos_underused` | At least 5 `desmos_able = true` items with recorded Desmos use, used on under 30% of them |
| `desmos_overused` | At least 5 `desmos_able = false` items with recorded use, used on 50% or more of them |
| `passage_time_overrun` | 2 or more passages (3+ timed questions each, in one sitting) taking ≥ 1.5× their expected time (item times capped as for pacing) |

**Desmos flags need two things that don't exist yet:**
- The `desmos_able` tag, which is null until Lane 5 fills it.
- A per-answer record of Desmos use, `Answer.response["desmos_used"]` (bool). This is requested from Lane 2's runner.

Untagged items are skipped, so these two flags stay off until both exist.

**Capped item time.** `time_ms` comes from the client and has no upper bound, so one question left open in an idle tab could flag a whole section (9 × 60 s plus 1 × 3600 s is a 6.2× ratio). Each item therefore counts for at most `ITEM_TIME_CAP = 3` times its expected seconds, and the pacing ratio leaves out the single slowest and the single fastest item (by capped/expected), so neither one idle question nor one instant guess decides the flag. With K0's per-question `est_seconds`, one idle 300-second item would otherwise still decide a 10-item section (9 × 30 s plus that item is 2.05×). Lane 2 has also been asked to put a `max_value` on `time_ms`.

**Acceptance:** a student who averages 1.5× `est_seconds` on ACT Math gets `pacing_too_slow` for MATH, with `time_ratio` 1.5.

## 7. Score predictor (`knowledge/predictor.py`)

`GET /api/knowledge/predicted-score/?form=A01` is labeled "Aptora predicted score". It carries a note that it is an estimate on the ACT 1-36 scale and not an official ACT score (decision 11). It is ACT only, because there are no SAT practice forms yet.

**Reference form.** `form` if given, else A01, else the first ACT form with active English, Math and Reading score tables.

**P(correct) per question:**
- `P = p_eff·(1 − slip) + (1 − p_eff)·guess`.
- `p_eff` is the primary skill's `p_known`, times `(0.5 + 0.5·p_known)` for each secondary skill (half weight, as in updates).
- Slip and guess are the item's difficulty-adjusted values (section 3).
- **Predictive slip is `PREDICT_SLIP_SCALE = 0.2` times the tracking slip**, so 0.02 on a typical item.
  - **Why tracking slip is pessimistic:** BKT's tracking slip (0.1) is deliberately high. It absorbs noise in practice data and keeps one wrong answer from collapsing a strong estimate.
  - **Why prediction needs its own:** prediction needs a calibrated P(correct). A student who has truly mastered a skill misses its test items far less often than 1 in 10. With the tracking slip, mastering everything would predict about 90% raw, which is about 31 on A01.
  - **Result:** with the scaled slip, `p_known = 1` predicts 35 on A01 (E 35, M 36, R 35).
  - **Calibration:** the constant is a launch guess. It gets calibrated, together with the rest of the predictor, against students' spring 2027 Kentucky ACT results (section 8).

**Section score.**
- Expected raw = Σ P, and variance = Σ P(1 − P).
- The scale score is read from the form's active `ScoreTable`, linear between whole raw scores.
- The range is the expected raw ± 1 standard deviation.
- `.5` rounds up.

**Composite.** The rounded average of the E, M and R scores. Science is left out, per decision 5. The range is ± 1 composite SD around the unrounded mean, where composite SD = √(Σ section variances) / 3 in scale space. Each section's scale SD is half the scale width of its ± 1 SD raw range. Averaging the section bounds would assume the three sections move together and overstate the range. The bounds always include the score and stay within 1–36.

**Most points if mastered.**
- For each skill on the section (primary or secondary), the scale-point gain if its `p_known` were 1.
- The top 3 are listed, with gain, number of questions and `p_known`.
- Frequent, weak skills win.
- Whole-test skills are never listed.

**Acceptance on A01:**
- `p_known = 1` everywhere predicts 35.
- `p_known = 0` everywhere predicts 9, which is chance: Σ 1/choices raw converts to 9-10.
- The top skill is the section's most frequent weak skill.

**On the Progress page** (`components/app/KnowledgeProgress.tsx`):
- **Aptora predicted score (ACT).** The composite with its range, each section with its range, and up to 3 skills per section worth at least 0.1 section points if mastered. The note says it isn't an official ACT score.
  - `predicted-score/` also returns `evidence` (the sum of `n_obs`) and `ready`. `ready` is False below `SHOW_FROM_OBSERVATIONS` (10).
  - Until then the page says to answer a few more questions; it never shows a score with no evidence behind it.
- **Test habits.** `behaviors/` also returns `habits` (`recommender.habits`). Each raised flag comes with its label, the same one-sentence evidence the recommender uses, and its fix:
  - the strategy unit or Desmos video;
  - otherwise a timed set, for pacing flags.
  The section is hidden until the student has timed answers on that test.

## 8. Recommender (`knowledge/recommender.py`)

`GET /api/knowledge/next-up/` (students only) returns one pick for the home hub:

```json
{"test": "ACT", "basis": "predicted_points",
 "daily_goal": {"minutes": 30, "done": 12, "met": false},
 "pick": {"kind": "lesson", "title": "Lesson: Factoring", "minutes": 10, "to": "/app/lessons/...",
          "skill": "BOTH-MATH-U04-S03", "for_skill": "BOTH-MATH-U05-S01", "points": 0.4,
          "reason": "Factoring comes first: you need it for Solving quadratics by factoring, which could add a little to your predicted ACT score."}}
```

`kind` is one of `diagnostic`, `full_length`, `section_test`, `strategy`, `review`, `timed_set`, `lesson`, `video`, `simulator`, `game`, `practice` or `course`. `section_test` is what a free-plan student gets instead of a due full-length test once their free one is used (while billing is on). It is ranked with the other picks, never a gate, and isn't suggested again for 14 days after a section test is submitted. `start`, when present, is the POST body for `/api/learning/practice/sessions/`.

**Fallback (little or no published content).** When no candidate below has content (at launch almost nothing is published), the ranking is one fallback pick with `"fallback": true`, so the card is never empty:
- **mixed practice** (`kind: "practice"`, `to: "/app/practice"`, `start: {"mode": "pick"}`) while the test has any practice-pool questions: "Lessons for your weakest skills aren't ready yet, so here's a mixed practice set." (or, when every skill is Mastered, "...so a mixed practice set keeps you sharp.");
- else **the course page** (`kind: "course"`, `to: "/app/courses"`, no length): "Your course page lists every lesson that's ready right now."

A due mistake review, a pacing timed set or a habit fix is real content, so any of them comes before the fallback. `LittleContentTests` (`tests_nextup_wire.py`) covers it. The test is the student's `StudyProfile.primary_exam` (the lead exam for "Both"; the SAT when there is no profile or the student is unsure).

**Order of decisions.**
1. **Diagnostic.** If the student has no submitted diagnostic for their test, the pick is the diagnostic: take it, or finish the one in progress. Without one there is no evidence to rank by.
2. **Full-length test (ACT).** This switches on only once T1's `/api/learning/act-tests/` route resolves. A test in progress is finished first. Otherwise one is due when all of these hold:
   - the test date is 8 to 56 days away (none in the last 7 days: test week is review and timed work, `FULL_LENGTH_MIN_DAYS_LEFT = 7`);
   - the last full-length was 14 or more days ago, or there hasn't been one;
   - an ACT assessment form exists.
   Its length is the form's English, Math and Reading time.
3. **Ranked candidates** (LAUNCH_PLAN §4, completed in [KM-rec2]). The value is **predicted points × (1 − `p_known`)**. Predicted points are composite points on the ACT reference form if the skill were mastered, from `predictor.gains()`. With no reference form (the SAT today), points count as 1, so the value is the weakness alone, and the sentence names no number. `basis` says which was used.
   - **Habit fixes first.** Each behavior flag (section 6) that has content inserts one pick, ranked ahead of skill work until it is done. A habit costs points on every question of the section.
     - **Strategy unit:** an unfinished lesson whose `behaviors`, or its unit's `Domain.behaviors`, include the flag. Units for the flagged section come first, then a whole-test strategy unit.
     - **Desmos flags:** `desmos_underused` and `desmos_overused` get a published `DESMOS`-type video for the test instead.
     - **Order among habit fixes:** by the section's points above guessing × the share of items the habit costs. A flag with no content adds nothing; pacing flags still give a timed set.
   - **Skill work:** every skill on the test short of Mastered (`p_known` < 0.95).
     - **Prerequisite awareness:** a skill with a weak hard prerequisite (< 0.4) is replaced by that prerequisite. The walk goes down until a skill's own hard prerequisites are met (at most 6 steps). The prerequisite ranks by the larger of the two values, and its sentence names the dependent.
     - **Action ladder:** the first step whose content exists.
       1. **Failing checks:** the first-try lesson checks on the skill are failing (at least 2, under half right) and its lesson was started. Lesson checks and last-practice dates come from the last 90 days only (`HISTORY_DAYS`), since this is read on every request. Next is the skill's published **EXP** video, else a `ready` simulator mapped to the skill.
       2. **Lesson in progress:** finish it.
       3. **Lesson not started** (`p_known` < 0.8, not in the test week): the lesson. It is found by the course-map `lesson_slug`, a skill tag, or a legacy skill tag.
       4. **`p_known` < 0.4 with the lesson done:** a **WALK** video, else the **EXP** video.
       5. **`p_known` < 0.8:** skill practice (10 questions at the section pace) or a `ready` game, rotating. The option used least recently goes first, judged by the last practice answer on the skill and the last round of each game; never-used counts as oldest.
       6. **`p_known` ≥ 0.8:** a timed set on the skill's section, one per section. When a pacing flag also asks for a timed set on that section, the pacing one (with its why) replaces it.
     - **Same exam only:** lessons (by their unit's section, or the course-map unit's test), videos (`Video.test`), games and simulators (`interactives.csv` `test`) and practice skills (their section's exam) must be built for the student's test or BOTH. The app's pages for the other exam wouldn't load them.
     - **Drafts:** never picked. Lessons come from the default manager, which hides archived lessons and (with #49) drafts.
     - **Points:** a prerequisite pick's `points` are its own gain; the dependent's appear only in the sentence.
     - **What is never assigned:** only published videos with a playback id and `ready` interactives (`needs_wiring`, `needs_content` and `new_needed` never). A skill with nothing to assign is skipped, and it is never offered past a weak prerequisite.
   - **Mistake review**, when review items on the student's test are due today (missed, and not answered right today). Items from the other exam aren't counted. Value: the largest value among their skills. Length: their `est_seconds`, up to 10 items.
   - **Timed set from pacing flags**, for a section flagged `pacing_too_slow`, `blanks_left` or `passage_time_overrun`. Value: the section's points above guessing × the share of items pacing costs. That share is:
     - 1 − 1/ratio for slow pacing;
     - the blank rate for blanks;
     - (1 − 1/1.5) × the share of passages run over.
4. **Test date and daily goal.**
   - In the last 7 days before the test, no new lessons or videos are offered. Lessons already started can be finished; review, timed sets, games and practice stay.
   - Candidates longer than the minutes left in today's goal (at least 10) rank after those that fit.

5. **Playable now** (`_make_playable`). Every pick that opens a lesson must open one the student can do right now.
   - "Locked" is the lesson page's own rule, called and not copied (`recommender.lesson_locked` uses `learning.courses._chapter_locked`, as `lesson_payload` does): every skill of the lesson's chapter is Not started, with an unstarted lesson and a prerequisite below Familiar that has a published lesson, and the student hasn't started this lesson.
   - A locked pick (lesson, strategy unit, video or simulator) becomes a `lesson` pick for the first lesson the student can open among its unmet prerequisites' lessons, walking down with a cycle guard. Its sentence: "Section order and timing comes first because it unlocks A pacing plan for every section."
   - Several locked picks that need the same lesson give one pick (the highest-ranked). With nothing to open (a prerequisite cycle, or the prerequisite's lesson belongs to the other exam), the pick is dropped; if that leaves nothing, the fallback pick stands in.
   - The Progress page's habit fixes follow the same rule: a habit never links to a locked lesson (a pacing habit then offers its timed set).
6. **The ACT diagnostic's priorities lead** (`_dx_lead`, in `ranked()`, so next-up and plan v1 agree). For `DX_LEAD_DAYS = 7` days after the student's latest submitted ACT diagnostic, the pick for its top priority moves to the front, ahead of habit fixes and everything else, so Today's plan starts with what the results page promised.
   - The top priority is the first entry of the attempt's `priorities.focus_first` that has a pick fitting today's minutes. A pick matches as on the results page (`links.dx_priorities`): it works on one of the category's skills, or on a skill one of them needs first.
   - The pick is the ranking's own (already playable), so the results page link and the plan's first item are the same thing. Its sentence names the priority: "Your diagnostic put Key ideas and details at the top of your list, so start here." (or "...flagged Algebra, and this is the first step toward it." for a prerequisite).
   - The gates still come first. With no matching pick (no content for any priority yet), the order is unchanged. Why a week: the diagnostic is the best evidence on day one; after that, practice answers and habits have had time to say more.

**Reasons.** Each reason is one short sentence in plain language for a high schooler, built only from the facts the pick was made from. No ratios, decimals or percents (shares read "about 3 in 10", point gains are whole points or "a little" under half a point), no skill ids or internal terms, no em dashes. `tests_playable.PlainReasonTests` checks this. Examples:
- "You haven't taken the ACT diagnostic yet, and it shows where to start."
- "Your ACT is in 30 days and your last full practice test was 16 days ago."
- "2 questions you missed are due for review today."
- "Your recent ACT Math answers took longer than the test clock allows."
- "You rushed ACT English: quick answers, about 3 in 10 right."
- "Getting Linear equations down could add about 1 point to your predicted ACT score."
- "You haven't nailed Transitions yet, and this is your next step." (when there is no predictor)
- "You missed 2 of 2 check questions on Solving quadratics by factoring, so this video explains it another way."
- "You're getting Linear equations right, so now try it against the clock."
- "You used Desmos on about 2 in 10 of your recent ACT Math questions where it saves time."

**Acceptance:**
- LAUNCH_PLAN §4: a seeded student gets a lesson first; after failing its checks they get the explainer video; with `pacing_too_slow` they get the section's strategy unit. Covered by `tests_rec2.AcceptanceTests`.
- A student whose hard prerequisite is weak gets the prerequisite skill, not the dependent one: `PrerequisiteTests.test_weak_hard_prerequisite_comes_first`, plus the predicted-points variant.
- A brand-new student gets the diagnostic: `DiagnosticTests.test_brand_new_student_gets_the_diagnostic`.

**Known gap.** 65 of the 271 course-map `lesson_slug`s are longer than `Lesson.slug`'s 50 characters, so those lessons can't be created at their course-map slug yet. A cross-lane row asks Lane 2 for `max_length=120`, matching `Skill.lesson_slug`. Until then, those lessons are found through their skill tags.

## 9. Plan v1 (`knowledge/plan.py`, flag `plan_v1`)

`GET /api/knowledge/plan/` (students only) returns today's items filling the daily goal. While the ops feature flag `plan_v1` is off for the student, it returns `{"enabled": false, "items": []}` and the home hub shows the older rule-based plan (`learning.services.plan_for`). The flag check follows the same rollout rule as `/api/status/`: `knowledge/flags.py`.

**On by default.** `plan_v1` is on for everyone. A flag with no ops row uses `flags.DEFAULTS` (`plan_v1: True`), which a `KNOWLEDGE_FLAG_DEFAULTS` setting can override. A row always wins: to turn plan v1 off, add a `plan_v1` flag in the ops console and leave it disabled (or give it a lower rollout). There is no data migration for it, because a row inserted by `migrate` would differ between the SQLite copy and the freshly migrated Postgres in the cutover (`pg_verify_cutover`).

```json
{"enabled": true, "test": "ACT", "basis": "predicted_points", "daily_minutes": 20, "done_minutes": 0, "goal_met": false,
 "budget_minutes": 20, "limit_minutes": 23, "total_minutes": 22,
 "items": [{"kind": "lesson", "minutes": 10, "reason": "...", "to": "..."}, ...]}
```

Items take the same shape as the next-up pick.

**Budget and limit.**
- While today's goal isn't met, the budget is `max(remaining minutes, 10)`, the same number next-up fits picks to (`ctx.slot`).
- Once the goal is met, the plan is empty and `goal_met` is true, so the hub can say the goal is done. Next-up still offers one optional pick (`FillTests.test_goal_met_means_an_empty_plan_but_next_up_still_offers_one`).
- The hard limit is `floor(budget × 1.15)`, measured against that budget, floor included: 4 minutes left gives a budget of 10 and a limit of 11 (`FillTests.test_cap_is_measured_against_the_floored_budget`). Nothing the fill adds goes past it, including the top-up and its rounding minute.
- **Daily goal:** the profile's `daily_minutes`, with a floor of 5 minutes (`goals.MIN_GOAL_MINUTES`), so a goal of 0 means 5. The 30-minute default applies only when the student has no profile. `recommender.context()` and `goals.check_daily_goal` use the same rule (`goals.goal_minutes`).

**Item lengths:**

| Item | Length |
|---|---|
| Lesson | `Lesson.minutes` |
| Video | The manifest's `target_minutes`, rounded up |
| Mistake review | The due items' `est_seconds` (the section pace when untagged), up to 10 items |
| Skill practice and timed sets | 10 questions at the section's pace |
| Game | 2 minutes |

**Fill:**
1. Go down the recommender's ranking. An item goes in when the plan stays within the limit. Only one item per skill.
2. If 4 or more minutes of the budget are left, add a top-up: a skill-practice set on the weakest skill that has practice questions. It is the largest length (20, 10 or 5 questions) that fits the remainder plus one minute for rounding, and that still fits under the limit.
3. If nothing fits, the plan is empty for today. Next-up still offers its single pick, and the home hub shows the older plan (or that pick) instead of an empty list.
4. **Gates:** when the diagnostic or a due full-length test is the pick, it is the whole plan, and it may run past the limit. Each is a single item the student starts deliberately (`FillTests.test_gates_may_run_past_the_limit`).
5. **Fallback:** when the ranking is only the fallback pick (section 8), that pick is the whole plan, like a gate.

**Acceptance:** a student with 20 daily minutes gets about 20 minutes of items:
- on test fixtures: `FillTests.test_twenty_daily_minutes_gets_about_twenty_minutes`;
- on real content (`load_content` lessons and practice plus form A01), for an ACT and an SAT student: `RealContentTests`. The total is between 16 and 23 minutes, and no item belongs to the other exam: not its `to` path, its `start.skill`, a practice URL's `skill=` or a lesson URL's slug, checked over the plan and every ranked pick.

## 9a. Where the app uses next-up and plan v1

`frontend/src/lib/knowledge.ts` has `nextUp()`, `plan()` and `dxPriorities()`, typed to the responses above. Every link to a pick goes through `components/app/PickLink.tsx`: the `href` is always the pick's `to` (a real page), and a pick with `start` opens that practice session directly, falling back to `to` if it can't start.

**Home hub** (`pages/app/Dashboard.tsx`), once the diagnostic is submitted:
- **Next-up card** (the navy card at the top): the next-up pick's title, its length, "Why this:" and the pick's reason, and a button by kind ("Start lesson", "Watch video", "Start review"...). Before the diagnostic it still sends the student to the diagnostic.
- **Today's plan**, in order of what is available: plan v1's items (each with its length and reason); "You met today's goal" when plan v1 says `goal_met`; the older `plan_for` list from `/api/learning/summary/` when plan v1 is off, failed or returned nothing; the next-up pick alone; the course page. It is never an empty list.

**Lesson end** (`pages/app/Lesson.tsx`, the "Lesson complete" screen): asks next-up after the lesson is saved, so the lesson's own checks already count. It shows the pick and its reason with its button, unless the pick is this lesson. The course order's next lesson (`Lesson.next`) stays as a second button, and is the main one when next-up isn't available.

**ACT-DX1 results** (`pages/app/Results.tsx`): `GET /api/knowledge/dx-priorities/<attempt id>/` (students only; another student's attempt is a 404) returns `priorities.focus_first` in order, each with a `pick` (`knowledge/links.py`):
1. the recommender's best non-fallback pick on one of the category's skills (the course-map tags of the diagnostic's own questions in that category), or one whose dependent is one of them;
2. else skill practice on one of those questions' app skills that has practice questions;
3. else `null`: the priority stays plain text, never a dead link.
The page also has **Start my plan**: plan v1's first item, else the home hub.

**Both models still run side by side.** The rule-based `learning/mastery.py` (levels from `SkillMastery`) still drives the course map, skill pages, lesson locks, `learning/courses.py up_next` (course and unit pages, practice home) and `plan_for` (the hub's fallback plan). The knowledge model drives next-up, plan v1, the predicted score and the Progress page's habits. Removing `mastery.py` is a later PR.

## 10. Content feedback (`knowledge/feedback.py`, weekly)

CONTENT_PLAN section 8. `python manage.py knowledge_item_stats [--days 7] [--out DIR]` runs once a week. Each run:
- stores a `ContentReport`, keeping the newest 12 (`KEEP_REPORTS`) and pruning older ones. The ops console shows it at `/ops/item-stats` (API: `GET /api/knowledge/ops/item-stats/`, ops admins only; `?flagged=1` for flagged rows only, `?download=items|lessons` for CSV);
- writes `item-stats.csv` and `lesson-stats.csv` only when `--out` is given. The scheduled run on Railway writes nothing to disk; the report in the DB has everything, and the ops page downloads it as CSV;
- guards CSV cells, in files and downloads, against formula injection: text starting with `=`, `+`, `-` or `@` gets a leading `'`;
- reads answers as plain values in chunks and loads each Question once, so memory stays flat as answers grow;
- records a `JobRun` (`knowledge_item_stats`).

**What counts.** Answers in the window, each student's **first** answer to each question only. Blanks are counted apart.

**Per question:** answers, share correct, blanks, median time against `est_seconds`, how often each choice is picked, how often each trap code is picked, and share correct for strong and weak students. "Strong" and "weak" are the top and bottom thirds of students by their share correct on their *other* answers in the window (at least 5 other answers).

**Question flags** (a question needs 20 non-blank answers first):
- `everyone_misses`: share correct under 20%.
- `strong_miss_more`: strong students get it right less often than weak ones, with at least 5 in each group. This is the usual sign of a mis-keyed or ambiguous question.
- `wrong_choice_beats_key`: a wrong choice is picked more often than the key.

**Per lesson:** students who completed it and then answered questions on its skills (course-map `lesson_slug`, skill tags, legacy tags). `lesson_needs_work` when at least 5 such students with 20 answers between them still score under 50%.

**Acceptance:** seeded data with a mis-keyed question gets that question flagged (`tests_feedback.ItemFlagTests.test_miskeyed_question_is_flagged`). The flags are prompts for a human review; nothing is changed automatically.

## 11. Analytics events

Both go through `analytics.track()` into our own Event table (decision 10):
- **`game_played`:** tracked on every new `learning.GameRound` (`post_save`). Props: `game`, `score`, `correct`, `answered`, `daily`.
- **`daily_goal_hit`:** tracked once per student per local day, guarded by `knowledge.DailyGoalHit`, which is unique on (user, date). Props: `goal_minutes`, `minutes`, `date`, `detected`.
  - Study time lands through `learning.services.record_study`, which uses `.update()` and fires no signal. So `knowledge.goals.check_daily_goal(user)` runs from `next-up/` and `state/`, checking today and yesterday.
  - Lane 2 is asked to call it right after `record_study`. Then `detected` is `"live"` on the same day; `"later"` means it was noticed on a later request.

## 12. Backfill (`manage.py knowledge_backfill`)

Rebuilds knowledge from scratch, per student. It is used:
- after a BKT parameter change (`SkillParams`);
- after a content mapping change (the crosswalk or the K0 switch);
- to repair knowledge after a failed live update (a provider error in the signal is only logged, so knowledge silently stops moving).

```
python manage.py knowledge_backfill --dry-run           # counts only
python manage.py knowledge_backfill --yes               # every student account (profile role "student") with answers, events or knowledge rows
python manage.py knowledge_backfill --yes --user 12     # one student (repeatable)
```

Only accounts whose profile role is `student` are rebuilt; naming another account with `--user` is refused.

For each student, `services.rebuild_user`, in one transaction with the student's row locked. The lock pauses that student's knowledge writes (answers, game rounds) until their rebuild finishes; other students aren't affected. The command's help says so.
1. Collect the answers the live paths would apply:
   - standalone answers (practice, lesson checks, review);
   - answers of **submitted** attempts.
   Autosaves of open sittings and sitting-source answers with no attempt are left out, as live.
2. Collect the game events with `applied=True`. The per-round and per-day caps stay as recorded.
3. Delete the student's `SkillKnowledge` rows and `AppliedAnswer` ledger rows.
4. Replay everything in **time order**:
   - answers by `created_at`, then pk; events by `created_at`, then id; an answer goes first on a tie;
   - answers use today's question tags; events use `GAME_WEIGHT` under `GAME_CEILING`.
5. Re-ledger every replayed answer.

It never patches incrementally, so knowledge from a deleted answer goes away. A student left with no evidence ends with no rows (the default `p_init`).

Answers within a submitted sitting replay at their own times, not at the submit time. With no other evidence in between, that is the same order as live.

`SkillEvent.choices` (new, nullable) stores the value `game_choices` decided for the round, so replays use the same guess floor. Rows from before it replay with `game_choices(game, None)`, the value live play uses when a client sends none (2 for a-or-b, 4 for beat-ace, 3 for an up-to-4 game), so the backfill matches live (`test_older_events_without_choices_replay_as_live_play_decides`).

Every real run records a `JobRun` (`knowledge_backfill`). A run without `--yes` or `--dry-run` refuses.

**Acceptance:** running it twice gives the same result: identical `SkillKnowledge` rows and ledger, compared exactly (`tests_backfill.BackfillTests.test_running_it_twice_gives_the_same_result`). A rebuild also matches what the live updates produced for the same history.

## 13. Not now

- **Seeding from ACT-DX1.** Done: see section 4a.
- **Fitting parameters per skill with pyBKT.** This waits until there is enough answer data. The fitted values go into `SkillParams`.
- **Calibrating the score predictor against official scores.** Students' spring 2027 Kentucky ACT results are the first real labels.
- **Half-life regression** for review timing.
- **IRT item calibration.** Until then, difficulty stays the authored 1-5 tag.
- **Later PRs in this lane:**
  - the Progress page switching to these levels
