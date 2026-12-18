# Gap report

What the course content and the question bank are missing, per skill, in the course map's priority order. CONTENT_PLAN section 1 asks for it: skills with no or too few questions, so we know what to write. It is built from the files in this repo on 2026-12-17: `course-map.csv`, `question-skill-map.csv` (2,761 real questions; the 14 DEBUG `ex-*` examples are left out), `traps.csv`, `interactives.csv` and `content/videos/manifest.csv`.

## Summary

- **271 skills**: 198 content skills and 73 strategy, Desmos Playbook and Test Week lessons.
- **Lessons:** none of the 271 course-map lessons is drafted yet. The 9 lessons under `backend/learning/content/course/` are examples written against the old skills.
- **Questions:** 71 content skills have **no question of any kind**, and 40 more have fewer than 10. Strategy lessons have no questions by design. They need timed drills and "which strategy fits" items (CONTENT_PLAN section 3).
- **Writing estimate:** about 3,903 new questions for the content skills. That is 10 lesson items per skill (3 to 5 knowledge checks and 5 mastery items, always new and original), plus enough bank items to give each skill at least 10 practice questions.
- **Interactives:** 190 skills have no existing interactive, only a planned `new_needed` one (120 content skills and 70 strategy lessons). None of the 11 simulators and 13 scored games reports per-skill results yet, so none can go in a lesson until it is wired (`needs_wiring`; Lane 4 C5 for games). The 14th game, Ace's Obby, is a reward and needs no skills.
- **Traps:** 77 content skills have no trap code mapped in `traps.csv`, so their trap spotlight needs a new trap code first (CONTENT_PLAN section 7).
- **Question tags (CONTENT_PLAN section 8):**
  - Only 42 of the 2,620 ACT form questions carry trap codes on their wrong choices; all 78 multiple-choice diagnostic questions do (the other 6 are SAT student-produced responses).
  - No question carries `desmos_able`, `est_seconds`, `test_format` or `secondary_skill_ids` yet; the K0 fields don't exist until Lane 2 adds them.
  - The 163 Modeling questions have their secondary skill in `question-skill-map.csv`, ready for import.
- **Videos:** none of the 747 manifest rows has a spec yet. The 76 priority 1 specs are due Dec 26.
- **Series traps:** the trap lists from the Can You Beat Ace? and A or B? video series are not in this repo, so `traps.csv` has only the 99 database codes. Rahbe keeps those series in separate skills. Their traps still need adding.

## How to read the tables

- **Rank** is the course map's `priority` (1 = build first).
- **Form**, **Dx** and **Bank** count questions whose primary skill is this one. Form questions come from the 20 ACT practice forms, Dx from the ACT and SAT diagnostics, and Bank from the 57 practice/course questions.
  - Form questions serve full-length tests unless an admin moves a form into the practice bank.
  - Diagnostic questions never appear in practice (`learning/practice.py`).
  - So **Bank** is the practice supply that exists today.
- **Questions**: **zero** means nothing in any source, thin means 1 to 9, and ok means 10 or more.
- **Traps** is how many `traps.csv` codes list the skill.
- **Interactive** names existing simulators and games with their status, or **none** with the planned `new_needed` row.
- **Video priority** is the manifest priority of the skill's `EXP` video.
- **To write** = 10 lesson items + whatever brings Bank up to 10.

## 1. ACT English, Math and Reading (launch scope)

163 skills, 47 with zero questions.

