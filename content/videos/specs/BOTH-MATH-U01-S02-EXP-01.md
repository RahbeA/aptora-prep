---
video_id: BOTH-MATH-U01-S02-EXP-01
title: Linear equations with no solution or infinitely many solutions
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can tell whether a linear equation has one solution, no solution, or infinitely many, and can find a constant that forces a given case.

## Concepts
Simplify each side to the form (number)x + (number) before deciding anything.
If the x-coefficients on the two sides are different, there is exactly one solution.
If the x-coefficients match and the constants match, the sides are identical: infinitely many solutions.
If the x-coefficients match and the constants differ, the x terms cancel and leave a false statement: no solution.
For "what value of k" questions, write the coefficient of x on each side in terms of k and set up the case the question asks for.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01).

## Outline
- 0:00 Hook: on screen, x + 3 = x + 5. "What is x?" Ace tries 1, 2, 3 on his fingers and gives up
- 0:20 Why no number works: subtract x and you get 3 = 5, which is false
- 0:45 The three cases, side by side, after simplifying
- 1:30 The coefficient test card: compare x-coefficients, then constants
- 1:55 Worked example 1 (easy): how many solutions?
- 2:40 Worked example 2 (test level): find k for no solution
- 4:10 Why each wrong choice is tempting
- 4:35 Recap and practice prompt

## Script notes
- A solution is a value of x that makes both sides equal. Most linear equations have exactly one, but two special cases come up on both tests.
- Coefficient: the number multiplying x. Constant: the number with no x.
- Simplify each side first: distribute and combine like terms until each side looks like ax + b. Comparing before simplifying is how mistakes happen.
- Case 1, one solution: the x-coefficients differ. Example: 2x + 1 = 5x + 1 gives x = 0. A solution of 0 is still one solution.
- Case 2, no solution: same x-coefficient, different constants. Example: x + 3 = x + 5. Subtracting x leaves 3 = 5, which is never true, so no value of x works.
- Case 3, infinitely many solutions: same x-coefficient and same constant. The two sides are the same expression, so every value of x works. Subtracting leaves something like 12 = 12, always true.
- Picture it as two lines, y = left side and y = right side. Different slopes cross once. Same slope, different intercepts are parallel and never meet. Same slope and intercept are one line on top of itself.
- For a constant k: collect all x terms on each side, write the coefficient as an expression in k, and match it to the other side. Then check the constants to confirm which case you have.

## Worked examples
### Worked example 1 (easy)
On screen:
3(x + 4) - x = 2x + 12
How many solutions does the equation above have?
A) Zero
B) Exactly one
C) Exactly two
D) Infinitely many

Steps:
1. Distribute on the left: 3x + 12 - x.
2. Combine like terms: 2x + 12.
3. The equation is 2x + 12 = 2x + 12. Same x-coefficient (2) and same constant (12).
4. Subtracting 2x from both sides leaves 12 = 12, which is always true.

Answer: D) Infinitely many.

Why the wrong choices are wrong:
- A) Zero: the x terms cancel, but what is left is true, not false.
- B) Exactly one: comes from comparing 3x on the left with 2x on the right before combining like terms.
- C) Exactly two: a linear equation can never have exactly two solutions; two lines either cross once, never, or always.

### Worked example 2 (test level)
On screen:
4(3x - 2) + kx = 5x + 7
In the equation above, k is a constant. If the equation has no solution, what is the value of k?
A) -12
B) -7
C) 5
D) 7

Steps:
1. Distribute on the left: 12x - 8 + kx.
2. Group the x terms: (12 + k)x - 8 = 5x + 7.
3. No solution needs equal x-coefficients and different constants. Set 12 + k = 5, so k = -7.
4. Check the constants: -8 and 7 are different. With k = -7 the equation is 5x - 8 = 5x + 7, and subtracting 5x gives -8 = 7, which is false. No solution.

Answer: B) -7.

Why the wrong choices are wrong:
- A) -12: makes the left side's x terms vanish, but the right side still has 5x. Then -8 = 5x + 7 has one solution, x = -3.
- C) 5: copies the 5 from the right side without accounting for the 12x already on the left. The left becomes 17x - 8, so there is one solution.
- D) 7: sign slip solving 12 + k = 5. The left becomes 19x - 8, so there is one solution.

## Traps to call out
- `dropped_term` at 2:40: forgetting the 12x already on the left and setting k equal to 5 (choice C).
- `sign_error` at 4:10: solving 12 + k = 5 as k = 7 (choice D).
- `partial_check` at 1:30: matching the x-coefficients but not checking the constants, which could give infinitely many instead of none.

## Visuals
- 0:00 Hook card: "x + 3 = x + 5. What is x?" Ace tries values on his fingers and shrugs.
- 0:20 The subtract-x step: x + 3 = x + 5 becomes 3 = 5 with a red "never true" stamp.
- 0:45 Three columns titled "one solution", "no solution", "infinitely many". Each shows a simplified example (2x + 1 = 5x + 1, x + 3 = x + 5, 2x + 12 = 2x + 12) and a small graph: two crossing lines; two parallel lines; one line drawn twice (thicker). Graph windows x from -5 to 5, y from -5 to 15.
- 1:30 Coefficient test card: "Different x-coefficients: one. Same x-coefficient, different constants: none. Both the same: infinitely many."
- 1:55 Worked example 1, with the left side simplifying in place. Ace points at the matching 2x and 12 on both sides.
- 2:40 Worked example 2, with (12 + k) highlighted and an arrow to the 5 on the right. Then -8 and 7 highlighted with a "different" label.
- 4:35 Recap card: the coefficient test card again, plus "Simplify first."

## Desmos segment
None.

## Practice prompt
5(x - 2) + 3x = ax + b
In the equation above, a and b are constants. If the equation has infinitely many solutions, what is the value of a + b?

Answer: -2. Simplify the left side: 5x - 10 + 3x = 8x - 10. Infinitely many solutions means both sides are identical, so a = 8 and b = -10. Then a + b = 8 + (-10) = -2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
