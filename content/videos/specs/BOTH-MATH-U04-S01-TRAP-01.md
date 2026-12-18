---
video_id: BOTH-MATH-U04-S01-TRAP-01
title: Trap: Distribute to every term
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S01, BOTH-MATH-U01-S01]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student multiplies the number outside parentheses by every term inside, so equations like 3(2x + 5) - x = 40 come out right.

## Concepts
Distributing means the outside number multiplies each term inside the parentheses, not only the first.
One arrow per term keeps every term from being skipped.
After distributing, combine like terms, then solve.
Substituting the answer into the original equation catches a missed term.

## Prerequisites
BOTH-MATH-U04-S01-EXP-01. BOTH-MATH-U01-S01-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace distributes the 3 to 2x only, gets x = 7, and picks B
- 0:25 Reveal: x = 7 fails the check
- 0:45 Where it broke: the 3 never reached the 5
- 1:05 Correct solve to x = 5, and the other planted choices
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- 3(2x + 5) means three groups of (2x + 5): three 2x's and three 5's. So it is 6x + 15, not 6x + 5.
- Ace wrote 6x + 5 - x = 40, so 5x + 5 = 40, 5x = 35, x = 7. Every step after the first is fine; the slip is all in the first line.
- Check x = 7 in the original: 3(19) - 7 = 57 - 7 = 50, not 40.
- Correct: 6x + 15 - x = 40. Combine like terms: 5x + 15 = 40. Subtract 15: 5x = 25. Divide by 5: x = 5. Check: 3(15) - 5 = 45 - 5 = 40.
- Two other planted slips: adding 15 instead of subtracting it (5x = 55, x = 11), and forgetting to multiply the 2x (2x + 15 - x = 40, x = 25).
- The fix in one sentence: draw an arrow from the outside number to every term inside before you write anything.

## Worked examples
### Worked example 1 (test level)
On screen:
3(2x + 5) - x = 40
What is the value of x?
A) 5
B) 7
C) 11
D) 25

Steps:
1. Distribute 3 to both terms: 6x + 15 - x = 40.
2. Combine like terms: 5x + 15 = 40.
3. Subtract 15 from both sides: 5x = 25.
4. Divide both sides by 5: x = 5.
5. Check: 3(2(5) + 5) - 5 = 3(15) - 5 = 40.

Answer: A) 5.

Why the wrong choices are wrong:
- B) 7: multiplies 3 by 2x only (6x + 5 - x = 40, so 5x = 35).
- C) 11: distributes correctly but moves the 15 without changing its sign (5x = 40 + 15 = 55).
- D) 25: multiplies 3 by the 5 only (2x + 15 - x = 40, so x = 25).

## Traps to call out
- `distribution_error` at 0:12 and 0:45: the 3 multiplies 2x but not 5 (choice B); at 1:05, the 3 multiplies 5 but not 2x (choice D).
- `sign_error` at 1:05: moving +15 across the equals sign as +15 (choice C).

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace's whiteboard: one arrow from the 3 to 2x, none to the 5. He writes 6x + 5 and solves to 7, then taps B.
- 0:25 Check panel: 3(19) - 7 = 50, beside the 40 on the right. Red "not equal" sign. Ace frowns at the 50.
- 0:45 A second arrow draws itself from the 3 to the 5; the 5 turns into 15 with a small pop.
- 1:05 Correct solve in four lines, answer x = 5 boxed, green check 40 = 40. Tags on B, C and D name each slip.
- 1:35 Fix card: "One arrow per term. Every term gets multiplied."

## Desmos segment
None.

## Practice prompt
4(x - 2) + 3 = 2x + 11
What is the value of x?
A) 5
B) 8
C) 3
D) 16

Answer: B) 8. Distribute: 4x - 8 + 3 = 2x + 11, so 4x - 5 = 2x + 11. Subtract 2x: 2x - 5 = 11. Add 5: 2x = 16. Divide by 2: x = 8. Check: 4(6) + 3 = 27 and 2(8) + 11 = 27. A comes from multiplying 4 by x only (4x - 2 + 3 = 2x + 11, so 2x = 10). C comes from subtracting 5 instead of adding (2x = 6). D stops at 2x = 16.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
