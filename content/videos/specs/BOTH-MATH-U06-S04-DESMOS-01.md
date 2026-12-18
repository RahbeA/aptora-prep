---
video_id: BOTH-MATH-U06-S04-DESMOS-01
title: Polynomial and rational functions, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S04, BOTH-MATH-U00-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a cubic that is not factored in Desmos, read every x-intercept by tapping the gray points, and use them to answer a question about the zeros.

## Concepts
- Zeros of f are the x-values where the graph meets the x-axis (x-intercepts).
- In Desmos, tap a curve and gray points appear at intercepts, highest and lowest turning points, and intersections. Tap a gray point to see its coordinates.
- Zoom out until the graph shows all its turns, so no intercept is off screen. A cubic has at most 3 real zeros.
- Read the question: sum, product, greatest, or how many.

## Prerequisites
BOTH-MATH-U00-S04-DESMOS-01 and BOTH-MATH-U06-S04-EXP-01.

## Outline
- 0:00 The question on screen.
- 0:15 Type the function; zoom to fit.
- 0:40 Tap each gray intercept: (-1, 0), (2, 0), (5, 0).
- 1:10 Add them: -1 + 2 + 5 = 6.
- 1:30 By-hand check: f(-1) = 0, then factor.
- 2:05 Why each wrong choice is wrong.
- 2:35 Recap and practice prompt.

## Script notes
- Factoring x^3 - 6x^2 + 3x + 10 by hand takes guessing; Desmos shows the zeros in seconds.
- Check one zero by substitution: f(-1) = -1 - 6 - 3 + 10 = 0. Then f(x) = (x + 1)(x^2 - 7x + 10) = (x + 1)(x - 2)(x - 5).
- Sum of the zeros is -1 + 2 + 5 = 6. (For a cubic x^3 + bx^2 + cx + d with three real zeros, the sum is -b, here -(-6) = 6. That shortcut is optional.)
- If Desmos shows a point like (4.999, 0), the zero is 5; check by substituting.
- On the SAT, Desmos is available for the whole Math section; on the ACT it is built in for online testers.

## Worked examples
### The problem
On screen: For h(x) = x^3 - 6x^2 + 3x + 10, what is the sum of all the x-coordinates of the x-intercepts of the graph of y = h(x) in the xy-plane?
A. -6
B. 7
C. 8
D. 6
- Desmos intercepts: (-1, 0), (2, 0), (5, 0).
- Check: f(-1) = 0, f(2) = 8 - 24 + 6 + 10 = 0, f(5) = 125 - 150 + 15 + 10 = 0.
- Sum: -1 + 2 + 5 = 6.
- Answer: D (6).
- A: -6 flips the sign of the sum (reading the -6 coefficient as the sum).
- B: 7 adds only 2 and 5, missing the zero at -1 (off screen in a narrow window).
- C: 8 adds 1 + 2 + 5, dropping the negative sign on -1.

## Traps to call out
- `missed_root` at 2:05: choice B misses the zero at -1.
- `sign_error` at 2:05: choice C drops the negative on -1.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices.
- 0:15 Desmos screen, first in a window x from 0 to 10, y from -20 to 20, where only (2, 0) and (5, 0) show. Then zoom out to x from -3 to 7, y from -20 to 20; the third intercept appears at (-1, 0).
- 0:40 Gray points tapped one by one with labels.
- 1:10 "-1 + 2 + 5 = 6". Choice D highlights.
- 1:30 Check card: "f(-1) = -1 - 6 - 3 + 10 = 0" and "(x + 1)(x - 2)(x - 5)".
- 2:05 Ace had circled B in the narrow window. The window widens, the point (-1, 0) pops in, and Ace slaps his forehead, then circles D. Red labels: A "sign of the sum", B "missed a zero", C "dropped a negative".
- 2:35 Recap: "Graph it, zoom out, tap every intercept, then do what the question asks." Practice card.

## Desmos segment
- Type `f(x)=x^3-6x^2+3x+10`. The cubic appears.
- Use the zoom-fit (house) button or set the window x from -3 to 7, y from -20 to 20.
- Tap the curve; tap each gray x-intercept: (-1, 0), (2, 0), (5, 0).
- Optional check: type `f(-1)`, `f(2)`, `f(5)`. Each shows = 0.

## Practice prompt
Let k(x) = x^3 - 3x^2 - 10x + 24. What is the least x-coordinate of an x-intercept of the graph of y = k(x)? (Student-produced response.)
Answer: -3. Desmos shows intercepts at (-3, 0), (2, 0), (4, 0). Check: k(-3) = -27 - 27 + 30 + 24 = 0, and k(x) = (x - 2)(x - 4)(x + 3).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
