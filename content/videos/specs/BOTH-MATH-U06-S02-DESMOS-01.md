---
video_id: BOTH-MATH-U06-S02-DESMOS-01
title: Exponential growth and decay, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S02, BOTH-MATH-U00-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can enter a table of exponential data in Desmos, fit y_1 ~ a b^{x_1}, read a and b, and use a horizontal line to find when the model first passes a target value.

## Concepts
- Exponential regression: Desmos finds a and b in y = a(b)^x that best fit the points.
- a is the value at x = 0; b is the factor per step. b = 1.2 means 20% growth per year.
- "First exceeds" with whole years: find where the curve crosses the target line, then round up to the next whole year.

## Prerequisites
BOTH-MATH-U00-S05-DESMOS-01 and BOTH-MATH-U06-S02-EXP-01.

## Outline
- 0:00 The table and question on screen.
- 0:15 Make the table in Desmos.
- 0:40 Type the exponential regression; read a = 500, b = 1.2, R^2 = 1.
- 1:10 Add the line y = 2000; tap the intersection near x = 7.6.
- 1:45 Round up: year 8. Check years 7 and 8.
- 2:15 Why each wrong choice is wrong.
- 2:40 Recap and practice prompt.

## Script notes
- A table is in the + menu. Columns are x_1 and y_1.
- The tilde (~) tells Desmos to fit; an equals sign would not.
- The ratio check by hand: 600/500 = 1.2, 720/600 = 1.2, 864/720 = 1.2. Constant ratio means exponential.
- The curve crosses 2000 at about x = 7.60. At year 7 the population is about 1,792 (still below); at year 8 it is about 2,150. So the first whole year above 2000 is year 8.
- Rounding to the nearest whole number would give 8 here too, but the rule is to round up for "first exceeds," because at 7.6 years the year 7 value is still under.
- Desmos is available for the whole SAT Math section; it is built in for ACT online testers.

## Worked examples
### The problem
On screen: The table shows the population of a colony of birds t years after a study began. The population grows exponentially.
| t | 0 | 1 | 2 | 3 |
| P | 500 | 600 | 720 | 864 |
If the pattern continues, in which year t will the population first be greater than 2,000?
A. 6
B. 7
C. 8
D. 9
- Desmos fit: a = 500, b = 1.2. Model P = 500(1.2)^t.
- Intersection with y = 2000 at t of about 7.60.
- Check: 500(1.2)^7 = 500(3.5831808) = 1,791.59, less than 2,000. 500(1.2)^8 = 500(4.29981696) = 2,149.91, greater than 2,000.
- Answer: C (8).
- A: at t = 6, P = 500(2.985984) = 1,492.99, well under 2,000.
- B: 7 rounds the crossing 7.60 down; the year 7 population is still about 1,792.
- D: 9 is a year after the population already passed 2,000.

## Traps to call out
- `rounded_wrong_way` at 2:15: choice B rounds 7.60 down.
- `linear_vs_exponential` at 2:15: adding 100 a year (the first jump) would not pass 2,000 until year 16, which shows why a line does not fit.

## Visuals
- 0:00 Blueprint grid. Problem card with the table and all four choices.
- 0:15 Desmos screen: table with x_1 = 0, 1, 2, 3 and y_1 = 500, 600, 720, 864. Window x from -1 to 10, y from 0 to 3000.
- 0:40 Regression line; panel shows a = 500, b = 1.2, R^2 = 1. Curve through all four points.
- 1:10 Horizontal line y = 2000; gray intersection point labeled (7.6, 2000).
- 1:45 Two callouts: "t = 7: 1,792" (red, under) and "t = 8: 2,150" (green, over). Choice C highlights.
- 2:15 Ace had circled B, the rounded 7.6. He drags a slider from 7 to 8 and watches the point jump above the line, then moves his circle to C.
- 2:40 Recap: "Table, tilde, target line, round up." Practice card.

## Desmos segment
- Click + then table. Enter x_1: 0, 1, 2, 3. Enter y_1: 500, 600, 720, 864. Four points appear.
- Type `y_1~ab^{x_1}`. Desmos shows a = 500, b = 1.2, R^2 = 1, and draws the curve.
- Type `y=2000`. A horizontal line appears. Tap the crossing point: about (7.6, 2000).
- Type `500(1.2)^7` (shows 1791.59...) and `500(1.2)^8` (shows 2149.91...). The first value over 2000 is at t = 8.

## Practice prompt
In Desmos, graph f(x) = 300(0.8)^x. Find the x-value, to the nearest tenth, where f(x) equals 150. (Student-produced response.)
Answer: 3.1. Type `f(x)=300(0.8)^x` and `y=150`; the intersection is at about x = 3.106. Check: 0.8^x = 0.5, so x = ln 0.5 / ln 0.8 = 3.106..., which rounds to 3.1.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
