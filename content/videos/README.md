# Video manifest

`manifest.csv` lists every video the ACT and SAT courses need, one row per video, in the fixed format of CONTENT_PLAN section 5. `specs/<video_id>.md` holds one spec per video, using the section 5 template. Rahbe makes the videos himself with Claude, outside this repo. Lane 5 writes the manifest and the specs. No lane generates, renders, voices or uploads a video.

Lane 2's `import_video_manifest` reads `manifest.csv` by its column names, so the columns, the ID pattern and the status values never change without Rahbe's approval.

## Rows without a spec: `status=planned`

Rahbe approved a new first status value, `planned` (2026-12-17), and CONTENT_PLAN section 5 now lists it:
- `planned` means the video is listed but has no spec yet. `spec_path` and `mux_playback_id` stay empty.
- When its spec is written, Lane 5 sets `status=spec_ready`, fills `spec_path` with `content/videos/specs/<video_id>.md`, and sets `updated_at` to that day's date.
- An empty status is invalid.
- Rahbe's video process only picks up `status=spec_ready`, and only `published` videos play in lessons, so `planned` rows are never made or shown.

## How the rows were built

The manifest was generated once from `content/course-map/course-map.csv` and `traps.csv`. From now on it is edited by hand. IDs never change, and a retired video gets `status=retired` and keeps its row.

| Type | Rows | Rule | `target_minutes` |
|---|---|---|---|
| `STRAT` | 11 | One per strategy unit in section 3: ACT Strategy (`ACT-ENG-U90`), the five section strategy units (`*-U00`), SAT Strategy (`SAT-RW-U90`), the Desmos Playbook (`BOTH-MATH-U00`) and the two Test Week units (`*-U99`). | 15 for whole-test strategy, 12 for section strategy and the Desmos Playbook, 8 for Test Week |
| `UNIT` | 51 | One per course-map unit, listing every skill in the unit. | 4 + 2 per skill, kept from 10 to 20 |
| `EXP` | 271 | One per course-map skill. | 5, or 4 for strategy and Test Week lessons |
| `WALK` | 271 | Content skills only (not strategy, Desmos Playbook or Test Week lessons): 3 for skills with 40 or more ACT form questions, 2 for 15 to 39, 1 otherwise. | 3 |
| `DESMOS` | 44 | One per Desmos Playbook technique (11), plus one per `desmos_able` math skill (33, listed below). A `BOTH` skill's Desmos video serves both tests. | 3 |
| `TRAP` | 99 | One per trap code in `traps.csv`. Every trap is mapped to skills whose lessons open on it (trap spotlight). | 2 |

Total: 747 rows (ACT 338, BOTH 369, SAT 40).

**`test` and `section`** are always the course map's values for the row's unit. A `BOTH` skill gets one `BOTH` video that is used in both courses.

**`lesson_slugs`** are the course map's `lesson_slug` values for the row's `skill_ids`. A skill-level Desmos video also lists its Desmos Playbook technique in `skill_ids`, but it only appears in the math skill's lesson.

**`depends_on`**:
- `WALK` depends on the skill's `EXP`.
- Each Desmos Playbook technique video after the first depends on `BOTH-MATH-U00-S01-DESMOS-01` (typing equations correctly).
- A skill's `DESMOS` video depends on its technique's video and on the skill's `EXP`.
- A `UNIT` video depends on its unit's `STRAT` (for strategy units) and on its skills' `EXP` videos of the same or higher priority.
- Nothing depends on a video with a lower priority, so a priority 1 video is never blocked by a priority 2 one.

**`TRAP` IDs** start with the first skill listed for the trap in `traps.csv` and are numbered in trap-code order within that skill. `skill_ids` lists every skill the trap is mapped to.

## Priorities

| Priority | Meaning (section 5) | What got it | Rows |
|---|---|---|---|
| 1 | Needed for launch | The ACT strategy units, the Desmos Playbook, and the top-ranked ACT skills (below) | 76 |
| 2 | Rest of ACT | Every other ACT and `BOTH` video, including ACT Science | 609 |
| 3 | SAT | SAT-only skills and units, and the SAT strategy units | 36 |
| 4 | Nice to have | The UNIT videos of the 11 strategy units (their `STRAT` video already covers the unit); the 11 Desmos Playbook `EXP` videos (each technique's `DESMOS` video is that lesson's explainer); and the videos for the two legacy English item types, idioms and paragraph ordering, which Rahbe kept as low-priority floor items | 26 |

