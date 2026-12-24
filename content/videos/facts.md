# Verified test facts for video specs and lessons

Specs and lessons state timing, scoring and policy facts **only** from this sheet. Anything else is left out or written as "check act.org for your test". Re-check before the launch, and whenever ACT changes a page.

Checked 2026-12-17 and 2026-12-18 against these act.org pages:
- **FAQ:** the K-12 enhancements FAQ, https://www.act.org/content/act/en/products-and-services/the-act-educator/the-act-test/enhancements-k12/faqs.html
- **Scores:** "Understanding your scores", https://www.act.org/content/act/en/products-and-services/the-act/scores/understanding-your-scores.html
- **Calculators:** the calculator policy, https://www.act.org/content/act/en/products-and-services/the-act/test-day/calculator-policy.html
- **K-12:** the K-12 enhancements page, https://www.act.org/content/act/en/products-and-services/the-act/test-changes/enhancements/k12.html
- **Test day:** https://www.act.org/content/act/en/products-and-services/the-act/test-day.html (checked 2026-12-18)

| Fact | Source and wording |
|---|---|
| English 50 questions in 35 minutes, Math 45 in 50, Reading 36 in 40, Science 40 in 40 | **FAQ**, section table ("50 \| 35", "45 \| 50", "36 \| 40", "40 \| 40", standard timing in minutes) |
| Section times add up to 125 minutes without Science and 165 with it (breaks are extra) | Sum of the FAQ times |
| Math has 4 answer choices (reduced from 5) | **K-12**: "Reduced Answer Choices for Math Questions (5 to 4)" |
| Shorter English and Reading passages | **K-12** |
| Composite = average of English, Math and Reading; under one half rounds down, one half or more rounds up | **Scores**; **FAQ** ("based only on English, math, and reading") |
| STEM = average of Math and Science; ELA = average of English, Reading and Writing (if taken) | **Scores** |
| Scores 1 to 36; no penalty for wrong answers; scores are based on the number right | **Scores** |
| Superscore from English, Math and Reading; section scores "can come from ANY test event, whether it was on the legacy blueprint or the enhanced ACT" | **FAQ** |
| Science is optional. "Some learners may choose not to take the science assessment"; "State and District Testing clients will decide whether they want to continue to have science administered" | **FAQ** |
| Enhanced ACT: online National from April 2025, paper National from September 2025, State and District Testing from spring 2026 | **FAQ** |
| Calculators on Math only; online testers have Desmos built in; paper testers bring a permitted calculator; CAS banned (TI-89, TI-92, TI-Nspire CAS; the non-CAS TI-Nspire is allowed); no phones, tablets, laptops, QWERTY keys or sharing | **Calculators** |
| English, Math and Reading are taken in one sitting; schools may allow a break (no break lengths stated) | **FAQ** |
| Section order: English, Math, Reading, then Science (if taken) | **Test day**: "The ACT includes multiple-choice sections in English, math, reading, and optional science", listed in that order with each section's timing. **FAQ** (state and district): "The extended break could come after the reading assessment or after the science assessment", so Science follows Reading |
| Who decides on Science: on national test dates the student chooses; in state and district testing the state or district decides | **FAQ**: "Allowing students to choose to take the ACT with or without science..."; "State and District Testing clients will decide whether they want to continue to have science administered" |

## SAT (Digital SAT)

Checked 2026-12-18 against the College Board calculator policy, https://satsuite.collegeboard.org/sat/what-to-bring-do/calculator-policy, and the **SPR** page, "Student-Produced Responses", https://satsuite.collegeboard.org/sat/whats-on-the-test/math/student-produced

