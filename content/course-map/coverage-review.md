# Coverage review

This file records how the course map was checked against the official sources, against our own question bank, and against an independent second-pass topic list. It follows CONTENT_PLAN section 1, steps 1 to 4. Source keys (ACT1, SAT1, ...) are defined in `sources.md`.

**Result:** the map has 271 skills. Every row of the second-pass list resolves to a map skill. Every map skill that has no second-pass row is explained below. The diff is empty or explained, and `validate.py` passes.

## 1. Method

1. **Official categories first.** Units follow the official reporting categories: ACT1 Tables 1.3, 1.5, 1.9 and 1.12, and SAT1 Tables 13 to 24. Skills inside a unit are topic level, taken from the ACT College and Career Readiness Standards (ACT3 to ACT6) and SAT1 Appendix B (Tables A34 to A38). A standard that spans several score bands becomes one teachable skill.
2. **Floor check.** Every item in the CONTENT_PLAN section 1 minimum floor maps to at least one skill.
3. **Own-material check.** All 2,761 questions in the bank (2,620 ACT form questions, 84 diagnostic questions and 57 practice/course questions) were classified to one primary skill by `build_map.py`. It uses each question's `subskill_code` plus keyword rules on the stem, choices and explanation. Splits were spot-checked by sampling questions per (code, skill) pair, and the rules were corrected where samples landed wrong. Examples: absolute-value and radical equations were split out of `alg.expressions`; "angle" no longer matches "triangle"; whole-essay goal questions go to the goal skill, not the purpose skill; two-way-table probability goes to conditional probability; "vertex of the parabola" goes to quadratic functions. The per-question result is `question-skill-map.csv`. The 14 `ex-*` questions are DEBUG-only examples; they are listed with `source=example` and never counted.
   - **After the PR #15 review:**
     - In rates, average-speed and "cents less per item" questions moved to rates and unit rates (`BOTH-MATH-U07-S02`), recipe "at this rate" questions to ratios and proportions (`U07-S01`), and only real conversions stay in unit conversion (`U07-S03`).
     - In percents, simple interest and commission moved to percents (`U07-S04`). Only percent change, including sale-then-tax, stays in percent change (`U07-S05`).
     - The 57 practice/course questions with a blank `subskill_code` are now mapped by hand (`BANK_MAP` in `build_map.py`) instead of by their old skill; 18 of them changed skill.
     - `emi.combine` (combining two experiments) now maps to `ACT-SCI-U01-S03`.
     - In total, 70 question tags changed: 51 form, 1 diagnostic and 18 practice/course questions.
   - **After the re-review:** 15 more tags changed.
     - The 11 "what value of x satisfies b^(...) = c^(...)" form questions moved to `ACT-MATH-U02-S04` (solving exponential equations).
     - "Main purpose of the passage" questions moved to author's purpose (`BOTH-READ-U02-S02`): `act-dx1-r-1`, plus form questions `a01-r-10` and `a01-r-28`, which use the same stem.
     - The pace question `sat-dx1-m1-2` moved to rates (`BOTH-MATH-U07-S02`).
4. **Independent second pass.** A separate agent built its own topic list from official sources only, without seeing this map: 511 rows (ACT English 70, Math 205, Reading 41, Science 57; SAT RW 32, Math 106). Section 4 below and `second-pass-diff.csv` resolve every row.

## 2. Cross-check against our own material

