---
video_id: BOTH-MATH-U06-S02-EXP-01
title: Exponential growth and decay
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read and write exponential models of the form y = a(b)^t, tell growth from decay, convert between the growth or decay factor b and the percent rate, and evaluate the model.

## Concepts
- Exponential model: y = a(b)^t. a is the starting amount (the value when t = 0). b is the factor the amount is multiplied by each time period.
- Growth: b > 1. Percent rate r = b - 1. b = 1.03 means grow 3% per period.
- Decay: 0 < b < 1. Percent rate r = 1 - b. b = 0.85 means lose 15% per period (85% remains).
- From words to model: "grows r%" gives b = 1 + r; "loses r%" gives b = 1 - r (r as a decimal).
- Doubling or halving: y = a(2)^(t/k) or a(0.5)^(t/k), where k is the doubling time or half-life.

## Prerequisites
Course prerequisites: BOTH-MATH-U04-S04 (exponent rules), BOTH-MATH-U07-S05 (percent change).

## Outline
- 0:00 Hook: "Lose 15% a year for 3 years. Is that 45% gone?" Ace nods yes.
- 0:20 The form y = a(b)^t, each letter labeled.
- 1:00 Growth vs decay: b > 1 or 0 < b < 1, and the rate rule r = b - 1 or 1 - b.
- 1:40 Worked example 1 (easy): reading 1.03.
- 2:20 Worked example 2 (test level): car value after 3 years.
- 3:50 Doubling time and half-life form, one line.
- 4:20 On the ACT / On the SAT.
- 4:35 Recap and practice prompt.

## Script notes
- Each period, the amount is multiplied by b. That is why the exponent is the number of periods.
- Percent rate vs factor: the factor is what you multiply by. The rate is the change. Growth of 3% multiplies by 1.03; losing 15% multiplies by 0.85.
- Hook answer: losing 15% three times is not 45%. Each loss is 15% of a smaller amount, so the total loss is 1 - 0.85^3 = 1 - 0.614125 = 0.385875, about 38.6%.
- Half-life form: if a quantity halves every k units of time, y = a(0.5)^(t/k). t/k counts how many halvings have happened.
- On the ACT: 4 choices. On the SAT: a growth question may be student-produced response; Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: The population of a town is modeled by P(t) = 12,000(1.03)^t, where t is the number of years since 2020. Which statement best describes 1.03 in this model?
A. The population increases by 3% each year.
B. The population increases by 103% each year.
C. The population increases by 1.03 people each year.
D. The population increases by 30% each year.
- b = 1.03 > 1, so this is growth. Rate r = 1.03 - 1 = 0.03 = 3%.
- Answer: A.
- B: 103% is the factor written as a percent; growing by 103% would more than double the town each year. C: the model multiplies, it does not add people. D: 0.03 is 3%, not 30%.

### Worked example 2 (test level)
On screen: A car is bought for $24,000. Its value decreases by 15% each year. What is the value of the car 3 years after it is bought?
A. $13,200
B. $14,739
C. $20,400
D. $36,501
- Decay, so b = 1 - 0.15 = 0.85. a = 24,000. Model: V(t) = 24,000(0.85)^t.
- 0.85^2 = 0.7225. 0.85^3 = 0.614125.
- V(3) = 24,000(0.614125) = 14,739.
- Answer: B ($14,739).
- A: subtracts 15% of $24,000 ($3,600) three times: 24,000 - 10,800 = 13,200. That is linear, not exponential.
- C: one year only: 24,000(0.85) = 20,400.
- D: uses growth, 24,000(1.15)^3 = 24,000(1.520875) = 36,501.

## Traps to call out
- `factor_vs_rate` at 1:40: choice B reads the factor 1.03 as the rate.
- `linear_vs_exponential` at 2:20: choice A takes 15% of the original every year.

## Visuals
- 0:00 Blueprint grid. A car icon with a price tag "$24,000" and three "-15%" stickers. Ace nods at a red "45% gone?" bubble.
- 0:20 "y = a(b)^t" with labels: a "start", b "multiply by this each period", t "number of periods".
- 1:00 Two-column card: "Growth: b > 1, r = b - 1" | "Decay: 0 < b < 1, r = 1 - b". Two curves: y = 100(1.5)^x rising and y = 100(0.5)^x falling, x from 0 to 5, y from 0 to 800.
- 1:40 WE1 card; "1.03 - 1 = 0.03 = 3%" highlighted.
- 2:20 WE2 card. A table: year 0: 24,000; year 1: 20,400; year 2: 17,340; year 3: 14,739. Each row arrow labeled "x 0.85".
- 3:20 Wrong-choice labels: A "linear", C "1 year", D "grew instead".
- 3:50 "Halves every k: a(0.5)^(t/k)".
- 4:20 Two-column test card. Ace shrugs at his earlier "45%" bubble, which pops.
- 4:35 Recap: "Factor multiplies. Rate is the change. Growth 1 + r, decay 1 - r." Practice card.

## Desmos segment
- Type `V(t)=24000(0.85)^t`. A falling curve appears.
- Type `V(3)`. Desmos shows = 14739.

## Practice prompt
A culture starts with 400 bacteria, and the number of bacteria doubles every 5 hours. How many bacteria are in the culture after 20 hours? (Student-produced response.)
Answer: 6400. Model: 400(2)^(t/5). t/5 = 20/5 = 4 doublings. 400(2^4) = 400(16) = 6400.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
