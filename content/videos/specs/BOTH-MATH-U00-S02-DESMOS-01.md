---
video_id: BOTH-MATH-U00-S02-DESMOS-01
title: Desmos keystrokes: Graphing both sides of an equation
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S02]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can solve a one-variable equation in Desmos by graphing each side as its own y = line and reading the x-coordinate of every intersection.

## Concepts
An equation in one variable is a statement that two expressions are equal.
Graph the left side as y = (left side) and the right side as y = (right side).
Every intersection point is a solution; the solution is the x-coordinate, not the y-coordinate.
Clicking a graph shows gray dots at its points of interest, including intersections; clicking a gray dot shows its coordinates.
The graph only shows real solutions that actually work, so solutions that fail the check (extraneous roots) never appear.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01).

## Outline
- 0:00 Hook: the question on screen; Ace squares both sides on a whiteboard and circles two answers
- 0:15 The idea: each side becomes its own graph; where they cross, the two sides are equal
- 0:35 Keystrokes: type both sides, zoom out until you see the crossing
- 1:20 Click the curve, click the gray dot, read (6, 4); the answer is x = 6
- 1:45 Why only one crossing: x = -1 makes the left side 3 and the right side -3
- 2:10 By-hand check and the wrong choices
- 2:40 Recap and practice prompt

## Script notes
- A solution of an equation is a value of x that makes both sides equal. If we graph y = left side and y = right side, both graphs have the same height exactly where the sides are equal, so the crossing points give the solutions.
- Read the x-coordinate. The y-coordinate is just the common value of the two sides, which the question did not ask for.
- An extraneous root is a value that comes out of the algebra (often after squaring both sides) but does not satisfy the original equation. Desmos graphs the original equation, so an extraneous root shows up as "no crossing there."
- Desmos shows coordinates as decimals. When the crossing is at a whole number, as here, the label reads it exactly.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers use an approved handheld, where the same idea works with the handheld's graph and intersect features.

## Worked examples
### Worked example 1 (test level)
On screen:
What is the solution set of the equation sqrt(x + 10) = x - 2?
A) {-1}
B) {6}
C) {-1, 6}
D) There is no real solution.

Steps:
1. Line 1: y = sqrt(x + 10). Line 2: y = x - 2.
2. Zoom out until both graphs and their crossing are visible. There is exactly one crossing.
3. Click either graph; a gray dot appears at the crossing. Click it: (6, 4).
4. The solution is x = 6.

Answer: B) {6}.

By-hand check: square both sides: x + 10 = x^2 - 4x + 4, so x^2 - 5x - 6 = 0, so (x + 1)(x - 6) = 0, giving x = -1 or x = 6. Check x = 6: sqrt(16) = 4 and 6 - 2 = 4. Works. Check x = -1: sqrt(9) = 3 but -1 - 2 = -3. Fails, so -1 is extraneous.

Why the wrong choices are wrong:
- A) {-1}: -1 is the extraneous root; it makes the left side 3 and the right side -3.
- C) {-1, 6}: keeps both algebra answers without checking them.
- D) No real solution: the graphs do cross, at (6, 4).

## Traps to call out
- `extraneous_root` at 1:45: choice C keeps x = -1, which does not check.
- `wrong_quantity` at 1:20: reading the y-coordinate 4 instead of the x-coordinate 6.

## Visuals
- 0:00 Question card. Ace at a whiteboard squares both sides, gets x = -1 and x = 6, circles both and looks proud.
- 0:35 Desmos screen. Line 1 y = sqrt(x + 10) (a half-parabola shape starting at (-10, 0)); line 2 y = x - 2. Final window: x from -11 to 10, y from -6 to 8.
- 1:20 Gray dot at (6, 4) with its label open. Big callout: "x = 6 is the answer. 4 is just the height."
- 1:45 Vertical dashed guide at x = -1 with two markers: (-1, 3) on the root curve and (-1, -3) on the line, labeled "3 is not -3". Ace looks at the gap and erases the -1 from his whiteboard.
- 2:10 By-hand factoring shown in three lines, check table for x = -1 and x = 6.
- Recap card: "Each side gets its own y =. Read x at every crossing."

## Desmos segment
1. Line 1 type: `y=sqrt(x+10)`. Typing sqrt turns into a square root symbol; the x+10 goes under it. Press the right arrow to leave the root if anything follows.
   Students see a curve starting at (-10, 0) and rising slowly to the right.
2. Line 2 type: `y=x-2`. Students see a straight line with slope 1.
3. If the crossing is off screen, zoom out (scroll or use the minus button) or drag the graph until both are visible.
4. Click the line. A gray dot appears where it crosses the curve (other gray dots may appear at intercepts). Click the dot: the label shows (6, 4).
5. Point out that there is no second crossing anywhere, even zoomed out: the root curve stays at or above the x-axis, and the line is below the x-axis for x < 2.

## Practice prompt
What is the sum of all solutions to the equation |2x - 3| = 5?
A) -1
B) 3
C) 4
D) 5

Answer: B) 3. Graph y = |2x - 3| (type abs( or the | key) and y = 5. Two crossings: (-1, 5) and (4, 5). The solutions are -1 and 4, and their sum is 3. By hand: 2x - 3 = 5 gives x = 4; 2x - 3 = -5 gives x = -1. A) -1 and C) 4 are only one solution each. D) 5 is the y-coordinate of the crossings.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
