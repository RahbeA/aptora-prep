---
video_id: ACT-MATH-U02-S08-WALK-01
title: Rational functions and asymptotes: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S08]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can describe every break in a rational function's graph (holes, vertical asymptotes and the horizontal asymptote) by factoring, canceling and comparing degrees, then match the description to the choices.

## Concepts
- Factor the top and the bottom completely, pulling out any common number first.
- A factor that cancels makes a hole; a factor left on the bottom makes a vertical asymptote.
- The horizontal asymptote comes from comparing degrees of the original top and bottom.
- Check each part of a choice; a choice is right only if every part is right.

## Prerequisites
ACT-MATH-U02-S08-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: factor the top (pull out the 2 first) and the bottom.
- 0:45 Step 2: cancel x - 2 and sort the factors into a hole and an asymptote.
- 1:15 Step 3: compare degrees for the horizontal asymptote.
- 1:35 Step 4: check each choice part by part.
- 1:55 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Every choice has three parts. Work out all three before you look for a match, then knock out choices one part at a time.
- Step 1: every term on the top has a common factor of 2: 2(x^2 + 2x - 8). Inside, 4 and -2 multiply to -8 and add to 2, so the top is 2(x + 4)(x - 2). The bottom needs two numbers that multiply to -14 and add to 5: 7 and -2, so (x + 7)(x - 2).
- Step 2: x - 2 is on the top and the bottom, so it cancels: f(x) = 2(x + 4) / (x + 7), for x not equal to 2. The canceled factor gives a hole at x = 2. Its height is 2(2 + 4) / (2 + 7) = 12/9 = 4/3, so the hole is at (2, 4/3). The factor left on the bottom, x + 7, gives a vertical asymptote at x = -7.
- Step 3: the top and the bottom both have degree 2. The horizontal asymptote is the ratio of leading coefficients: 2 / 1, so y = 2.
- Step 4: only one choice has a hole at x = 2, an asymptote at x = -7 and y = 2 all together.
- The x + 4 on the top does not cancel, so x = -4 is where the graph crosses the x-axis, not a hole.
- On the ACT: 4 choices, and a calculator is allowed on Math. A graph in the built-in Desmos (online testers) shows the asymptotes but not the hole, so factor even when you graph.

## Worked examples
### The problem
On screen: Which of the following is true about the graph of f(x) = (2x^2 + 4x - 16) / (x^2 + 5x - 14)?
A. Vertical asymptotes at x = 2 and x = -7, and horizontal asymptote y = 2
B. A hole at x = -4, a vertical asymptote at x = 7, and horizontal asymptote y = 2
C. A hole at x = 2, a vertical asymptote at x = -7, and horizontal asymptote y = 2
D. A hole at x = 2, a vertical asymptote at x = -7, and horizontal asymptote y = 0
- Factor: the top is 2(x^2 + 2x - 8) = 2(x + 4)(x - 2), and the bottom is (x + 7)(x - 2).
- Cancel x - 2: f(x) = 2(x + 4) / (x + 7), x not equal to 2. Hole at (2, 4/3).
- Vertical asymptote: x + 7 = 0, so x = -7.
- Degrees 2 and 2: horizontal asymptote y = 2 / 1 = 2.
- Answer: C (a hole at x = 2, a vertical asymptote at x = -7, and horizontal asymptote y = 2).
- A: calls the canceled factor x - 2 an asymptote. B: uses the top's leftover zero, x = -4, as the hole and flips the sign of the asymptote. D: has the hole and asymptote right but uses y = 0, the rule for a smaller top degree.

## Traps to call out
- `hole_vs_asymptote` at 0:45 and 1:55: choice A treats x = 2 as an asymptote even though x - 2 cancels.
- `horizontal_asymptote_rule` at 1:15 and 1:55: choice D uses y = 0 with equal degrees.
- `sign_error` at 1:55: choice B puts the asymptote at x = 7 instead of -7.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Factor card: "top = 2(x + 4)(x - 2)" and "bottom = (x + 7)(x - 2)".
- 0:45 The fraction "2(x + 4)(x - 2) / ((x + 7)(x - 2))" with both x - 2 factors crossed out in orange and labeled "hole at x = 2". The x + 7 is circled in blue and labeled "asymptote x = -7".
- 1:15 Degree card: "degree 2 over degree 2: y = 2/1 = 2".
- 1:35 A three-column checklist (hole, vertical asymptote, horizontal asymptote) with a row per choice and a green check or red cross in each cell. Only row C is all green. Ace runs his finger down the columns and stops at C.
- 1:45 Graph of the simplified function 2(x + 4) / (x + 7), window x from -16 to 8, y from -8 to 12: dashed x = -7, dashed y = 2, and an open circle at (2, 4/3).
- 1:55 Red one-line labels: A "canceled factor is a hole", B "wrong factor, wrong sign", D "equal degrees: ratio, not 0".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "Factor. Cancel. Canceled: hole. Left: asymptote. Then compare degrees." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Type `f(x)=(2x^2+4x-16)/(x^2+5x-14)`: the graph splits at x = -7 and levels off near y = 2. At x = 2 the curve looks unbroken.
- Type `f(2)`: Desmos reports that it is undefined, which flags the hole that the graph hides. (Script note: confirm the exact wording Desmos shows for an undefined value while recording.)

## Practice prompt
How many vertical asymptotes does the graph of f(x) = (x^2 + x) / (x^3 - 4x) have?
A. 3
B. 1
C. 0
D. 2
Answer: D (2). Factor: x^2 + x = x(x + 1) and x^3 - 4x = x(x - 2)(x + 2). The x cancels, leaving (x + 1) / ((x - 2)(x + 2)) with a hole at x = 0. The factors left on the bottom give vertical asymptotes at x = 2 and x = -2. A counts the canceled factor x as an asymptote too. B and C miscount the factors left on the bottom.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
