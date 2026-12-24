---
video_id: BOTH-MATH-U00-S05-EXP-01
title: Regressions from tables
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S05]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can choose the right model for a table (linear, quadratic or exponential), fit it in Desmos with a tilde, and use the parameters to answer the question.

## Concepts
Pick the model before you fit: equal jumps mean linear, equal ratios mean exponential, equal second differences mean quadratic.
Desmos will fit any model to any data, so a wrong model still gives official looking numbers.
Make a table from the + menu; the columns are x_1 and y_1.
Type the model with a tilde (~), which means "fit this": y_1 ~ mx_1 + b, y_1 ~ ax_1^2 + bx_1 + c, y_1 ~ ab^(x_1).
A fit statistic (r^2 or R^2) of 1 means the curve passes through every point, so the parameters are exact.
Then use the model: substitute the new input into the equation with the parameters.

## Prerequisites
BOTH-MATH-U00-S10 (video BOTH-MATH-U00-S10-EXP-01); BOTH-MATH-U08-S04 (helpful).

## Outline
- 0:00 Hook: worked example 2's table on screen; Ace fits a line and gets 38.3
- 0:20 Concept: check the shape first (jumps, ratios, second differences)
- 0:50 Worked example 1 (easy): a linear table, fit y_1 ~ mx_1 + b, predict at x = 15
- 1:50 Concept: r^2 below 1 on a table that should be exact means the wrong model
- 2:10 Worked example 2 (test level): an exponential table, fit y_1 ~ ab^(x_1), find f(5)
- 3:25 Recap and practice prompt

## Script notes
- A regression finds the parameters (the numbers like m and b) that make a model fit the data as closely as possible. The tilde tells Desmos to do this.
- Equal jumps: the y-values go up or down by the same amount for each equal step in x. That is a line. Equal ratios: each y-value is the same multiple of the one before. That is exponential. Equal second differences: the jumps themselves change by the same amount each time. That is quadratic.
- When x steps are not equal (like 2, 4, 7, 9), compare jump in y per unit of x, not jump per row.
- r^2 is the fit statistic for a line; R^2 is the one Desmos shows for other models. A value of exactly 1 means a perfect fit. If a question says the table comes from an exact function and the fit statistic is not 1, change the model.
- To type x_1, type x, an underscore, then 1, and press the right arrow to leave the subscript.
- After fitting, write the model with its parameters and evaluate it, or type the new input into the fitted equation on a new line.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
| x | 2 | 4 | 7 | 9 |
| y | 1 | 7 | 16 | 22 |
The table shows four points on a line. What is the value of y when x = 15?
A) 40
B) 45
C) 58
D) 50

Steps:
1. Make a table and enter x_1: 2, 4, 7, 9 and y_1: 1, 7, 16, 22.
2. Line 2: y_1~mx_1+b. Desmos shows m = 3, b = -5, r^2 = 1.
3. The line is y = 3x - 5. At x = 15: 3(15) - 5 = 40.
4. By hand: slope (7 - 1)/(4 - 2) = 3; 1 = 3(2) + b gives b = -5. Check another point: 3(9) - 5 = 22.

Answer: A) 40.

Why the wrong choices are wrong:
- B) 45: 3(15), dropping the intercept -5.
- C) 58: treats the jump of 6 between the first two rows as the change for each 1 unit of x: 22 + 6(15 - 9) = 58. But those rows are 2 units of x apart.
- D) 50: flips the sign of the intercept: 3(15) + 5.

### Worked example 2 (test level)
On screen:
| x | 0 | 1 | 2 | 3 |
| f(x) | 8 | 12 | 18 | 27 |
The table shows four values of the exponential function f. What is the value of f(5)?
A) 38.3
B) 40.5
C) 60.75
D) 45

Steps:
1. Check the shape: jumps are 4, 6, 9 (not equal); ratios are 12/8 = 18/12 = 27/18 = 1.5 (equal). Exponential.
2. Enter the table and type y_1~ab^(x_1). Desmos shows a = 8, b = 1.5, R^2 = 1.
3. f(x) = 8(1.5)^x, so f(5) = 8(1.5)^5 = 8(7.59375) = 60.75.
4. By hand: keep multiplying by 1.5: 27 x 1.5 = 40.5 at x = 4, and 40.5 x 1.5 = 60.75 at x = 5.

Answer: C) 60.75.

Why the wrong choices are wrong:
- A) 38.3: the prediction from a linear fit. y_1~mx_1+b gives y = 6.3x + 6.8 with r^2 about 0.97, and 6.3(5) + 6.8 = 38.3. The wrong model still gives a number.
- B) 40.5: f(4), one step short.
- D) 45: keeps adding the last jump of 9: 27 + 9 + 9.

## Traps to call out
- `wrong_table_value` at 0:50: choice C in worked example 1 uses the jump between rows (6 per row) as the change per unit of x, when the rows are 2 units of x apart.
- `substitution_error` at 0:50: choice D in worked example 1 substitutes the intercept with the wrong sign, 3(15) + 5.
- In words (no code), at 0:00 and 2:10: fitting the wrong model. Choice A in worked example 2 is the linear fit's prediction for exponential data.

## Visuals
- Blueprint grid background; Desmos expression list with a table on the left, graph on the right.
- 0:00 The table for worked example 2. Ace (official rig) fits a line, reads 38.3 and nods, nonverbal.
- 0:20 Shape card with three rows: "equal jumps: linear", "equal ratios: exponential", "equal second differences: quadratic". Arrows over the worked example 2 table show "+4, +6, +9" in red and "x1.5, x1.5, x1.5" in green. Ace frowns at his line.
- 0:50 Four points, window x from 0 to 16, y from -6 to 42. The fitted line passes through all four; the parameter box reads m = 3, b = -5, r^2 = 1. A dashed guide at x = 15 meets the line at 40.
- 1:50 Card: "Exact table, fit statistic not 1? Wrong model."
- 2:10 Same four points with two fits: the line misses the points slightly (r^2 about 0.97), the exponential curve passes through every point (R^2 = 1). Window x from 0 to 6, y from 0 to 70. A dashed guide at x = 5 meets the curve at 60.75.
- 3:25 Recap card: "Shape first. Then ~. Then use the model." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Click + at the top of the expression list and choose table. Enter x_1: 2, 4, 7, 9 and y_1: 1, 7, 16, 22.
2. Next line: `y_1~mx_1+b` (type x, underscore, 1, right arrow for each subscript). Students see m = 3, b = -5, r^2 = 1.
3. New table with x_1: 0, 1, 2, 3 and y_1: 8, 12, 18, 27. Next line: `y_1~ab^(x_1)`. Students see a = 8, b = 1.5, R^2 = 1.
4. For contrast, add `y_1~mx_1+b` under the second table: m = 6.3, b = 6.8, r^2 about 0.97.

## Practice prompt
| x | 0 | 1 | 2 | 3 |
| y | 3 | 2 | 3 | 6 |
The table shows four values of a quadratic function. What is the value of y when x = 6?
A) 27
B) 8
C) 3
D) 15

Answer: A) 27. Second differences: the jumps are -1, 1, 3, which change by 2 each time, so the data are quadratic. Fit y_1 ~ ax_1^2 + bx_1 + c: a = 1, b = -2, c = 3, R^2 = 1. At x = 6: 36 - 12 + 3 = 27. B) 8 is the linear fit's prediction (y = x + 2). C) 3 is the table's value at x = 0, the constant term. D) 15 keeps adding the last jump of 3 instead of letting the jumps grow.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
