---
video_id: ACT-MATH-U04-S01-DESMOS-01
title: Conic sections, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S01, BOTH-MATH-U00-S08]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can type any conic equation into Desmos exactly as given, click a parabola to read its vertex and intercepts, and read an ellipse's or hyperbola's key points by adding a line and checking candidate points on the graph.

## Concepts
Desmos graphs every conic exactly as typed, even when the equation is multiplied out.
Clicking a parabola that is written as y = (an expression in x) shows gray dots at its vertex and intercepts.
For an ellipse or a hyperbola, add a line through the center and read where it meets the curve against the gridlines.
Confirm a reading by typing the point itself: a point that sits exactly on the curve is on it.
The picture also shows the shape and the direction it opens, a fast check on any by-hand answer.

## Prerequisites
BOTH-MATH-U00-S08 (video BOTH-MATH-U00-S08-DESMOS-01). ACT-MATH-U04-S01 (video ACT-MATH-U04-S01-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace sees the long equation and starts writing "complete the square" on a notepad
- 0:15 Warm-up: a parabola. Type it, click it, read the vertex dot
- 0:45 The question: type the ellipse exactly as printed; an oval appears
- 1:05 Add the line y = -3 through the middle; read where it meets the ellipse: x = 0 and x = 8
- 1:30 Confirm by typing the points (0, -3) and (8, -3); both sit on the curve. Longer axis 8
- 1:55 By-hand check by completing the square, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- The Desmos Playbook circle technique (BOTH-MATH-U00-S08-DESMOS-01) works for every conic: type the equation as printed, read the graph against the gridlines, then confirm.
- Parabolas written as y = (an expression in x) are functions, so clicking the curve shows gray dots at the vertex and the intercepts. Click a dot to read its coordinates.
- Ellipses and hyperbolas are not functions of x, so do not count on those dots. Instead, add a line. A horizontal line through the center, like y = -3, crosses an ellipse at its left and right ends.
- Desmos does not label the center of an ellipse. Find it as the midpoint of the ends you read: here (0 + 8)/2 = 4 for x.
- Confirm a reading by typing it as a point, such as (8,-3). If the dot sits exactly on the curve, the reading is right. An exact check by hand: substitute the point into the equation.
- Look at the shape too: an oval is an ellipse, two opposite curves are a hyperbola, and the graph shows which way each opens.
- On the ACT: Desmos is built in for online testers. Paper testers bring a permitted calculator, so also know the completing the square method shown at 1:55.
- Script notes: confirm while recording (1) that clicking the warm-up parabola shows the vertex and intercept dots, and (2) whether Desmos marks clickable intersection points where the line y = -3 meets the ellipse. If it does, click them; if not, read the crossings against the gridlines and confirm with the typed points, as scripted.

## Worked examples
### Warm-up (no choices)
On screen: Graph y = 0.5x^2 - 4x + 3. Where is its vertex?
- Type it, click the curve, click the lowest gray dot: (4, -5). It opens up because 0.5 is positive.
- By hand: x = -b/(2a) = 4/(2 * 0.5) = 4, and y = 0.5(16) - 16 + 3 = -5.

### Worked example 1 (test level)
On screen:
In the xy-plane, the graph of x^2 + 4y^2 - 8x + 24y + 36 = 0 is an ellipse. What is the length of its longer axis?
A. 4
B. 8
C. 16
D. 32

Steps in Desmos:
1. Type the equation exactly as printed. An oval appears below the x-axis.
2. Type y = -3, a horizontal line through the middle of the oval.
3. Read where the line meets the ellipse: at x = 0 and x = 8.
4. Type the points (0,-3) and (8,-3). Both sit exactly on the curve.
5. The ellipse is 8 - 0 = 8 wide. Its top and bottom are at y = -1 and y = -5, only 4 apart, so the horizontal axis is the longer one.

Answer: B (8).

By-hand check: group and complete the square. (x^2 - 8x + 16) + 4(y^2 + 6y + 9) = -36 + 16 + 36, so (x - 4)^2 + 4(y + 3)^2 = 16. Divide by 16: (x - 4)^2/16 + (y + 3)^2/4 = 1. The center is (4, -3), a = sqrt(16) = 4 and b = sqrt(4) = 2. The longer axis is 2 x 4 = 8.

Why the wrong choices are wrong:
- A. 4: this is a, the distance from the center to one end; the axis runs across the whole ellipse. (4 is also the length of the shorter axis.)
- C. 16: this is a^2, the squared distance under the x term in standard form.
- D. 32: doubles 16 without taking its square root first.

## Traps to call out
- `forgot_double` at 1:55: choice A stops at the distance from the center to one end. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `forgot_root` at 1:55: choices C and D use 16, the squared distance.
- `wrong_feature` at 1:30: reading the shorter (vertical) axis, 4, as the answer.

## Visuals
- 0:00 Question card. Ace writes "complete the square" on a notepad, looks at the length of the equation, and slides the notepad aside toward the Desmos icon.
- 0:15 Desmos window x from -2 to 10, y from -8 to 6. The parabola in blue with gray dots; the vertex dot opened to show (4, -5).
- 0:45 Window x from -2 to 10, y from -8 to 2, gridlines every 1. The ellipse in blue, sitting from x = 0 to x = 8 and from y = -5 to y = -1.
- 1:05 The line y = -3 in green across the ellipse. Callouts at its two crossings: "x = 0" and "x = 8".
- 1:30 Two orange points at (0, -3) and (8, -3) sitting on the ellipse. A bracket under them labeled "8". Ace taps choice B, nonverbal.
- 1:55 By-hand panel: the three completing the square lines, with +16 and +36 highlighted on both sides (the 36 is 4 x 9).
- 2:35 Recap card: "Type it as printed. Parabola: click it. Ellipse or hyperbola: add a line, then type the point to check."

## Desmos segment
1. Warm-up, line 1 type: `y=0.5x^2` right arrow `-4x+3`. Students see an upward parabola. Click it: gray dots appear. Click the lowest one: (4, -5).
2. Delete line 1 (or hide it). Line 1 type: `x^2` right arrow `+4y^2` right arrow `-8x+24y+36=0`. Students see an ellipse centered below the x-axis.
3. Line 2 type: `y=-3`. Students see a horizontal line through the middle of the ellipse, meeting it at x = 0 and x = 8.
4. Line 3 type: `(0,-3)`. Line 4 type: `(8,-3)`. Both points sit exactly on the ellipse.
5. Optional overlay: line 5 type `(x-4)^2` right arrow `+4(y+3)^2` right arrow `=16`. It lands exactly on top of the first ellipse.

## Practice prompt
In the xy-plane, the graph of 9y^2 - x^2 + 2x - 36y + 26 = 0 is a hyperbola. Which way does it open, and what are its vertices?

Answer: It opens up and down, with vertices (1, 3) and (1, 1). In Desmos the two branches open up and down; the vertical line x = 1 meets them at y = 3 and y = 1, and the typed points (1,3) and (1,1) sit on the curve. By hand: 9(y^2 - 4y + 4) - (x^2 - 2x + 1) = -26 + 36 - 1, so 9(y - 2)^2 - (x - 1)^2 = 9, which is (y - 2)^2/1 - (x - 1)^2/9 = 1. The y term is positive, the center is (1, 2) and a = 1. Check (1, 3): 81 - 1 + 2 - 108 + 26 = 0.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
