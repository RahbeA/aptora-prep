# Course map sources

Only official ACT (act.org) and College Board (satsuite.collegeboard.org) pages and PDFs, plus our own plan docs, were used to build the map. All web sources were accessed on **2026-12-17**. The `official_source` column in `course-map.csv` cites the keys below, with a table or section number where one applies, for example `ACT1 Table 1.9` or `SAT1 A35`.

The PDFs could not be read by the web-fetch tool directly. Their saved bytes were converted to text locally with `pypdf` and read from that text. No official test questions were copied. Category names are paraphrased.

## Sources cited in course-map.csv

| Key | Source | URL | Accessed | Used for |
|---|---|---|---|---|
| ACT1 | *Design Framework for the ACT Enhancements*, ACT Research R2519 (Feb 2026) | https://www.act.org/content/dam/act/unsecured/documents/R2519-Design-Framework-for-the-ACT-Enhancements-2026-02.pdf | 2026-12-17 | The main ACT source. Reporting categories and skill areas for English (Table 1.3), Reading (Table 1.5), Math (Table 1.9) and Science (Table 1.12). Final blueprints (Tables 2.1 to 2.4). Discontinued English item types (sec 1.5.1.2.4). Reading passage genres and paired/visual passages (sec 1.5.2.1, Table 2.3). Calculator and formula policy (sec 1.5.3.3). Composite, STEM score and superscoring (sec 1.3.9). Section counts and timing for the strategy units. |
| ACT2 | Enhanced ACT FAQs for K-12 educators | https://www.act.org/content/act/en/products-and-services/the-act-educator/the-act-test/enhancements-k12/faqs.html | 2026-12-17 | Strategy units: section lengths, scoring and superscoring, optional Science. |
| ACT3 | ACT College and Career Readiness Standards: English | https://www.act.org/content/act/en/college-and-career-readiness/standards/english-standards.html | 2026-12-17 | Topic-level English skills (TOD, ORG, KLA, SST, USG, PUN statements). |
| ACT4 | ACT College and Career Readiness Standards: Mathematics | https://www.act.org/content/act/en/college-and-career-readiness/standards/mathematics-standards.html | 2026-12-17 | Topic-level Math skills (N, A, AF, F, G, S statements). |
| ACT5 | ACT College and Career Readiness Standards: Reading | https://www.act.org/content/act/en/college-and-career-readiness/standards/reading-standards.html | 2026-12-17 | Topic-level Reading skills (CLR, IDT, REL, WME, TST, PPV, ARG, SYN statements). |
| ACT6 | ACT College and Career Readiness Standards: Science | https://www.act.org/content/act/en/college-and-career-readiness/standards/science-standards.html | 2026-12-17 | Topic-level Science skills (IOD, SIN, EMI statements). |
| SAT1 | *Assessment Framework for the Digital SAT Suite* (College Board) | https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf | 2026-12-17 | The main SAT source. RW and Math domains and skills (Tables 13 to 21, A30, A31). Detailed testing points in Appendix B (Tables A34 to A38), which set the topic-level SAT skills. Adaptive design, scoring, tools (Desmos, reference sheet) and student-produced response rules for the SAT strategy units. |
| SAT2 | *Digital SAT Test Specifications Overview* (College Board) | https://satsuite.collegeboard.org/media/pdf/digital-sat-test-spec-overview.pdf | 2026-12-17 | Cross-check of domain names, question counts and timing. |
| CP1 | `docs/CONTENT_PLAN.md` section 1, minimum floor | (repo file) | 2026-12-17 | Floor items the official sources don't list as separate skills, such as the four ACT Reading passage types. |
| CP3 | `docs/CONTENT_PLAN.md` section 3, strategy units | (repo file) | 2026-12-17 | Lesson list for every strategy unit, the Desmos Playbook and Test Week. Every timing fact in those rows is also cited to ACT1, ACT2 or SAT1. |

## Consulted but not cited in course-map.csv

| Source | URL | Accessed | Notes |
|---|---|---|---|
| SAT Reading and Writing student page | https://satsuite.collegeboard.org/sat/whats-on-the-test/reading-writing | 2026-12-17 | Matched SAT1. Added nothing new. |
| Second-pass sources (used only for the diff in `coverage-review.md`) | ACT Technical Manual, *Preparing for the ACT Test 2025-2026*, ACT calculator policy page, ACT K-12 enhancements page, College Board content-domains and SAT structure pages | 2026-12-17 | The independent second pass read these. Their URLs are listed in `coverage-review.md` where a resolution depends on them. |

## Could not reach or could not use

