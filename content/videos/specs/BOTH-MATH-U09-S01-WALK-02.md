---
video_id: BOTH-MATH-U09-S01-WALK-02
title: Probability of a single event: worked problem 2
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the probability that a number is "not this or that" by counting the overlap once and then using the complement.

## Concepts
- "Not A or B" is the complement of "A or B".
- To count A or B, add the two counts and subtract the numbers counted twice (the overlap).
- A number that is a multiple of both 4 and 6 is a multiple of 12.
- P(not A or B) = 1 - P(A or B).

## Prerequisites
BOTH-MATH-U09-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: count multiples of 4 (12) and of 6 (8) from 1 to 50.
- 0:45 Step 2: the overlap, multiples of 12 (4 of them), so 12 + 8 - 4 = 16.
- 1:15 Step 3: complement: 50 - 16 = 34, P = 34/50 = 17/25.
- 1:35 Check by listing the overlap: 12, 24, 36, 48.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- Multiples of 4 from 1 to 50: 4, 8, 12, ..., 48. That is 48 / 4 = 12 numbers.
- Multiples of 6 from 1 to 50: 6, 12, ..., 48. That is 48 / 6 = 8 numbers.
- Some numbers are on both lists: the multiples of 12, which are 12, 24, 36 and 48. If you just add 12 + 8, those four are counted twice.
- Multiples of 4 or 6: 12 + 8 - 4 = 16.
- The question wants numbers that are neither, so take the complement: 50 - 16 = 34 numbers. P = 34/50 = 17/25.
- Picture two overlapping circles: the outside of both circles is what we want.
- On the ACT: 4 choices. On the SAT: you might enter 17/25 or 0.68.

## Worked examples
### The problem
On screen: A whole number from 1 to 50 is picked at random. Find the probability that the number picked is NOT a multiple of 4 and NOT a multiple of 6.
A. 8/25
B. 3/5
C. 19/25
D. 17/25
- Multiples of 4: 12. Multiples of 6: 8. Multiples of both (multiples of 12): 4.
- Multiples of 4 or 6: 12 + 8 - 4 = 16.
- Neither: 50 - 16 = 34.
- P = 34/50 = 17/25.
- Check: 17/25 = 0.68, and 16/50 = 0.32; 0.68 + 0.32 = 1.
- Answer: D (17/25).
- A: 8/25 is 16/50, the probability that the number IS a multiple of 4 or 6, the opposite event. B: 3/5 is 30/50, from 50 - 20: it adds 12 + 8 and counts 12, 24, 36 and 48 twice. C: 19/25 is 38/50, removing only the multiples of 4.

## Traps to call out
- `overlap_counted_twice` at 0:45 and 1:50: choice B adds 12 and 8 without subtracting the 4 shared numbers.
- `complement_error` at 1:50: choice A gives the probability of the event instead of its complement.
- `partial_step` at 1:50: choice C removes one list and forgets the other.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A 5 by 10 grid of the numbers 1 to 50.
- 0:15 Multiples of 4 shaded blue (12 squares), then multiples of 6 shaded yellow (8 squares).
- 0:45 The four squares 12, 24, 36, 48 turn green where blue and yellow overlap. A Venn diagram beside the grid: 8 in the blue-only part, 4 in the middle, 4 in the yellow-only part, 34 outside.
- 1:15 "50 - 16 = 34" and "34/50 = 17/25"; choice D highlighted. Ace counts the unshaded squares on his fingers, then nods, nonverbal.
- 1:50 Red labels: A "that's the shaded part", B "counted green twice", C "forgot the yellow".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer".
- 2:45 Recap: "Add, subtract the overlap, then 1 minus." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A whole number from 1 to 30 is picked at random. Find the probability that the number picked is a multiple of neither 2 nor 5.
Answer: 2/5. Multiples of 2: 15. Multiples of 5: 6. Multiples of both (multiples of 10): 3. Multiples of 2 or 5: 15 + 6 - 3 = 18. Neither: 30 - 18 = 12, and 12/30 = 2/5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