| What was checked | Count | Result |
|---|---|---|
| Database skills (`learning_skill`) | 62 | All 62 are in `skill-crosswalk.csv`, and `validate.py` checks the slugs against `backend/learning/content/catalog.py`. 31 are umbrella skills whose questions split across several new skills: the target is the new skill with the most questions, the full split is in the notes, and per-question targets are in `question-skill-map.csv`. 4 have no questions (`sat-inference`, `sat-right-triangles`, `sat-trigonometry`, `act-controls`) and were mapped by name. `act-model-predictions` points to `ACT-SCI-U03-S05` by name, although its only question maps elsewhere (the note says so). |
| Distinct `subskill_code` values | 95 (plus blank on the 57 practice/course questions) | All 95 are in `subskill-crosswalk.csv`. A build fails if a new code appears without a rule, or a new blank-code question appears without a `BANK_MAP` entry. 37 codes split across more than one skill. |
| `reporting_category` values | ACT: ALG, CS, CSE, EMI, FUN, GEO, IES, IKI, IOD, KID, KLA, NQ, POW, SIN, SP. SAT diagnostic: adv, conv, craft, data, expr, geom, info, lin | Each matches an official category that is a unit or group of units in the map. ALG, FUN, GEO, NQ and SP are the ACT PHM subcategories (ACT1 Table 1.9). |
| Tags | `MOD` on 163 questions | `MOD` is the ACT Modeling category (ACT1 Table 1.9), counted on top of the PHM and IES items. MOD questions keep their content skill as primary. The Modeling skill (`ACT-MATH-U06-S02` or `S03`) is listed in `secondary_skill_ids`. |
| Trap codes (`learning_trapcode`) | 99 | Trap codes are distractor error types, not topics. Every one fits a map skill or a strategy lesson (table below). None needed a new skill. |
| ACT form questions | 2,620 | All 2,620 have exactly one primary skill. The counts in `question_count_act_forms` add up to 2,620 (`validate.py` checks this). |

**What our material added.** The bank has no topic outside the official lists. It shaped how the official topics were split into skills:
- redundancy vs wordiness
- percents vs percent change
- unit conversion as its own skill
- linear-nonlinear systems
- absolute value equations
- radical and rational equations
- pronoun case vs possessive determiners and contractions
- relative pronouns
- figurative language as an ACT-only Reading skill, apart from shared words in context

**Trap codes mapped to skills**

| Where they are taught | Trap codes |
|---|---|
| Sentence boundaries and punctuation (`BOTH-ENG-U02`, `U03`) | comma_splice, run_on, fragment, semicolon_misuse, colon_misuse, missing_comma, unneeded_comma, unbalanced_commas, list_punctuation, redundant_conjunction |
| Agreement, verbs, pronouns, modifiers, possessives (`BOTH-ENG-U04` to `U06`, `ACT-ENG-U04`) | agreement_intervening, pronoun_agreement, wrong_case, which_for_person, tense_shift, not_parallel, dangling_modifier, apostrophe_error |
| Production of Writing and Knowledge of Language (`ACT-ENG-U01` to `U03`, `BOTH-ENG-U01`) | misses_goal, off_topic_kept, partial_support, redundant, wrong_transition |
| Reading (`BOTH-READ`, `ACT-READ`, `SAT-RW-U01`) | contradicts_text, extreme, literal_meaning, misread_focus, not_in_passage, opposite_meaning, out_of_scope, overgeneralize, reversed_logic, too_narrow, wrong_claim, wrong_meaning, wrong_part, wrong_reason, wrong_text, opposite_effect |
| Data in Reading and Science (`BOTH-READ-U03-S02`, `ACT-SCI-U01` to `U03`) | misread_data, misread_trend, partial_data, wrong_column, wrong_row, wrong_table_value, wrong_axis, wrong_comparison, interpolation_error, assumes_trend, extreme_value, control_confusion |
| Algebra (`BOTH-MATH-U01` to `U06`) | absolute_value_error, distribution_error, dropped_term, exponent_rule, extraneous_root, forgot_root, forgot_square, inequality_flip, missed_root, partial_division, radical_error, sign_error, slope_rule, substitution_error, wrong_feature, wrong_inequality, wrong_order |
| Advanced math (`ACT-MATH-U02`, `U03`) | log_rule, trig_identity_error |
| Ratios, percents and growth (`BOTH-MATH-U06-S02`, `U07`) | additive_reasoning, combined_percents, factor_vs_rate, linear_vs_exponential, reversed_ratio, wrong_base |
| Statistics and probability (`BOTH-MATH-U08`, `U09`, `ACT-MATH-U05`) | ignores_margin, ignores_random_assignment, order_matters, unsorted_median, unweighted_mean, with_replacement, wrong_condition, wrong_population, wrong_statistic, off_by_one |
| Geometry and trig (`BOTH-MATH-U10`, `U11`) | forgot_double, forgot_pi, formula_error, wrong_angle, wrong_ratio, wrong_total |
| Any section: strategy units (checking the question asked, checking every condition) | arithmetic_error, partial_check, partial_step, rounded_wrong_way, wrong_direction, wrong_operation, wrong_quantity |