- **SAT Math student page**, https://satsuite.collegeboard.org/sat/whats-on-the-test/math. The fetched page held only navigation, with no topic detail. SAT1 covers the same domains in full.
- **CCRS PDFs** (CCRS-EnglishStandards.pdf and the matching Math, Reading and Science PDFs). These were not downloaded. The HTML pages ACT3 to ACT6 were used instead. Some long Math statements were cut off in the fetch, and the score band of each standard was not visible.
- The CCRS pages are not labeled as revised for the Enhanced ACT. ACT1 says the reporting categories and skill areas are unchanged, so they were treated as current. The two exceptions are the item types ACT1 says were discontinued (see `coverage-review.md`).

## Conventions

These rules are fixed for this map. Lanes 2 and 6 can rely on them.

**IDs and units**
- Skill IDs follow `<TEST>-<SEC>-U<2d>-S<2d>` and unit IDs follow `<TEST>-<SEC>-U<2d>`, as CONTENT_PLAN section 1 requires. IDs are written by hand in `map_data.py` and never renumbered. A new skill gets the next free number in its unit.
- **Unit 00 is the strategy unit** of its section (`ACT-ENG-U00` is ACT English Strategy, as in the CONTENT_PLAN video ID example). `BOTH-MATH-U00` is the shared Desmos Playbook.
- **Whole-test units use reserved numbers**, because the ID pattern has no whole-test section code. They are filed under the first section of each test:
  - `ACT-ENG-U90` ACT Strategy (whole test)
  - `ACT-ENG-U99` ACT Test Week
  - `SAT-RW-U90` SAT Strategy (whole test)
  - `SAT-RW-U99` SAT Test Week
  
  Course builders should place U90 first and U99 last in the course, whatever its section. **This needs sign-off.** If it is rejected, only these four unit IDs change.
- **Shared topics are written once as BOTH.** Shared grammar and writing skills are `BOTH-ENG-*`, shared reading skills are `BOTH-READ-*`, and shared math skills are `BOTH-MATH-*`. On the SAT, `BOTH-ENG` and `BOTH-READ` skills belong to the Reading and Writing course, and `BOTH-MATH` skills belong to the Math course. The SAT has no separate English or Reading section. `test` and `section` in the CSV always match the skill ID.

**Columns**
- `official_category` is the official reporting category path, paraphrased, for example `ACT English > Production of Writing > Topic Development`. BOTH skills list the ACT path and the SAT path, separated by ` | `.
- `question_count_act_forms` is the number of the 2,620 ACT practice-form questions whose primary skill is this one. The counts add up to 2,620. Each question counts once, under its primary skill. Questions tagged `MOD` (Modeling) keep their primary skill, and the ACT Modeling skill is listed in `secondary_skill_ids` in `question-skill-map.csv`.
- `has_questions` is `true` when any question in the bank maps to the skill: form, diagnostic, or the 71 practice/course questions. `false` means there is nothing yet. `gap-report.md` will list these.
- `lesson_slug` is `<test>-<section>-<kebab-case skill title>`. Once written, a slug never changes, even if the skill title is edited. `build_map.py` reuses the slug from the existing CSV.
- `priority` is a unique rank, 1 = build first, following CONTENT_PLAN section 6:
  1. ACT strategy units and the Desmos Playbook, in course order: ACT Strategy, English Strategy, Math Strategy, Desmos Playbook, Reading Strategy, ACT Test Week.
  2. ACT and BOTH English, Math and Reading skills, highest form question count first. Ties are broken by section, then ID.
  3. The two legacy English item types (idioms, paragraph ordering). See `coverage-review.md`.
  4. ACT Science Strategy, then Science skills.
  5. SAT Strategy, the SAT section strategy units and SAT Test Week.
  6. SAT-only skills.
- `prerequisites.csv` strength: `hard` means the skill can't be learned without the prerequisite, and `soft` means the prerequisite helps.

**Regenerating**
- `map_data.py` holds the units, skills, sources and prerequisites. `build_map.py` reads the question bank read-only and writes `course-map.csv`, `prerequisites.csv`, `skill-crosswalk.csv` and `question-skill-map.csv`:
  ```
  python3 -I content/course-map/build_map.py --db <path to a loaded sqlite copy>
  python3 -I content/course-map/validate.py
  ```
- `question-skill-map.csv` gives the skill for each question (2,775 rows) and the rule that chose it. It is finer than the crosswalk, because umbrella old skills split across several new skills.
- `second-pass-diff.csv` resolves every row of the independent second-pass topic list to map skills. Rows are referenced by number. The topic text itself is not copied.
