---
video_id: ACT-MATH-U03-S04-DESMOS-01
title: Solving trig equations, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S04, BOTH-MATH-U00-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can count and find the solutions of a trig equation in a given range by switching Desmos to Degrees, graphing each side as its own y =, and reading the x-coordinates of the crossings inside the range.

## Concepts
Set the angle mode to Degrees (wrench menu) when the question is in degrees.
Graph the left side as y = (left side) and the right side as y = (right side); every crossing is a solution.
Or graph y = (left side) - (right side) and read its x-intercepts; it is the same answer.
Count only the crossings inside the given range: 0 <= x < 360 includes 0 and leaves out 360.
The graph shows only real solutions of the original equation, so answers that appear after squaring but do not check never show up.

## Prerequisites
BOTH-MATH-U00-S02 (video BOTH-MATH-U00-S02-DESMOS-01). ACT-MATH-U03-S04 (video ACT-MATH-U03-S04-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace squares both sides on a whiteboard, finds four angles and circles D
- 0:15 Degrees first: the wrench menu
- 0:30 Keystrokes: y = sin(x) + cos(x) and y = 1; set the window
- 0:55 Click the line: crossings at (0, 1), (90, 1) and (360, 1)
- 1:15 Count only inside the range: 360 is left out, so 2 solutions
- 1:35 The other way: graph the difference and read the x-intercepts
- 1:55 By-hand check: why squaring gave 180 and 270, and why they fail; the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Desmos uses radians by default. Open the wrench menu and choose Degrees; otherwise the window from 0 to 360 shows the wrong waves.
- The idea from the Playbook: a solution makes both sides equal. Graph y = sin(x) + cos(x) and y = 1. Where the curve meets the line, the two sides are equal, so the x-coordinates of the crossings are the solutions.
- Clicking the line (or the curve) shows gray dots at the crossings. Clicking each dot shows its coordinates: (0, 1), (90, 1) and (360, 1).
- The range 0 <= x < 360 includes 0 but leaves out 360. So the solutions are 0 and 90 degrees: 2 of them. (360 is the same angle as 0, one full turn later.)
- Graphing the difference works too: y = sin(x) + cos(x) - 1 crosses the x-axis at the same x-values.
- By hand, a common route is to square both sides: sin^2 x + 2 sin x cos x + cos^2 x = 1, so 1 + 2 sin x cos x = 1, so sin x cos x = 0. That gives x = 0, 90, 180 and 270. Squaring can create answers that do not work, so check each in the original: at 180, sin + cos = 0 + (-1) = -1, not 1; at 270, -1 + 0 = -1, not 1. Only 0 and 90 survive. The graph never shows 180 or 270, because it graphs the original equation.
- ACT: Desmos is built in for online testers; paper testers bring a permitted calculator, so know the by-hand check too.

## Worked examples
### Worked example 1 (test level)
On screen:
sin x + cos x = 1
How many solutions does the equation above have for 0 <= x < 360 degrees?
A. 2
B. 1
C. 3
D. 4

Steps in Desmos:
1. Wrench menu: Degrees.
2. Line 1: y = sin(x) + cos(x). Line 2: y = 1. Window x from -30 to 390, y from -2 to 2.
3. Click the line y = 1. Gray dots appear at (0, 1), (90, 1) and (360, 1).
4. 360 is outside the range, so there are 2 solutions: x = 0 and x = 90.

Answer: A (2).

By-hand check: at x = 0, 0 + 1 = 1. At x = 90, 1 + 0 = 1. Squaring both sides gives sin x cos x = 0 and the candidates 0, 90, 180 and 270, but 180 and 270 give -1, not 1.

Why the wrong choices are wrong:
- B: 1 misses x = 0, the left end of the range, which the range includes.
- C: 3 counts x = 360, which the range leaves out.
- D: 4 keeps all the angles from squaring without checking them; 180 and 270 do not work.

## Traps to call out
- `extraneous_root` at 0:00 and 1:55: Ace keeps 180 and 270 after squaring (choice D).
- `solution_count` at 1:15: choices B and C miscount the crossings at the ends of the range.

## Visuals
- 0:00 Question card. Ace squares both sides on a whiteboard, gets "0, 90, 180, 270", and circles D proudly.
- 0:15 The wrench menu open with "Degrees" highlighted.
- 0:30 Desmos screen with the key-press ticker. Window x from -30 to 390, y from -2 to 2. A wave of height about 1.41 and the flat line y = 1.
- 0:55 Gray dots at (0, 1), (90, 1) and (360, 1), labels open. A shaded band from x = 0 to just under 360 marks the range; the dot at 360 sits on its open right edge.
- 1:15 Counter: "inside the range: 2". The dot at 360 is grayed out.
- 1:35 Line 3: y = sin(x) + cos(x) - 1, with x-intercepts at 0, 90 and 360.
- 1:55 By-hand panel: the squaring steps, then a check table for 0, 90, 180, 270 with green checks on 0 and 90 and red crosses on 180 and 270. Ace looks at the red crosses and erases two of his angles.
- 2:35 Recap card: "Degrees. Each side its own y =. Count crossings inside the range."

## Desmos segment
1. Open the wrench menu and select Degrees.
2. Line 1 type: `y=sin(x)+cos(x)`. Students see a wave that rises above 1 and dips below -1.
3. Line 2 type: `y=1`. Students see a horizontal line.
4. Set the window to x from -30 to 390 and y from -2 to 2.
5. Click the line y = 1. Gray dots appear where it meets the wave. Click each: (0, 1), (90, 1), (360, 1). Keep only 0 and 90.
6. Optional, line 3 type: `y=sin(x)+cos(x)-1`. Click it: x-intercepts at (0, 0), (90, 0) and (360, 0).

## Practice prompt
What is the greatest solution of 3 cos x = 2 for 0 <= x < 360 degrees, to the nearest hundredth of a degree?
A. 228.19 degrees
B. 311.81 degrees
C. 48.19 degrees
D. 318.19 degrees
Answer: B (311.81 degrees). In Desmos (Degrees), graph y = 3cos(x) and y = 2; the crossings in the range are at about (48.19, 2) and (311.81, 2), and the greater is 311.81. By hand: cos x = 2/3, the reference angle is about 48.19 degrees, and cosine is positive in quadrants I and IV: 48.19 and 360 - 48.19 = 311.81. A uses quadrant III, where cosine is negative. C is the smaller solution. D starts from 41.81 degrees, the angle whose sine is 2/3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