## 3. Skills with no ACT form questions

**162 of 271 skills have `question_count_act_forms = 0`.** Most of these are expected:
- 73 strategy, Desmos Playbook and Test Week lessons, which have no content questions by design.
- 30 ACT Science content skills. The 20 practice forms have no Science section.
- 3 SAT-only skills. ACT forms can't map to them.

That leaves **56 ACT/BOTH English, Math and Reading skills** that are official topics our 20 forms don't test. A `*` marks skills that still have diagnostic or practice questions (`has_questions = true`):

`ACT-ENG-U01-S03`; `ACT-ENG-U01-S05`; `ACT-ENG-U02-S04`; `ACT-ENG-U02-S05`; `ACT-ENG-U02-S06`; `ACT-ENG-U04-S02`; `ACT-ENG-U04-S04`; `ACT-ENG-U04-S06`; `ACT-ENG-U04-S10`; `ACT-MATH-U01-S01`*; `ACT-MATH-U01-S03`; `ACT-MATH-U01-S04`; `ACT-MATH-U02-S01`; `ACT-MATH-U02-S05`; `ACT-MATH-U02-S07`; `ACT-MATH-U02-S08`; `ACT-MATH-U02-S09`; `ACT-MATH-U02-S10`; `ACT-MATH-U03-S02`; `ACT-MATH-U03-S03`; `ACT-MATH-U03-S04`; `ACT-MATH-U04-S02`; `ACT-MATH-U04-S03`; `ACT-MATH-U04-S04`; `ACT-MATH-U05-S05`; `ACT-MATH-U06-S01`; `ACT-MATH-U06-S02`; `ACT-MATH-U06-S03`; `ACT-READ-U01-S04`; `ACT-READ-U04-S01`; `ACT-READ-U04-S02`; `ACT-READ-U04-S03`; `ACT-READ-U04-S04`; `BOTH-ENG-U02-S06`*; `BOTH-ENG-U02-S07`; `BOTH-MATH-U01-S02`; `BOTH-MATH-U02-S02`*; `BOTH-MATH-U02-S03`; `BOTH-MATH-U02-S05`*; `BOTH-MATH-U02-S06`; `BOTH-MATH-U03-S01`*; `BOTH-MATH-U03-S04`; `BOTH-MATH-U04-S06`; `BOTH-MATH-U05-S03`; `BOTH-MATH-U06-S03`; `BOTH-MATH-U06-S04`; `BOTH-MATH-U06-S07`*; `BOTH-MATH-U08-S03`; `BOTH-MATH-U08-S04`*; `BOTH-MATH-U08-S05`; `BOTH-MATH-U08-S06`; `BOTH-MATH-U08-S07`*; `BOTH-MATH-U10-S03`; `BOTH-MATH-U10-S08`; `BOTH-MATH-U11-S01`; `BOTH-MATH-U11-S05`

Notes:
- The two ACT Modeling skills (`ACT-MATH-U06-S02`, `S03`) show 0 only because Modeling is a secondary skill. 163 form questions carry it in `secondary_skill_ids`.
- Form counts are a weak frequency proxy. The 20 forms are built from templated question families, so one topic's count mostly says how many forms reuse its template, not how often the real test asks it. The rank uses the counts only inside the ACT English, Math and Reading band, and every hard prerequisite is pulled ahead of its dependents.
- 144 skills have no question of any kind (`has_questions = false`). 71 of them are content skills; the rest are strategy lessons. `gap-report.md` (due Dec 23) will turn this into a question-writing list.

