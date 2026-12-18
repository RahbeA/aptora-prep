---
video_id: ACT-MATH-U02-S09-EXP-01
title: Quadratic and polynomial inequalities
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S09]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a quadratic or polynomial inequality by getting 0 on one side, factoring, using the roots to split the number line, and testing a point in each region.

## Concepts
- Get 0 on one side first, then factor.
- The roots split the number line into regions. Inside each region the polynomial keeps the same sign.
- Test one number in each region and keep the regions that make the inequality true.
- Shortcut for an upward parabola (positive x^2 coefficient): below zero between the roots, above zero outside them.
- With a negative leading coefficient, multiply both sides by -1 and flip the inequality sign first.
- Endpoints: < and > leave the roots out; <= and >= include them.

## Prerequisites
BOTH-MATH-U04-S03 (factoring quadratics). Video: BOTH-MATH-U04-S03-EXP-01. BOTH-MATH-U01-S03 (linear inequalities). Video: BOTH-MATH-U01-S03-EXP-01.

## Outline
- 0:00 Hook: "x^2 - 4x - 32 < 0. Is the answer between the roots or outside them?" Ace guesses outside.
- 0:20 Step 1: 0 on one side and factor. Step 2: the roots split the line.
- 0:50 Step 3: test a point in each region; the parabola picture.
- 1:30 Worked example 1 (easy): the hook question.
- 2:20 Moving terms first, and the endpoint rule.
- 2:50 Worked example 2 (test level): x^2 + 28 >= 11x.
- 3:50 Negative leading coefficient: multiply by -1 and flip.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- An inequality like x^2 - 4x - 32 < 0 asks: for which x is this expression negative? The answer is a range of x-values, not one number.
- Step 1: make one side 0. Only then does factoring tell you anything, because a product compared with 0 depends only on the signs of its factors.
- Step 2: the roots are where the expression equals 0. They are the only places it can switch from positive to negative, so they cut the number line into regions, and the sign stays the same within each region.
- Step 3: pick any number inside a region (0 is easy when it is not a root), plug it in, and see whether the inequality is true. The whole region goes with that answer.
- The parabola picture: y = x^2 - 4x - 32 opens upward and crosses the x-axis at -4 and 8. It dips below the axis between the roots and rises above it outside. So < 0 means between, and > 0 means outside.
- Endpoints: at a root the expression equals 0. For < or > the roots are not included; for <= or >= they are.
- If the x^2 coefficient is negative, as in -x^2 + x + 6 > 0, multiply every term by -1 and flip the sign: x^2 - x - 6 < 0. Now the upward-parabola shortcut works again.
- The same steps work for a cubic or any factored polynomial. There are just more regions to test.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Online testers can graph the expression in the built-in Desmos and look above or below the x-axis.

## Worked examples
### Worked example 1 (easy)
On screen: Which of the following describes all solutions of x^2 - 4x - 32 < 0?
A. x < -4 or x > 8
B. -8 < x < 4
C. -4 < x < 8
D. -4 <= x <= 8
- It already has 0 on one side. Factor: (x - 8)(x + 4) < 0. Roots: 8 and -4.
- Regions: x < -4, -4 < x < 8, x > 8.
- Test x = 0 (middle region): 0 - 0 - 32 = -32, which is < 0. True.
- Test x = 10 (right region): 100 - 40 - 32 = 28, not < 0. Test x = -10 (left region): 100 + 40 - 32 = 108, not < 0.
- Strict <, so the roots are left out: -4 < x < 8.
- Answer: C (-4 < x < 8).
- A: the regions where the expression is positive, the opposite of what is asked. B: flips the signs of the roots, using -8 and 4. D: includes the roots, but at x = -4 and x = 8 the expression is 0, and 0 is not < 0.

### Worked example 2 (test level)
On screen: Which of the following describes all solutions of x^2 + 28 >= 11x?
A. 4 <= x <= 7
B. x <= -7 or x >= -4
C. x < 4 or x > 7
D. x <= 4 or x >= 7
- Get 0 on one side: subtract 11x from both sides. x^2 - 11x + 28 >= 0.
- Factor: -4 and -7 multiply to 28 and add to -11, so (x - 4)(x - 7) >= 0. Roots: 4 and 7.
- Test x = 0: 0 + 28 >= 0 is true, so the left region x < 4 is in. Test x = 5.5: (1.5)(-1.5) = -2.25, so the middle region is out. Test x = 8: (4)(1) = 4, so the right region is in.
- >= includes the roots: x <= 4 or x >= 7.
- Answer: D (x <= 4 or x >= 7).
- A: the region between the roots, where the expression is negative. B: flips the signs of both roots. C: leaves out the roots, but at x = 4 and x = 7 both sides are equal, and >= allows that.

## Traps to call out
- `between_outside_swap` at 0:00 and 1:30: choice A in worked example 1 and choice A in worked example 2 give the wrong set of regions.
- `sign_error` at 1:30 and 2:50: choice B in each example flips the signs of the roots when reading them from the factors.
- `partial_step` at 2:20: choice D in worked example 1 and choice C in worked example 2 get the regions right but not the endpoints.
- `inequality_flip` at 3:50: forgetting to flip the sign after multiplying by -1.

## Visuals
- 0:00 Blueprint grid background. The hook inequality. Ace points outward with both hands, "outside".
- 0:20 Number line with open dots at -4 and 8, splitting it into three colored regions.
- 0:50 Graph of y = x^2 - 4x - 32, window x from -8 to 12, y from -40 to 30. The part below the x-axis is shaded orange and labeled "< 0"; the parts above are shaded blue and labeled "> 0". Ace looks at the orange part sitting between the roots and slowly brings his hands together.
- 1:30 Worked example 1 card. A sign chart under the number line: "+ | - | +" with test values 108, -32, 28. C highlighted. Red labels on A, B, D.
- 2:20 Endpoint card: "< or >: open dot, root left out" and "<= or >=: filled dot, root included".
- 2:50 Worked example 2 card. "x^2 + 28 >= 11x" with an arrow to "x^2 - 11x + 28 >= 0", then "(x - 4)(x - 7) >= 0". Number line with filled dots at 4 and 7, outer regions shaded. D highlighted.
- 3:50 Card: "-x^2 + x + 6 > 0" times -1 becomes "x^2 - x - 6 < 0", with the flipped sign in yellow.
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "0 on one side. Factor. Roots split the line. Test a point. Check the endpoints." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Type `y=x^2-11x+28`. Click the curve: gray dots at the x-intercepts read (4, 0) and (7, 0). The curve is above the x-axis to the left of 4 and to the right of 7, which matches choice D in worked example 2.

## Practice prompt
Which of the following describes all solutions of (x - 3)^2 < 25?
A. -2 < x < 8
B. x < -2 or x > 8
C. x < 8
D. -8 < x < 2
Answer: A (-2 < x < 8). The expression equals 25 when x - 3 = 5 or x - 3 = -5, so the roots are 8 and -2. Expanding and moving the 25 gives an upward parabola, which is negative between its roots: -2 < x < 8. Check x = 0: (0 - 3)^2 = 9 < 25, true. B is the outside regions. C takes only the positive square root, x - 3 < 5, and loses the left end. D flips the signs of the roots.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