**Priority 1 in detail (76 videos):**
- ACT strategy units: the `STRAT` video and one `EXP` per lesson for ACT Strategy (`ACT-ENG-U90`), ACT English, Math and Reading Strategy (`*-U00`) and ACT Test Week (`ACT-ENG-U99`): 5 `STRAT` + 35 `EXP`.
- The Desmos Playbook: its `STRAT` video and its 11 technique `DESMOS` videos.
- **The top-ranked ACT skills:** the top 4 English, top 4 Math and top 4 Reading skills by the course map's `priority` rank, which orders ACT English, Math and Reading skills by ACT form question count. Each gets its `EXP` and its first `WALK` (24 videos). The other `WALK` videos for these skills are priority 2.
  - English: `BOTH-ENG-U01-S01` transitions, `ACT-ENG-U01-S04` essay goals, `ACT-ENG-U01-S01` relevance, `ACT-ENG-U03-S02` redundancy.
  - Reading: `BOTH-READ-U01-S02` details, `BOTH-READ-U01-S03` inferences, `BOTH-READ-U02-S03` function of a sentence or paragraph, `BOTH-READ-U01-S01` central idea.
  - Math: `BOTH-MATH-U06-S01` function notation, `ACT-MATH-U02-S06` sequences, `BOTH-MATH-U08-S01` mean, median and mode, `BOTH-MATH-U07-S04` percents.

**Why this cutoff.** The 8 English and Reading skills are exactly the course map's overall top 8. Those are the lessons CONTENT_PLAN section 6 drafts by Jan 3, so their videos are ready when the lessons are. A pure top-N by question count would have no Math skill until rank 64, because ACT form counts come from templated item families and Math spreads its 45 questions over many more skills. So the cutoff takes the top 4 per section instead of the top 12 overall. ACT Science Strategy is priority 2 because Science is out of launch scope (LAUNCH_PLAN decision 5). If Rahbe confirms Kentucky's March 2027 ACT includes Science, `ACT-SCI-U00-STRAT-01` and its 5 `EXP` videos move to priority 1.

## `desmos_able` math skills

`DESMOS` videos exist for these skills. The technique in brackets is the Desmos Playbook lesson the video builds on.

- Linear: `BOTH-MATH-U01-S01` (S02), `U01-S02` (S06), `U01-S03` (S07), `U01-S06` (S02), `U02-S02` (S01), `U02-S04` (S09), `U02-S06` (S07)
- Systems: `BOTH-MATH-U03-S01` (S03), `U03-S02` (S06), `U03-S03` (S03), `U03-S04` (S07), `U03-S05` (S03)
- Polynomials and quadratics: `BOTH-MATH-U04-S03` (S04), `U05-S01` to `U05-S04` (S04)
- Functions: `BOTH-MATH-U06-S02` (S05), `U06-S03` (S05), `U06-S04` (S04), `U06-S05` (S02), `U06-S06` (S06), `U06-S07` (S10)
- Data and circles: `BOTH-MATH-U08-S04` (S05), `BOTH-MATH-U11-S04` (S08)
- ACT only: `ACT-MATH-U02-S01` (S10), `U02-S04` (S02), `U02-S05` (S01), `U02-S08` (S10), `U02-S09` (S07), `U03-S01` (S06), `U03-S04` (S02), `ACT-MATH-U04-S01` (S08)

Lessons use the same list for their "Desmos way" step (CONTENT_PLAN section 4).

## Validator

```
python3 -I content/videos/validate_manifest.py                 # the real files
python3 -I content/videos/validate_manifest.py --root <dir>     # a copy: <dir> holds course-map/ and videos/
python3 -I content/videos/test_validate_manifest.py             # 51 corruption tests, run in temp copies
python3 -I content/videos/check_originality.py --deep        # copy scan against backend/learning/content
```

It checks:
- **Columns**: exactly the section 5 columns, in order, and every row has all of them.
- **`video_id`**: matches `<skill_id or unit_id>-<TYPE>-<2 digits>` (numbers start at 01), is unique, and its type part equals `type`.
- **Units**:
  - `unit_id` is a unit in `course-map.csv`, including the approved whole-test units `ACT-ENG-U90`, `ACT-ENG-U99`, `SAT-RW-U90` and `SAT-RW-U99`.
  - The unit part of the `video_id` equals `unit_id`.
  - `EXP`, `WALK`, `DESMOS` and `TRAP` IDs start with a real skill whose unit is `unit_id`.
  - `STRAT` and `UNIT` IDs start with the unit itself.
  - `STRAT` videos belong only to strategy units (`U00`, `U90`, `U99`).