| Rank | Skill | Title | Form | Dx | Bank | Questions | Traps | Interactive | Video priority | To write |
|---|---|---|---|---|---|---|---|---|---|---|
| 47 | `BOTH-ENG-U01-S01` | Choosing a transition by its logical relationship | 111 | 3 | 5 | ok | 1 | `passage_annotator` (needs_wiring), `transition-match` (needs_wiring) | 1 | 15 |
| 48 | `BOTH-READ-U01-S02` | Locating and understanding details | 103 | 1 | 0 | ok | 3 | **none**; planned `new-reading-lens` | 1 | 20 |
| 49 | `ACT-ENG-U01-S04` | Judging whether an essay meets a stated goal | 94 | 1 | 0 | ok | 4 | **none**; planned `new-essay-editor` | 1 | 20 |
| 50 | `ACT-ENG-U01-S01` | Relevance: keeping, adding or deleting a sentence | 92 | 1 | 0 | ok | 2 | **none**; planned `new-essay-editor` | 1 | 20 |
| 51 | `BOTH-READ-U01-S03` | Drawing inferences | 86 | 3 | 0 | ok | 6 | **none**; planned `new-reading-lens` | 1 | 20 |
| 52 | `BOTH-READ-U02-S03` | Function of a sentence or paragraph | 84 | 2 | 0 | ok | 4 | **none**; planned `new-reading-lens` | 1 | 20 |
| 53 | `BOTH-READ-U01-S01` | Central idea and theme | 75 | 1 | 1 | ok | 4 | `passage_annotator` (needs_wiring) | 1 | 19 |
| 54 | `ACT-ENG-U03-S02` | Redundancy | 71 | 1 | 1 | ok | 1 | **none**; planned `new-essay-editor` | 1 | 19 |
| 55 | `BOTH-READ-U02-S01` | Word and phrase meaning in context | 71 | 4 | 6 | ok | 3 | `context-clues` (needs_wiring) | 2 | 14 |
| 56 | `BOTH-READ-U03-S01` | Comparing paired passages and cross-text connections | 71 | 1 | 0 | ok | 3 | **none**; planned `new-reading-lens` | 2 | 20 |
| 57 | `BOTH-READ-U03-S02` | Using data from tables and graphs with a text | 65 | 2 | 0 | ok | 8 | **none**; planned `new-reading-lens` | 2 | 20 |
| 58 | `ACT-ENG-U03-S04` | Consistent style and tone | 58 | 0 | 0 | ok | 0 | **none**; planned `new-essay-editor` | 2 | 20 |
| 59 | `BOTH-ENG-U04-S01` | Subject-verb agreement | 56 | 1 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 60 | `ACT-ENG-U03-S03` | Precise word choice | 44 | 0 | 0 | ok | 1 | **none**; planned `new-essay-editor` | 2 | 20 |
| 61 | `BOTH-ENG-U05-S01` | Verb tense and aspect | 44 | 0 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 62 | `ACT-READ-U01-S02` | Cause and effect | 43 | 1 | 0 | ok | 2 | **none**; planned `new-reading-lens` | 2 | 20 |
| 63 | `ACT-ENG-U04-S01` | Parallel structure | 38 | 0 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 64 | `BOTH-MATH-U06-S01` | Function notation and evaluating functions | 38 | 0 | 0 | ok | 1 | `graph` (needs_wiring), `function_machine` (needs_wiring) | 1 | 20 |
| 65 | `BOTH-ENG-U06-S02` | Plural and possessive nouns | 37 | 4 | 1 | ok | 1 | `a-or-b` (needs_content) | 2 | 19 |
| 66 | `ACT-MATH-U02-S06` | Arithmetic and geometric sequences and series | 36 | 1 | 0 | ok | 2 | **none**; planned `new-function-lab` | 1 | 20 |
| 67 | `BOTH-MATH-U08-S01` | Mean, median and mode | 36 | 2 | 1 | ok | 3 | `data_explorer` (needs_wiring) | 1 | 19 |
| 68 | `ACT-ENG-U02-S03` | Conclusions and closing sentences | 35 | 0 | 0 | ok | 0 | **none**; planned `new-essay-editor` | 2 | 20 |
| 69 | `ACT-ENG-U02-S01` | Placing a sentence in a paragraph | 33 | 0 | 0 | ok | 0 | **none**; planned `new-essay-editor` | 2 | 20 |
| 70 | `BOTH-MATH-U07-S04` | Percents | 33 | 2 | 1 | ok | 1 | `percent_bar` (needs_wiring), `percent-blitz` (needs_wiring) | 1 | 19 |
| 71 | `ACT-READ-U02-S02` | Tone and the author's attitude | 30 | 0 | 0 | ok | 0 | **none**; planned `new-reading-lens` | 2 | 20 |
| 72 | `BOTH-ENG-U06-S01` | Modifier placement: dangling and misplaced modifiers | 29 | 1 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 73 | `ACT-ENG-U01-S02` | Adding detail that supports a point | 28 | 0 | 0 | ok | 2 | **none**; planned `new-essay-editor` | 2 | 20 |
| 74 | `ACT-READ-U03-S01` | Identifying a central claim | 2 | 0 | 0 | thin | 0 | `passage_annotator` (needs_wiring) | 2 | 20 |
| 75 | `ACT-READ-U03-S02` | How evidence supports an argument | 28 | 1 | 0 | ok | 2 | `passage_annotator` (needs_wiring) | 2 | 20 |
| 76 | `BOTH-ENG-U03-S03` | Commas around nonessential elements and appositives | 27 | 0 | 2 | ok | 1 | `a-or-b` (needs_content), `comma-splice-sprint` (needs_wiring) | 2 | 18 |
| 77 | `ACT-ENG-U03-S01` | Concision: cutting wordiness | 26 | 0 | 0 | ok | 1 | **none**; planned `new-essay-editor` | 2 | 20 |
| 78 | `ACT-MATH-U01-S05` | Complex numbers | 26 | 1 | 0 | ok | 1 | **none**; planned `new-number-lab` | 2 | 20 |
| 79 | `BOTH-MATH-U10-S06` | Area and perimeter | 26 | 1 | 0 | ok | 1 | `shape` (needs_wiring) | 2 | 20 |
| 80 | `BOTH-MATH-U10-S07` | Volume and surface area | 26 | 0 | 0 | ok | 2 | `shape` (needs_wiring) | 2 | 20 |
| 81 | `BOTH-MATH-U04-S04` | Exponent rules | 25 | 1 | 0 | ok | 1 | **none**; planned `new-exponent-lab` | 2 | 20 |
| 82 | `BOTH-MATH-U10-S09` | Distance, midpoint and partitioning a segment | 24 | 0 | 0 | ok | 1 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 83 | `BOTH-MATH-U11-S04` | Equation of a circle | 25 | 1 | 0 | ok | 2 | **none**; planned `desmos-block` | 2 | 20 |
| 84 | `BOTH-MATH-U04-S01` | Combining like terms and distributing | 15 | 0 | 1 | ok | 2 | `balance` (needs_wiring), `beat-ace` (needs_wiring), `trap-hunter` (needs_wiring) +5 | 2 | 19 |
| 85 | `BOTH-MATH-U04-S02` | Multiplying polynomials | 4 | 1 | 0 | thin | 4 | **none**; planned `new-algebra-tiles` | 2 | 20 |
| 86 | `BOTH-MATH-U04-S03` | Factoring: common factors, difference of squares and trinomials | 12 | 1 | 0 | ok | 1 | **none**; planned `desmos-block` | 2 | 20 |
| 87 | `BOTH-MATH-U05-S01` | Solving quadratics by factoring | 24 | 2 | 4 | ok | 1 | **none**; planned `desmos-block` | 2 | 16 |
| 88 | `BOTH-MATH-U07-S01` | Ratios, proportions, scale drawings and variation | 23 | 1 | 0 | ok | 3 | `percent_bar` (needs_wiring) | 2 | 20 |
| 89 | `BOTH-MATH-U07-S05` | Percent change | 23 | 1 | 4 | ok | 3 | `percent_bar` (needs_wiring), `percent-blitz` (needs_wiring) | 2 | 16 |
| 90 | `ACT-MATH-U01-S06` | Matrices | 22 | 0 | 0 | ok | 0 | **none**; planned `new-number-lab` | 2 | 20 |
| 91 | `BOTH-MATH-U11-S01` | Circumference and area of circles | 0 | 0 | 0 | **zero** | 2 | `shape` (needs_wiring) | 2 | 20 |
| 92 | `BOTH-MATH-U11-S02` | Arc length and sector area | 22 | 1 | 0 | ok | 3 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 93 | `BOTH-ENG-U06-S03` | Possessive determiners and contractions | 21 | 0 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 94 | `BOTH-ENG-U02-S01` | Complete sentences and fragments | 4 | 1 | 1 | thin | 2 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content) | 2 | 19 |
| 95 | `BOTH-ENG-U02-S03` | Semicolons between independent clauses | 19 | 0 | 1 | ok | 1 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content), `comma-splice-sprint` (needs_wiring) | 2 | 19 |
| 96 | `BOTH-MATH-U09-S01` | Probability of a single event | 19 | 1 | 0 | ok | 3 | **none**; planned `new-probability-lab` | 2 | 20 |
| 97 | `BOTH-MATH-U06-S02` | Exponential growth and decay | 11 | 1 | 0 | ok | 2 | **none**; planned `desmos-block` | 2 | 20 |
| 98 | `ACT-MATH-U02-S04` | Logarithms and solving exponential equations | 18 | 1 | 0 | ok | 2 | **none**; planned `desmos-block` | 2 | 20 |
| 99 | `BOTH-MATH-U10-S01` | Angles, parallel lines and triangle angle sums | 18 | 1 | 0 | ok | 2 | `geometry` (needs_wiring) | 2 | 20 |
| 100 | `ACT-READ-U02-S01` | Point of view and the narrator | 18 | 0 | 0 | ok | 0 | **none**; planned `new-reading-lens` | 2 | 20 |
| 101 | `BOTH-ENG-U02-S02` | Run-ons and comma splices | 17 | 2 | 3 | ok | 3 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content), `comma-splice-sprint` (needs_wiring) | 2 | 17 |
| 102 | `BOTH-MATH-U02-S01` | Slope from points, graphs and tables | 11 | 0 | 1 | ok | 1 | `graph` (needs_wiring), `function_machine` (needs_wiring) | 2 | 19 |
| 103 | `BOTH-MATH-U02-S04` | Parallel and perpendicular lines | 17 | 0 | 0 | ok | 1 | `graph` (needs_wiring) | 2 | 20 |
| 104 | `BOTH-MATH-U06-S06` | Graph transformations | 17 | 0 | 0 | ok | 1 | `graph` (needs_wiring) | 2 | 20 |
| 105 | `ACT-ENG-U04-S09` | Pronoun case and reflexive pronouns | 16 | 1 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 106 | `ACT-MATH-U04-S01` | Conic sections: parabolas, ellipses and hyperbolas | 16 | 0 | 0 | ok | 1 | `graph` (needs_wiring) | 2 | 20 |
| 107 | `BOTH-MATH-U07-S02` | Rates and unit rates | 16 | 1 | 0 | ok | 3 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 108 | `ACT-READ-U01-S03` | Comparative relationships | 16 | 0 | 0 | ok | 1 | **none**; planned `new-reading-lens` | 2 | 20 |
| 109 | `ACT-MATH-U02-S03` | Inverse functions | 15 | 0 | 0 | ok | 0 | **none**; planned `new-function-lab` | 2 | 20 |
| 110 | `ACT-MATH-U05-S03` | Compound events: and, or, complements and independence | 15 | 0 | 0 | ok | 1 | **none**; planned `new-probability-lab` | 2 | 20 |
| 111 | `BOTH-ENG-U03-S06` | Dashes and parentheses | 14 | 0 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 112 | `ACT-MATH-U05-S01` | Counting principle and Venn diagrams | 14 | 0 | 0 | ok | 1 | **none**; planned `new-probability-lab` | 2 | 20 |
| 113 | `ACT-MATH-U05-S04` | Expected value | 14 | 0 | 0 | ok | 0 | **none**; planned `new-probability-lab` | 2 | 20 |
| 114 | `BOTH-MATH-U04-S05` | Rational exponents and radicals | 14 | 0 | 0 | ok | 2 | **none**; planned `new-exponent-lab` | 2 | 20 |
| 115 | `BOTH-MATH-U05-S04` | Quadratic functions: vertex, zeros and forms | 14 | 0 | 0 | ok | 1 | `graph` (needs_wiring) | 2 | 20 |
| 116 | `BOTH-MATH-U07-S03` | Unit conversion | 14 | 0 | 0 | ok | 1 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 117 | `BOTH-MATH-U09-S02` | Conditional probability | 14 | 1 | 0 | ok | 2 | **none**; planned `new-probability-lab` | 2 | 20 |
| 118 | `BOTH-ENG-U03-S05` | Unnecessary punctuation | 13 | 1 | 0 | ok | 2 | `a-or-b` (needs_content) | 2 | 20 |
| 119 | `ACT-MATH-U05-S02` | Permutations and combinations | 13 | 1 | 0 | ok | 3 | **none**; planned `new-probability-lab` | 2 | 20 |
| 120 | `BOTH-MATH-U01-S01` | Solving linear equations in one variable | 13 | 2 | 5 | ok | 5 | `graph` (needs_wiring), `balance` (needs_wiring), `beat-ace` (needs_wiring) +6 | 2 | 15 |
| 121 | `BOTH-MATH-U01-S04` | Writing linear equations and inequalities from words | 11 | 0 | 0 | ok | 3 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 122 | `BOTH-MATH-U03-S01` | Solving a system of two linear equations | 0 | 1 | 4 | thin | 3 | `graph` (needs_wiring), `cancel-out` (needs_wiring) | 2 | 16 |
| 123 | `BOTH-MATH-U03-S03` | Writing and interpreting systems from word problems | 13 | 1 | 1 | ok | 2 | **none**; planned `desmos-block` | 2 | 19 |
| 124 | `BOTH-MATH-U03-S05` | Systems with a linear and a nonlinear equation | 13 | 0 | 0 | ok | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 125 | `ACT-MATH-U01-S02` | Arithmetic: fractions, decimals, the number line and order of operations | 12 | 0 | 0 | ok | 2 | `number_line` (needs_wiring) | 2 | 20 |
| 126 | `ACT-MATH-U01-S07` | Vectors | 12 | 0 | 0 | ok | 0 | **none**; planned `new-number-lab` | 2 | 20 |
| 127 | `ACT-MATH-U02-S02` | Composite functions | 12 | 1 | 0 | ok | 2 | **none**; planned `new-function-lab` | 2 | 20 |
| 128 | `BOTH-MATH-U01-S03` | Solving linear and compound inequalities | 12 | 1 | 0 | ok | 2 | `number_line` (needs_wiring) | 2 | 20 |
| 129 | `BOTH-MATH-U03-S02` | Systems with no solution or infinitely many solutions | 12 | 0 | 0 | ok | 0 | `graph` (needs_wiring) | 2 | 20 |
| 130 | `BOTH-MATH-U06-S05` | Rational and radical equations | 12 | 0 | 0 | ok | 1 | **none**; planned `desmos-block` | 2 | 20 |
| 131 | `BOTH-MATH-U11-S03` | Radians, degrees and the unit circle | 12 | 0 | 0 | ok | 0 | `unit_circle` (needs_wiring) | 2 | 20 |
| 132 | `ACT-READ-U01-S01` | Sequence of events | 12 | 0 | 1 | ok | 0 | **none**; planned `new-reading-lens` | 2 | 19 |
| 133 | `BOTH-ENG-U02-S04` | Colons | 11 | 0 | 1 | ok | 1 | `a-or-b` (needs_content) | 2 | 19 |
| 134 | `BOTH-ENG-U03-S02` | Commas and semicolons in a series | 11 | 0 | 0 | ok | 2 | `a-or-b` (needs_content) | 2 | 20 |
| 135 | `BOTH-ENG-U04-S02` | Pronoun-antecedent agreement | 10 | 0 | 0 | ok | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 136 | `BOTH-ENG-U05-S02` | Verb finiteness: verbs, gerunds, participles and infinitives | 9 | 0 | 0 | thin | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 137 | `BOTH-MATH-U05-S02` | The quadratic formula and the discriminant | 9 | 1 | 1 | ok | 3 | **none**; planned `desmos-block` | 2 | 19 |
| 138 | `BOTH-MATH-U10-S02` | Similar and congruent triangles | 9 | 0 | 0 | thin | 1 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 139 | `BOTH-MATH-U10-S03` | The Pythagorean theorem | 0 | 0 | 0 | **zero** | 2 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 140 | `BOTH-MATH-U10-S05` | Right triangle trigonometry | 9 | 1 | 0 | ok | 4 | `unit_circle` (needs_wiring) | 2 | 20 |
| 141 | `ACT-MATH-U03-S01` | Graphs of sine and cosine: amplitude and period | 8 | 0 | 0 | thin | 0 | `unit_circle` (needs_wiring) | 2 | 20 |
| 142 | `BOTH-ENG-U02-S05` | Commas with coordinating conjunctions | 7 | 0 | 2 | thin | 1 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content), `comma-splice-sprint` (needs_wiring) | 2 | 18 |
| 143 | `BOTH-MATH-U01-S05` | Solving a formula for one variable | 7 | 0 | 0 | thin | 1 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 144 | `BOTH-MATH-U08-S02` | Spread: range, standard deviation and outliers | 7 | 0 | 0 | thin | 1 | `data_explorer` (needs_wiring) | 2 | 20 |
| 145 | `BOTH-READ-U02-S02` | Author's purpose | 6 | 2 | 0 | thin | 3 | **none**; planned `new-reading-lens` | 2 | 20 |
| 146 | `ACT-ENG-U02-S02` | Introductions and opening sentences | 5 | 0 | 0 | thin | 0 | **none**; planned `new-essay-editor` | 2 | 20 |
| 147 | `BOTH-MATH-U01-S06` | Absolute value equations and inequalities | 5 | 0 | 0 | thin | 2 | `number_line` (needs_wiring) | 2 | 20 |
| 148 | `ACT-READ-U03-S03` | Evaluating reasoning: facts, opinions, counterclaims and bias | 5 | 0 | 0 | thin | 0 | `passage_annotator` (needs_wiring) | 2 | 20 |
| 149 | `ACT-READ-U02-S03` | Figurative and connotative language | 3 | 0 | 0 | thin | 1 | **none**; planned `new-reading-lens` | 2 | 20 |
| 150 | `ACT-ENG-U04-S11` | Relative pronouns: who, whom, which and that | 2 | 0 | 0 | thin | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 151 | `BOTH-ENG-U03-S01` | Commas after introductory elements | 2 | 0 | 0 | thin | 0 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content) | 2 | 20 |
| 152 | `BOTH-MATH-U10-S04` | Special right triangles | 2 | 1 | 0 | thin | 1 | `unit_circle` (needs_wiring), `geometry` (needs_wiring) | 2 | 20 |
| 153 | `BOTH-READ-U02-S04` | Overall text structure | 2 | 0 | 0 | thin | 0 | **none**; planned `new-reading-lens` | 2 | 20 |
| 154 | `ACT-ENG-U04-S03` | Irregular verbs, past participles and 'would have' | 1 | 0 | 0 | thin | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 155 | `ACT-ENG-U04-S05` | Comparatives and superlatives | 1 | 0 | 0 | thin | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 156 | `ACT-ENG-U04-S08` | Commonly confused words | 1 | 0 | 0 | thin | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 157 | `BOTH-ENG-U03-S04` | Essential elements: when not to use commas | 1 | 0 | 0 | thin | 1 | `a-or-b` (needs_content) | 2 | 20 |
| 158 | `ACT-ENG-U01-S03` | Purpose of a word, phrase or sentence | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-essay-editor` | 2 | 20 |
| 159 | `ACT-ENG-U01-S05` | Strongest support for a claim and answering a counterclaim | 0 | 0 | 0 | **zero** | 1 | `passage_annotator` (needs_wiring) | 2 | 20 |
| 160 | `ACT-ENG-U02-S04` | Where to divide or join paragraphs | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-essay-editor` | 2 | 20 |
| 161 | `ACT-ENG-U02-S05` | Transition sentences between paragraphs | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-essay-editor` | 2 | 20 |
| 162 | `ACT-ENG-U04-S02` | Verb mood: conditional and subjunctive | 0 | 0 | 0 | **zero** | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 163 | `ACT-ENG-U04-S04` | Shifts in verb voice and pronoun person | 0 | 0 | 0 | **zero** | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 164 | `ACT-ENG-U04-S06` | Adjectives and adverbs | 0 | 0 | 0 | **zero** | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 165 | `ACT-ENG-U04-S10` | Vague and ambiguous pronouns | 0 | 0 | 0 | **zero** | 0 | `a-or-b` (needs_content) | 2 | 20 |
| 166 | `BOTH-ENG-U02-S06` | Conjunctive adverbs and their punctuation | 0 | 0 | 1 | thin | 2 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content), `comma-splice-sprint` (needs_wiring) | 2 | 19 |
| 167 | `BOTH-ENG-U02-S07` | Subordination and coordination | 0 | 0 | 0 | **zero** | 2 | `sentence_builder` (needs_wiring), `a-or-b` (needs_content), `comma-splice-sprint` (needs_wiring) | 2 | 20 |
| 168 | `ACT-MATH-U01-S01` | Number properties: factors, multiples and primes | 0 | 1 | 0 | thin | 1 | **none**; planned `new-number-lab` | 2 | 20 |
| 169 | `ACT-MATH-U01-S03` | Rational and irrational numbers | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-number-lab` | 2 | 20 |
| 170 | `ACT-MATH-U01-S04` | Scientific notation | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-exponent-lab` | 2 | 20 |
| 171 | `ACT-MATH-U02-S01` | Domain and range | 0 | 0 | 0 | **zero** | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 172 | `ACT-MATH-U02-S05` | Piecewise functions | 0 | 0 | 0 | **zero** | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 173 | `ACT-MATH-U02-S07` | Polynomial division and the remainder theorem | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-algebra-tiles` | 2 | 20 |
| 174 | `BOTH-MATH-U04-S06` | Rational expressions | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-algebra-tiles` | 2 | 20 |
| 175 | `ACT-MATH-U02-S08` | Rational functions and asymptotes | 0 | 0 | 0 | **zero** | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 176 | `ACT-MATH-U02-S09` | Quadratic and polynomial inequalities | 0 | 0 | 0 | **zero** | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 177 | `ACT-MATH-U02-S10` | The binomial theorem | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-algebra-tiles` | 2 | 20 |
| 178 | `ACT-MATH-U03-S02` | Trig identities | 0 | 0 | 0 | **zero** | 1 | `unit_circle` (needs_wiring) | 2 | 20 |
| 179 | `ACT-MATH-U03-S03` | Law of sines, law of cosines and triangle area | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 180 | `ACT-MATH-U03-S04` | Solving trig equations and reciprocal trig functions | 0 | 0 | 0 | **zero** | 0 | `unit_circle` (needs_wiring) | 2 | 20 |
| 181 | `ACT-MATH-U04-S02` | Geometric transformations | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 182 | `ACT-MATH-U04-S03` | Polygons and their angles | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 183 | `ACT-MATH-U04-S04` | Logical reasoning, proof and constructions | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 184 | `ACT-MATH-U05-S05` | Normal distributions | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-probability-lab` | 2 | 20 |
| 185 | `ACT-MATH-U06-S01` | Multi-step word problems | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 186 | `ACT-MATH-U06-S02` | Building a model from a situation | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 187 | `ACT-MATH-U06-S03` | Interpreting, evaluating and improving a model | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-word-problem-builder` | 2 | 20 |
| 188 | `BOTH-MATH-U01-S02` | Linear equations with no solution or infinitely many solutions | 0 | 0 | 0 | **zero** | 0 | `graph` (needs_wiring), `boss-level` (needs_wiring) | 2 | 20 |
| 189 | `BOTH-MATH-U02-S02` | Slope-intercept and standard form: graphing lines | 0 | 2 | 0 | thin | 1 | `graph` (needs_wiring) | 2 | 20 |
| 190 | `BOTH-MATH-U02-S03` | Writing the equation of a line | 0 | 0 | 0 | **zero** | 0 | `graph` (needs_wiring), `function_machine` (needs_wiring) | 2 | 20 |
| 191 | `BOTH-MATH-U02-S05` | Interpreting slope and intercepts in context | 0 | 1 | 0 | thin | 1 | `graph` (needs_wiring) | 2 | 20 |
| 192 | `BOTH-MATH-U02-S06` | Linear inequalities in two variables and their graphs | 0 | 0 | 0 | **zero** | 1 | **none**; planned `desmos-block` | 2 | 20 |
| 193 | `BOTH-MATH-U03-S04` | Systems of linear inequalities | 0 | 0 | 0 | **zero** | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 194 | `BOTH-MATH-U05-S03` | Completing the square | 0 | 0 | 0 | **zero** | 0 | `graph` (needs_wiring) | 2 | 20 |
| 195 | `BOTH-MATH-U06-S03` | Linear vs exponential models | 0 | 0 | 0 | **zero** | 1 | **none**; planned `desmos-block` | 2 | 20 |
| 196 | `BOTH-MATH-U06-S04` | Polynomial and simple rational functions: zeros and graphs | 0 | 0 | 0 | **zero** | 0 | **none**; planned `desmos-block` | 2 | 20 |
| 197 | `BOTH-MATH-U06-S07` | Interpreting graphs and key features of functions | 0 | 1 | 0 | thin | 2 | `graph` (needs_wiring) | 2 | 20 |
| 198 | `BOTH-MATH-U08-S03` | Data displays: tables, bar charts, box plots, histograms and dot plots | 0 | 0 | 0 | **zero** | 1 | `data_explorer` (needs_wiring) | 2 | 20 |
| 199 | `BOTH-MATH-U08-S04` | Scatterplots and lines of best fit | 0 | 1 | 0 | thin | 0 | `data_explorer` (needs_wiring) | 2 | 20 |
| 200 | `BOTH-MATH-U08-S05` | Two-way tables | 0 | 0 | 0 | **zero** | 2 | **none**; planned `new-probability-lab` | 2 | 20 |
| 201 | `BOTH-MATH-U08-S06` | Sampling, inference and margin of error | 0 | 0 | 0 | **zero** | 3 | **none**; planned `new-sampling-lab` | 2 | 20 |
| 202 | `BOTH-MATH-U08-S07` | Observational studies and experiments | 0 | 1 | 0 | thin | 3 | **none**; planned `new-sampling-lab` | 2 | 20 |
| 203 | `BOTH-MATH-U10-S08` | Scale factors and their effect on area and volume | 0 | 0 | 0 | **zero** | 1 | `shape` (needs_wiring) | 2 | 20 |
| 204 | `BOTH-MATH-U11-S05` | Central and inscribed angles, chords and tangents | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-geometry-lab` | 2 | 20 |
| 205 | `ACT-READ-U01-S04` | Summarizing ideas across a text | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-reading-lens` | 2 | 20 |
| 206 | `ACT-READ-U04-S01` | Literary narrative passages | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-reading-lens` | 2 | 20 |
| 207 | `ACT-READ-U04-S02` | Social science passages | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-reading-lens` | 2 | 20 |
| 208 | `ACT-READ-U04-S03` | Humanities passages | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-reading-lens` | 2 | 20 |
| 209 | `ACT-READ-U04-S04` | Natural science passages | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-reading-lens` | 2 | 20 |

