---
video_id: BOTH-MATH-U00-S06-DESMOS-01
title: Desmos keystrokes: Sliders for 'what value of k'
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S06]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can turn an unknown constant such as k into a Desmos slider, watch how the graphs change, and test each answer choice exactly to find the value that gives no solution, one solution, or infinitely many.

## Concepts
A constant like k is a fixed number the question has not told you yet.
Typing an equation with a new letter makes Desmos offer an "add slider" button for that letter; a slider lets you drag the letter's value.
Two lines have no solution when they are parallel and different, exactly one when they cross, and infinitely many when they are the same line.
Dragging shows the pattern; typing a choice's value into the slider box checks it exactly.
Confirm with the slope rule by hand: parallel lines have equal slopes and different intercepts.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U03-S02.

## Outline
- 0:00 Hook: the question on screen; Ace confidently picks 6 "to match the 6"
- 0:15 What a slider is and how to make one
- 0:35 Keystrokes: type the fixed line, then kx + 6y = 5, click add slider
- 1:05 Drag k: the second line tilts; at one value it never meets the first line
- 1:30 Type each choice into the slider: -4, 2, 4, 6; only k = 4 gives parallel lines that never touch
- 1:55 By-hand check with slopes, and why the lines are not the same line
- 2:25 Solution-count summary card, recap and practice prompt

## Script notes
- A slider is a number you can drag. In Desmos, when an expression uses a letter that has no value yet, an "add slider" button appears under it; clicking it creates the slider. You can also make one by typing k=1 on its own line.
- The slider's number box can be clicked and typed into. Dragging is for seeing the pattern; typing the exact choice is how you check an answer, because a dragged slider can land on decimals.
- Solution count for two lines: crossing lines, one solution. Parallel and different, no solution. Same line, infinitely many.
- Slope of Ax + By = C is -A/B. Line 1 has slope -2/3. Line 2 has slope -k/6. Equal slopes need k = 4. Then check the lines are not identical: doubling line 1 gives 4x + 6y = 14, and 14 is not 5, so they are parallel and different.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld, so solve by slopes there.

## Worked examples
### Worked example 1 (test level)
On screen:
2x + 3y = 7
kx + 6y = 5
In the system of equations above, k is a constant. For what value of k does the system have no solution?
A) -4
B) 2
C) 4
D) 6

Steps:
1. Line 1: 2x+3y=7. Line 2: kx+6y=5. Click "add slider" for k.
2. Drag k. The second line rotates; for most values it crosses line 1.
3. Type each choice into the slider box. At k = -4, 2 and 6 the lines cross. At k = 4 the lines are parallel and never meet.
4. No solution means parallel and different: k = 4.

Answer: C) 4.

By-hand check: slopes -2/3 and -k/6 are equal when k = 4. Line 1 times 2 is 4x + 6y = 14, not 4x + 6y = 5, so the lines are different.

Why the wrong choices are wrong:
- A) -4: right size, wrong sign. Slope becomes +4/6, so the lines cross.
- B) 2: copies line 1's x-coefficient, but the y-coefficient doubled, so the x-coefficient must double too.
- D) 6: matches the y-coefficient, not the slope; the slope would be -1, so the lines cross.

## Traps to call out
- `sign_error` at 1:30: choice A, -4 instead of 4.
- `partial_check` at 1:55: equal slopes alone could mean the same line (infinitely many solutions); check that the constants do not match too.

## Visuals
- 0:00 Question card. Ace points from the 6 in 6y to choice D and grins.
- 0:35 Desmos, window x from -6 to 8, y from -5 to 7. Line 1 2x + 3y = 7 in one color; line 2 kx + 6y = 5 with a slider for k under it (range -10 to 10 by default).
- 1:05 Animated drag of k from -10 to 10: the second line pivots around (0, 5/6).
- 1:30 Four small panels, k = -4, 2, 4, 6. Three show a gray crossing dot; the k = 4 panel shows two parallel lines labeled "never meet". Ace looks at the k = 6 panel's crossing and shrugs, then moves his finger to C.
- 1:55 Slope work: -2/3 = -k/6 gives k = 4; doubled line 1 shown next to line 2 with "14 vs 5" circled.
- 2:25 Summary card: "Cross: 1 solution. Parallel: 0. Same line: infinitely many."

## Desmos segment
1. Line 1 type: `2x+3y=7`. Students see a falling line.
2. Line 2 type: `kx+6y=5`. Under it Desmos shows an "add slider" button for k. Click it. A slider for k appears under the line, set to a starting value.
3. Drag the slider. The second line pivots around the point (0, 5/6), because when x = 0 the k term disappears.
4. Click the number next to k = and type -4, then 2, then 4, then 6. At k = 4 the lines are parallel with no crossing; at the others, clicking a line shows a gray intersection dot.
5. Optional: type k = 4 and change the 5 in line 2 to 14: the two lines lie exactly on top of each other (infinitely many solutions).

## Practice prompt
In the equation x^2 - 6x + c = 0, c is a constant. For what value of c does the equation have exactly one real solution?
A) -9
B) 3
C) 6
D) 9

Answer: D) 9. Graph y = x^2 - 6x + c and add a slider for c. The parabola touches the x-axis at exactly one point when its vertex sits on the axis, at c = 9 (vertex (3, 0)). By hand: the discriminant 36 - 4c equals 0 when c = 9; or x^2 - 6x + 9 = (x - 3)^2. A) -9 gives two solutions. B) 3 is the x-coordinate of the vertex. C) 6 uses the coefficient of x instead of half of it, squared.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
