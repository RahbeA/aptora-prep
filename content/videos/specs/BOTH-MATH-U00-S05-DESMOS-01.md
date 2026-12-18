---
video_id: BOTH-MATH-U00-S05-DESMOS-01
title: Desmos keystrokes: Regressions from tables
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S05]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can enter a table into Desmos, fit a linear, quadratic or exponential model with the tilde (~) syntax, read the parameters, and use the model to answer the question.

## Concepts
A table in Desmos has columns named x_1 and y_1; each row is a point that Desmos plots.
A regression finds the equation of a chosen type that best fits the points.
Type y_1 ~ m x_1 + b for a line, y_1 ~ a x_1^2 + b x_1 + c for a quadratic, y_1 ~ a b^{x_1} for an exponential.
The tilde (~) means "fit this"; an equals sign would not fit anything.
When the points fit the model exactly, r^2 or R^2 shows 1 and the parameters are the exact coefficients.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Course prerequisite: BOTH-MATH-U00-S10 (reading points and tables). Helpful: BOTH-MATH-U08-S04.

## Outline
- 0:00 Hook: the quadratic table on screen, and Ace extending the last jump with a ruler
- 0:15 Making a table: the + menu, then table; columns x_1 and y_1
- 0:35 Quick linear demo: y_1 ~ m x_1 + b gives m = 3, b = 5
- 1:05 Worked example: quadratic table, y_1 ~ a x_1^2 + b x_1 + c gives a = 3, b = -4, c = 2
- 1:40 Use the model: q(6) = 86
- 2:00 By-hand check with differences, and the wrong choices
- 2:35 Recap (which model to type for which shape) and practice prompt

## Script notes
- A regression is the calculator's best-fitting equation of a form you choose. You choose the form from the problem: "linear," "quadratic," "exponential," or the shape of the points.
- In Desmos, open the + menu at the top of the expression list and choose table. The columns are labeled x_1 and y_1. Typing an underscore makes the subscript: x_1 is typed x, underscore, 1.
- The tilde key (~, usually shift plus the key left of 1) tells Desmos to fit. Below the line Desmos shows the parameter values and a statistic, r^2 for a linear fit or R^2 for other fits. A value of 1 means the curve passes through every point.
- When the question promises the data come from an exact function, the fitted parameters are its exact coefficients, so you can write the function and evaluate it.
- Wrong model, wrong answer: fitting a line to curved data still returns numbers, but r^2 is below 1 and predictions are off.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld (many handhelds have regression menus, but the steps differ).

## Worked examples
### Worked example 1 (easy, quick demo)
On screen:
| x | 2 | 5 | 9 | 14 |
| y | 11 | 20 | 32 | 47 |
The table shows four points on a line. Which equation describes the line?
A) y = 3x + 5
B) y = 5x + 3
C) y = 3x + 11
D) y = 9x - 7

Steps: enter the table; type y_1 ~ m x_1 + b. Desmos shows m = 3, b = 5, r^2 = 1.
Answer: A) y = 3x + 5.
By-hand check: slope (20 - 11)/(5 - 2) = 3; 11 = 3(2) + b gives b = 5.
Why the others are wrong: B swaps slope and intercept. C uses the first y-value as the intercept, but 11 is the value at x = 2, not x = 0. D passes through (2, 11) only: at x = 5 it gives 38, not 20.

### Worked example 2 (test level)
On screen:
| x | 0 | 1 | 2 | 3 |
| q(x) | 2 | 1 | 6 | 17 |
The table shows four values of the quadratic function q. What is the value of q(6)?
A) 50
B) 57
C) 86
D) 108

Steps:
1. New table: x_1 values 0, 1, 2, 3; y_1 values 2, 1, 6, 17.
2. Type y_1 ~ a x_1^2 + b x_1 + c. Desmos shows a = 3, b = -4, c = 2, R^2 = 1.
3. So q(x) = 3x^2 - 4x + 2. On a new line type 3(6)^2 - 4(6) + 2: Desmos shows 86.

Answer: C) 86.

By-hand check: first differences -1, 5, 11; second difference 6 each time. Continue: next first differences 17, 23, 29, so q(4) = 34, q(5) = 57, q(6) = 86. Or directly: 108 - 24 + 2 = 86.

Why the wrong choices are wrong:
- A) 50: extends the last straight-line jump (slope 11 from x = 2 to 3) to x = 6: 17 + 33. Quadratics do not grow at a constant rate.
- B) 57: that is q(5), one step short.
- D) 108: only the 3x^2 term.

## Traps to call out
- `off_by_one` at 2:00: choice B stops at q(5).
- `dropped_term` at 2:00: choice D keeps only 3x^2.
- `wrong_operation` at 0:00 and 1:40: Ace's ruler adds a constant jump (a straight-line extension) where the quadratic's jumps keep growing; choice A.

## Visuals
- 0:00 Quadratic table card. Ace lines up a ruler along the last two points (2, 6) and (3, 17) and draws the line out to x = 6, landing at 50; he looks satisfied.
- 0:15 Desmos: + menu opening, "table" highlighted, an empty table with headers x_1 and y_1.
- 0:35 Linear table entered, four points on screen (window x from 0 to 16, y from 0 to 50), the fitted line through all four, parameter box m = 3, b = 5, r^2 = 1.
- 1:05 Quadratic table entered (window x from -1 to 7, y from -5 to 95), fitted parabola through all four points, parameter box a = 3, b = -4, c = 2, R^2 = 1.
- 1:40 The parabola extended to (6, 86) with a dot; Ace's ruler line ending at (6, 50) shown in gray, well below. Ace looks at the gap and lowers the ruler.
- 2:00 Difference ladder: 2, 1, 6, 17, 34, 57, 86 with first differences -1, 5, 11, 17, 23, 29 and second differences 6.
- 2:35 Recap card with three lines: y_1 ~ m x_1 + b, y_1 ~ a x_1^2 + b x_1 + c, y_1 ~ a b^{x_1}.

## Desmos segment
1. Click the + at the top left of the expression list and choose table. Students see a table with headers x_1 and y_1.
2. Enter x_1: 0, 1, 2, 3 and y_1: 2, 1, 6, 17 (press Enter to move down a row). Four points appear on the graph.
3. On a new line type: `y_1~ax_1^2+bx_1+c`. Keystrokes: y, underscore, 1, right arrow, tilde, a, x, underscore, 1, right arrow, caret, 2, right arrow, +b, x, underscore, 1, right arrow, +c.
   Students see a parabola through all four points and, below the line, a = 2, b = -3, c = 1 and R^2 = 1.
4. New line: `3(6)^2-4(6)+2`. Students see = 86.
5. For the linear demo the line is `y_1~mx_1+b` (shows m = 3, b = 5, r^2 = 1). For an exponential the line is `y_1~ab^{x_1}` (type b, caret, x, underscore, 1).

## Practice prompt
| x | 0 | 1 | 2 | 3 |
| f(x) | 5 | 15 | 45 | 135 |
The table shows four values of the exponential function f. What is the value of f(5)?
A) 405
B) 675
C) 1,215
D) 3,645

Answer: C) 1,215. In Desmos, y_1 ~ a b^{x_1} gives a = 5 and b = 3, so f(x) = 5(3)^x and f(5) = 5(243) = 1,215. By hand: each step multiplies by 3, so 135, 405, 1,215. A) 405 is f(4). B) 675 multiplies 135 by 5 (the starting value) instead of by 3. D) 3,645 is f(6).

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
