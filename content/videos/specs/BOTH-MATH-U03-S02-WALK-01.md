---
video_id: BOTH-MATH-U03-S02-WALK-01
title: Systems with no or infinite solutions: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the constant that makes a system of two linear equations have no solution by matching the x and y coefficients with one multiplier and confirming that the constants do not match.

## Concepts
No solution means the lines are parallel and separate: same slope, different intercepts.
In standard form, the x and y coefficients of one equation are the same multiple of the other's, but the constants are not.
Find the multiplier from the pair of coefficients you know, then apply it to the unknown one.
Always confirm the constants break the pattern; if they match too, the system has infinitely many solutions instead.

## Prerequisites
BOTH-MATH-U03-S02 (video BOTH-MATH-U03-S02-EXP-01).

## Outline
- 0:00 The question on screen; Ace sees -9 next to the blank and picks 9 times 1.5
- 0:15 What "no solution" means: parallel lines
- 0:30 Find the multiplier from the x coefficients: 4 to 6 is times 1.5
- 1:00 Apply it to y: k times 1.5 = -9, so k = -6
- 1:30 Confirm the constants do not follow the pattern
- 1:50 Slope check and why each wrong choice is wrong
- 2:35 Recap and practice prompt

## Script notes
- Parallel lines have the same slope. In standard form, that happens when the x and y coefficients of one equation are the same multiple of the other's.
- Going from the first equation to the second, the x coefficient goes from 4 to 6. The multiplier is 6 divided by 4, which is 1.5.
- The y coefficient must follow the same rule: k times 1.5 = -9. To undo times 1.5, divide: k = -9 / 1.5 = -6.
- Then check the constants: 7 times 1.5 = 10.5, and the second equation has 2. They do not match, so the lines are separate and parallel. If they had matched, the lines would be the same line, with infinitely many solutions.
- Slope check: in slope-intercept form, 4x - 6y = 7 becomes y = (2/3)x - 7/6, and 6x - 9y = 2 becomes y = (2/3)x - 2/9. Same slope 2/3, different intercepts.

## Worked examples
### Worked example 1 (test level)
On screen:
4x + ky = 7
6x - 9y = 2
In the system of equations above, k is a constant. For what value of k does the system have no solution?
A) -13.5
B) -6
C) 6
D) 13.5

Steps:
1. No solution means the x and y coefficients follow one multiplier and the constants do not.
2. x coefficients: 4 to 6. Multiplier = 6 / 4 = 1.5.
3. y coefficients: k times 1.5 = -9, so k = -9 / 1.5 = -6.
4. Constants: 7 times 1.5 = 10.5, which is not 2. The constants break the pattern, so the lines are parallel and separate.
5. Slope check: 4x - 6y = 7 gives -6y = -4x + 7, so y = (2/3)x - 7/6. And 6x - 9y = 2 gives -9y = -6x + 2, so y = (2/3)x - 2/9. Same slope, different intercepts.

Answer: B) -6.

Why the wrong choices are wrong:
- A) -13.5: multiplies -9 by 1.5 instead of dividing. With k = -13.5 the first line has slope 4/13.5 = 8/27, not 2/3, so the lines cross once.
- C) 6: drops the negative. With k = 6 the first line has slope -2/3, so the lines cross once.
- D) 13.5: both slips at once. The slope is -8/27, so the lines cross once.

## Traps to call out
- `wrong_operation` at 0:00 and 1:00: multiplying -9 by 1.5 instead of dividing (choice A).
- `sign_error` at 1:00: losing the negative on -9 (choices C and D).
- `partial_check` at 1:30: stopping after the coefficients without checking that the constants do not also match.

## Visuals
- 0:00 Question card. Ace writes "-9 x 1.5 = -13.5" on a mini whiteboard and holds it up next to choice A.
- 0:15 Grid, x and y from -4 to 4, with two parallel lines and a "never meet" tag.
- 0:30 The 4 and the 6 glow, with a "x 1.5" arrow between them. The arrow then hops to the k and the -9.
- 1:00 Equation line "k x 1.5 = -9" then "k = -9 / 1.5 = -6". Ace looks at his whiteboard, flips it over, and writes -6.
- 1:30 Constants row: "7 x 1.5 = 10.5" next to "2" with a not-equal sign.
- 1:50 Two slope-intercept lines side by side, the 2/3 slopes in matching color, the intercepts -7/6 and -2/9 in different colors.
- 2:35 Recap card: "Coefficients match by one multiplier, constants do not: no solution."

## Desmos segment
Optional check after 1:50.
1. Line 1 type: `4x+ky=7`. Desmos offers a slider for k; click "k" to add it.
2. Line 2 type: `6x-9y=2`.
3. Set the slider to k = -6 (click the slider's value and type -6). The two lines are parallel, and clicking them shows no intersection dot.
4. Set k = -13.5 and then k = 6: in each case the lines visibly cross, so those choices give one solution.

## Practice prompt
mx - 2y = 5
10x + 4y = 3
In the system above, m is a constant. For what value of m does the system have no solution?

Answer: -5. The y coefficients go from -2 to 4, so the multiplier is -2. Then m times -2 = 10, so m = -5. Constants: 5 times -2 = -10, not 3, so the lines are parallel and separate. Slope check: -5x - 2y = 5 gives y = -2.5x - 2.5, and 10x + 4y = 3 gives y = -2.5x + 0.75.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
