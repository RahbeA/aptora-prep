---
video_id: BOTH-MATH-U06-S02-WALK-01
title: Exponential growth and decay: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can build a half-life model from words, count the number of halvings, and evaluate it on a test-level question.

## Concepts
- Half-life: the time it takes for a quantity to be cut in half.
- Model: m(d) = a(0.5)^(d/k), where a is the start amount and k is the half-life. d/k is the number of halvings.
- Each halving multiplies by 0.5; it does not subtract a fixed amount.

## Prerequisites
BOTH-MATH-U06-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Plan: write the model, count halvings, evaluate.
- 0:35 Step 1: m(d) = 640(0.5)^(d/12).
- 1:00 Step 2: 60/12 = 5 halvings.
- 1:20 Step 3: 640 to 320 to 160 to 80 to 40 to 20.
- 1:50 Why each wrong choice is wrong.
- 2:30 Desmos check and test note.
- 2:45 Recap and practice prompt.

## Script notes
- "Halved every 12 days" means the factor is 0.5 and one period is 12 days. After d days, the number of periods is d/12.
- 60 days / 12 days per halving = 5 halvings.
- 640(0.5)^5 = 640 / 32 = 20. Show the chain so students see each halving.
- Check: 2^5 = 32 and 32 x 20 = 640.
- Dividing by the number of halvings (640 / 5) is a different operation entirely. Five halvings means dividing by 2 five times.

## Worked examples
### The problem
On screen: A sample of a substance has a mass of 640 grams. The mass of the sample is halved every 12 days. What is the mass, in grams, of the sample after 60 days?
A. 20
B. 40
C. 80
D. 128
- Step 1: m(d) = 640(0.5)^(d/12).
- Step 2: d = 60, so d/12 = 5.
- Step 3: (0.5)^5 = 1/32. 640(1/32) = 20.
- Answer: A (20).
- B: 40 is only 4 halvings (640, 320, 160, 80, 40), stopping at 48 days.
- C: 80 is 3 halvings, from treating the half-life as 20 days.
- D: 128 is 640 / 5, dividing by the number of halvings instead of halving 5 times.

## Traps to call out
- `wrong_operation` at 1:50: choice D divides by 5 instead of multiplying by 0.5 five times.
- `off_by_one` at 1:50: choice B counts one halving too few.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices.
- 0:15 Three-step plan: "model", "count halvings", "evaluate".
- 0:35 "m(d) = 640(0.5)^(d/12)" with labels: 640 "start", 0.5 "halved", d/12 "number of halvings".
- 1:00 A timeline from day 0 to day 60 with tick marks at 12, 24, 36, 48, 60.
- 1:20 Above each tick, the mass: 640, 320, 160, 80, 40, 20. Choice A highlights.
- 1:50 Ace had circled B; he counts ticks on his fingers, reaches 5, and moves his circle to A. Red labels: B "4 halvings", C "3 halvings", D "640 / 5".
- 2:30 Desmos screen (below). Card: "On the ACT: 4 choices | On the SAT: may be enter-your-answer".
- 2:45 Recap: "Halvings = time / half-life. Multiply by 0.5 that many times." Practice card.

## Desmos segment
- Type `m(d)=640(0.5)^(d/12)`. A decay curve appears.
- Type `m(60)`. Desmos shows = 20.

## Practice prompt
A deposit of $2,000 earns 6% interest per year, compounded once a year. Which expression gives the value, in dollars, of the deposit after t years?
A. 2,000(0.06)^t
B. 2,000(1.6)^t
C. 2,000 + 1.06t
D. 2,000(1.06)^t
Answer: D. Growth of 6% gives factor 1 + 0.06 = 1.06, multiplied once per year. A uses the rate as the factor, which would shrink the deposit. B reads 6% as 0.6. C adds instead of multiplying.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
