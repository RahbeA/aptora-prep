---
video_id: BOTH-MATH-U01-S01-TRAP-02
title: Trap: Stopping one step early
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S01, BOTH-MATH-U05-S02, BOTH-MATH-U10-S04, BOTH-MATH-U11-S02, ACT-MATH-U02-S06]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student finishes the solve before choosing: the variable must stand alone with a coefficient of 1, and the answer must be what the question asked for.

## Concepts
A solve is finished only when the variable stands alone: x = (a number), with nothing multiplying x.
Intermediate values, such as the value of (3/4)x, are often planted in the answer choices.
To undo multiplying by a fraction, multiply by its reciprocal (flip the fraction).
Before choosing, reread the question and check the answer in the original.

## Prerequisites
BOTH-MATH-U01-S01-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace adds 5, sees 18 in the choices, and grabs it
- 0:25 Reveal: 18 is the value of (3/4)x, not x
- 0:45 The last step: multiply by the reciprocal 4/3
- 1:10 Why the other choices are tempting
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- After adding 5 to both sides, the equation is (3/4)x = 18. That is not finished: x still has a 3/4 attached.
- The coefficient is the number multiplying the variable. Here it is 3/4. To undo multiplying by 3/4, multiply both sides by its reciprocal, 4/3 (the fraction flipped).
- (4/3)(18) = 72/3 = 24. Check: (3/4)(24) - 5 = 18 - 5 = 13.
- Test writers know where students stop, so the halfway number is often one of the choices. Seeing your number in the choices does not mean you are done.
- The same trap shows up in many topics: a side length instead of an area, one root instead of both, a radius instead of a diameter. The habit is the same: reread the question before you pick.
- The fix in one sentence: keep going until the variable stands alone and matches what the question asks for, then check it.

## Worked examples
### Worked example 1 (test level)
On screen:
(3/4)x - 5 = 13
What is the value of x?
A) 8
B) 13.5
C) 18
D) 24

Steps:
1. Add 5 to both sides: (3/4)x = 18.
2. Multiply both sides by 4/3: x = (4/3)(18) = 24.
3. Check: (3/4)(24) - 5 = 18 - 5 = 13.

Answer: D) 24.

Why the wrong choices are wrong:
- A) 8: subtracts 5 instead of adding it, getting (3/4)x = 8, and then also stops early.
- B) 13.5: multiplies 18 by 3/4 instead of dividing by it: (3/4)(18) = 13.5.
- C) 18: the value of (3/4)x. One step short.

## Traps to call out
- `partial_step` at 0:12 and 0:25: Ace stops at (3/4)x = 18 and picks C.
- `wrong_operation` at 1:10: multiplying by 3/4 instead of by 4/3 gives B.
- `sign_error` at 1:10: subtracting 5 instead of adding it gives A.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace writes "(3/4)x = 18", spots 18 in choice C, does a quick fist pump, and taps C.
- 0:25 The line (3/4)x = 18 with the 3/4 circled in red and a label "still attached". Ace looks at the circle and slowly lowers his fist.
- 0:45 Reciprocal animation: 3/4 flips into 4/3; both sides multiplied by 4/3; x = 24 boxed. Check panel: 18 - 5 = 13, green check.
- 1:10 Small table, three rows: A "subtracted 5", B "multiplied by 3/4", C "stopped early".
- 1:30 Fix card: "Done means x alone, and it answers the question asked."

## Desmos segment
None.

## Practice prompt
(2/5)x + 1 = 9
What is the value of x?
A) 8
B) 16/5
C) 20
D) 25

Answer: C) 20. Subtract 1: (2/5)x = 8. Multiply by 5/2: x = 20. Check: (2/5)(20) + 1 = 8 + 1 = 9. A stops at (2/5)x = 8. B multiplies 8 by 2/5 instead of 5/2. D adds 1 instead of subtracting it, getting (2/5)x = 10 and x = 25.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