## 2. Legacy English item types (low-priority floor items)

2 skills, 1 with zero questions.

| Rank | Skill | Title | Form | Dx | Bank | Questions | Traps | Interactive | Video priority | To write |
|---|---|---|---|---|---|---|---|---|---|---|
| 210 | `ACT-ENG-U04-S07` | Idioms and prepositions | 12 | 0 | 0 | ok | 0 | `a-or-b` (needs_content) | 4 | 20 |
| 211 | `ACT-ENG-U02-S06` | Ordering paragraphs in an essay (legacy item type) | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-essay-editor` | 4 | 20 |

## 3. ACT Science (post-launch unless Kentucky's test includes Science)

30 skills, 23 with zero questions.

| Rank | Skill | Title | Form | Dx | Bank | Questions | Traps | Interactive | Video priority | To write |
|---|---|---|---|---|---|---|---|---|---|---|
| 217 | `ACT-SCI-U01-S01` | Reading values from tables and graphs | 0 | 1 | 1 | thin | 4 | **none**; planned `new-figure-reader` | 2 | 19 |
| 218 | `ACT-SCI-U01-S02` | Identifying trends and relationships between variables | 0 | 1 | 4 | thin | 3 | `data_explorer` (needs_wiring) | 2 | 16 |
| 219 | `ACT-SCI-U01-S04` | Interpolation | 0 | 1 | 1 | thin | 1 | **none**; planned `new-figure-reader` | 2 | 19 |
| 220 | `ACT-SCI-U01-S05` | Extrapolation and predictions from trends | 0 | 0 | 2 | thin | 2 | **none**; planned `new-figure-reader` | 2 | 18 |
| 221 | `ACT-SCI-U01-S03` | Comparing and combining data from several figures | 0 | 1 | 0 | thin | 5 | **none**; planned `new-figure-reader` | 2 | 20 |
| 222 | `ACT-SCI-U02-S01` | Understanding an experiment's design and procedure | 0 | 1 | 0 | thin | 1 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 223 | `ACT-SCI-U03-S01` | Whether data support a hypothesis or conclusion | 0 | 1 | 0 | thin | 2 | **none**; planned `new-figure-reader` | 2 | 20 |
| 224 | `ACT-SCI-U01-S06` | Translating data between tables and graphs | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-figure-reader` | 2 | 20 |
| 225 | `ACT-SCI-U01-S07` | Using math relationships in data | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-figure-reader` | 2 | 20 |
| 226 | `ACT-SCI-U02-S02` | Independent, dependent and controlled variables | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 227 | `ACT-SCI-U02-S03` | Controls and control groups | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 228 | `ACT-SCI-U02-S04` | Comparing experiments | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 229 | `ACT-SCI-U02-S05` | Predicting results of new trials | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 230 | `ACT-SCI-U02-S06` | Extending and improving an experiment | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 231 | `ACT-SCI-U02-S07` | Precision, accuracy and measurement error | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 232 | `ACT-SCI-U02-S08` | Engineering and design: goals, constraints and tradeoffs | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-experiment-designer` | 2 | 20 |
| 233 | `ACT-SCI-U03-S02` | How new information strengthens or weakens a claim | 0 | 0 | 0 | **zero** | 1 | **none**; planned `new-viewpoints-compare` | 2 | 20 |
| 234 | `ACT-SCI-U03-S03` | Conflicting viewpoints: understanding each model | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-viewpoints-compare` | 2 | 20 |
| 235 | `ACT-SCI-U03-S04` | Conflicting viewpoints: comparing models | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-viewpoints-compare` | 2 | 20 |
| 236 | `ACT-SCI-U03-S05` | Predictions and hypotheses from models | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-viewpoints-compare` | 2 | 20 |
| 237 | `ACT-SCI-U03-S06` | Evaluating engineering solutions with evidence | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-viewpoints-compare` | 2 | 20 |
| 238 | `ACT-SCI-U04-S01` | Lab basics: terms, units and measurement | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 239 | `ACT-SCI-U04-S02` | Cells and living systems | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 240 | `ACT-SCI-U04-S03` | Genetics and heredity | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 241 | `ACT-SCI-U04-S04` | Ecology and evolution | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 242 | `ACT-SCI-U04-S05` | Matter, density and solutions | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 243 | `ACT-SCI-U04-S06` | Chemical reactions and the periodic table | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 244 | `ACT-SCI-U04-S07` | Motion, forces and energy | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 245 | `ACT-SCI-U04-S08` | Waves, light and electricity | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |
| 246 | `ACT-SCI-U04-S09` | Earth and space science | 0 | 0 | 0 | **zero** | 0 | **none**; planned `new-science-sprint` | 2 | 20 |