## 4. Second-pass diff

Each of the 511 second-pass rows is resolved in `second-pass-diff.csv`. The columns are:
- `second_pass_row`
- `test`, `section`, `official_subcategory`
- `skill_ids`: one or more map skills
- `resolution`

Topic text is not copied, so rows are referenced by number. 481 rows map directly onto a skill whose title and source cover them. 30 rows needed a judgment call or a change to the map; the `resolution` column records it. They group as follows.

### 4a. Added or widened because of the second pass

| Second-pass row(s) | Change |
|---|---|
| 200 (binomial theorem) | New skill `ACT-MATH-U02-S10` *The binomial theorem*. Hard prerequisite: `BOTH-MATH-U04-S02` (multiplying polynomials). Soft prerequisite: `ACT-MATH-U05-S02` (combinations). |
| 43 ("would have" vs "would of") | Added to `ACT-ENG-U04-S03`. Title widened. |
| 53, 55 (reflexive pronouns; who vs whom) | Added to `ACT-ENG-U04-S09` *Pronoun case and reflexive pronouns*. Title widened. |
| 115 (basic scientific terminology) | Added to `ACT-SCI-U04-S01` *Lab basics: terms, units and measurement*. Title widened. |
| 188 (compound inequalities on a number line) | `BOTH-MATH-U01-S03` widened to *Solving linear and compound inequalities*. |
| 213 (solving exponential equations) | `ACT-MATH-U02-S04` widened to *Logarithms and solving exponential equations*. |
| 226, 325 (inverse variation, scale drawings) | `BOTH-MATH-U07-S01` widened to *Ratios, proportions, scale drawings and variation*. |
| 255, 256 (proof, constructions) | `ACT-MATH-U04-S04` widened to *Logical reasoning, proof and constructions*. |
| 263 (triangle area using trig) | `ACT-MATH-U03-S03` widened to *Law of sines, law of cosines and triangle area*. |
| 268 (partitioning a segment) | `BOTH-MATH-U10-S09` widened to *Distance, midpoint and partitioning a segment*. |
| 351 to 357, 467 to 470 (tables, bar charts, line plots, dot plots) | `BOTH-MATH-U08-S03` widened to *Data displays: tables, bar charts, box plots, histograms and dot plots*. |
| 453 (graphs of polynomial and simple rational functions) | `BOTH-MATH-U06-S04` widened to *Polynomial and simple rational functions: zeros and graphs*. |
| 99, 106 (authorial bias; facts vs opinions) | `ACT-READ-U03-S03` widened to *Evaluating reasoning: facts, opinions, counterclaims and bias*. |

Widening a title does not change a skill ID or a lesson slug.

### 4b. Mapped to an existing skill (judgment calls)

