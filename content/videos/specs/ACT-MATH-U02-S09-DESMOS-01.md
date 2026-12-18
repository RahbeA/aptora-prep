---
video_id: ACT-MATH-U02-S09-DESMOS-01
title: Quadratic and polynomial inequalities, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S09, BOTH-MATH-U00-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a polynomial inequality that is hard to factor by graphing the polynomial in Desmos, clicking its x-intercepts, and reading where the curve is above or below the x-axis, with the endpoints set by the inequality symbol.

## Concepts
Put the inequality in the form polynomial < 0 (or >, <=, >=), so the other side is 0.
Graph y = the polynomial. The x-intercepts are the roots, and they split the number line into regions.
Below the x-axis means the polynomial is < 0; above means > 0.
The symbol decides the endpoints: < and > leave the roots out; <= and >= include them.
Typing the inequality itself shades the x-values that work, the same shading idea as a two-variable inequality.

## Prerequisites
BOTH-MATH-U00-S07 (video BOTH-MATH-U00-S07-DESMOS-01). ACT-MATH-U02-S09 (video ACT-MATH-U02-S09-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace tries to factor the cubic, gets stuck, and stares at the calculator icon
- 0:15 Idea: graph the polynomial and look above and below the x-axis
- 0:30 Keystrokes for the cubic; set the window
- 0:55 Click the curve: x-intercepts at -1, 1 and 6
- 1:15 Read the regions below the axis; strict <, so the roots are out
- 1:35 Optional: type the inequality itself and watch Desmos shade the solution bands
- 1:55 By-hand check: find the root 1, factor, sign chart; the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- The question asks for every x that makes x^3 - 6x^2 - x + 6 negative. If we graph y = x^3 - 6x^2 - x + 6, the height of the curve is the value of the expression, so "negative" means "below the x-axis".
- The curve can only switch between above and below where it touches the x-axis. Clicking the curve shows gray dots at its x-intercepts; clicking each dot shows its coordinates: (-1, 0), (1, 0) and (6, 0).
- Reading left to right: the curve is below the axis to the left of -1, above between -1 and 1, below between 1 and 6, and above to the right of 6.
- The symbol is strict, <, so the roots themselves (where the expression equals 0) are not solutions. Answer: x < -1 or 1 < x < 6.
- Technique link: a two-variable inequality shades a region of the plane. An inequality with only x shades the vertical bands of x-values where it is true. Typing the inequality is a second check on the reading. (Script note: confirm while recording that Desmos shades the vertical bands for an x-only polynomial inequality and draws the boundary lines dashed for a strict inequality.)
- By hand: when the coefficients add up to 0 (1 - 6 - 1 + 6 = 0), x = 1 is a root, so x - 1 is a factor. Dividing gives x^2 - 5x - 6 = (x - 6)(x + 1). Grouping works too: x^2(x - 6) - 1(x - 6) = (x^2 - 1)(x - 6).
- ACT: Desmos is built in for online testers; paper testers bring a permitted calculator, and many graphing calculators can find zeros the same way. Know the sign-chart method too.

## Worked examples
### Worked example 1 (test level)
On screen:
x^3 - 6x^2 - x + 6 < 0
Which of the following describes all solutions of the inequality above?
A. -1 < x < 1 or x > 6
B. x <= -1 or 1 <= x <= 6
C. 1 < x < 6
D. x < -1 or 1 < x < 6

Steps in Desmos:
1. Line 1: y = x^3 - 6x^2 - x + 6.
2. Click the curve. Gray dots appear at the x-intercepts; they read (-1, 0), (1, 0) and (6, 0).
3. The curve is below the x-axis for x < -1 and for 1 < x < 6.
4. Strict <, so leave out -1, 1 and 6.

Answer: D (x < -1 or 1 < x < 6).

By-hand check: 1 - 6 - 1 + 6 = 0, so x = 1 is a root. Synthetic division by 1: row 1, -6, -1, 6 gives 1, -5, -6 | 0, so the cubic is (x - 1)(x^2 - 5x - 6) = (x - 1)(x - 6)(x + 1). Test points: x = -2 gives -24 (negative), x = 0 gives 6 (positive), x = 3 gives -24 (negative), x = 7 gives 48 (positive).

Why the wrong choices are wrong:
- A: the regions above the x-axis, where the expression is positive.
- B: includes the roots, but at -1, 1 and 6 the expression is 0, and 0 is not < 0.
- C: finds only the region between 1 and 6 and misses the left tail, x < -1.

## Traps to call out
- `between_outside_swap` at 1:15: choice A reads the regions above the axis instead of below.
- `partial_step` at 1:15: choice B gets the regions right but includes the endpoints.
- `partial_check` at 1:55: choice C checks only the middle dip and never looks at the left end of the graph.

## Visuals
- 0:00 Question card. Ace tries factoring on a notepad, scribbles, and looks at the calculator icon.
- 0:30 Desmos screen with the key-press ticker. Window x from -3 to 8, y from -40 to 30. The cubic rises, crosses at -1, peaks just left of the y-axis near (-0.08, 6.04), crosses at 1, dips to about -30 near x = 4.1, and rises again past 6.
- 0:55 Three gray dots labeled (-1, 0), (1, 0) and (6, 0).
- 1:15 The parts of the curve below the x-axis drawn thick in orange, with open circles at the three roots. Under the graph, a number line with the two solution pieces shaded. Ace points at the right-hand dip and then, after a nudge from a callout arrow, at the left tail too, and picks D.
- 1:35 Line 2 shows the inequality typed in; vertical bands shade x < -1 and 1 < x < 6, lining up with the orange parts.
- 1:55 By-hand panel: "1 - 6 - 1 + 6 = 0", the synthetic division row, the factored form, and a sign chart "- | + | - | +".
- 2:35 Recap card: "Graph it. Click the x-intercepts. Below = < 0, above = > 0. Strict means open endpoints."

## Desmos segment
1. Line 1 type: `y=x^3-6x^2-x+6`. Press the right arrow after each exponent to leave it before typing the next term. Students see an S-shaped cubic.
2. Set the window (wrench menu, or zoom) to x from -4 to 7 and y from -30 to 30 so all three crossings and both turning points show.
3. Click the curve. Gray dots appear at the x-intercepts and turning points. Click each x-intercept: (-1, 0), (1, 0), (6, 0).
4. Read the answer: below the axis for x < -1 and 1 < x < 6.
5. Optional, line 2 type: `x^3-6x^2-x+6<0`. Desmos shades the vertical bands x < -1 and 1 < x < 6. (Confirm while recording.)

## Practice prompt
Which of the following describes all solutions of x^3 + 2x^2 - 5x - 6 >= 0?
A. -3 <= x <= -1 or x >= 2
B. x <= -3 or -1 <= x <= 2
C. x >= 2
D. -3 < x < -1 or x > 2
Answer: A (-3 <= x <= -1 or x >= 2). In Desmos, graph y = x^3 + 2x^2 - 5x - 6; the x-intercepts are (-3, 0), (-1, 0) and (2, 0), and the curve is on or above the axis from -3 to -1 and from 2 on. By hand: x = -1 gives -1 + 2 + 5 - 6 = 0, so the cubic is (x + 1)(x^2 + x - 6) = (x + 1)(x + 3)(x - 2). B is the regions at or below 0. C misses the middle bump. D leaves out the roots, but >= includes them.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
