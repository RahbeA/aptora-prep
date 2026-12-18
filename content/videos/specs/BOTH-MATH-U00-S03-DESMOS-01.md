---
video_id: BOTH-MATH-U00-S03-DESMOS-01
title: Desmos keystrokes: Systems by intersections
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S03]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can solve a system of two equations in Desmos by typing both equations and reading the intersection point, then answer exactly the quantity the question asks for.

## Concepts
A system of equations is two or more equations that must be true at the same time; its solution is every (x, y) that makes all of them true.
On a graph, a solution of a system is a point where the graphs cross.
Desmos accepts equations in any form, such as 5x - 2y = 4; you do not have to solve for y first.
Click a graph to show gray dots at intersections; click a dot to read its coordinates.
Finish the problem: the question often asks for x + y, xy, or one coordinate, not the point itself.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U03-S01.

## Outline
- 0:00 Hook: the question on screen, with the stem's last words "what is x + y?" highlighted
- 0:15 What a system's solution looks like: the crossing point
- 0:30 Keystrokes: type both equations exactly as given
- 1:05 Click a line, click the gray dot: (2, 3)
- 1:25 Answer the question that was asked: x + y = 5
- 1:45 By-hand check with elimination, and the wrong choices
- 2:20 Fallback: if no gray dot appears, solve each equation for y and retype
- 2:40 Recap and practice prompt

## Script notes
- A system is solved by a point that makes both equations true. Each line is the set of points that make one equation true, so the point on both lines is the crossing.
- Desmos draws an equation like 5x - 2y = 4 directly. Type it the way it is printed; retyping it into slope-intercept form wastes time and invites sign mistakes.
- Clicking a graph shows its points of interest as gray dots; the one where two graphs meet is an intersection. Clicking that dot shows coordinates such as (2, 3).
- The last step is reading the stem again. Here the question asks for x + y, so the answer is 2 + 3 = 5, not 2 and not 3.
- If a gray dot does not appear at a crossing (for example, with some equations that are not written as y =), solve each equation for y, retype them, and click again.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld.

## Worked examples
### Worked example 1 (test level)
On screen:
5x - 2y = 4
3x + 4y = 18
If (x, y) is the solution to the system of equations above, what is the value of x + y?
A) 2
B) 3
C) 5
D) 6

Steps:
1. Line 1: 5x-2y=4. Line 2: 3x+4y=18.
2. Click either line; click the gray dot where they cross. Label: (2, 3).
3. x + y = 2 + 3 = 5.

Answer: C) 5.

By-hand check: multiply the first equation by 2: 10x - 4y = 8. Add to the second: 13x = 26, so x = 2. Then 5(2) - 2y = 4 gives y = 3. Check the second equation: 3(2) + 4(3) = 6 + 12 = 18.

Why the wrong choices are wrong:
- A) 2: that is x alone.
- B) 3: that is y alone.
- D) 6: that is xy, the product, not the sum.

## Traps to call out
- `wrong_quantity` at 1:25: stopping at x = 2 or y = 3, or multiplying instead of adding.
- `partial_check` at 1:45: a point that fits one equation but not the other is not a solution; check both.

## Visuals
- 0:00 Question card, "x + y" highlighted in yellow.
- 0:30 Desmos screen, window x from -2 to 8, y from -2 to 8. Line 1 5x - 2y = 4 (steep, rising), line 2 3x + 4y = 18 (falling). Both typed exactly as printed.
- 1:05 Gray dot at (2, 3) with label open.
- 1:25 Ace taps answer choice A (the 2 from the label) with confidence; a stamp "x + y?" appears over his finger; he slides over to C.
- 1:45 Elimination in three lines; a two-row check table showing both equations true at (2, 3).
- Recap card: "Type it as printed. Click the crossing. Then answer what they asked."

## Desmos segment
1. Line 1 type: `5x-2y=4`. Students see a line crossing the x-axis at (0.8, 0) and the y-axis at (0, -2).
2. Line 2 type: `3x+4y=18`. Students see a falling line through (6, 0) and (0, 4.5).
3. Click line 1. Gray dots appear, including one at the crossing. Click that dot: (2, 3).
4. Optional speed tip: type `2+3` on a new line to show 5, or just add mentally.

## Practice prompt
y = x^2 - 4x - 5
y = x + 9
The system above has two solutions. If (a, b) is the solution with a > 0, what is the value of a + b?
A) 5
B) 7
C) 16
D) 23

Answer: D) 23. Graph both; the crossings are (-2, 7) and (7, 16). The one with a > 0 is (7, 16), so a + b = 23. By hand: x^2 - 4x - 5 = x + 9 gives x^2 - 5x - 14 = 0, so (x - 7)(x + 2) = 0, x = 7 or x = -2, and y = x + 9 gives 16 when x = 7. A) 5 is the sum for the other point (-2, 7). B) 7 is a alone. C) 16 is b alone.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
