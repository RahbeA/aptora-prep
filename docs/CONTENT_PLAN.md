# Aptora content plan

This file defines what Aptora's courses must cover, how every lesson is built, and the exact format for every video. Lane 5 (course content) owns it and works from it. The video manifest and specs it produces are what Rahbe uses to make every video himself with Claude, so **the formats in sections 5 and 6 are fixed. Never change a field name, ID pattern or status value without my approval.**

---

## 1. Coverage rule: nothing that can appear on the ACT or SAT is missed

The course map must cover **every** skill and topic that can appear on:
- the **Enhanced ACT**: English, Math, Reading and Science (Science is optional on the test but fully covered in the course)
- the **digital SAT**: Reading and Writing, and Math

### How to build the map
1. **Start from the official public specifications**, not from our existing 31 skills:
   - **ACT:** ACT's published test descriptions, reporting categories and the ACT College and Career Readiness Standards for each section.
   - **SAT:** College Board's published SAT Suite skills and knowledge tested, with domains, skills and the topics under each.
   - Record the URL and date of every source in `content/course-map/sources.md`.
2. **Break every official category down to the topic level.** "Algebra" isn't a topic. "Solving a system of two linear equations" is. Each topic becomes one skill, and each skill gets one lesson.
3. **Cross-check against our own material:**
   - every `subskill_code`, `reporting_category` and tag on the 2,620 ACT form questions and the diagnostic items
   - the 62 skills already in the database
   - the trap list in section 7

   Anything in our material that's missing from the map goes in. Anything in the map that we have no questions for gets flagged in the gap report.
4. **Independent second pass.** A separate subagent, given only the official sources (not the first map), builds its own topic list. Diff the two lists. Every difference is resolved and noted in `content/course-map/coverage-review.md`. The map isn't final until the diff is empty or every remaining difference is explained.
5. **Shared skills are written once.** When a topic is the same on both tests (linear equations, subject-verb agreement), it's one skill tagged `BOTH`, with test-specific notes in the lesson where the format differs. That cuts duplicate lessons and videos.

### Minimum floor (the map must include at least all of this)

**ACT English:**
- Production of Writing: topic development, relevance, adding and deleting, purpose questions, organization, sentence and paragraph placement, transitions, introductions and conclusions
- Knowledge of Language: concision, redundancy, wordiness, precision, word choice, style and tone consistency
- Conventions of Standard English:
  - sentence structure: fragments, run-ons, comma splices, modifiers, parallelism, verb tense and mood
  - usage: subject-verb agreement, pronoun case and agreement, possessives, comparatives, idioms, commonly confused words
  - punctuation: commas, semicolons, colons, dashes, apostrophes, unnecessary punctuation

**ACT Math:**
- Number and Quantity: real and complex numbers, exponents and radicals, vectors, matrices
- Algebra: linear equations and inequalities, systems, quadratics, polynomials, rational and radical equations, absolute value, exponential expressions
- Functions: notation, domain and range, composition, inverses, transformations, linear, quadratic, exponential, logarithmic, piecewise, trig functions and the unit circle, sequences
- Geometry: lines and angles, triangles (similar, right, special), polygons, circles (arc, sector, chord, equation of a circle), area, volume and surface area, coordinate geometry, conic sections, right-triangle trig, law of sines and cosines, transformations
- Statistics and Probability: mean, median, mode, range and spread, data displays (box plots, histograms, scatterplots), two-way tables, counting (permutations and combinations), probability, expected value
- Integrating Essential Skills: rates, ratios, proportions, percents, unit conversion, multi-step word problems
- Modeling: building and interpreting models

**ACT Reading:**
- Key Ideas and Details: central idea, details, sequence, cause and effect, inferences
- Craft and Structure: word and phrase meaning in context, author's purpose, point of view, text structure
- Integration of Knowledge and Ideas: arguments and claims, paired passages, comparing texts, using visual and quantitative information where it appears
- Passage types: literary narrative, social science, humanities, natural science