## 4. SAT-only skills (post-launch)

3 skills, 0 with zero questions.

| Rank | Skill | Title | Form | Dx | Bank | Questions | Traps | Interactive | Video priority | To write |
|---|---|---|---|---|---|---|---|---|---|---|
| 269 | `SAT-RW-U02-S01` | Rhetorical synthesis: using notes to meet a goal | 0 | 2 | 0 | thin | 2 | **none**; planned `new-essay-editor` | 3 | 20 |
| 270 | `SAT-RW-U01-S01` | Choosing a finding that supports or weakens a claim | 0 | 1 | 0 | thin | 4 | `passage_annotator` (needs_wiring) | 3 | 20 |
| 271 | `SAT-RW-U01-S02` | Choosing a quotation that illustrates a claim | 0 | 1 | 0 | thin | 2 | `passage_annotator` (needs_wiring) | 3 | 20 |

## 5. Strategy, Desmos Playbook and Test Week lessons

These lessons have no content questions by design. Each needs timed drills or "which strategy fits" items, and the Desmos Playbook needs Desmos lesson blocks (Lane 2 T3).

| Unit | Lessons | Interactive (all planned) | Video priority |
|---|---|---|---|
| `ACT-ENG-U90` ACT Strategy | 9 | `new-pacing-drill`, `new-score-calculator`, `new-test-day-checklist` | 1 |
| `ACT-ENG-U00` ACT English Strategy | 7 | `new-pacing-drill`, `new-strategy-picker` | 1 |
| `ACT-MATH-U00` ACT Math Strategy | 8 | `desmos-block`, `new-pacing-drill`, `new-strategy-picker` | 1 |
| `BOTH-MATH-U00` Desmos Playbook | 11 | `desmos-block` | 4 |
| `ACT-READ-U00` ACT Reading Strategy | 5 | `new-pacing-drill`, `new-strategy-picker`, `passage_annotator` | 1 |
| `ACT-ENG-U99` ACT Test Week | 6 | `new-test-day-checklist` | 1 |
| `ACT-SCI-U00` ACT Science Strategy | 5 | `new-pacing-drill`, `new-strategy-picker` | 2 |
| `SAT-RW-U90` SAT Strategy | 6 | `new-pacing-drill`, `new-score-calculator`, `new-test-day-checklist` | 3 |
| `SAT-RW-U00` SAT Reading and Writing Strategy | 6 | `new-pacing-drill`, `new-strategy-picker`, `sentence_builder` | 3 |
| `SAT-MATH-U00` SAT Math Strategy | 4 | `desmos-block`, `new-pacing-drill`, `new-strategy-picker`, `new-test-day-checklist` | 3 |
| `SAT-RW-U99` SAT Test Week | 6 | `new-test-day-checklist` | 3 |