| Second-pass row(s) | Mapped to | Why |
|---|---|---|
| 16, 21 (reordering sentences; sequencing an argument) | `ACT-ENG-U02-S01`, plus `ACT-ENG-U01-S05` for 21 | On the Enhanced ACT, sentence order is tested as sentence placement. ACT1 keeps sentence placement and drops paragraph ordering. |
| 26 (conjunctions that link clauses logically) | `BOTH-ENG-U01-S01` + `BOTH-ENG-U02-S07` | This is a KLA standard, but the skill is choosing the right logical relationship (transitions) and building the clause (subordination). Many-to-one is fine. |
| 100 (perspectives and sources) | `ACT-READ-U02-S01` | Taught with point of view. |
| 133 (hypothesis an experiment tests) | `ACT-SCI-U02-S01` | Part of reading an experiment's design. |
| 152 (strengths and weaknesses of models) | `ACT-SCI-U03-S04` | Taught by comparing models. |
| 185, 324 (quantities and units; precision and rounding) | `BOTH-MATH-U07-S03` | The ACT "Quantities and Units" subcategory is too broad to split. Unit reasoning lives in the unit-conversion skill. |
| 207 (linear system as a matrix equation) | `ACT-MATH-U01-S06` | Taught in the matrices lesson. |
| 228 (radical functions) | `BOTH-MATH-U06-S07` | Key features of functions. Radical equations are in `BOTH-MATH-U06-S05`. |
| 236 to 240 (sequences and series) | `ACT-MATH-U02-S06` | "Series" was flagged as too vague to split. One skill covers arithmetic and geometric sequences and series. |
| 244 (angle addition) | `ACT-MATH-U03-S02` | Taught with trig identities. |
| 287 (simulation-based inference) | `BOTH-MATH-U08-S06` | Taught with sampling and margin of error. |
| 302 (absolute value as distance) | `ACT-MATH-U01-S02` | Number-line arithmetic. |
| 310 (defined operations) | `BOTH-MATH-U06-S01` | They behave like function notation. |
| 327 (angle sums of 90, 180, 360 degrees) | `BOTH-MATH-U10-S01` + `ACT-MATH-U04-S03` | Leads into polygon angle sums. |
| 353 (rounded values in reported data) | `BOTH-MATH-U08-S03` | Reading data displays. |
| 367 to 373 (ACT Modeling: producing, interpreting, understanding, evaluating, improving) | `ACT-MATH-U06-S02`, `ACT-MATH-U06-S03` | Modeling was flagged as too vague to split further. Two skills: building a model, and interpreting/evaluating/improving one. In the bank, Modeling is a secondary tag (`MOD`). |
| 376 to 381, 382, 388, 389, 390 (SAT Command of Evidence, Inferences, Cross-Text, Rhetorical Synthesis, Transitions) | `SAT-RW-U01-S01/S02`, `BOTH-READ-U03-S02`, `BOTH-READ-U01-S03`, `BOTH-READ-U03-S01`, `SAT-RW-U02-S01`, `BOTH-ENG-U01-S01` | Flagged as too vague to split. SAT1 names no subtypes, so each is one skill. Textual evidence is split into "finding that supports or weakens a claim" and "quotation that illustrates a claim", because SAT1 A34 names both. |
| 482 (area models for probability) | `BOTH-MATH-U09-S01` | Probability of a single event. |
| 494 (statements needed to prove a relationship) | `BOTH-MATH-U10-S02` | On the SAT this is asked about similar and congruent triangles. |

### 4c. In the map with no second-pass row

| Map skill(s) | Why it stays |
|---|---|
| All 73 strategy, Desmos Playbook and Test Week lessons (`*-U00`, `*-U90`, `*-U99`, `BOTH-MATH-U00`) | Required by CONTENT_PLAN sections 2 and 3 (CP3). They are not official content topics, so the second pass has no rows for them. |
| `ACT-READ-U04-S01` to `S04` (literary narrative, social science, humanities, natural science passages) | In the CONTENT_PLAN floor. ACT1 sec 1.5.2.1 and Table 2.3 describe the passage genres. They are passage types, not reporting categories, which is why the second pass has no rows for them. |
| `ACT-ENG-U04-S02` Verb mood: conditional and subjunctive | In the CONTENT_PLAN floor ("verb tense and mood"). ACT1 and the CCRS don't name mood separately, and the bank has no mood questions. Kept as a floor item at its question-count rank (0). It is a candidate to merge into `BOTH-ENG-U05-S01` if the floor is relaxed. |
| `ACT-MATH-U03-S04` Solving trig equations and reciprocal trig functions | ACT1 Table 1.9 puts trigonometric functions and identities in the Functions subcategory. The CONTENT_PLAN floor lists trig functions. The second pass folded this into identities and graphs. |
| `ACT-MATH-U04-S03` Polygons and their angles | In the CONTENT_PLAN floor ("polygons"). Now also linked from second-pass row 327. |
| `ACT-ENG-U04-S07` Idioms; `ACT-ENG-U02-S06` Ordering paragraphs | Legacy item types. See section 5, item 1. |

### 4d. Excluded on purpose

