---
video_id: BOTH-MATH-U01-S02-DESMOS-01
title: No solution or infinitely many solutions, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S02, BOTH-MATH-U00-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph both sides of a one-variable equation in Desmos, use a slider for the unknown constant, and spot the value that makes the lines parallel (no solution) or identical (infinitely many).

## Concepts
Graph y = left side and y = right side; crossings are solutions.
Parallel, separate lines never cross: no solution.
The same line twice: every x works, infinitely many solutions.
A constant like k becomes a slider; type each answer choice into the slider box to test it exactly.
Confirm by simplifying and comparing coefficients and constants.

## Prerequisites
BOTH-MATH-U00-S06 (video BOTH-MATH-U00-S06-DESMOS-01). BOTH-MATH-U01-S02 (video BOTH-MATH-U01-S02-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace picks 10 because it is the biggest number he sees on the left
- 0:15 Each side becomes a line; what parallel and identical look like
- 0:35 Keystrokes: line 1 for the left side, line 2 with k, add the slider
- 1:00 Drag k: the second line swings around its y-intercept (0, 9)
- 1:20 Type each choice: -6, 4, 6, 10. Only k = 6 makes the lines parallel
- 1:50 By-hand check: the left side simplifies to 6x - 6
- 2:20 Recap and practice prompt

## Script notes
- Graphing each side as its own line turns "how many solutions" into "how many crossings." One crossing: one solution. Parallel and separate: none. Same line: infinitely many.
- A slider is a number you can drag. When an expression uses a letter with no value yet, Desmos shows an "add slider" button; clicking it makes the slider. Clicking the number box lets you type an exact value, which is how to test an answer choice.
- Line 2 is y = kx + 9. Changing k changes its slope, so it swings around the point (0, 9).
- By hand: 2(5x - 3) - 4x = 10x - 6 - 4x = 6x - 6. The right side is kx + 9. Same slope needs k = 6. Then the constants are -6 and 9, which differ, so the lines are parallel and separate: no solution.
- Infinitely many would need the same slope and the same intercept. Here the right side's constant is 9, never -6, so no value of k gives infinitely many. Students who see "parallel" should still check the intercepts.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld or the by-hand coefficient test.

## Worked examples
### Worked example 1 (test level)
On screen:
2(5x - 3) - 4x = kx + 9
In the equation above, k is a constant. For what value of k does the equation have no solution?
A) -6
B) 4
C) 6
D) 10

Steps in Desmos:
1. Line 1: y = 2(5x - 3) - 4x. A line with slope 6 through (0, -6).
2. Line 2: y = kx + 9. Click "add slider" for k.
3. Type -6 in the slider box: the lines cross. Type 4: they cross. Type 10: they cross. Type 6: the lines are parallel and never meet.
4. No solution means parallel and separate: k = 6.

Answer: C) 6.

By-hand check: the left side simplifies to 6x - 6. With k = 6 the equation is 6x - 6 = 6x + 9. Subtract 6x: -6 = 9, false. No solution.

Why the wrong choices are wrong:
- A) -6: copies the constant -6 from the simplified left side, or the slope with the wrong sign. Slopes 6 and -6 differ, so the lines cross once (at x = 1.25).
- B) 4: copies the coefficient of the subtracted 4x. Slopes 6 and 4 differ: one crossing (at x = 7.5).
- D) 10: uses 10x and forgets the -4x. Slopes 6 and 10 differ: one crossing (at x = -3.75).

## Traps to call out
- `dropped_term` at 0:00: Ace uses the 10x and ignores the -4x (choice D).
- `sign_error` at 1:20: -6 instead of 6 (choice A).
- `partial_check` at 1:50: confirming parallel slopes but not checking that the intercepts differ.

## Visuals
- 0:00 Question card. Ace circles the 10 in 10x, ignores the -4x, and taps D.
- 0:15 Two small sketches: parallel lines labeled "never cross: no solution"; one thick line labeled "same line: infinitely many".
- 0:35 Desmos, window x from -5 to 10, y from -30 to 50 (wide enough to show every crossing in the 1:20 snapshots). Line 1 in blue: y = 2(5x - 3) - 4x. Line 2 in green: y = kx + 9 with the k slider below it.
- 1:00 Drag animation: the green line swings around (0, 9), with a dot marking (0, 9).
- 1:20 Four quick snapshots, one per choice, each labeled with k and "crosses" or "parallel". At k = 6 the two lines run side by side with a gap of 15 units vertically. Ace watches the k = 10 snapshot cross the blue line and quietly erases his D.
- 1:50 By-hand panel: 2(5x - 3) - 4x = 6x - 6, then 6x - 6 = 6x + 9, then -6 = 9 with a red "never true" stamp.
- 2:20 Recap card: "Parallel and separate: none. Same line: infinitely many. Test choices by typing them into the slider."

## Desmos segment
1. Line 1 type: `y=2(5x-3)-4x`. Students see a line through (0, -6) rising with slope 6.
2. Line 2 type: `y=kx+9`. An "add slider" button for k appears under the line. Click it. A slider for k appears (default value 1).
3. Drag the slider. The green line swings around (0, 9).
4. Click the number in the slider box and type -6, then 4, then 10. Each time the green line crosses the blue line; clicking the crossing shows a gray dot with its coordinates.
5. Type 6. The green line becomes parallel to the blue line. Clicking either line shows no crossing point, at any zoom.
6. Read the answer: k = 6.

## Practice prompt
7x - 2(x + c) = 5x - 8
In the equation above, c is a constant. For what value of c does the equation have infinitely many solutions?
A) -8
B) -4
C) 4
D) 8

Answer: C) 4. Simplify the left side: 7x - 2x - 2c = 5x - 2c. The x-coefficients already match (5 and 5), so the constants must match: -2c = -8, so c = 4. In Desmos, graph y = 7x - 2(x + c) and y = 5x - 8 with a slider for c; at c = 4 the lines sit exactly on top of each other. A uses -8 as c directly. B drops a negative. D forgets to divide by 2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