**ACT Science:**
- Interpretation of Data: tables, graphs and figures, trends, interpolation and extrapolation
- Scientific Investigation: experimental design, variables, controls
- Evaluation of Models, Inferences and Experimental Results: conflicting viewpoints, hypotheses, predictions
- The outside science knowledge that commonly appears

**SAT Reading and Writing:**
- Information and Ideas: central ideas and details, command of evidence (textual and quantitative), inferences
- Craft and Structure: words in context, text structure and purpose, cross-text connections
- Expression of Ideas: rhetorical synthesis (notes questions), transitions
- Standard English Conventions: boundaries (sentence and clause punctuation), and form, structure and sense (agreement, verb forms, pronouns, plurals and possessives, modifiers)

**SAT Math:**
- Algebra: linear equations in one and two variables, linear functions, systems of two linear equations, linear inequalities
- Advanced Math: equivalent expressions, nonlinear equations in one variable and systems, nonlinear functions (quadratic, exponential, polynomial, rational, radical)
- Problem-Solving and Data Analysis: ratios, rates, proportions and units, percentages, one-variable data (distributions and spread), two-variable data (scatterplots and models), probability and conditional probability, inference from sample statistics and margin of error, evaluating statistical claims (observational studies and experiments)
- Geometry and Trigonometry: area and volume, lines, angles and triangles, right triangles and trigonometry, circles (including radians and the circle equation)

This floor is the minimum. The official sources decide the final list.

### Outputs (Lane 5 owns all of these)
- `content/course-map/course-map.csv`: one row per skill. Columns, in this order:
  `skill_id, test, section, unit_id, unit_title, skill_title, official_category, official_source, question_count_act_forms, has_questions, lesson_slug, priority`
