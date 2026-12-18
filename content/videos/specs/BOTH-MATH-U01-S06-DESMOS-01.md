---
video_id: BOTH-MATH-U01-S06-DESMOS-01
title: Absolute value equations and inequalities, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S06, BOTH-MATH-U00-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve an absolute value equation in Desmos by graphing each side and reading the x-coordinates of the intersections, and can see why a case solution that fails the check never appears as a crossing.

## Concepts
The graph of y = |x - 3| is a V shape with its corner at (3, 0).
Graph each side of the equation as its own y = equation; every crossing is a solution, read as its x-coordinate.
Solving by cases can produce a value that does not work in the original equation; Desmos shows no crossing there.
An absolute value can never be negative, so a right side that is negative at a case solution rules that solution out.

## Prerequisites
BOTH-MATH-U00-S02 (video BOTH-MATH-U00-S02-DESMOS-01). Video BOTH-MATH-U01-S06-EXP-01.

## Outline
- 0:00 Hook: the question on screen; Ace solves both cases by hand and picks C
- 0:15 Keystrokes: the bar key makes absolute value; type both sides
- 0:45 The V and the line; zoom so the whole picture shows
- 1:05 Only one crossing: click it, read (-1, 4); the answer is x = -1
- 1:30 Where is x = -9? The line is at -12 there, the V is at 12: no crossing
- 1:55 By-hand check of both case answers and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Absolute value means distance from zero, so |x - 3| is never negative. Its graph is a V that touches the x-axis at x = 3 and opens upward.
- To solve |x - 3| = 2x + 6, graph y = |x - 3| and y = 2x + 6. Where the graphs cross, the two sides are equal, so the x-coordinate of each crossing is a solution.
- By cases, you would solve x - 3 = 2x + 6 (giving x = -9) and x - 3 = -(2x + 6) (giving x = -1). The first one fails: at x = -9, the right side is 2(-9) + 6 = -12, and an absolute value cannot equal a negative number. A value that comes out of the algebra but fails the original equation is called extraneous.
- Desmos graphs the original equation, so it never shows the extraneous value. That is why only one crossing appears.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld's graph and intersect features or check each case by hand.

## Worked examples
### Worked example 1 (test level)
On screen:
Which of the following is the set of all solutions to |x - 3| = 2x + 6 ?
A) {-9}
B) {-1}
C) {-9, -1}
D) There is no real solution.

Steps:
1. Line 1: y = |x - 3|. Line 2: y = 2x + 6.
2. Set the window: x from -12 to 6, y from -15 to 15.
3. There is exactly one crossing. Click either graph, then click the gray dot: (-1, 4).
4. The solution is x = -1.

Answer: B) {-1}

By-hand check: x = -1: |-1 - 3| = |-4| = 4, and 2(-1) + 6 = 4. Works. x = -9: |-9 - 3| = 12, but 2(-9) + 6 = -12. Fails.

Why the wrong choices are wrong:
- A) Keeps only the extraneous value, which fails the check (12 is not -12).
- C) Ace's choice: keeps both case answers without checking; -9 does not work.
- D) There is a crossing at x = -1, so there is a real solution.

## Traps to call out
- `extraneous_root` at 0:00 and 1:30: keeping x = -9 from the first case even though it fails the original equation.
- `absolute_value_error` at 1:55: treating |x - 3| as if it could equal -12, as plain parentheses could.

## Visuals
- 0:00 Question card. Ace writes two case equations on a whiteboard, circles -9 and -1, and taps C.
- 0:15 Close-up of the Desmos keypad: the bar key (or typing abs) creates the absolute value bars.
- 0:45 Desmos, window x from -12 to 6, y from -15 to 15. Blue V: y = |x - 3| with its corner at (3, 0). Red line: y = 2x + 6.
- 1:05 Gray dot at the crossing, label (-1, 4). Callout: "Read the x: x = -1."
- 1:30 Vertical dashed guide at x = -9 with two markers: the V at (-9, 12) and the line at (-9, -12). Label: "24 apart: no crossing." Ace looks from one marker to the other, shrugs, and erases -9 from his whiteboard.
- 1:55 Check table: x = -1 (4 and 4, green check), x = -9 (12 and -12, red cross).
- 2:35 Recap card: "Graph both sides. Count the crossings. Read x. An absolute value is never negative."

## Desmos segment
1. Line 1 type: `y=|x-3|` (pressing the bar key makes both bars; typing `abs(x-3)` also works). A V appears with its corner at (3, 0).
2. Line 2 type: `y=2x+6`. A rising line appears.
3. Use the wrench (graph settings) to set x from -12 to 6 and y from -15 to 15, or zoom out until the V and the line are both clear.
4. Click the line. A gray dot appears where it meets the V. Click the dot: (-1, 4).
5. Optional: type `x=-9` on line 3 to draw a vertical guide; it meets the V at height 12 and the line at height -12, far apart.
6. Answer: x = -1 only.

## Practice prompt
What is the sum of all solutions to the equation |x + 2| = 0.5x + 4 ?
A) -4
B) 4
C) 8
D) 0

Answer: D) 0. Graph y = |x + 2| and y = 0.5x + 4: they cross at (-4, 2) and (4, 6). Check: |-4 + 2| = 2 and 0.5(-4) + 4 = 2; |4 + 2| = 6 and 0.5(4) + 4 = 6. The solutions are -4 and 4, and their sum is 0. A and B each keep only one solution. C is the distance between the two solutions, not their sum.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
