---
video_id: BOTH-MATH-U01-S02-WALK-01
title: No solution or infinitely many solutions: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can scan four equations, simplify each side, and pick the one with no solution using the coefficient test.

## Concepts
Simplify each side to ax + b before comparing.
No solution: same x-coefficient on both sides, different constants.
Infinitely many: same x-coefficient and same constant.
One solution: different x-coefficients, even when the equation looks symmetric.

## Prerequisites
BOTH-MATH-U01-S02-EXP-01.

## Outline
- 0:00 The question on screen with its four choices
- 0:15 Plan: simplify each side of each choice, then apply the coefficient test
- 0:35 Choice A: identical sides, infinitely many
- 1:00 Choice B: different coefficients, one solution (x = 0)
- 1:20 Choice C: 3x - 5 = 3x - 6, no solution
- 1:55 Choice D: looks mirrored, but has one solution (x = 3.5)
- 2:25 Answer, recap and practice prompt

## Script notes
- The x-coefficient is the number in front of x after the side is fully simplified. The constant is the number without x.
- Choice A: 2(x - 3) = 2x - 6. Distribute: 2x - 6 = 2x - 6. Everything matches, so every x works: infinitely many solutions. Not what we want.
- Choice B: 3(x + 1) = 2x + 3. Left side 3x + 3. Coefficients 3 and 2 differ, so exactly one solution. Solving: x = 0. Students sometimes think "0" means "no solution"; it does not. Zero is a perfectly good solution.
- Choice C: 4x - (x + 5) = 3(x - 2). The minus in front of the parentheses subtracts both x and 5: 4x - x - 5 = 3x - 5. Right side 3x - 6. Same coefficient 3, different constants -5 and -6: no solution.
- Choice D: 7 - 2x = 2x - 7. It looks like a mirror image, but the coefficients are -2 and 2, which are different. Add 2x and 7 to both sides: 14 = 4x, so x = 3.5. One solution.
- Answer: choice C. Watch the subtracted parentheses in C: forgetting to subtract the 5 gives 3x + 5 = 3x - 6, which is still no solution here, but the habit causes errors elsewhere.

## Worked examples
### Worked example 1 (test level)
On screen:
Which of the following equations has no solution?
A) 2(x - 3) = 2x - 6
B) 3(x + 1) = 2x + 3
C) 4x - (x + 5) = 3(x - 2)
D) 7 - 2x = 2x - 7

Steps:
1. A: left side 2x - 6, right side 2x - 6. Same coefficient, same constant: infinitely many solutions.
2. B: left side 3x + 3, right side 2x + 3. Coefficients 3 and 2 differ: one solution. Subtract 2x and 3: x = 0.
3. C: left side 4x - x - 5 = 3x - 5. Right side 3x - 6. Same coefficient 3, constants -5 and -6 differ. Subtract 3x: -5 = -6, false. No solution.
4. D: coefficients -2 and 2 differ: one solution. Add 2x and add 7: 14 = 4x, so x = 3.5. Check: 7 - 7 = 0 and 7 - 7 = 0.

Answer: C) 4x - (x + 5) = 3(x - 2).

Why the wrong choices are wrong:
- A) The x terms cancel, but the leftover statement -6 = -6 is true, so every x works: infinitely many, not none.
- B) Solving gives x = 0, which is one real solution. "The answer is zero" is not "no solution."
- D) It looks like the sides are opposites, but -2x and 2x are different coefficients, so the lines cross once, at x = 3.5.

## Traps to call out
- `partial_check` at 0:35: seeing the x terms cancel in A and stopping without checking whether the leftover statement is true or false.
- `distribution_error` at 1:20: in C, subtracting the x but not the 5 from the parentheses.

## Visuals
- 0:00 Question card with the four equations. Ace hovers over A, sees 2x on both sides, and reaches for it.
- 0:15 A four-row worksheet table with columns "simplified", "x-coefficients", "constants", "solutions". Each row fills in as it is discussed.
- 0:35 Row A fills: "2x - 6 = 2x - 6", "2 and 2", "-6 and -6", "infinitely many". Ace pulls his hand back.
- 1:00 Row B fills: "3x + 3 = 2x + 3", "3 and 2", "3 and 3", "one (x = 0)". Callout: "0 is a solution."
- 1:20 Row C fills: "3x - 5 = 3x - 6", "3 and 3", "-5 and -6", "none". Small parallel-lines icon: y = 3x - 5 and y = 3x - 6 on x from -3 to 3, y from -10 to 5.
- 1:55 Row D fills: "-2x + 7 = 2x - 7", "-2 and 2", "7 and -7", "one (x = 3.5)".
- 2:25 Row C glows green. Ace taps it and nods. Recap card: "Simplify, then compare coefficients, then constants."

## Desmos segment
None.

## Practice prompt
3(x - c) = 3x + 12
In the equation above, c is a constant. For what value of c does the equation have infinitely many solutions?
A) -12
B) -4
C) 4
D) 12

Answer: B) -4. Distribute: 3x - 3c = 3x + 12. The x-coefficients already match, so the constants must match too: -3c = 12, so c = -4. Check: 3(x + 4) = 3x + 12. A and D treat the 12 as c without dividing by 3. C drops the negative.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