- `content/course-map/sources.md`
- `content/course-map/coverage-review.md`: the two-pass diff and how each difference was resolved
- `content/course-map/gap-report.md`: skills with no or too few questions in our bank, so we know what questions to write
- `content/course-map/prerequisites.csv`: columns `skill_id, prerequisite_skill_id, strength` (`hard` = can't learn it without this, `soft` = helps). The knowledge model uses this graph (section 8)
- `content/course-map/skill-crosswalk.csv`: columns `old_skill_slug, new_skill_id, notes`. Maps each of the 62 existing database skills to the new IDs, so the 2,620 form questions and every existing answer carry over

**Skill ID pattern:** `<TEST>-<SEC>-U<2-digit unit>-S<2-digit skill>`
- TEST is `ACT`, `SAT` or `BOTH`
- SEC is `ENG`, `MATH`, `READ`, `SCI` or `RW`
- Examples: `ACT-ENG-U03-S04`, `BOTH-MATH-U02-S01`

---

## 2. Course structure

Each test has its own course, made from shared and test-specific units:

**ACT course:**
- Unit 0: ACT Strategy
- English units, each opening with an English Strategy unit
- Math units, each opening with a Math Strategy unit and the shared Desmos Playbook unit
- Reading units, each opening with a Reading Strategy unit
- Science units, each opening with a Science Strategy unit
- Final unit: Test Week

**SAT course:**
- Unit 0: SAT Strategy
- Reading and Writing units, each opening with an RW Strategy unit
- Math units, each opening with a Math Strategy unit and the shared Desmos Playbook unit
- Final unit: Test Week

Units follow the official categories. Within each unit, skills are ordered by prerequisites, then by how often they're tested.

---

## 3. Strategy units (required, one per test and one per section)

Strategy units are built like regular units: lessons, checks and videos. The checks use timed drills and "which strategy fits" questions instead of content questions. Every timing number below must be re-checked against the official sources before publishing.

| Unit | Must cover |
|---|---|
| **ACT Strategy** (whole test) | How the Enhanced ACT is scored (composite from English, Math and Reading; Science reported separately and in the STEM score); no penalty for wrong answers, so never leave a blank; section order and timing; pacing per section; flag and return; when to guess and how; digital vs paper test day; calculator rules (Desmos online, approved handheld on paper); superscoring and retakes |
| **ACT English Strategy** | 50 questions in 35 minutes; read the whole sentence; when the shortest correct answer wins; how to treat "NO CHANGE"; read the question stem first on rhetorical questions; add/delete questions; sentence-placement questions |
| **ACT Math Strategy** | 45 questions in 50 minutes with 4 choices; easy-first passes; plugging in the answers; picking numbers; drawing the figure; checking units; when to use Desmos and when not to; a guessing plan for the last 5 minutes |
| **ACT Reading Strategy** | 36 questions in 40 minutes; a time budget per passage; a passage-reading approach; finding evidence before picking an answer; paired passages; which passage type to do first |
| **ACT Science Strategy** | 40 questions in 40 minutes; figures first, text only when needed; reading trends; conflicting-viewpoints passages; which questions need outside knowledge |
| **SAT Strategy** (whole test) | How the digital SAT is adaptive (module 1 decides how hard module 2 is, and how high you can score); scoring from 400 to 1600; no penalty for wrong answers; Bluebook tools (mark for review, answer eliminator, annotation, reference sheet, Desmos); pacing per module; test-day setup |
| **SAT Reading and Writing Strategy** | 27 questions per module in 32 minutes; question types in the order they appear; one short passage per question; notes questions (rhetorical synthesis): match the goal in the stem; transitions: read the sentence before; boundaries: find the clauses |
| **SAT Math Strategy** | 22 questions per module in 35 minutes; student-produced response entry rules; using the reference sheet; pacing; checking with Desmos |
| **Desmos Playbook** (one `BOTH` unit, in the ACT and SAT math courses) | One lesson per technique, each using the Desmos lesson block so students practice in a live calculator: typing equations and functions correctly; solving one-variable equations by graphing both sides; systems by intersections; zeros, vertex, max and min; regressions from tables (linear, quadratic, exponential); sliders for "for what value of k" and "no solution / infinitely many" questions; inequalities and shading; circles and their equations; checking answer choices by graphing; reading points and tables; when doing it by hand is faster. On the SAT notes: Desmos is available for the whole Math section in Bluebook with a graphing and scientific toggle, and is worth more there than on the ACT. On the ACT notes: the online test's calculator, and a handheld note for paper testers |
| **Test Week** (each test) | A final 7-day plan; a full practice test schedule; what to review; sleep and logistics; what to bring; the night before and the morning of |

---

## 4. Lesson template (one lesson per skill)

Every lesson uses the existing block types, in this order:

1. **Trap spotlight:** opens on the mistake students actually make on this skill
2. **Concept page:** the rule or method, short
3. **Worked example 1:** step-reveal, easy
4. **Worked example 2:** step-reveal, at real test difficulty
5. **Simulator or game:** every lesson has at least one, chosen from the interactives map (section 9). If nothing fits yet, the skill goes on the "new interactive needed" list
6. **Knowledge checks:** 3 to 5, mixed types (MCQ, spot the mistake, tap to fix, order steps, matching, graph it, highlight evidence)
7. **Mastery check:** 5 items at test difficulty
8. **Cheat sheet card** and **flashcards**
9. **Video slots:** the video IDs from the manifest that belong to this lesson

For every `desmos_able` skill, the lesson also gets a **"Desmos way"** step after worked example 2: the same problem solved in a Desmos lesson block, plus one sentence on when Desmos is faster than doing it by hand and when it isn't. Students learn both routes.

Rules:
- Every question is original.
- Every answer key is solved twice, independently, by two subagents. It ships only if both agree.
- Lessons stay as **drafts** until I publish them.
- For `BOTH` skills, the lesson includes a short "On the ACT / On the SAT" note wherever the question format differs.

---

## 5. Video manifest (fixed format)

Every video the course needs is listed in **one** manifest file, with **one** spec file per video.

**Rahbe makes every video himself, with Claude, outside this repo.** Claude Code and its subagents write the manifest and specs only. They never generate, render, voice or upload videos, and never change a video's status past `spec_ready`.

### Video types

| Type code | What it is | Length | How many |
|---|---|---|---|
| `STRAT` | Long-form strategy video for a whole test or section | 8 to 15 min | One per strategy unit in section 3 |
| `UNIT` | Long-form unit deep dive: every skill in the unit taught in order, then a set of test-level problems | 10 to 20 min | One per unit |
| `EXP` | Explainer for exactly one skill | 3 to 6 min | One per skill |
| `WALK` | Walkthrough of one test-level problem, start to finish | 2 to 5 min | 1 to 3 per skill, more for heavily tested skills |
| `DESMOS` | One Desmos technique, shown in the real calculator with exact keystrokes | 2 to 5 min | One per Desmos Playbook technique, plus one per `desmos_able` math skill for both tests |
| `TRAP` | Short video on one common mistake (same style as Can You Beat Ace?) | 1 to 2 min | One per trap in section 7 that a lesson uses |

### File locations
- Manifest: `content/videos/manifest.csv`
- Specs: `content/videos/specs/<video_id>.md`, exactly one per manifest row

### Video ID pattern
`<skill_id or unit_id>-<TYPE>-<2-digit number>`

| Example | Meaning |
|---|---|
| `ACT-MATH-U04-S02-EXP-01` | The explainer for one ACT math skill |
| `BOTH-MATH-U02-S01-WALK-02` | The second walkthrough for a skill shared by both tests |
| `ACT-ENG-U00-STRAT-01` | The ACT English strategy video |
| `SAT-MATH-U01-UNIT-01` | A SAT math unit deep dive |

IDs never change once written. A retired video gets `status=retired`; it's never deleted or renumbered.

### `manifest.csv` columns (exactly these, in this order)
```
video_id,title,type,test,section,unit_id,skill_ids,lesson_slugs,target_minutes,priority,depends_on,status,spec_path,mux_playback_id,updated_at
```

| Column | Rule |
|---|---|
| `video_id` | Unique, follows the pattern |
| `title` | Student-facing title, under 70 characters, no em dashes |
| `type` | One of `STRAT, UNIT, EXP, WALK, DESMOS, TRAP` |
| `test` | `ACT`, `SAT` or `BOTH` |
| `section` | `ENG, MATH, READ, SCI, RW` |
| `skill_ids` | Semicolon-separated skill IDs from the course map |
| `lesson_slugs` | Semicolon-separated lessons this video appears in |
| `target_minutes` | A number |
| `priority` | `1` = needed for launch (ACT strategy units and the top-ranked ACT skills), `2` = rest of ACT, `3` = SAT, `4` = nice to have |
| `depends_on` | Semicolon-separated video IDs that should be made first (empty if none) |
| `status` | One of `planned, spec_ready, scripted, rendered, uploaded, published, retired`. `planned` means listed, no spec yet (`spec_path` stays empty until the spec exists). Never empty |
| `spec_path` | Path to the spec file; empty while `status=planned` |
| `mux_playback_id` | Empty until uploaded |
| `updated_at` | ISO date of the last status change |

Sort the manifest by `priority`, then `test`, `section`, `unit_id`, then `video_id`.

### Spec file template (every spec uses exactly these headings, in this order)

```markdown
---
video_id: ACT-MATH-U04-S02-EXP-01
title: Slope from Any Form of a Line
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S02]
target_minutes: 5
priority: 1
visual_style: blueprint-lab
---

## Goal
One sentence: what the student can do after watching.

## Concepts
Each concept on its own line, in the order taught. One idea per line.

## Prerequisites
Skills or videos the viewer should already know, by ID.

## Outline
Timestamped beats, for example:
- 0:00 Hook: the trap, shown as a question (no title card)
- 0:20 Concept 1 ...
- ...
- 4:30 Recap and practice prompt

## Script notes
The key explanations written out in plain words, enough that a script can be written without guessing what to say. Define every term the first time it's used.

## Worked examples
Each example in full: the problem exactly as shown on screen, every step, the final answer, and why each wrong choice is wrong (for multiple choice).

## Traps to call out
Each trap by code from section 7, and the moment in the outline where it's shown.

## Visuals
Every on-screen visual: graphs (with exact equations and axis ranges), diagrams (with labels and measurements), simulators, text callouts, and where Ace appears and what he does (Ace is nonverbal).

## Desmos segment
Exact expressions to type and what the student should see. Write "None" if not used.

## Practice prompt
The question shown at the end for the viewer to try, with its answer and explanation (the answer is revealed in the lesson, not in the video).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
```

### Production rules every spec follows
- Open directly on the question or hook. No title card.
- Visual style IDs from the Aptora studio: `blueprint-lab` for math, `paper-studio` for English and Reading, `clean-white` for Science and strategy.
- **Look (Rahbe, Dec 24, 2026):** every video is made in the one style in `content/videos/style-guide.md` (dark background, one accent colour per section). The `visual_style` value stays in each spec as a label and is still checked, but it no longer picks the look.
- **Captions are optional:** never drawn into the picture. Each video ships with a caption file made from its narration script, and the student turns captions on or off in the player.
- **Narration:** scripts follow `content/videos/narration-guide.md`.
- Ace appears through the official rig only and stays nonverbal.
- Playful, not childish. At most one celebration per video.
- Every math and grammar fact must be correct.

### How video generation uses this (keep it stable)
Rahbe's video process (by hand or with a scheduled task):
1. picks the first manifest row with `status=spec_ready` whose `depends_on` videos are all `published`
2. builds the video from the spec
3. moves the status forward and fills `mux_playback_id`

Video generation only edits `status`, `mux_playback_id` and `updated_at`. Lane 5 owns everything else, and never touches those three fields after `spec_ready`.

---

## 6. Order of work and deadlines

| By | Deliverable |
|---|---|
| Dec 22 | Course map for **both** tests, `sources.md`, the two-pass coverage review with an empty or explained diff, `prerequisites.csv`, and `skill-crosswalk.csv` (Lanes 2 and 6 are waiting on these) |
| Dec 23 | `gap-report.md`; `interactives.csv` (section 9) mapping every simulator and game to skills and placements; full video manifest for **both** tests (every row, priorities set) |
| Dec 26 | Specs for every **priority 1** video (ACT strategy units plus the top-ranked ACT skills), so I can start making videos |
| Jan 3 | ACT strategy units (all 5 plus Test Week) and the shared Desmos Playbook drafted, and lessons for the top 8 ACT skills by question count |
| Jan 12 | Lessons drafted for **every** ACT English, Math and Reading skill; specs for all priority 2 videos |
| After launch | ACT Science lessons (before launch if Kentucky's test includes Science); then the SAT strategy units and all SAT lessons (the shared Desmos Playbook is already done); then the priority 3 and 4 video specs |

Priorities inside each deadline: ACT before SAT; English, Math and Reading before Science; within a section, highest question count first.

---

## 7. Trap list

Build `content/course-map/traps.csv` with columns `trap_code, test, section, skill_ids, description, example_wrong_answer, why_students_fall_for_it`, starting from:
- the 99 trap codes already in the database
- every trap used so far in the Can You Beat Ace? and A or B? video series

New traps found while writing lessons get added here with a new code.

---

## 8. Content-to-model contract (shared with Lanes 2 and 6)

The knowledge model learns from content and recommends content, so both sides use the **same skill IDs from the course map**. Nothing gets published without this tagging.

### Every question (form items, diagnostics, bank, lesson checks, mastery checks)
| Tag | Rule |
|---|---|
| `skill_id` | Exactly one primary skill from the course map |
| `secondary_skill_ids` | 0 to 2 more skills the question also needs (for example a geometry question that also needs solving a quadratic) |
| `difficulty` | 1 to 5, where 3 is a typical test question |
| `trap_codes` | For multiple choice: the trap code behind each wrong choice, from `traps.csv` |
| `desmos_able` | true or false: whether Desmos is a real shortcut |
| `est_seconds` | Expected time at test pace |
| `test_format` | `ACT`, `SAT` or `BOTH` |

The existing 2,620 ACT form questions are retagged through `skill-crosswalk.csv` first, then the missing tags (trap codes, `desmos_able`, `est_seconds`) are filled in, highest-count skills first.

### Every game item and game round
Reports results per `skill_id`, never just a score.

### Every lesson, strategy unit and video
Lists the `skill_ids` it teaches. Strategy units also list the **behaviors** they fix, from this fixed list:
`pacing_too_slow, pacing_too_fast, blanks_left, careless_errors, trap_prone, desmos_underused, desmos_overused, passage_time_overrun`

### What the model reads from content
- the course map and `prerequisites.csv`, to know what depends on what
- each question's skill, difficulty, trap codes and `est_seconds`, to update knowledge and to judge pacing
- each lesson's, unit's and video's `skill_ids` and behaviors, to recommend the right one

### What the model gives back to content
Weekly item stats per question (share correct, median time, how often each trap is picked), written to `content/reports/item-stats.csv` and shown in the ops console. Questions that look wrong get flagged for review: everyone misses them, strong students miss them more than weak ones, or a wrong choice is picked more than the key. Skills where students who finish the lesson still score low get flagged as "lesson needs work".

---

## 9. Games and simulators in the course

Every simulator and every game is mapped to course-map skills and placed in the course. None sits alone in the Games tab.

### The interactives map
Build `content/course-map/interactives.csv` with these columns, in this order:
```
interactive_id,kind,name,skill_ids,placements,test,status,notes
```

| Column | Rule |
|---|---|
| `interactive_id` | The existing slug from the code (for example the simulator or game key) |
| `kind` | `simulator` or `game` |
| `skill_ids` | Semicolon-separated course-map skills it teaches or practices |
| `placements` | Semicolon-separated from: `lesson` (a block inside a skill's lesson), `practice` (the recommender can assign it as practice), `unit_review` (end of unit), `reward` (study-time reward) |
| `test` | `ACT`, `SAT` or `BOTH` |
| `status` | `ready` (works and reports per-skill results), `needs_wiring` (works but doesn't report skills yet), `needs_content` (needs more items for these skills), `new_needed` (a planned interactive that doesn't exist yet) |

### Placement rules
- **Simulators** (graph, number line, balance scale, percent and ratio bar, function machine, shape builder and the rest): placed in the lesson of **every** skill they fit, not just one. The graph simulator alone should appear across linear equations, slope, systems, functions, quadratics and transformations.
- **Games** (A or B, Beat Ace, speed sprint, trap hunter, boat race, kart race, tower defense and the rest): each is mapped to the skills its items cover, placed in those lessons as the "play it" step where it fits, and marked `practice` so the recommender can assign it.
  - A or B covers the grammar skills (ACT English conventions, SAT Standard English Conventions).
  - Beat Ace and trap hunter cover skills with common traps from `traps.csv`.
- **Boss Level:** every unit ends with a Boss Level review that uses only that unit's skills.
- **Obby reward game:** stays tied to hitting the daily study goal (`reward`), not to a skill.
- **Coverage:** every skill in the course map has at least one interactive. Skills with none get a `new_needed` row describing the simulator or game that would teach it, so new ones can be built after launch.
- Every interactive placed in a lesson must report per-skill results (contract in section 8). One that doesn't yet is `needs_wiring` and is left out of lessons and the recommender until it does.
