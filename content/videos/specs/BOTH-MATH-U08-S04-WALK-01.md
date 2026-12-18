---
video_id: BOTH-MATH-U08-S04-WALK-01
title: Scatterplots and lines of best fit: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write the equation of a line of best fit from two points on the line and say what its slope and intercept mean in context.

## Concepts
- Two points on the line give its slope: (change in y) / (change in x), subtracting in the same order on top and bottom.
- The intercept comes from putting one point into y = mx + b and solving for b.
- The slope is a rate (cm per week); the intercept is the predicted starting value (at week 0).
- A point on the line is not the intercept unless its x-coordinate is 0.

## Prerequisites
BOTH-MATH-U08-S04-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: slope from the two points, 48 / 8 = 6.
- 0:45 Step 2: intercept, 31 = 6(2) + b, so b = 19.
- 1:05 Step 3: the model, y = 6x + 19, and what 6 and 19 mean.
- 1:20 Check: the second point, 6(10) + 19 = 79.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- The line passes through (2, 31) and (10, 79). Slope = (79 - 31) / (10 - 2) = 48 / 8 = 6. Keep the same order on top and bottom: second point minus first point in both.
- To find b, put either point into y = 6x + b. With (2, 31): 31 = 12 + b, so b = 19.
- In context: the plants are predicted to grow 6 cm per week, and the model's predicted height at week 0 is 19 cm.
- 31 is a height at week 2, not at week 0. Using it as b is a common slip.
- Check with the other point: 6(10) + 19 = 60 + 19 = 79. It matches.
- On the ACT: 4 choices. On the SAT: the same setup often asks for the slope or intercept alone, or asks which statement interprets one of them.

## Worked examples
### The problem
On screen: A scientist measured the heights of a group of plants over several weeks. A line of best fit for the height y, in centimeters, x weeks after the study began passes through the points (2, 31) and (10, 79). Which equation represents this line of best fit?
A. y = 6x + 19
B. y = 6x + 31
C. y = 19x + 6
D. y = -6x + 43
- Slope: (79 - 31) / (10 - 2) = 48 / 8 = 6.
- Intercept: 31 = 6(2) + b, so b = 31 - 12 = 19.
- Line: y = 6x + 19.
- Check: at x = 10, 6(10) + 19 = 79.
- Answer: A (y = 6x + 19).
- B: uses 31, the height at week 2, as the intercept. C: swaps the slope and the intercept. D: subtracts in mixed order, (31 - 79) / (10 - 2) = -6, then solves for b with that slope; it doesn't pass through (10, 79), since -6(10) + 43 = -17.

## Traps to call out
- `misread_slope` at 1:40: choice B reads a point's y-value as the intercept, and choice C swaps slope and intercept.
- None from traps.csv for choice D: a sign slip from subtracting the coordinates in a different order on top and bottom.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A scatterplot with x from 0 to 12 weeks and y from 0 to 100 cm, a loose uphill cloud of points, and a line through it with two marked points at (2, 31) and (10, 79).
- 0:15 A slope triangle between the marked points: "run 8", "rise 48", "48 / 8 = 6".
- 0:45 The line extended back to the y-axis, where a dot appears at (0, 19): "31 = 12 + b, b = 19".
- 1:05 Model card "y = 6x + 19" with labels: 6 "cm per week", 19 "cm at week 0". Choice A highlighted. Ace measures the plant with a ruler, nonverbal.
- 1:20 Check line: "6(10) + 19 = 79" with a green check.
- 1:40 Red labels: B "31 is at week 2", C "swapped", D "wrong order, wrong sign".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may ask for slope or intercept alone".
- 2:45 Recap: "Slope from two points. b from one point. Say both in context." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Using the model y = 6x + 19, what is the predicted height, in centimeters, of a plant 7 weeks after the study began? (Enter your answer.)
Answer: 61. y = 6(7) + 19 = 42 + 19 = 61. Week 7 is between the two weeks used to build the line (2 and 10), so this is not a stretch far outside the data.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