| Topic | Why |
|---|---|
| ACT Writing (essay) and the SAT Essay | Out of scope. CONTENT_PLAN covers only ACT English, Math, Reading and Science and SAT RW and Math, and LAUNCH_PLAN decision 5 agrees. The second pass lists both only as format facts, not as topic rows. |
| NOT/LEAST question stems | A stem format, not a topic. See section 5, item 2. |

## 5. Flagged items

1. **Discontinued English item types: idioms and paragraph ordering.**
   - ACT1 sec 1.5.1.2.4 says the Enhanced ACT discontinues usage items that test idiomatic language and organization items that test paragraph ordering. Sentence placement and paragraph division are kept.
   - The CCRS English page (ACT3) still lists idiom standards (USG 304/403/404/702) and paragraph rearranging (ORG 505). Older practice material, including 12 questions in our own forms, still tests idioms.
   - Both are floor items, so **they are kept, not dropped:** `ACT-ENG-U04-S07` *Idioms and prepositions* and `ACT-ENG-U02-S06` *Ordering paragraphs in an essay (legacy item type)*.
   - Both get **low priority** (210 and 211, after every ACT English, Math and Reading skill and before Science). Their `official_source` cites ACT1 sec 1.5.1.2.4.
   - Lessons should say plainly that these appear on older practice tests, not on the Enhanced ACT.
2. **NOT/LEAST sentence-structure stems.**
   - ACT1 sec 1.5.1.2.4 discontinues sentence-structure items with NOT in the stem.
   - The 2025-2026 student prep guide (*Preparing for the ACT Test*, https://www.act.org/content/dam/act/unsecured/documents/Preparing-for-the-ACT-e.pdf, read by the second pass) still mentions NOT/LEAST questions.
   - This is a question format, not a skill, so no skill is added. The ACT English Strategy lessons (`ACT-ENG-U00-S04`, `S05`) should mention that NOT/LEAST stems appear on older tests and may still appear outside sentence structure.
3. **Science is optional.** On national test dates, the student chooses. On school-day tests, the state or district decides (ACT1; ACT K-12 enhancements page, https://www.act.org/content/act/en/products-and-services/the-act/test-changes/enhancements/k12.html).
   - This doesn't change the map. Science stays a full section ranked after English, Math and Reading, as CONTENT_PLAN section 6 says.
   - `ACT-ENG-U90-S01` (scoring) and `ACT-SCI-U00-S01` should explain both cases, including that the Composite uses only English, Math and Reading and that Science feeds the STEM score.
4. **Math has 4 answer choices.** ACT1, the ACT Technical Manual and the prep guide all say 4. Older CCRS pages and legacy material reflect 5. Our forms already use 4. The ACT Math Strategy lessons (`ACT-MATH-U00-S01`, `S03`, `S08`) must use 4.
5. **Science Engineering and Design.** ACT1 Table 1.12 lists Engineering and Design subcategories under SIN and EMI and calls them "added for future development". The map keeps `ACT-SCI-U02-S08` and `ACT-SCI-U03-S06`.
   - They sit in the Science band, after the core Science skills by bank count. Neither has questions.
   - Lessons should not say these are reported as separate scores.
6. **Too vague to split.** The following were flagged:
   - SAT: Transitions, Rhetorical Synthesis, Cross-Text Connections, Inferences.
   - ACT: Modeling; Proof, Reasoning and Constructions; Quantities and Units; Series.
   
   Each maps many-to-one onto one or two skills (section 4b). None is split further than the source names.

**Format facts for strategy lessons.** Lesson writers should take these from the sources, not from memory:
- The ACT has no formula sheet (ACT1 sec 1.5.3.3.2).
- No calculator is allowed on ACT Science.
- CAS calculators are banned on the ACT. Online ACT testing has a built-in Desmos calculator.
- In each SAT RW module, questions run in domain order: Craft and Structure, Information and Ideas, Standard English Conventions, Expression of Ideas (SAT1 sec 3.1.1).
- SAT student-produced responses allow up to 6 characters, and the first may be a negative sign.
- The SAT allows a calculator on every Math question.

CONTENT_PLAN section 3 says every timing number must be re-checked before publishing.
