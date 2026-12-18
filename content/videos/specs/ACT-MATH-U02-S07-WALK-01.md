---
video_id: ACT-MATH-U02-S07-WALK-01
title: Polynomial division and the remainder theorem: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can divide a cubic by a divisor of the form x + a with synthetic division, using c = -a, and check the quotient and remainder by multiplying back.

## Concepts
- Find c from the divisor: x + 2 = x - (-2), so c = -2.
- For the remainder alone, evaluate p(c).
- For the quotient, use synthetic division with c.
- Check: (divisor)(quotient) + remainder must rebuild p(x).

## Prerequisites
ACT-MATH-U02-S07-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: find c from the divisor x + 2.
- 0:30 Step 2: the remainder first, by p(-2).
- 0:55 Step 3: synthetic division with -2 for the quotient.
- 1:30 Step 4: check by multiplying back.
- 1:55 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Two choices share each quotient, so the question really asks for two things. Get the remainder fast, then the quotient.
- Step 1: the divisor is x + 2. Set it to 0: x = -2. So c = -2.
- Step 2: p(-2) = 3(-8) + 5(4) - 4(-2) + 7 = -24 + 20 + 8 + 7 = 11. The remainder is 11. That already rules out A and C.
- Step 3: synthetic division with -2. Row 3, 5, -4, 7 (no power is missing). Bring down 3. 3 x (-2) = -6, and 5 + (-6) = -1. -1 x (-2) = 2, and -4 + 2 = -2. -2 x (-2) = 4, and 7 + 4 = 11. Bottom row 3, -1, -2 | 11.
- A cubic divided by a linear divisor gives a quadratic: 3x^2 - x - 2.
- Step 4: (x + 2)(3x^2 - x - 2) = 3x^3 - x^2 - 2x + 6x^2 - 2x - 4 = 3x^3 + 5x^2 - 4x - 4. Add the remainder: 3x^3 + 5x^2 - 4x + 7. It matches.
- In synthetic division you always add down the columns. Subtracting is the long-division habit, and it breaks the shortcut.
- On the ACT: 4 choices, and a calculator is allowed on Math. Online testers can check p(-2) in the built-in Desmos.

## Worked examples
### The problem
On screen: What are the quotient and the remainder when 3x^3 + 5x^2 - 4x + 7 is divided by x + 2?
A. 3x^2 + 11x + 18, remainder 43
B. 3x^2 - x - 2, remainder 11
C. 3x^2 - x - 2, remainder 3
D. 3x^3 - x^2 - 2x, remainder 11
- c = -2, because x + 2 = 0 when x = -2.
- Remainder: p(-2) = -24 + 20 + 8 + 7 = 11.
- Synthetic division: 3 | 5 + (-6) = -1 | -4 + 2 = -2 | 7 + 4 = 11. Quotient 3x^2 - x - 2, remainder 11.
- Check: (x + 2)(3x^2 - x - 2) + 11 = 3x^3 + 5x^2 - 4x + 7.
- Answer: B (3x^2 - x - 2, remainder 11).
- A: divides by x - 2 instead, using c = 2 (that row is 3, 11, 18 | 43, and p(2) = 43). C: subtracts in the last column, 7 - 4 = 3, instead of adding. D: has the right numbers but keeps the degree at 3; the quotient must be one degree lower.

## Traps to call out
- `remainder_sign` at 0:15 and 1:55: choice A uses c = 2 for the divisor x + 2.
- `arithmetic_error` at 1:55: choice C subtracts in the last column instead of adding.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Callout: "x + 2 = 0, so c = -2". Ace reaches for a "2" tile, sees the callout, and flips it over to "-2".
- 0:30 "p(-2) = -24 + 20 + 8 + 7 = 11". Choices A and C fade.
- 0:55 Synthetic division table with -2 in the corner, the row 3, 5, -4, 7, and animated arrows: down, multiply, add. Bottom row "3, -1, -2 | 11".
- 1:30 Multiply-back panel: the product line by line, then "+ 11", ending in 3x^3 + 5x^2 - 4x + 7 with a green check. B highlighted.
- 1:55 Red one-line labels: A "used +2", C "subtracted in the last column", D "degree not lowered".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "c makes the divisor 0. Remainder = p(c). Add down every column. Multiply back to check." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers.
- Type `p(x)=3x^3+5x^2-4x+7`, then `p(-2)`: Desmos shows = 11.
- Type `(x+2)(3x^2-x-2)+11`: its graph lies exactly on top of the graph of p, a visual check that the division is right.

## Practice prompt
What is the remainder when x^4 - 5x^2 + 2x - 3 is divided by x + 2? (Enter your answer.)
Answer: -11. Set x + 2 = 0, so c = -2. p(-2) = 16 - 5(4) + 2(-2) - 3 = 16 - 20 - 4 - 3 = -11. Plugging in 2 instead gives 16 - 20 + 4 - 3 = -3, the wrong sign for c. By synthetic division with -2, the row needs a 0 for the missing x^3 term: 1, 0, -5, 2, -3 gives 1, -2, -1, 4 | -11.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
