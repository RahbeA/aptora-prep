---
video_id: BOTH-MATH-U01-S01-DESMOS-01
title: Solving linear equations in one variable, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S01, BOTH-MATH-U00-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a messy linear equation in one variable in Desmos by graphing each side as its own line and reading the x-coordinate of the crossing.

## Concepts
Each side of the equation becomes its own graph: y = (left side) and y = (right side).
For a linear equation, both graphs are straight lines, and they cross at most once unless they are the same line.
The solution is the x-coordinate of the crossing, not the y-coordinate.
Type fractions with the / key and keep numerators in parentheses.
Confirm by hand when time allows.

## Prerequisites
BOTH-MATH-U00-S02 (video BOTH-MATH-U00-S02-DESMOS-01). BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace stares at the two fractions and starts counting on his fingers
- 0:15 Idea: two sides, two lines, one crossing
- 0:30 Keystrokes for line 1 and line 2, with the parentheses on each numerator
- 1:05 The lines look almost parallel; zoom in to find the crossing
- 1:25 Click the crossing: (-1, 3). The answer is x = -1, not 3
- 1:50 By-hand check with the LCD 10, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- A solution makes both sides equal. If you graph y = left side and y = right side, the two lines have the same height exactly where the sides are equal, so the crossing point shows the solution.
- Read the x-coordinate. The y-coordinate, 3 here, is the value both sides share at the solution. The question asks for x.
- In Desmos, typing / starts a fraction. Typing (3x-2)/5 puts the whole 3x - 2 on top. Without the parentheses, only the 2 would go on top. Press the right arrow to leave the fraction before typing + 4.
- These two lines have slopes 0.6 and 0.5, so they cross at a shallow angle. Zoom in on the crossing or just click it; Desmos gives the exact point.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld, so know the by-hand method too.

## Worked examples
### Worked example 1 (test level)
On screen:
(3x - 2)/5 + 4 = (x + 9)/2 - 1
What value of x satisfies the equation above?
A) -1
B) 1
C) 3
D) 44

Steps in Desmos:
1. Line 1: y = (3x - 2)/5 + 4.
2. Line 2: y = (x + 9)/2 - 1.
3. Click either line; a gray dot appears at the crossing. Click the dot: it reads (-1, 3).
4. The solution is the x-coordinate: x = -1.

Answer: A) -1.

By-hand check: the LCD of 5 and 2 is 10. Multiply every term by 10: 2(3x - 2) + 40 = 5(x + 9) - 10. Distribute: 6x - 4 + 40 = 5x + 45 - 10, so 6x + 36 = 5x + 35. Subtract 5x and 36: x = -1. Substitute: (3(-1) - 2)/5 + 4 = -1 + 4 = 3, and (-1 + 9)/2 - 1 = 4 - 1 = 3. Both sides are 3.

Why the wrong choices are wrong:
- B) 1: from 6x + 36 = 5x + 35, subtracts in the wrong order and writes x = 36 - 35.
- C) 3: the y-coordinate of the crossing, the shared value of both sides, not x.
- D) 44: multiplies the fractions by 10 but not the 4 or the -1, giving 6x - 4 + 4 = 5x + 45 - 1, so x = 44.

## Traps to call out
- `wrong_quantity` at 1:25: answering 3, the y-coordinate, instead of x = -1 (choice C).
- `partial_division` at 1:50: when clearing fractions by hand, multiplying only the fraction terms by 10 (choice D).
- `sign_error` at 1:50: x = 1 instead of -1 (choice B).

## Visuals
- 0:00 Question card. Ace counts on his fingers, gives up, and looks at the calculator icon.
- 0:30 Desmos screen, keystrokes shown in a key-press ticker at the bottom. Line 1 in blue, line 2 in green.
- 1:05 Starting window x from -10 to 10, y from -6 to 10: lines nearly overlap. Zoom to x from -3 to 1, y from 2 to 4: the crossing is clear.
- 1:25 Gray dot at (-1, 3) with its label open. Callout: "x = -1 is the answer. 3 is just the height." Ace points at the 3, then gets nudged by the callout arrow over to the -1.
- 1:50 By-hand panel: the multiply-by-10 line with arrows to all four terms, then the three lines of algebra.
- 2:35 Recap card: "Left side = line 1. Right side = line 2. Read x at the crossing."

## Desmos segment
1. Line 1 type: `y=(3x-2)/5+4`. After typing the 5, press the right arrow once to leave the fraction, then type +4. Students see a line through (0, 3.6) with slope 0.6.
2. Line 2 type: `y=(x+9)/2-1`. Press the right arrow after the 2 before typing -1. Students see a line through (0, 3.5) with slope 0.5.
3. The lines look close together. Zoom in near x = -1 (scroll, or the plus button) until the crossing is clear.
4. Click either line. Gray dots appear; click the one where the lines cross. Its label reads (-1, 3).
5. Read the answer: x = -1.
6. Optional exact check: on line 3 type `(3(-1)-2)/5+4` and on line 4 type `(-1+9)/2-1`. Both show = 3.

## Practice prompt
Solve for x: 0.4(x + 15) = 1.5x - 5.

Answer: 10. In Desmos, graph y = 0.4(x + 15) and y = 1.5x - 5; they cross at (10, 10), so x = 10. By hand: 0.4x + 6 = 1.5x - 5. Subtract 0.4x and add 5: 11 = 1.1x, so x = 10. Check: 0.4(25) = 10 and 1.5(10) - 5 = 10.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
