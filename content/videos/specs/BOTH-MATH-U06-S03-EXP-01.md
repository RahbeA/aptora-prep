---
video_id: BOTH-MATH-U06-S03-EXP-01
title: Linear vs exponential models
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can tell a linear model from an exponential one in words, tables and equations, and compare the two over time.

## Concepts
- Linear model: changes by the same amount each step (constant difference). y = mx + b.
- Exponential model: changes by the same factor each step (constant ratio). y = a(b)^x.
- Word clues: "increases by $2,000 each year" is linear; "increases by 4% each year" is exponential.
- Table test: subtract neighbors (equal differences means linear) or divide neighbors (equal ratios means exponential).
- An increasing exponential model eventually passes any increasing linear model, but it may start out behind.

## Prerequisites
BOTH-MATH-U06-S02-EXP-01. Course prerequisite: BOTH-MATH-U02-S05 (slope and intercept in context).

## Outline
- 0:00 Hook: "$2,000 raise a year or a 4% raise a year. Which pays more in 10 years?" Ace points at 4%.
- 0:20 Constant difference vs constant ratio, with two short tables.
- 1:10 Word clues: "by an amount" vs "by a percent".
- 1:40 Worked example 1 (easy): classify a table.
- 2:20 Worked example 2 (test level): the two raise plans.
- 4:00 The long run: exponential always catches up eventually.
- 4:20 On the ACT / On the SAT.
- 4:35 Recap and practice prompt.

## Script notes
- Difference means subtract. Ratio means divide. Check both on a table and see which one stays the same.
- 4% of $40,000 is $1,600 in the first year, less than $2,000. Each year the 4% is taken of a larger salary, so the raise grows, but in 10 years it has not caught up yet.
- Exact: 40,000(1.04)^10 = 40,000(1.4802442849...) = 59,209.77. Plan A: 40,000 + 2,000(10) = 60,000. Difference 790.23.
- Long run: at year 20, plan B is 40,000(1.04)^20 = 87,644.92 and plan A is 80,000. So the answer depends on the time asked about. Always compute at the time in the question.
- On the ACT: 4 choices. On the SAT: model comparison questions can show a table or a graph; Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: The table shows values of y for several values of x.
| x | 0 | 1 | 2 | 3 |
| y | 5 | 10 | 20 | 40 |
Which statement describes the relationship between x and y?
A. Linear, and y increases by 5 for each increase of 1 in x.
B. Linear, and y increases by 10 for each increase of 1 in x.
C. Exponential, and y doubles for each increase of 1 in x.
D. Exponential, and y triples for each increase of 1 in x.
- Differences: 5, 10, 20. Not constant, so not linear.
- Ratios: 10/5 = 2, 20/10 = 2, 40/20 = 2. Constant ratio 2, so exponential and doubling.
- Answer: C.
- A: 5 is only the first difference. B: 10 is only the second difference. D: the ratio is 2, not 3.

### Worked example 2 (test level)
On screen: Two job offers each start at a salary of $40,000. Under plan A, the salary increases by $2,000 each year. Under plan B, the salary increases by 4% each year. Which statement is true about the salaries 10 years after the start?
A. Plan A pays more, by about $790.
B. Plan B pays more, by about $790.
C. Plan A pays more, by about $4,000.
D. The two plans pay the same amount.
- Plan A (linear): 40,000 + 2,000(10) = 60,000.
- Plan B (exponential): 40,000(1.04)^10 = 59,209.77.
- 60,000 - 59,209.77 = 790.23.
- Answer: A.
- B: right gap, wrong winner; assumes the percent plan always wins.
- C: treats plan B as linear, adding $1,600 a year: 40,000 + 16,000 = 56,000.
- D: assumes 4% of $40,000 each year and $2,000 each year end up equal; they do not.

## Traps to call out
- `linear_vs_exponential` at 3:30: choice C adds 4% of the starting salary each year.
- `wrong_feature` at 1:40: choices A and B read one difference instead of checking the pattern.

## Visuals
- 0:00 Blueprint grid. Two money stacks labeled "+$2,000/yr" and "+4%/yr". Ace points at the 4% stack.
- 0:20 Two tables side by side: linear (3, 7, 11, 15 with "+4" arrows) and exponential (3, 6, 12, 24 with "x2" arrows).
- 1:10 Callout: "by an amount: linear | by a percent: exponential".
- 1:40 WE1 table with difference arrows in red and ratio arrows in green.
- 2:20 WE2 card. Graph: y = 40000 + 2000x (blue) and y = 40000(1.04)^x (orange), x from 0 to 25, y from 30,000 to 110,000. A vertical dashed line at x = 10 with points (10, 60,000) and (10, 59,209.77).
- 3:30 Red labels on B, C, D. Ace looks at the dashed line, then at his 4% stack, and slides it slightly behind.
- 4:00 The same graph zooms out; the curves cross between x = 11 and x = 12; labeled point (20, 87,644.92) on the orange curve.
- 4:35 Recap: "Same amount: linear. Same percent: exponential. Compute at the time asked." Practice card.

## Desmos segment
- Type `y=40000+2000x` and `y=40000(1.04)^x`.
- Click each curve at x = 10: (10, 60000) and (10, 59209.771).
- Tap the intersection to the right of 0: the curves cross between x = 11 and x = 12, so plan B pays more only from year 12 on.

## Practice prompt
Which situation is best modeled by an exponential function?
A. A tank loses 3 gallons of water each hour.
B. A phone plan costs $20 a month plus $5 for each gigabyte used.
C. A candle gets 0.5 centimeter shorter each hour.
D. A town's population increases by 2% each year.
Answer: D. A 2% increase each year multiplies by 1.02 each year, a constant ratio. A, B and C each change by a fixed amount per unit, which is linear.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
