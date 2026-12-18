---
video_id: BOTH-MATH-U03-S05-DESMOS-01
title: Systems with a linear and a nonlinear equation, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S05, BOTH-MATH-U00-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a line and a parabola in Desmos exactly as written, click every intersection, and combine the coordinates the question asks for.

## Concepts
Each point where the graphs cross is a solution of the system.
Desmos takes both equations as printed, decimals and all; the line does not need to be solved for y.
Clicking a crossing shows its exact coordinates; a line and a parabola can have two crossings, so find them all.
Read the question for which coordinates to use: x-values or y-values, one solution or both.

## Prerequisites
BOTH-MATH-U00-S03 (video BOTH-MATH-U00-S03-DESMOS-01). Video BOTH-MATH-U03-S05-EXP-01.

## Outline
- 0:00 Hook: the question on screen; Ace sees the decimals and starts a long hand solve
- 0:15 Line 1: type the parabola
- 0:30 Line 2: type the line as written
- 0:45 Click both crossings: (-2, 10) and (9, -1)
- 1:15 Add the y-values: 9
- 1:35 By-hand check and the wrong choices
- 2:20 Zoom out: are there any more crossings?
- 2:40 Recap and practice prompt

## Script notes
- Every crossing of the two graphs is a pair (x, y) that makes both equations true, so it is a solution of the system.
- Decimal coefficients like 0.5 and 4.5 make the algebra slower by hand. Desmos does not care: type it as is.
- Desmos accepts x + y = 8 directly. There is no need to rewrite it as y = 8 - x.
- Click a curve, and gray dots appear at its intersections with the other graph. Click each dot to see its coordinates.
- Here the dots are (-2, 10) and (9, -1). The question asks for the sum of the y-values: 10 + (-1) = 9. The x-values add to 7, and that is a choice too.
- A line can cross a parabola at most twice, so after finding two crossings you have them all. Zooming out confirms nothing else is hiding off screen.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers solve by hand as in the check.

## Worked examples
### Worked example 1 (test level)
On screen:
y = 0.5x^2 - 4.5x - 1
x + y = 8
The system of equations above has two solutions, (x1, y1) and (x2, y2). What is the value of y1 + y2?
A) -1
B) 7
C) 9
D) 10

Steps in Desmos:
1. Line 1: y=0.5x^2-4.5x-1. An upward parabola with its lowest point at (4.5, -11.125).
2. Line 2: x+y=8. A falling line through (8, 0) and (0, 8).
3. Click the parabola; gray dots appear at the two crossings. They read (-2, 10) and (9, -1).
4. y1 + y2 = 10 + (-1) = 9.

Answer: C) 9

By-hand check: from the line, y = 8 - x. Substitute: 0.5x^2 - 4.5x - 1 = 8 - x, so 0.5x^2 - 3.5x - 9 = 0. Multiply by 2: x^2 - 7x - 18 = 0, so (x - 9)(x + 2) = 0, and x = 9 or x = -2. Then y = 8 - 9 = -1 and y = 8 - (-2) = 10. Check in the parabola: 0.5(81) - 40.5 - 1 = -1 and 0.5(4) + 9 - 1 = 10.

Why the wrong choices are wrong:
- A) -1: the y-value of only the crossing (9, -1).
- B) 7: the sum of the x-values, 9 + (-2).
- D) 10: the y-value of only the crossing (-2, 10).

## Traps to call out
- `missed_root` at 0:45: reading only the first crossing Desmos shows gives choice A or D.
- `partial_step` at 1:15: adding the x-values (choice B) instead of the y-values the question asks for.

## Visuals
- 0:00 Question card with choices. Ace writes "0.5x^2 - 4.5x - 1 = 8 - x" and starts multiplying out, with crumpled paper piling up beside him.
- 0:15 Desmos screen, window x from -5 to 12 and y from -15 to 15. The parabola appears in red.
- 0:30 The line x + y = 8 appears in blue.
- 0:45 Two gray dots at the crossings; labels (-2, 10) and (9, -1) pop up one after the other. Ace stops writing, looks at the screen, and drops his pencil.
- 1:15 Callout: "y1 + y2 = 10 + (-1) = 9", with both y-values highlighted in yellow on the point labels.
- 1:35 By-hand panel: four lines of algebra and a two-row check table.
- 2:20 The window zooms out to x from -20 to 30 and y from -30 to 60: still only two crossings. Callout: "A line meets a parabola at most twice."
- 2:40 Recap card: "Type both. Click every crossing. Use the coordinates they asked for."

## Desmos segment
1. Line 1 type: `y=0.5x^2-4.5x-1`. Typing ^ raises the exponent; press the right arrow to come back down before typing -4.5x. Students see an upward parabola with its vertex at (4.5, -11.125).
2. Line 2 type: `x+y=8`. Students see a falling line through (0, 8) and (8, 0).
3. Click the parabola. Gray dots appear where it meets the line. Click each: (-2, 10) and (9, -1).
4. Answer: y1 + y2 = 10 + (-1) = 9.
5. Optional: zoom out to confirm there are only two crossings.

## Practice prompt
y = -0.5x^2 + 4x
y = x + 2.5
The system of equations above has two solutions. What is the greatest y-value among the solutions?

Answer: 7.5 (also accepted as 15/2). In Desmos, the crossings are (1, 3.5) and (5, 7.5). By hand: -0.5x^2 + 4x = x + 2.5 gives -0.5x^2 + 3x - 2.5 = 0; multiply by -2: x^2 - 6x + 5 = 0, so (x - 1)(x - 5) = 0. x = 5 gives y = 7.5 and x = 1 gives y = 3.5. Check: -0.5(25) + 20 = 7.5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
