---
video_id: BOTH-MATH-U08-S04-DESMOS-01
title: Scatterplots and lines of best fit, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S04, BOTH-MATH-U00-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can enter scatterplot data in a Desmos table, fit a line of best fit with y_1 ~ m x_1 + b, read the slope and intercept, and use the model to make a prediction.

## Concepts
A Desmos table with columns x_1 and y_1 plots the data as a scatterplot.
Typing y_1 ~ m x_1 + b tells Desmos to find the line of best fit; it shows m, b and r^2 below the line.
The fitted line is a model: a prediction is the model's y-value at the given x, not an average of nearby data points.
r^2 near 1 means the points lie close to the line (a strong linear association).
By hand, the line of best fit passes through the point (mean of x, mean of y), which gives a quick check.

## Prerequisites
BOTH-MATH-U00-S05 (video BOTH-MATH-U00-S05-DESMOS-01). BOTH-MATH-U08-S04 (video BOTH-MATH-U08-S04-EXP-01).

## Outline
- 0:00 Hook: the data table on screen; Ace eyeballs a line with a ruler and hesitates
- 0:15 Idea: let Desmos draw the line of best fit
- 0:30 Keystrokes: open a table, enter 6 points
- 1:00 Type the regression line; read m = 3, b = 2 and r^2
- 1:25 Predict at x = 2.5: 3(2.5) + 2 = 9.5
- 1:50 By-hand check through the mean point, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- The question says "based on a linear model", so the form to fit is a line: y_1 ~ m x_1 + b.
- Desmos picks the m and b that make the line fit the points best. Here it gives m = 3 and b = 2, so the model is y = 3x + 2: each extra hour of practice goes with about 3 more free throws made.
- r^2 measures how closely the points follow the line. Here it is about 0.975, close to 1, so the association is strong and positive.
- The prediction is the model's value at x = 2.5: 3(2.5) + 2 = 9.5. It is not the average of the two nearest data points, (2, 7) and (3, 11), which would give 9.
- By-hand check: a least-squares line of best fit always passes through (mean of x, mean of y). The x-values 1 to 6 have mean 3.5; the y-values add to 75, so their mean is 12.5. And 3(3.5) + 2 = 12.5. The slope between the first and last points, (21 - 6) / (6 - 1) = 3, also matches here.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld, so know the by-hand check too.
- Confirm while recording: that Desmos shows r^2 = 0.9752 (rounded) for this table, and that the parameters m and b can be used on a later line (for example, typing m*2.5+b). If m and b can't be reused, type 3(2.5)+2 instead.

## Worked examples
### Worked example 1 (test level)
On screen:
Six players recorded the number of hours x they practiced free throws in a week and the number y of free throws they made out of 25 at the end of the week:
| x | 1 | 2 | 3 | 4 | 5 | 6 |
| y | 6 | 7 | 11 | 14 | 16 | 21 |
Based on a linear model fit to the data, how many free throws would a player who practiced 2.5 hours be predicted to make?
A) 7.5
B) 9
C) 9.5
D) 12.5

Steps in Desmos:
1. Open a table and enter x_1: 1, 2, 3, 4, 5, 6 and y_1: 6, 7, 11, 14, 16, 21.
2. On a new line type y_1 ~ m x_1 + b. Desmos shows m = 3 and b = 2.
3. On a new line type 3(2.5) + 2. Desmos shows 9.5.

Answer: C) 9.5.

By-hand check: mean of x = 21 / 6 = 3.5 and mean of y = 75 / 6 = 12.5. The line y = 3x + 2 passes through (3.5, 12.5), since 3(3.5) + 2 = 12.5. At x = 2.5: 7.5 + 2 = 9.5.

Why the wrong choices are wrong:
- A) 7.5: 3(2.5) without the intercept, b = 2.
- B) 9: averages the two nearby data points, (7 + 11) / 2, instead of using the model.
- D) 12.5: the mean of the y-values, the prediction at x = 3.5, not 2.5.

## Traps to call out
- `misread_slope` at 1:25: choice A drops the intercept and uses only the slope term.
- `claim_beyond_display` at 1:50: choice B treats the scatterplot's nearby points as the model's prediction.

## Visuals
- 0:00 Data table card with choices A to D. Ace holds a ruler over a sketch of the six points, tilts it back and forth, and frowns.
- 0:30 Desmos screen, keystrokes shown in a key-press ticker at the bottom. The table fills in row by row; six points appear (window x from 0 to 7, y from 0 to 25).
- 1:00 The regression line appears through the cloud; below it the parameter box reads m = 3, b = 2 and r^2 near 0.975.
- 1:25 A vertical dashed line at x = 2.5 meeting the fitted line at height 9.5; label "(2.5, 9.5)". A small gray label at 9 between the data points (2, 7) and (3, 11): "average of neighbors, not the model". Ace sets the ruler down.
- 1:50 By-hand panel: "mean x = 3.5, mean y = 12.5", a dot at (3.5, 12.5) sitting on the line, then "3(2.5) + 2 = 9.5".
- 2:35 Recap card: "Table in. y_1 ~ m x_1 + b. Read m and b. Plug in x."

## Desmos segment
1. Click the + at the top left of the expression list and choose table. Students see a table with headers x_1 and y_1.
2. Enter x_1: 1, 2, 3, 4, 5, 6 and y_1: 6, 7, 11, 14, 16, 21 (press Enter to move down a row). Six points appear. Zoom out or use the zoom-fit button if they are off screen.
3. On a new line type: `y_1~mx_1+b`. Keystrokes: y, underscore, 1, right arrow, tilde, m, x, underscore, 1, right arrow, +b. Students see a line through the points and, below the line, m = 3, b = 2 and r^2 (about 0.975).
4. New line: `3(2.5)+2`. Students see = 9.5.
5. Optional check of the mean point: type `mean([6,7,11,14,16,21])`; Desmos shows 12.5. Then `3(3.5)+2` also shows 12.5.

## Practice prompt
| x | 10 | 20 | 30 | 40 | 50 |
| y | 27 | 20 | 18 | 16 | 9 |
Based on a linear model fit to the data in the table, what is the predicted value of y when x = 35? (Enter your answer.)

Answer: 16. In Desmos, y_1 ~ m x_1 + b gives m = -0.4 and b = 30, so the model is y = -0.4x + 30, and -0.4(35) + 30 = -14 + 30 = 16. By-hand check: mean of x = 30 and mean of y = 90 / 5 = 18, and -0.4(30) + 30 = 18, so the line passes through the mean point.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
