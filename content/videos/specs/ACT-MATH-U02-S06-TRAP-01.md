---
video_id: ACT-MATH-U02-S06-TRAP-01
title: Trap: Counting one too few
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S06, ACT-MATH-U05-S01, ACT-MATH-U05-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student counts the terms of a list (or the items in a run) by counting the gaps and then adding 1 for the starting item.

## Concepts
Subtracting the first number from the last measures the distance, not the number of items.
Dividing that distance by the common difference counts the gaps (steps) between terms.
There is always one more term than there are gaps, because the first term is already there before any step.
Number of terms = (last - first) / d + 1.
Check by rebuilding the last term: a_1 + (number of terms - 1)d should equal the last term.

## Prerequisites
ACT-MATH-U02-S06-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace divides 294 by 6, gets 49, and picks A
- 0:25 Reveal: the 49th term is only 297, so 303 is one step further
- 0:45 Why: 49 counts the gaps; the first term was never counted
- 1:05 The fix, worked in full: gaps plus 1, then rebuild the last term
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- Counting terms is a fence-post question. Posts are terms, gaps are steps. Five posts in a row have only four gaps between them.
- Ace's work, (303 - 9) / 6 = 49, is right as far as it goes: it is the number of steps of 6 it takes to climb from 9 to 303. But 9 itself is a term, and it sits there before the first step.
- The quick test: the 49th term is 9 + 48(6) = 297. That is not 303, so 303 must be one term later, the 50th.
- The fix: count the gaps, then add 1. Number of terms = (last - first) / d + 1.
- The same slip shows up in counting questions: the whole numbers from 37 to 112, the days from the 4th to the 19th, the seats from 15 to 40. Whenever both ends count, subtract and add 1.
- The fix in one sentence: subtracting counts the gaps, so add 1 for the first term.

## Worked examples
### Worked example 1 (test level)
On screen:
9, 15, 21, 27, ..., 303
The list above is an arithmetic sequence. How many terms are in the sequence?
A. 49
B. 50
C. 51
D. 294

Steps:
1. Common difference: d = 15 - 9 = 6.
2. Distance from the first term to the last: 303 - 9 = 294.
3. Gaps: 294 / 6 = 49 steps of 6.
4. Terms: 49 gaps + 1 = 50 terms.
5. Check: a_50 = 9 + (50 - 1)(6) = 9 + 294 = 303.

Answer: B (50).

Why the wrong choices are wrong:
- A. 49: the number of gaps, one too few, because the first term 9 was never counted.
- C. 51: adds 1 at both ends, one too many.
- D. 294: the distance from 9 to 303, never divided by the step of 6.

## Traps to call out
- `off_by_one` at 0:12 and 0:45: Ace counts the 49 gaps and forgets the first term (choice A); choice C adds one too many.

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace at a whiteboard writes "303 - 9 = 294", then "294 / 6 = 49", circles 49 and taps A.
- 0:25 Check panel: "a_49 = 9 + 48(6) = 297", with a red "not 303" label. Ace's smile drops.
- 0:45 A fence of posts labeled 9, 15, 21, ... with the gaps glowing. Callouts: "posts = terms", "gaps = steps". A small 5-post fence shows "5 posts, 4 gaps".
- 1:05 Correct solve in three lines, "49 + 1 = 50" boxed, then the green check "9 + 49(6) = 303".
- 1:35 Fix card: "Subtract, divide by d, then add 1."

## Desmos segment
None.

## Practice prompt
A student reads every page of a book from page 37 through page 112, including both of those pages. How many pages does the student read?
A. 149
B. 75
C. 76
D. 77

Answer: C (76). The pages run from 37 to 112 with a step of 1, so there are 112 - 37 = 75 gaps and 75 + 1 = 76 pages. Check with a small case: pages 37 through 39 are 3 pages, and 39 - 37 + 1 = 3. B (75) is the number of gaps, one too few. D (77) adds one too many. A (149) adds the page numbers.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
