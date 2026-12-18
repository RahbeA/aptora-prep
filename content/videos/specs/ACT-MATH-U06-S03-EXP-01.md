---
video_id: ACT-MATH-U06-S03-EXP-01
title: Interpreting, evaluating and improving a model
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U06
skill_ids: [ACT-MATH-U06-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can explain what the numbers in a model mean, compute and read residuals, judge where a model makes sense, and use the pattern in data or residuals to improve a model.

## Concepts
- The rate is the number multiplied by the variable: the change in the output for each 1-unit increase in the input.
- The starting value is the output when the input is 0.
- Residual = actual - predicted. Positive means the model predicted too low; negative means too high.
- A model only works on a sensible domain, the inputs that fit the situation.
- Equal differences in the data point to a linear model; equal ratios point to an exponential model.

## Prerequisites
ACT-MATH-U06-S02-EXP-01.

## Outline
- 0:00 Hook: a taxi meter ticking up, and a model's line drifting away from the data dots. "What do the numbers mean, and is the model right?"
- 0:20 Rate and starting value.
- 0:55 Worked example 1 (easy): what the rate in a taxi model tells you.
- 1:45 Residuals: actual minus predicted, and what the sign means.
- 2:15 Worked example 2 (test level): residuals that grow, and how to fix the model.
- 3:25 Domain: where a model makes sense. Equal ratios mean exponential.
- 4:05 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- In a linear model y = b + mx, m is the rate: each time x goes up by 1, y changes by m. b is the starting value: y when x = 0.
- In an exponential model y = a(r)^x, a is the starting value and r is the multiplier for each 1-unit increase in x.
- The rate times a change in input gives the change in output. Going from 6 miles to 10 miles is 4 more miles, so the fare goes up 4 times the rate per mile. The starting fee does not repeat.
- A residual compares the model with real data: residual = actual - predicted. If the model says 18 and the real value is 18.5, the residual is 18.5 - 18 = 0.5, positive, so the model predicted too low.
- Evaluating: residuals that bounce around 0 mean a good fit. Residuals that grow steadily in one direction mean the model is off in a fixed way. If they grow by the same amount each step, the rate is wrong by that amount.
- Domain: a model only works for inputs that fit the story. A fare model needs miles of 0 or more; a draining tank model stops making sense once the tank is empty.
- Improving: check the pattern in the data. Equal differences (the same amount added each step) fit a linear model. Equal ratios (the same multiplier each step) fit an exponential model.
- On the ACT: 4 choices per Math question. Questions often ask what a number in a model "represents", so say it in words with units.

## Worked examples
### Worked example 1 (easy)
On screen: A taxi fare F, in dollars, for a ride of d miles is modeled by F = 3.50 + 2.25d. According to the model, how much more does a 10-mile ride cost than a 6-mile ride?
A. $9.00
B. $12.50
C. $4.00
D. $26.00
- The rate is 2.25: each extra mile adds $2.25.
- The 10-mile ride is 4 miles longer, so it costs 4 x $2.25 = $9.00 more.
- Check: F(10) = 3.50 + 22.50 = $26.00 and F(6) = 3.50 + 13.50 = $17.00. The difference is $9.00.
- Answer: A ($9.00).
- B: $12.50 adds the $3.50 starting fee to the difference; the fee is paid once on each ride, so it cancels. C: $4.00 is the difference in miles, not dollars. D: $26.00 is the whole fare for the 10-mile ride, not how much more it costs.

### Worked example 2 (test level)
On screen: A model predicts y = 12 + 3x. The measured values are y = 15, 18.5, 22 and 25.5 at x = 1, 2, 3 and 4. Which statement best describes how the model should be changed?
A. The rate in the model is 0.5 too high.
B. The starting value in the model is 0.5 too low.
C. The measured values grow by equal ratios, so an exponential model is needed.
D. The rate in the model is 0.5 too low.
- Predictions: 12 + 3x gives 15, 18, 21 and 24.
- Residuals (actual - predicted): 0, 0.5, 1 and 1.5. They are positive and grow by 0.5 for each step in x.
- The data rise by 3.5 each step (15 to 18.5 to 22 to 25.5), but the model rises by only 3. The rate is 0.5 too low.
- Improved model: rate 3.5, and through (1, 15): b = 15 - 3.5 = 11.5. y = 11.5 + 3.5x gives 15, 18.5, 22, 25.5, residuals all 0.
- Answer: D (the rate is 0.5 too low).
- A: the residuals are positive, so the model predicts too low, not too high. B: changing only the starting value would shift every prediction by the same amount, but these residuals grow. C: the differences are equal (3.5 each), not the ratios (18.5 / 15 is about 1.23, but 22 / 18.5 is about 1.19), so the data are linear.

## Traps to call out
- `wrong_feature` at 0:55 and 2:15: choice B in worked example 1 treats the starting fee as part of the change, and choice B in worked example 2 blames the starting value instead of the rate.
- `residual_error` at 2:15: choice A in worked example 2 gets the residuals' sign backward.
- `wrong_quantity` at 0:55: choices C and D in worked example 1 answer with a different quantity.
- (`wrong_feature`, `residual_error` and `wrong_quantity` are mapped to other skills in traps.csv; their meanings fit exactly.)

## Visuals
- 0:00 Blueprint grid background. A taxi meter showing "$3.50" and then ticking up by "$2.25" per mile. Beside it, a graph with four data dots and a line that falls farther below each dot. Ace looks at the gaps, nonverbal.
- 0:20 Card: "y = b + mx: m = change per 1 unit, b = value at 0". The taxi model with 3.50 labeled "start fee" and 2.25 labeled "per mile".
- 0:55 Worked example 1 card with choices. A number line from 6 to 10 miles with 4 jumps of "+$2.25". Choice A highlighted. Red labels: B "fee counted again", C "miles, not dollars", D "whole fare".
- 1:45 Residual card: "residual = actual - predicted"; a dot above the line labeled "+ means model too low", a dot below labeled "- means model too high".
- 2:15 Worked example 2 card. Graph x from 0 to 5, y from 10 to 28: the four data dots (1, 15), (2, 18.5), (3, 22), (4, 25.5), the model line y = 12 + 3x in orange, and vertical residual segments of 0, 0.5, 1 and 1.5 growing to the right. Then the improved line y = 11.5 + 3.5x in green passing through all four dots. Choice D highlighted. Ace tilts the orange line up until it matches the green, nonverbal.
- 3:25 Domain card: the taxi model drawn only for d of 0 or more, with the part left of 0 dashed and crossed out. Then a table pair: "equal differences: +3.5, +3.5, +3.5: linear" and "equal ratios: x 2, x 2, x 2: exponential".
- 4:05 Card: "On the ACT: 4 choices | Say what each number means, with units".
- 4:30 Recap card: "Rate: per 1 unit. Start: at 0. Residual: actual minus predicted. Pattern decides the model." Practice prompt card.

## Desmos segment
- Type `y=12+3x` and `y=11.5+3.5x`, then the points `(1,15)`, `(2,18.5)`, `(3,22)`, `(4,25.5)` on separate lines. The four points sit on the second line and above the first, by more each step.

## Practice prompt
A water tower holds 50,000 gallons when it is full. While no water is added, the amount left is modeled by G = 50,000 - 1,250h, where h is the number of hours since the tower was full. For which values of h does the model make sense?
Answer: h from 0 to 40, including both. Time starts at h = 0, and the tower is empty when 50,000 - 1,250h = 0, so h = 50,000 / 1,250 = 40. After 40 hours the model would give negative gallons, which cannot happen.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
