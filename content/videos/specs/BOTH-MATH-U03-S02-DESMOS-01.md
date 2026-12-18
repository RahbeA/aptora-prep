---
video_id: BOTH-MATH-U03-S02-DESMOS-01
title: Systems with no or infinite solutions, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S02, BOTH-MATH-U00-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can use Desmos to count the solutions of a system of two linear equations, telling one line drawn twice apart from two parallel lines, and can confirm the count by hand.

## Concepts
The number of solutions of a system is the number of points the two graphs share.
Lines that cross: one solution. Parallel, separate lines: none. One line drawn twice: infinitely many.
When two equations describe the same line, Desmos draws the second exactly on top of the first, so you see only one line and no intersection dot.
"I see only one line" can also mean a typo or a hidden line, so confirm: hide one line, compare the intercept dots of both, or check by hand that one equation is a multiple of the other.
Parallel lines can sit so close that they look like one line; zoom in to see the gap.

## Prerequisites
BOTH-MATH-U00-S06 (video BOTH-MATH-U00-S06-DESMOS-01). BOTH-MATH-U03-S02 (video BOTH-MATH-U03-S02-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace graphs it, sees no gray crossing dot, and points at "Zero"
- 0:15 Three outcomes, three pictures
- 0:35 Keystrokes for both equations
- 0:55 Only one line shows: hide line 1 and line 2 is right there underneath
- 1:20 Click the line: both equations have intercepts (4, 0) and (0, -1.6)
- 1:45 By-hand check: the second equation is the first times -10/3; the wrong choices
- 2:20 Close parallel lines: zoom in to see the gap
- 2:40 Recap and practice prompt

## Script notes
- A solution of the system is a point on both lines. Count the shared points.
- Desmos shows a gray intersection dot only where two different graphs cross. Two separate parallel lines have no such dot, and neither does one line drawn twice. So "no dot" alone does not tell you zero solutions.
- Each expression line in Desmos has a colored circle on its left. Clicking it hides or shows that graph. Hide line 1: if line 2 is drawn in exactly the same place, the equations are the same line.
- Clicking a line shows gray dots at its intercepts, the points where it crosses the axes. Here both equations give (4, 0) and (0, -1.6). Two lines that share two points are the same line.
- By hand: multiply 0.6x - 1.5y = 2.4 by -10/3. Then 0.6 times -10/3 = -2, -1.5 times -10/3 = 5, and 2.4 times -10/3 = -8. That is exactly -2x + 5y = -8, so every solution of one is a solution of the other.
- Parallel lines with intercepts close together can look like one line at the default zoom. Zoom in on any part of the graph; parallel lines separate into two, while one line drawn twice never does.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld, so know the multiple test too.

## Worked examples
### Worked example 1 (test level)
On screen:
0.6x - 1.5y = 2.4
-2x + 5y = -8
How many solutions does the system of equations above have?
A) Zero
B) Exactly one
C) Exactly two
D) Infinitely many

Steps in Desmos:
1. Line 1: 0.6x-1.5y=2.4. Line 2: -2x+5y=-8.
2. Only one line is visible, and clicking it shows no intersection dot.
3. Click the colored circle next to line 1 to hide it. Line 2 is still drawn in the same place. Show line 1 again.
4. Click the line: intercept dots at (4, 0) and (0, -1.6). Hiding either equation leaves the other with these same intercepts.
5. Two lines that share two points are the same line, so every point on it is a solution.

Answer: D) Infinitely many.

By-hand check: multiply the first equation by -10/3: -2x + 5y = -8, the second equation exactly. Or rewrite both in slope-intercept form: each becomes y = 0.4x - 1.6.

Why the wrong choices are wrong:
- A) Zero: reads "no intersection dot" as "no solution". Zero solutions needs two separate parallel lines, and here there is only one line.
- B) Exactly one: two different lines that are not parallel cross once; these are not two different lines.
- C) Exactly two: two lines cannot meet at exactly two points. If they share two points, they are the same line.

## Traps to call out
- `partial_check` at 0:55 and 1:20: checking only whether an intersection dot appears, and reading "no dot" as "no solution" without hiding a line or comparing intercepts (choice A).

## Visuals
- 0:00 Question card. Ace types both lines, sees no gray dot, and confidently taps choice A.
- 0:15 Three mini graphs, x and y from -6 to 6: crossing lines with a dot ("one"), two parallel lines ("zero"), one thick line labeled "line 1 = line 2" ("infinitely many").
- 0:35 Desmos with a key-press ticker. Line 1 blue, line 2 green. Window x from -3 to 7, y from -4 to 3.
- 0:55 Only a green line shows (green drawn on top). The cursor clicks the blue circle: nothing moves. Clicks it again, then hides green: the blue line appears in the same spot. Callout: "Same line."
- 1:20 Intercept dots at (4, 0) and (0, -1.6) labeled for line 1, then for line 2. Ace slides his finger from choice A to choice D.
- 1:45 By-hand panel: "x (-10/3)" arrows to the three parts of the first equation, giving -2x + 5y = -8. Both slope-intercept forms y = 0.4x - 1.6 shown side by side.
- 2:20 Practice-prompt preview: y = 1.25x - 3 and y = 1.25x - 2.5 at default zoom look like one thick line; zoom to x from 1 to 3, y from -1.5 to 1.5 and the gap of 0.5 opens up.
- 2:40 Recap card: "No dot? Hide a line. Same spot: infinitely many. A gap: none."

## Desmos segment
1. Line 1 type: `0.6x-1.5y=2.4`. A rising line appears through (4, 0) and (0, -1.6).
2. Line 2 type: `-2x+5y=-8`. It is drawn exactly on top of line 1; no second line is visible.
3. Click either line. Gray dots appear only at (4, 0) and (0, -1.6), the intercepts. There is no intersection dot.
4. Click the colored circle beside line 1 to hide it. Line 2 remains in the same place. Click the circle again to show line 1, then hide line 2: line 1 is in the same place.
5. Read the answer: the equations draw the same line, so the system has infinitely many solutions.
6. Optional: on line 3 type `y=0.4x-1.6`. It lands on the same line again.

## Practice prompt
y = 1.25x - 3
5x - 4y = 10
How many solutions does the system above have?

Answer: zero (no solution). Rewrite the second equation: -4y = -5x + 10, so y = 1.25x - 2.5. Both lines have slope 1.25, but their y-intercepts are -3 and -2.5, so they are parallel and separate. In Desmos they look like one line at first; zooming in shows a constant vertical gap of 0.5, and there is no intersection dot.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