- **Course map**:
  - `test` and `section` equal the course map's values for the unit.
  - Every `skill_ids` entry is a course-map skill.
  - For `UNIT`, `EXP` and `WALK` videos, every skill is in the row's unit. **`STRAT`, `DESMOS` and `TRAP` videos may list skills from other units and other tests:** a trap or a Desmos technique can belong to lessons anywhere in the course. Their first skill (the ID prefix) still pins the unit, test and section.
  - An `EXP` lists exactly its own skill. Skill-level videos list their own skill first. A `UNIT` lists every skill in its unit. A `STRAT` lists at least every skill in its unit.
- **`lesson_slugs`**: each is a course-map `lesson_slug` and belongs to one of the row's `skill_ids`.
- **Values**:
  - `type` and `status` take the section 5 values, and an empty `status` is rejected. A `planned` row has an empty `spec_path` (and `updated_at`, if set, is an ISO date).
  - Every other status needs `spec_path`, pointing to a spec file that exists, and an ISO `updated_at`. A `retired` row may have an empty `spec_path`.
  - `mux_playback_id` stays empty before `uploaded`, and `uploaded` and `published` need one.
  - `priority` is 1 to 4.
  - `target_minutes` is a number inside its type's range from the section 5 table.
- **`title`**: under 70 characters, with no em dash, en dash, `--`, `&mdash;` or `&ndash;`.
- **`depends_on`**: every ID exists, there are no cycles, and no video depends on one with a lower priority (compared as numbers).
- **Sort order**: by `priority`, `test`, `section`, `unit_id`, then `video_id`.
- **Specs**:
  - Every non-empty `spec_path` is `content/videos/specs/<video_id>.md` and exists.
  - Every file in `specs/` has exactly one manifest row.
  - Each spec's front matter matches its row.
  - The headings are exactly the section 5 template headings, in order.
  - Trap codes in "Traps to call out" exist in `traps.csv`.
  - The spec has no em dash, en dash, `--`, `&mdash;` or `&ndash;` (front matter fences and table rules excepted).
  - **Answer balance:** per section, once there are 8 or more keyed answers (`Answer: B` lines), no letter is the key for more than 40% or less than 10% of them. Reorder choices to fix it.
  - `visual_style` follows the production rules: `blueprint-lab` for math, `paper-studio` for English and Reading, and `clean-white` for Science and strategy. The value is a label only: every video is made in the style in `style-guide.md`.
- **Coverage**: exactly one `UNIT` per unit, one `EXP` per skill, one `STRAT` per strategy unit, and a `DESMOS` video for every Desmos Playbook technique. Retired rows don't count.

## Originality scan

`check_originality.py` compares every spec (or the files you pass) with `backend/learning/content`, the practice forms, diagnostics and banks, in two ways:
- **Equations:** each normalized equation, for example `3(x-4)=2x+5`, that also appears there.
- **8-grams:** each run of 8 words that also appears there. Runs made only of stock words are skipped.

**Deep mode:** `--deep` also compares canonical forms, so a copy with its terms reordered, its sides swapped or its variables renamed (`x^2 - 6x + y^2 + 4y = 12`, `12 = y^2 + 4y + x^2 - 6x`, `n^2 + 9n + 20`) is caught, as are short lines like `y = 2x - 1`. CI runs the deep scan on the specs and the draft lessons. It still can't see a copy that has been expanded or factored (`(x - 3)^2 + (y + 2)^2 = 25` for `x^2 + y^2 - 6x + 4y = 12`) or written out in words, so every writer checks by eye that no equation they write is a rearrangement of a corpus item. Absolute values (`|2x - 8|` or `abs(2x - 8)`), superscripts (`27x⁶`) and the line breaks inside `practice.py` prompts are read correctly.

**Official wording:** the scan always fails on College Board's exact SAT stems ("Which choice completes the text so that it conforms to the conventions of Standard English?" and "Which choice completes the text with the most logical transition?"), in the files it scans and in every .json, .py, .md, .csv and .txt file under `backend/learning/content`, and a reviewed row can't excuse it. In .py files it joins adjacent string literals first, so a stem split across `"..." "..."` is still caught. Use our own stems in practice items: "Which choice correctly completes the text?" and "Which transition fits best here?" These are our wording, not the test's, so never present them as what the SAT asks; describe the SAT question instead ("the question asks which transition is most logical").

A hit is a lead, not proof. Rewrite real copies, including a known item with only its constants changed. A hit that a person checked and judged fine, such as a stock stem ("Which choice best states the main idea of the text?") or a rule statement, goes in `originality_reviewed.csv` (`file,match,reason`) and then passes. Run the scan on every new batch of specs or lessons before marking it ready. For draft lessons, pass the files: `python3 -I content/videos/check_originality.py backend/learning/content/course_drafts/*/*.json` (the drafts folder is never part of the corpus).
