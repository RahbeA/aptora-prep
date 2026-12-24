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
- 0:00 Hook: worked example 2's table on screen; Ace fits a line and gets 106.25
- 0:20 Concept: check the shape first (jumps, ratios, second differences)
- 0:50 Worked example 1 (easy): a burning candle's table, fit y_1 ~ mx_1 + b, find when the height reaches 0
- 1:50 Concept: r^2 below 1 on a table that should be exact means the wrong model
- 2:10 Worked example 2 (test level): an exponential table with x going up by 2, fit y_1 ~ ab^(x_1), find f(3) between the rows
- 3:25 Recap and practice prompt

## Script notes
- A regression finds the parameters (the numbers like m and b) that make a model fit the data as closely as possible. The tilde tells Desmos to do this.
- Equal jumps: the y-values go up or down by the same amount for each equal step in x. That is a line. Equal ratios: each y-value is the same multiple of the one before. That is exponential. Equal second differences: the jumps themselves change by the same amount each time. That is quadratic.
- When x steps are not 1 (like 0, 2, 5, 8, or 0, 2, 4, 6), compare the change in y per unit of x, not the change per row. Desmos does this for you: its b is the growth for each 1 unit of x.
- r^2 is the fit statistic for a line; R^2 is the one Desmos shows for other models. A value of exactly 1 means a perfect fit. If a question says the table comes from an exact function and the fit statistic is not 1, change the model.
- To type x_1, type x, an underscore, then 1, and press the right arrow to leave the subscript.
- After fitting, write the model with its parameters and evaluate it, or type the new input into the fitted equation on a new line.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
| t (hours) | 0 | 2 | 5 | 8 |
| h (centimeters) | 30 | 26 | 20 | 14 |
The table shows the height h of a burning candle t hours after it was lit. The height decreases linearly. According to the linear model, how many hours after it was lit will the candle's height reach 0 centimeters?
A) 15
B) 30
C) 7.5
D) -2

Steps:
1. Make a table and enter x_1: 0, 2, 5, 8 and y_1: 30, 26, 20, 14.
2. Line 2: y_1~mx_1+b. Desmos shows m = -2, b = 30, r^2 = 1.
3. The model is h = 30 - 2t. Set it to 0: 30 - 2t = 0, so t = 15. (Or graph y = 30 - 2x and click its x-intercept: (15, 0).)
4. By hand: the height drops 4 centimeters in the first 2 hours, so 2 centimeters per hour. Check another row: 30 - 2(8) = 14.

Answer: A) 15.

Why the wrong choices are wrong:
- B) 30: the starting height, the y-intercept b, not a time.
- C) 7.5: treats the drop of 4 between the first two rows as the drop per hour: 30/4 = 7.5. But those rows are 2 hours apart.
- D) -2: the slope m, the change in height per hour.

### Worked example 2 (test level)
On screen:
| x | 0 | 2 | 4 | 6 |
| f(x) | 5 | 20 | 80 | 320 |
The table shows four values of the exponential function f. What is the value of f(3)?
A) 106.25
B) 80
C) 40
D) 320

Steps:
1. Check the shape: the jumps are 15, 60, 240 (not equal); the ratios are 20/5 = 80/20 = 320/80 = 4 (equal). Exponential.
2. Enter the table and type y_1~ab^(x_1). Desmos shows a = 5, b = 2, R^2 = 1.
3. The ratio is 4 for every 2 units of x, so b = 2 for every 1 unit, because 2 x 2 = 4. The model is f(x) = 5(2)^x.
4. f(3) = 5(2)^3 = 5(8) = 40.
5. By hand: f(2) = 20, and one more unit of x multiplies by 2: 20 x 2 = 40. Then one more gives 80 = f(4), which matches the table.

Answer: C) 40.

Why the wrong choices are wrong:
- A) 106.25: the prediction from a linear fit. y_1~mx_1+b gives y = 50.25x - 44.5 with r^2 about 0.79, and 50.25(3) - 44.5 = 106.25. The wrong model still gives a number.
- B) 80: f(4), the table value just after x = 3.
- D) 320: uses the ratio per row, 4, as the growth per unit of x: 5(4)^3 = 320. That value belongs to x = 6.

## Traps to call out
- `wrong_table_value` at 0:50: choice C in worked example 1 uses the drop between rows (4 per row) as the drop per hour, when the rows are 2 hours apart.
- `wrong_table_value` at 2:10: choice D in worked example 2 uses the ratio between rows (4) as the growth per unit of x, when the rows are 2 units of x apart.
- In words (no code), at 0:00 and 2:10: fitting the wrong model. Choice A in worked example 2 is the linear fit's prediction for exponential data.

## Visuals
- Blueprint grid background; Desmos expression list with a table on the left, graph on the right.
- 0:00 The table for worked example 2. Ace (official rig) fits a line, reads 106.25 and nods, nonverbal.
- 0:20 Shape card with three rows: "equal jumps: linear", "equal ratios: exponential", "equal second differences: quadratic". Arrows over the worked example 2 table show "+15, +60, +240" in red and "x4, x4, x4" in green. Ace frowns at his line.
- 0:50 A candle icon shrinking beside the table. Four points, window x from -1 to 17, y from -4 to 34. The fitted line passes through all four; the parameter box reads m = -2, b = 30, r^2 = 1. The line meets the x-axis at (15, 0), marked with a dot.
- 1:50 Card: "Exact table, fit statistic not 1? Wrong model."
- 2:10 Same four points with two fits: the line misses the points (r^2 about 0.79), the exponential curve passes through every point (R^2 = 1). Window x from -1 to 7, y from -60 to 340. A dashed guide at x = 3 meets the curve at 40. A small card: "x4 every 2 steps = x2 every step."
- 3:25 Recap card: "Shape first. Then ~. Then use the model." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Click + at the top of the expression list and choose table. Enter x_1: 0, 2, 5, 8 and y_1: 30, 26, 20, 14.
2. Next line: `y_1~mx_1+b` (type x, underscore, 1, right arrow for each subscript). Students see m = -2, b = 30, r^2 = 1.
3. New table with x_1: 0, 2, 4, 6 and y_1: 5, 20, 80, 320. Next line: `y_1~ab^(x_1)`. Students see a = 5, b = 2, R^2 = 1.
4. For contrast, add `y_1~mx_1+b` under the second table: m = 50.25, b = -44.5, r^2 about 0.79.

## Practice prompt
| x | 0 | 1 | 2 | 3 | 4 |
| y | 10 | 4 | 0 | -2 | -2 |
The table shows five values of a quadratic function. According to the quadratic model, what is the minimum value of y?
A) -2.25
B) -2
C) 3.5
D) 10

Answer: A) -2.25. The jumps are -6, -4, -2, 0, which change by 2 each time, so the data are quadratic. Fit y_1 ~ ax_1^2 + bx_1 + c: a = 1, b = -7, c = 10, R^2 = 1. The turning point is at x = -b/(2a) = 7/2 = 3.5, and there y = 3.5^2 - 7(3.5) + 10 = 12.25 - 24.5 + 10 = -2.25. Graph it and click the turning point to see (3.5, -2.25). B) -2 is the smallest value in the table, but the turning point falls between x = 3 and x = 4. C) 3.5 is where the minimum happens, not its value. D) 10 is the value at x = 0, the constant term.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
