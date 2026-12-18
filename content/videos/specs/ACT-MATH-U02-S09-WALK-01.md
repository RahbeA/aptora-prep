---
video_id: ACT-MATH-U02-S09-WALK-01
title: Quadratic and polynomial inequalities: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S09]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a cubic inequality by moving every term to one side, factoring completely, testing a point in each of the four regions, and writing the answer with the right endpoints.

## Concepts
- Get 0 on one side; never divide both sides by x, because x could be negative or 0.
- Factor completely: a common factor first, then any difference of squares.
- Three roots split the number line into four regions; test one point in each.
- Write the regions that work, including the roots for >= or <=.

## Prerequisites
ACT-MATH-U02-S09-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: subtract 9x, so 0 is on one side. Ace's shortcut first.
- 0:35 Step 2: factor completely: x(x - 3)(x + 3).
- 0:55 Step 3: four regions, four test points.
- 1:35 Step 4: write the answer with filled endpoints.
- 1:55 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- The tempting move is to divide both sides by x and get x^2 >= 9. That loses information: dividing by a negative x would flip the sign, and x = 0 cannot be divided by at all. So move everything to one side instead.
- Step 1: x^3 - 9x >= 0.
- Step 2: pull out x: x(x^2 - 9) >= 0. Then x^2 - 9 is a difference of squares: x(x - 3)(x + 3) >= 0. The roots are -3, 0 and 3.
- Step 3: the roots make four regions. Test one number in each, using the factored form so only signs matter.
  - x = -4: (-4)(-7)(-1) = -28. Negative, so x < -3 is out.
  - x = -1: (-1)(-4)(2) = 8. Positive, so -3 < x < 0 is in.
  - x = 1: (1)(-2)(4) = -8. Negative, so 0 < x < 3 is out.
  - x = 4: (4)(1)(7) = 28. Positive, so x > 3 is in.
- Step 4: >= includes the roots, where the expression equals 0. Answer: -3 <= x <= 0 or x >= 3.
- Quick check with the original: x = -2 gives -8 >= -18, true. x = 2 gives 8 >= 18, false. Both agree with the answer.
- On the ACT: 4 choices, and a calculator is allowed on Math. Online testers can graph y = x^3 - 9x in the built-in Desmos and read where the curve is on or above the x-axis.

## Worked examples
### The problem
On screen: Which of the following describes all solutions of x^3 >= 9x?
A. x <= -3 or x >= 3
B. -3 <= x <= 0 or x >= 3
C. x <= -3 or 0 <= x <= 3
D. -3 < x < 0 or x > 3
- 0 on one side: x^3 - 9x >= 0.
- Factor: x(x - 3)(x + 3) >= 0. Roots -3, 0, 3.
- Signs by region, left to right: negative, positive, negative, positive.
- Keep the positive regions and the roots: -3 <= x <= 0 or x >= 3.
- Answer: B (-3 <= x <= 0 or x >= 3).
- A: divides both sides by x and solves x^2 >= 9, which wrongly keeps x = -4 (-64 >= -36 is false) and loses x = -1 (-1 >= -9 is true). C: picks the regions where the expression is negative, the opposite of what is asked. D: leaves out the roots, but x = -3, 0 and 3 make both sides equal, and >= allows that.

## Traps to call out
- `wrong_operation` at 0:15 and 1:55: Ace divides both sides by x (choice A).
- `between_outside_swap` at 1:55: choice C keeps the negative regions instead of the positive ones.
- `partial_step` at 1:35: choice D drops the endpoints.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Ace writes "divide by x" and "x^2 >= 9", then circles A. A test card pops up: "x = -4: -64 >= -36?" with a red cross. Ace erases his line.
- 0:35 Factor card: "x^3 - 9x = x(x^2 - 9) = x(x - 3)(x + 3)".
- 0:55 Number line with dots at -3, 0, 3 and four regions. A sign chart row under it: test values -4, -1, 1, 4 and results -28, 8, -8, 28, with "-, +, -, +".
- 1:35 The two positive regions shaded, with filled dots at -3, 0 and 3. B highlighted.
- Graph of y = x^3 - 9x, window x from -5 to 5, y from -20 to 20, the parts on or above the x-axis drawn thick.
- 1:55 Red one-line labels: A "divided by x", C "negative regions", D "endpoints dropped".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "0 on one side. Factor all the way. Test every region. Check the endpoints." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Type `y=x^3-9x`. Click the curve: gray dots appear at (-3, 0), (0, 0) and (3, 0). The curve is above the x-axis between -3 and 0 and to the right of 3.

## Practice prompt
A rectangle has width w inches and length w + 4 inches, where w > 0. For which widths is the area of the rectangle at most 45 square inches?
A. -9 <= w <= 5
B. w >= 5
C. 0 < w <= 5
D. 0 < w <= 9
Answer: C (0 < w <= 5). Area: w(w + 4) <= 45, so w^2 + 4w - 45 <= 0, which factors as (w + 9)(w - 5) <= 0. The parabola is at or below 0 between the roots: -9 <= w <= 5. A width must be positive, so 0 < w <= 5. Check w = 5: 5 x 9 = 45. A forgets that a width cannot be negative. B takes the outside region. D uses 9 from the factor w + 9 as the upper bound.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
