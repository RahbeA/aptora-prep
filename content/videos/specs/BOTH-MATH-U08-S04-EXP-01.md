---
video_id: BOTH-MATH-U08-S04-EXP-01
title: Scatterplots and lines of best fit
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can describe the direction and strength of an association in a scatterplot, interpret the slope and intercept of a line of best fit in context, make a prediction, and compute a residual with the right sign.

## Concepts
- A scatterplot shows pairs of values (x, y) as points.
- Direction: if y tends to rise as x rises, the association is positive; if y tends to fall, it is negative; no trend means no association.
- Strength: points close to a line mean a strong association; a loose cloud means a weak one. Direction and strength are separate readings.
- A line of best fit y = mx + b runs through the middle of the cloud and is used to predict y from x.
- Slope m: the predicted change in y for each increase of 1 unit in x, in the problem's units.
- Intercept b: the predicted y when x = 0 (it may not make sense if x = 0 is far from the data).
- Residual = actual y - predicted y. Points above the line have positive residuals; points below have negative ones.
- An association is not a cause, and predictions far outside the data's x values are unreliable.

## Prerequisites
BOTH-MATH-U02-S01-EXP-01.

## Outline
- 0:00 Hook: a scatterplot of 8 points sloping down. "Strong or weak? Positive or negative?"
- 0:20 Direction and strength, with three small example plots.
- 1:00 The line of best fit and what slope and intercept mean in words.
- 1:40 Worked example 1 (easy): interpreting a slope with its units.
- 2:40 Residuals: actual minus predicted.
- 3:00 Worked example 2 (test level): the residual of one day.
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- Read the direction first: left to right, do the points go up (positive) or down (negative)?
- Then the strength: how tightly do the points hug a line? Tight is strong, loose is weak. A tight downhill pattern is a strong negative association, not a weak one.
- The hook's points are (1, 18), (2, 16), (3, 15), (4, 12), (5, 11), (6, 9), (7, 7), (8, 6): each step right, y drops by 1 to 3 and the points stay near a line. Strong negative.
- A line of best fit is a model. Its slope is a rate: say it as a sentence, "for each additional (1 unit of x), the predicted (y) changes by (m units of y)". Its intercept is a starting value: "when x is 0, the predicted (y) is b".
- Watch the units of x. If x is in hundreds of feet, "1 unit of x" is 100 feet, not 1 foot.
- A residual measures how far a real point is from the line: actual minus predicted. Above the line, the model guessed too low, so the residual is positive. Below the line, it guessed too high, so the residual is negative.
- On the ACT: 4 choices per Math question. On the SAT: slope and intercept interpretation questions are common, and Desmos can fit a line to a table (see BOTH-MATH-U08-S04-DESMOS-01).

## Worked examples
### Worked example 1 (easy)
On screen: For 20 hikers on different trails, a line of best fit models the time t, in minutes, to finish a trail by the trail's elevation gain g, in hundreds of feet: t = 12g + 35. Which is the best interpretation of the number 12 in this model?
A. For each additional 100 feet of elevation gain, the predicted time increases by 12 minutes.
B. A trail with no elevation gain is predicted to take 12 minutes.
C. For each additional foot of elevation gain, the predicted time increases by 12 minutes.
D. For each additional minute of hiking, the predicted elevation gain increases by 1,200 feet.
- 12 multiplies g, so it is the slope: the change in predicted t for each increase of 1 in g.
- g is in hundreds of feet, so an increase of 1 in g is 100 more feet.
- The slope sentence: for each additional 100 feet of gain, the predicted time goes up 12 minutes.
- Answer: A (12 more minutes per additional 100 feet).
- B: that describes the intercept, and the intercept is 35, not 12. C: misses the units; g counts hundreds of feet. D: swaps the roles of the variables; the model predicts time from gain.

### Worked example 2 (test level)
On screen: For 12 days, a coffee shop recorded the day's high temperature x, in degrees Fahrenheit, and the number y of hot drinks it sold. A line of best fit is y = -3.5x + 410. On one of the days, the high temperature was 70 degrees and the shop sold 150 hot drinks. What is the residual for that day?
A. -15
B. 15
C. 150
D. 165
- Predicted y at x = 70: -3.5(70) + 410 = -245 + 410 = 165.
- Residual = actual - predicted = 150 - 165 = -15.
- Sense check: the shop sold fewer drinks than the model predicted, so the point is below the line and the residual is negative.
- Answer: A (-15).
- B: subtracts in the wrong order, predicted minus actual. C: the actual number of drinks. D: the predicted number of drinks.

## Traps to call out
- `misread_association` at 0:20: calling the hook's tight downhill pattern weak, or positive.
- `misread_slope` at 1:40: choices B, C and D in worked example 1 attach the slope to the wrong quantity or the wrong unit.
- `residual_error` at 3:00: choice B in worked example 2 subtracts predicted minus actual.

## Visuals
- 0:00 Blueprint grid background. A scatterplot with x from 0 to 9 and y from 0 to 20, points (1, 18), (2, 16), (3, 15), (4, 12), (5, 11), (6, 9), (7, 7), (8, 6). Ace traces the downhill trend with a finger, nonverbal.
- 0:20 Three mini plots labeled "strong positive" (points tight along an uphill line), "weak negative" (a loose downhill cloud) and "no association" (a round cloud). The hook plot gets the label "strong negative".
- 1:00 Text card: "slope: change in y per 1 unit of x" and "intercept: y when x = 0", with the units in a different color.
- 1:40 Worked example 1 card with choices A to D. A scatterplot sketch with g from 0 to 10 (hundreds of feet) and t from 0 to 180 minutes, the line t = 12g + 35 drawn through the cloud, and a slope triangle "run 1 (100 ft), rise 12 min". A highlighted.
- 2:40 A line with one point above it (arrow up labeled "+") and one below it (arrow down labeled "-"), and the card "residual = actual - predicted".
- 3:00 Worked example 2 card. The line y = -3.5x + 410 on axes x from 40 to 100 and y from 0 to 300, with a point at (70, 150) and the line's height 165 above it; a vertical segment between them labeled "-15". A highlighted.
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: interpret slope and intercept; Desmos can fit lines".
- 4:30 Recap card: "Direction, then strength. Slope: per 1 unit of x. Intercept: at x = 0. Residual: actual minus predicted." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Using the hiking model t = 12g + 35, where g is the elevation gain in hundreds of feet, what is the predicted time, in minutes, for a trail with 850 feet of elevation gain? (Enter your answer.)
Answer: 137. 850 feet is 8.5 hundred feet, so g = 8.5. t = 12(8.5) + 35 = 102 + 35 = 137. Using g = 850 would give 10,235 minutes, a sign that the units were missed.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
