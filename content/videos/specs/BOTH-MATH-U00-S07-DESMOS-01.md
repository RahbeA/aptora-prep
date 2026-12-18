---
video_id: BOTH-MATH-U00-S07-DESMOS-01
title: Desmos keystrokes: Inequalities and shading
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S07]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can graph one or more inequalities in Desmos, read the shaded overlap as the solution set, tell a dashed boundary from a solid one, and test answer-choice points against it.

## Concepts
An inequality in x and y is true for a whole region of points, not just a line.
Desmos shades the region where the inequality is true.
A strict inequality (< or >) gets a dashed boundary: points on the line are not solutions. A non-strict one (<= or >=) gets a solid boundary: points on it are solutions.
For a system of inequalities, the solutions are where all the shadings overlap.
Type each answer choice as a point to see where it lands; check points on a boundary by hand.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U02-S06.

## Outline
- 0:00 Hook: the question on screen; Ace picks (0, 5) after checking only the first inequality
- 0:15 What shading means; dashed vs solid
- 0:35 Keystrokes: type both inequalities; <= becomes the symbol for at most
- 1:05 The overlap is the solution region
- 1:20 Type the four choices as points; only (1, 2) sits inside the overlap
- 1:45 Boundary check: (2, 1) is on the dashed line, so it does not count
- 2:05 By-hand check of each point, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- The solution set of an inequality like y > 2x - 3 is every point above the line y = 2x - 3. Desmos draws the line and shades the side where the statement is true.
- Strict inequality means < or >, "not allowed to equal." Desmos draws its boundary dashed. Non-strict means <= or >=, "equal is allowed," and the boundary is solid.
- In a system, a point must satisfy every inequality, so the answer region is the overlap, where the shadings stack and look darker.
- A point right on a boundary is hard to judge by eye. Plug it in: equal sign plus strict inequality means not a solution.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld or test points by hand.

## Worked examples
### Worked example 1 (test level)
On screen:
y > 2x - 3
x + y <= 4
Which of the following points (x, y) is a solution to the system of inequalities above?
A) (3, 4)
B) (0, 5)
C) (1, 2)
D) (2, 1)

Steps:
1. Line 1: y>2x-3. Line 2: x+y<=4. The overlap is the region above the dashed line and below the solid line.
2. Lines 3 to 6: type (3,4), (0,5), (1,2), (2,1). Desmos plots each point.
3. Only (1, 2) is inside the overlap. (2, 1) sits exactly on the dashed line.

Answer: C) (1, 2).

By-hand check: (1, 2): 2 > 2(1) - 3 = -1, true; 1 + 2 = 3 <= 4, true.

Why the wrong choices are wrong:
- A) (3, 4): 4 > 3 is true, but 3 + 4 = 7 is not at most 4.
- B) (0, 5): 5 > -3 is true, but 0 + 5 = 5 is not at most 4.
- D) (2, 1): 1 > 2(2) - 3 = 1 is false (1 is not greater than 1); the point is on the dashed boundary.

## Traps to call out
- `partial_check` at 0:00 and 2:05: choices A and B pass the first inequality and fail the second.
- `wrong_inequality` at 1:45: treating the strict > as if it were >=, which would wrongly accept (2, 1).

## Visuals
- 0:00 Question card. Ace checks (0, 5) in the first inequality only, gives a thumbs up, and picks B.
- 0:35 Desmos, window x from -4 to 6, y from -4 to 8. y > 2x - 3: dashed line, shaded above. x + y <= 4: solid line, shaded below. Overlap darker, labeled "solutions".
- 1:20 Four points plotted and labeled A to D. A and B sit in only one shade (lighter); C sits in the dark overlap; D sits on the dashed line with a zoom bubble.
- 1:45 Zoom bubble on (2, 1): "on a dashed line = not included". Ace looks at B sitting in the lighter shade, shrugs, and switches to C.
- 2:05 Check table: four rows (points), two columns (each inequality), with true or false in each cell.
- Recap card: "Overlap = answer. Dashed: line not included. Solid: line included."

## Desmos segment
1. Line 1 type: `y>2x-3`. Students see a dashed line with the region above it shaded.
2. Line 2 type: `x+y<=4`. Typing <= turns into the at-most symbol. Students see a solid line with the region below it shaded; the overlap with line 1's shading is darker.
3. Lines 3 to 6 type: `(3,4)`, `(0,5)`, `(1,2)`, `(2,1)`. Each shows as a point.
4. Zoom in on (2, 1) to show it lies on the dashed boundary.
5. Optional: click a point to see its coordinates if a label is needed.

## Practice prompt
y >= x^2 - 4
y < 2
Which of the following points (x, y) is a solution to the system of inequalities above?
A) (0, -5)
B) (1, 2)
C) (3, 1)
D) (0, 0)

Answer: D) (0, 0). In Desmos the solution region is inside (above) the parabola and below the dashed line y = 2. By hand: 0 >= -4 and 0 < 2, both true. A) -5 >= -4 is false. B) 2 < 2 is false (on the dashed line). C) 1 >= 3^2 - 4 = 5 is false.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