## Skills with zero questions

71 content skills, in priority order. These are the first question-writing targets: each needs lesson items and a practice bank from scratch.

- **ACT English, Math and Reading (launch scope)** (47): `BOTH-MATH-U11-S01` Circumference and area of circles; `BOTH-MATH-U10-S03` The Pythagorean theorem; `ACT-ENG-U01-S03` Purpose of a word, phrase or sentence; `ACT-ENG-U01-S05` Strongest support for a claim and answering a counterclaim; `ACT-ENG-U02-S04` Where to divide or join paragraphs; `ACT-ENG-U02-S05` Transition sentences between paragraphs; `ACT-ENG-U04-S02` Verb mood: conditional and subjunctive; `ACT-ENG-U04-S04` Shifts in verb voice and pronoun person; `ACT-ENG-U04-S06` Adjectives and adverbs; `ACT-ENG-U04-S10` Vague and ambiguous pronouns; `BOTH-ENG-U02-S07` Subordination and coordination; `ACT-MATH-U01-S03` Rational and irrational numbers; `ACT-MATH-U01-S04` Scientific notation; `ACT-MATH-U02-S01` Domain and range; `ACT-MATH-U02-S05` Piecewise functions; `ACT-MATH-U02-S07` Polynomial division and the remainder theorem; `BOTH-MATH-U04-S06` Rational expressions; `ACT-MATH-U02-S08` Rational functions and asymptotes; `ACT-MATH-U02-S09` Quadratic and polynomial inequalities; `ACT-MATH-U02-S10` The binomial theorem; `ACT-MATH-U03-S02` Trig identities; `ACT-MATH-U03-S03` Law of sines, law of cosines and triangle area; `ACT-MATH-U03-S04` Solving trig equations and reciprocal trig functions; `ACT-MATH-U04-S02` Geometric transformations; `ACT-MATH-U04-S03` Polygons and their angles; `ACT-MATH-U04-S04` Logical reasoning, proof and constructions; `ACT-MATH-U05-S05` Normal distributions; `ACT-MATH-U06-S01` Multi-step word problems; `ACT-MATH-U06-S02` Building a model from a situation; `ACT-MATH-U06-S03` Interpreting, evaluating and improving a model; `BOTH-MATH-U01-S02` Linear equations with no solution or infinitely many solutions; `BOTH-MATH-U02-S03` Writing the equation of a line; `BOTH-MATH-U02-S06` Linear inequalities in two variables and their graphs; `BOTH-MATH-U03-S04` Systems of linear inequalities; `BOTH-MATH-U05-S03` Completing the square; `BOTH-MATH-U06-S03` Linear vs exponential models; `BOTH-MATH-U06-S04` Polynomial and simple rational functions: zeros and graphs; `BOTH-MATH-U08-S03` Data displays: tables, bar charts, box plots, histograms and dot plots; `BOTH-MATH-U08-S05` Two-way tables; `BOTH-MATH-U08-S06` Sampling, inference and margin of error; `BOTH-MATH-U10-S08` Scale factors and their effect on area and volume; `BOTH-MATH-U11-S05` Central and inscribed angles, chords and tangents; `ACT-READ-U01-S04` Summarizing ideas across a text; `ACT-READ-U04-S01` Literary narrative passages; `ACT-READ-U04-S02` Social science passages; `ACT-READ-U04-S03` Humanities passages; `ACT-READ-U04-S04` Natural science passages
- **Legacy English item types (low-priority floor items)** (1): `ACT-ENG-U02-S06` Ordering paragraphs in an essay (legacy item type)
- **ACT Science (post-launch unless Kentucky's test includes Science)** (23): `ACT-SCI-U01-S06` Translating data between tables and graphs; `ACT-SCI-U01-S07` Using math relationships in data; `ACT-SCI-U02-S02` Independent, dependent and controlled variables; `ACT-SCI-U02-S03` Controls and control groups; `ACT-SCI-U02-S04` Comparing experiments; `ACT-SCI-U02-S05` Predicting results of new trials; `ACT-SCI-U02-S06` Extending and improving an experiment; `ACT-SCI-U02-S07` Precision, accuracy and measurement error; `ACT-SCI-U02-S08` Engineering and design: goals, constraints and tradeoffs; `ACT-SCI-U03-S02` How new information strengthens or weakens a claim; `ACT-SCI-U03-S03` Conflicting viewpoints: understanding each model; `ACT-SCI-U03-S04` Conflicting viewpoints: comparing models; `ACT-SCI-U03-S05` Predictions and hypotheses from models; `ACT-SCI-U03-S06` Evaluating engineering solutions with evidence; `ACT-SCI-U04-S01` Lab basics: terms, units and measurement; `ACT-SCI-U04-S02` Cells and living systems; `ACT-SCI-U04-S03` Genetics and heredity; `ACT-SCI-U04-S04` Ecology and evolution; `ACT-SCI-U04-S05` Matter, density and solutions; `ACT-SCI-U04-S06` Chemical reactions and the periodic table; `ACT-SCI-U04-S07` Motion, forces and energy; `ACT-SCI-U04-S08` Waves, light and electricity; `ACT-SCI-U04-S09` Earth and space science

## Skills with no interactive

190 skills are covered only by a planned `new_needed` row in `interactives.csv`, so they have nothing to play in their lesson today:

- `desmos-block` (30): `ACT-MATH-U00-S07`; `BOTH-MATH-U00-S01`; `BOTH-MATH-U00-S02`; `BOTH-MATH-U00-S03`; `BOTH-MATH-U00-S04`; `BOTH-MATH-U00-S10`; `BOTH-MATH-U00-S05`; `BOTH-MATH-U00-S06`; `BOTH-MATH-U00-S07`; `BOTH-MATH-U00-S08`; `BOTH-MATH-U00-S09`; `BOTH-MATH-U00-S11`; `BOTH-MATH-U11-S04`; `BOTH-MATH-U04-S03`; `BOTH-MATH-U05-S01`; `BOTH-MATH-U06-S02`; `ACT-MATH-U02-S04`; `BOTH-MATH-U03-S03`; `BOTH-MATH-U03-S05`; `BOTH-MATH-U06-S05`; `BOTH-MATH-U05-S02`; `ACT-MATH-U02-S01`; `ACT-MATH-U02-S05`; `ACT-MATH-U02-S08`; `ACT-MATH-U02-S09`; `BOTH-MATH-U02-S06`; `BOTH-MATH-U03-S04`; `BOTH-MATH-U06-S03`; `BOTH-MATH-U06-S04`; `SAT-MATH-U00-S04`
- `new-strategy-picker` (20): `ACT-ENG-U00-S02`; `ACT-ENG-U00-S03`; `ACT-ENG-U00-S04`; `ACT-ENG-U00-S05`; `ACT-ENG-U00-S06`; `ACT-ENG-U00-S07`; `ACT-MATH-U00-S03`; `ACT-MATH-U00-S04`; `ACT-MATH-U00-S05`; `ACT-MATH-U00-S06`; `ACT-READ-U00-S04`; `ACT-SCI-U00-S02`; `ACT-SCI-U00-S03`; `ACT-SCI-U00-S04`; `ACT-SCI-U00-S05`; `SAT-RW-U00-S02`; `SAT-RW-U00-S03`; `SAT-RW-U00-S04`; `SAT-RW-U00-S05`; `SAT-MATH-U00-S02`
- `new-reading-lens` (18): `BOTH-READ-U01-S02`; `BOTH-READ-U01-S03`; `BOTH-READ-U02-S03`; `BOTH-READ-U03-S01`; `BOTH-READ-U03-S02`; `ACT-READ-U01-S02`; `ACT-READ-U02-S02`; `ACT-READ-U02-S01`; `ACT-READ-U01-S03`; `ACT-READ-U01-S01`; `BOTH-READ-U02-S02`; `ACT-READ-U02-S03`; `BOTH-READ-U02-S04`; `ACT-READ-U01-S04`; `ACT-READ-U04-S01`; `ACT-READ-U04-S02`; `ACT-READ-U04-S03`; `ACT-READ-U04-S04`
- `new-test-day-checklist` (17): `ACT-ENG-U90-S07`; `ACT-ENG-U90-S08`; `ACT-ENG-U99-S01`; `ACT-ENG-U99-S02`; `ACT-ENG-U99-S03`; `ACT-ENG-U99-S04`; `ACT-ENG-U99-S05`; `ACT-ENG-U99-S06`; `SAT-RW-U90-S04`; `SAT-RW-U90-S06`; `SAT-MATH-U00-S03`; `SAT-RW-U99-S01`; `SAT-RW-U99-S02`; `SAT-RW-U99-S03`; `SAT-RW-U99-S04`; `SAT-RW-U99-S05`; `SAT-RW-U99-S06`
- `new-essay-editor` (15): `ACT-ENG-U01-S04`; `ACT-ENG-U01-S01`; `ACT-ENG-U03-S02`; `ACT-ENG-U03-S04`; `ACT-ENG-U03-S03`; `ACT-ENG-U02-S03`; `ACT-ENG-U02-S01`; `ACT-ENG-U01-S02`; `ACT-ENG-U03-S01`; `ACT-ENG-U02-S02`; `ACT-ENG-U01-S03`; `ACT-ENG-U02-S04`; `ACT-ENG-U02-S05`; `ACT-ENG-U02-S06`; `SAT-RW-U02-S01`
- `new-pacing-drill` (14): `ACT-ENG-U90-S03`; `ACT-ENG-U90-S04`; `ACT-ENG-U90-S05`; `ACT-ENG-U90-S06`; `ACT-ENG-U00-S01`; `ACT-MATH-U00-S01`; `ACT-MATH-U00-S02`; `ACT-MATH-U00-S08`; `ACT-READ-U00-S01`; `ACT-READ-U00-S05`; `ACT-SCI-U00-S01`; `SAT-RW-U90-S05`; `SAT-RW-U00-S01`; `SAT-MATH-U00-S01`
- `new-geometry-lab` (9): `BOTH-MATH-U10-S09`; `BOTH-MATH-U11-S02`; `BOTH-MATH-U10-S02`; `BOTH-MATH-U10-S03`; `ACT-MATH-U03-S03`; `ACT-MATH-U04-S02`; `ACT-MATH-U04-S03`; `ACT-MATH-U04-S04`; `BOTH-MATH-U11-S05`
- `new-science-sprint` (9): `ACT-SCI-U04-S01`; `ACT-SCI-U04-S02`; `ACT-SCI-U04-S03`; `ACT-SCI-U04-S04`; `ACT-SCI-U04-S05`; `ACT-SCI-U04-S06`; `ACT-SCI-U04-S07`; `ACT-SCI-U04-S08`; `ACT-SCI-U04-S09`
- `new-probability-lab` (8): `BOTH-MATH-U09-S01`; `ACT-MATH-U05-S03`; `ACT-MATH-U05-S01`; `ACT-MATH-U05-S04`; `BOTH-MATH-U09-S02`; `ACT-MATH-U05-S02`; `ACT-MATH-U05-S05`; `BOTH-MATH-U08-S05`
- `new-experiment-designer` (8): `ACT-SCI-U02-S01`; `ACT-SCI-U02-S02`; `ACT-SCI-U02-S03`; `ACT-SCI-U02-S04`; `ACT-SCI-U02-S05`; `ACT-SCI-U02-S06`; `ACT-SCI-U02-S07`; `ACT-SCI-U02-S08`
- `new-word-problem-builder` (7): `BOTH-MATH-U07-S02`; `BOTH-MATH-U07-S03`; `BOTH-MATH-U01-S04`; `BOTH-MATH-U01-S05`; `ACT-MATH-U06-S01`; `ACT-MATH-U06-S02`; `ACT-MATH-U06-S03`
- `new-figure-reader` (7): `ACT-SCI-U01-S01`; `ACT-SCI-U01-S04`; `ACT-SCI-U01-S05`; `ACT-SCI-U01-S03`; `ACT-SCI-U03-S01`; `ACT-SCI-U01-S06`; `ACT-SCI-U01-S07`
- `new-score-calculator` (6): `ACT-ENG-U90-S01`; `ACT-ENG-U90-S02`; `ACT-ENG-U90-S09`; `SAT-RW-U90-S01`; `SAT-RW-U90-S02`; `SAT-RW-U90-S03`
- `new-number-lab` (5): `ACT-MATH-U01-S05`; `ACT-MATH-U01-S06`; `ACT-MATH-U01-S07`; `ACT-MATH-U01-S01`; `ACT-MATH-U01-S03`
- `new-viewpoints-compare` (5): `ACT-SCI-U03-S02`; `ACT-SCI-U03-S03`; `ACT-SCI-U03-S04`; `ACT-SCI-U03-S05`; `ACT-SCI-U03-S06`
- `new-algebra-tiles` (4): `BOTH-MATH-U04-S02`; `ACT-MATH-U02-S07`; `BOTH-MATH-U04-S06`; `ACT-MATH-U02-S10`
- `new-function-lab` (3): `ACT-MATH-U02-S06`; `ACT-MATH-U02-S03`; `ACT-MATH-U02-S02`
- `new-exponent-lab` (3): `BOTH-MATH-U04-S04`; `BOTH-MATH-U04-S05`; `ACT-MATH-U01-S04`
- `new-sampling-lab` (2): `BOTH-MATH-U08-S06`; `BOTH-MATH-U08-S07`

Every other skill has at least one existing simulator or game, but none of those reports per-skill results yet. A or B also needs grammar items before it covers the 31 grammar skills it is mapped to.

## Skills with no trap code

77 content skills have no trap in `traps.csv`. Their lesson's opening trap spotlight (CONTENT_PLAN section 4) needs a new trap code written with the lesson:

`ACT-ENG-U03-S04`; `ACT-ENG-U02-S03`; `ACT-ENG-U02-S01`; `ACT-READ-U02-S02`; `ACT-READ-U03-S01`; `ACT-MATH-U01-S06`; `ACT-READ-U02-S01`; `ACT-MATH-U02-S03`; `ACT-MATH-U05-S04`; `BOTH-MATH-U03-S05`; `ACT-MATH-U01-S07`; `BOTH-MATH-U03-S02`; `BOTH-MATH-U11-S03`; `ACT-READ-U01-S01`; `BOTH-ENG-U05-S02`; `ACT-MATH-U03-S01`; `ACT-ENG-U02-S02`; `ACT-READ-U03-S03`; `BOTH-ENG-U03-S01`; `BOTH-READ-U02-S04`; `ACT-ENG-U04-S03`; `ACT-ENG-U04-S05`; `ACT-ENG-U04-S08`; `ACT-ENG-U02-S04`; `ACT-ENG-U04-S02`; `ACT-ENG-U04-S04`; `ACT-ENG-U04-S06`; `ACT-ENG-U04-S10`; `ACT-MATH-U01-S03`; `ACT-MATH-U01-S04`; `ACT-MATH-U02-S01`; `ACT-MATH-U02-S05`; `ACT-MATH-U02-S07`; `BOTH-MATH-U04-S06`; `ACT-MATH-U02-S08`; `ACT-MATH-U02-S09`; `ACT-MATH-U02-S10`; `ACT-MATH-U03-S03`; `ACT-MATH-U03-S04`; `ACT-MATH-U04-S02`; `ACT-MATH-U04-S04`; `ACT-MATH-U05-S05`; `ACT-MATH-U06-S01`; `ACT-MATH-U06-S02`; `ACT-MATH-U06-S03`; `BOTH-MATH-U01-S02`; `BOTH-MATH-U02-S03`; `BOTH-MATH-U03-S04`; `BOTH-MATH-U05-S03`; `BOTH-MATH-U06-S04`; `BOTH-MATH-U08-S04`; `ACT-READ-U04-S01`; `ACT-READ-U04-S02`; `ACT-READ-U04-S03`; `ACT-READ-U04-S04`; `ACT-ENG-U04-S07`; `ACT-ENG-U02-S06`; `ACT-SCI-U01-S06`; `ACT-SCI-U01-S07`; `ACT-SCI-U02-S04`; `ACT-SCI-U02-S05`; `ACT-SCI-U02-S06`; `ACT-SCI-U02-S07`; `ACT-SCI-U02-S08`; `ACT-SCI-U03-S03`; `ACT-SCI-U03-S04`; `ACT-SCI-U03-S05`; `ACT-SCI-U03-S06`; `ACT-SCI-U04-S01`; `ACT-SCI-U04-S02`; `ACT-SCI-U04-S03`; `ACT-SCI-U04-S04`; `ACT-SCI-U04-S05`; `ACT-SCI-U04-S06`; `ACT-SCI-U04-S07`; `ACT-SCI-U04-S08`; `ACT-SCI-U04-S09`