| Fact | Source and wording |
|---|---|
| Desmos is built into Bluebook, with graphing and scientific modes | College Board: Bluebook has "an embedded Desmos calculator with 2 options" (graphing and scientific; paraphrased around the quote) |
| A calculator is allowed on the whole Math section, and not on Reading and Writing | "Students can toggle between scientific and graphing options at any point in the Math section"; "You may not use a calculator while working on the Reading and Writing section" |
| Students may bring their own approved handheld calculator instead | "You may use your own approved handheld calculator or take advantage of the Desmos calculator embedded in Bluebook" |
| Some SAT Math questions are student-produced responses (SPR): the student enters their own answer instead of choosing one | **SPR**: "you'll generate your own response and enter it into a response field" (the page gives no entry rules for fractions, decimals or negatives, so don't state them) |

**Not confirmed, so don't state as fact:**
- Whether a formula sheet is given. Write "don't count on a formula sheet (check act.org for your test)".
- Break lengths, retake limits, ID and admission rules, arrival times.
- Online review and flagging tools.
- The number of Reading or Science passages.

## SAT Math format (added 2026-12-24 for SAT-MATH-U00)

Checked 2026-12-24 against these College Board sources:
- **BB directions:** *Fall 2026 SAT School Day Bluebook Test Directions* (a translation of the directions and reference sheet shown in Bluebook), https://satsuite.collegeboard.org/media/pdf/english-sat-test-directions-bb.pdf. The PDF text was extracted locally with a stdlib script; the quotes below are from that text.
- **Structure:** "SAT structure", https://satsuite.collegeboard.org/sat/whats-on-the-test/structure
- **SPR:** the Student-Produced Responses page above (https://satsuite.collegeboard.org/sat/whats-on-the-test/math/student-produced)
- **Spec:** SAT2 in `content/course-map/sources.md`, *Digital SAT Test Specifications Overview*, https://satsuite.collegeboard.org/media/pdf/digital-sat-test-spec-overview.pdf
- **Scoring:** "How SAT scores are calculated", https://satsuite.collegeboard.org/sat/scores/understanding-scores/how-scores-are-calculated

| Fact | Source and wording |
|---|---|
| Math has 2 modules of 22 questions each (44 in all); each Math module is 35 minutes (70 in all) | **BB directions**: "There are two modules in the Math section. Each module has 22 questions." **Structure**: "70 (two 35-minute modules)", "44" |
| Reading and Writing has 2 modules of 27 questions, 32 minutes each | **BB directions**: "Each module has 27 questions." **Structure**: "64 (two 32-minute modules)" |
| Reading and Writing questions: each has one or more passages (a passage may include a table or graph); all are multiple choice with four choices and a single best answer | **BB directions**: "Each question includes one or more passages, which may include a table or graph." "All questions in this section are multiple-choice with four answer choices. Each question has a single best answer." |
| Average pace: 35 minutes = 2,100 seconds; 2,100 / 22 is about 95 seconds per Math question | Arithmetic on the facts above |
| Each module has 2 pretest questions that don't count toward the score (20 scored + 2 pretest in each Math module); students can't tell which they are | **Spec** Table 1 ("20 operational questions and 2 pretest questions"); **Scoring**: "Student responses to these pretest questions don't affect their scores." (The "can't tell which" part is not stated; say only that they are mixed in and don't count.) |
| Modules are timed separately; you can review your answers inside a module if time permits; when the timer reaches zero you move on automatically; once you leave a module you can't go back to it | **BB directions**: "If time permits, you can review your answers in a given module. When the timer reaches zero, you will automatically move on. Once you move on from any module, you cannot return to it." |
| Bluebook tools: mark for review (flag a question and come back within the module); a countdown timer you can hide, with an alert when 5 minutes remain | **Spec**: "Mark for review: Students can flag and return to any question within a given test module"; "Testing timer: ... they get an alert when 5 minutes remain in the module." |
| Math questions in each module are arranged from easiest to hardest | **Spec**: "Across each module, questions are arranged from easiest to hardest" |
| Math multiple-choice questions have 4 choices and one correct answer; about 75% of Math questions are multiple choice and the rest are SPR | **SPR**: "Approximately 75% of questions in the Math section use the same 4-option multiple-choice format"; **BB directions**: "Each multiple-choice question has a single correct answer." |
| A calculator is allowed on every Math question; the reference sheet, calculator and directions can be opened throughout the test | **BB directions**: "Use of a calculator is permitted for all questions. A reference sheet, calculator, and these directions can be accessed throughout the test." |
| Unless a question says otherwise: all variables and expressions are real numbers, figures are drawn to scale, and figures lie in a plane | **BB directions**, Math directions list |
| SPR entry rules: if you find more than one correct answer, enter only one; up to 5 characters for a positive answer and up to 6 (including the negative sign) for a negative answer; a fraction that doesn't fit is entered as its decimal; a decimal that doesn't fit is truncated or rounded at the fourth digit; a mixed number such as 3 1/2 is entered as 7/2 or 3.5; no symbols such as a percent sign, comma or dollar sign | **BB directions**, the student-produced response bullets. **SPR**: "you'll supply only one answer" |
| SPR examples from the directions: 3.5 can be entered as 3.5, 3.50 or 7/2 (not 31/2 or 3 1/2); 2/3 as 2/3, .6666, .6667, 0.666 or 0.667 (not 0.66, .66, 0.67 or .67); -1/3 as -1/3, -.3333 or -0.333 (not -.33 or -0.33) | **BB directions**, examples table. Don't copy the table layout; restate the rule with our own numbers where possible |
| Reference sheet contents: A = pi r^2 and C = 2 pi r (circle); A = lw (rectangle); A = (1/2)bh (triangle); c^2 = a^2 + b^2; the 30-60-90 (x, x root 3, 2x) and 45-45-90 (s, s, s root 2) special right triangles; V = lwh (box); V = pi r^2 h (cylinder); V = (4/3) pi r^3 (sphere); V = (1/3) pi r^2 h (cone); V = (1/3) lwh (pyramid); a circle has 360 degrees and 2 pi radians of arc; a triangle's angles add to 180 degrees | **BB directions**, "Reference Sheet" page |
| Guessing beats a blank | **Scoring**: "it's better to guess than leave a question blank" |

**Still not confirmed for the SAT, so don't state:** the length of the break between sections in Bluebook for every administration, what the timer looks like when hidden, and any per-question time limit (there isn't one stated).
