---
video_id: ACT-MATH-U06-S01-WALK-01
title: Multi-step word problems: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U06
skill_ids: [ACT-MATH-U06-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can chain area, coverage and cost in one problem, carrying units through each step to reach a dollar answer.

## Concepts
- Area of a rectangle: length x width, in square units.
- Coverage: square meters / (square meters per bag) = bags.
- Cost: bags x (dollars per bag) = dollars.
- Keep exact values until the last step.

## Prerequisites
ACT-MATH-U06-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once; target boxed: "? dollars".
- 0:15 Step 1: area, 120 x 80 = 9,600 square meters.
- 0:40 Step 2: bags, 9,600 / 50 = 192 bags.
- 1:00 Step 3: cost, 192 x $14 = $2,688. Units: dollars.
- 1:20 Check with an estimate.
- 1:35 Why each wrong choice is wrong.
- 2:25 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Read the last sentence first: the question asks for a cost, so the answer is in dollars.
- The chain: field size to area, area to bags, bags to dollars.
- Area: 120 m x 80 m = 9,600 square meters. Meters times meters gives square meters.
- Bags: each bag covers 50 square meters. 9,600 square meters / 50 square meters per bag = 192 bags. The square meters cancel, leaving bags. It comes out whole, so there is no rounding to do.
- Cost: 192 bags x $14 per bag = $2,688. Bags cancel, leaving dollars, which matches the target.
- Estimate: about 200 bags at about $14 is about $2,800, close to $2,688. Use the estimate to check, not as the answer.
- On the ACT: 4 choices. The calculator handles 192 x 14; the plan is what earns the point.

## Worked examples
### The problem
On screen: A rectangular field is 120 meters long and 80 meters wide. One bag of grass seed covers 50 square meters, and each bag costs $14. What is the cost of enough seed to cover the whole field?
A. $2,688
B. 192
C. $134,400
D. $2,800
- Area: 120 x 80 = 9,600 square meters.
- Bags: 9,600 / 50 = 192 bags.
- Cost: 192 x $14 = $2,688.
- Check: 192 x 14 = 192 x 10 + 192 x 4 = 1,920 + 768 = 2,688.
- Answer: A ($2,688).
- B: 192 is the number of bags, a halfway number with the wrong units. C: $134,400 is 9,600 x $14, which skips the bags step and pays $14 for every square meter. D: $2,800 rounds 192 bags to 200 before multiplying; rounding early changes the answer.

## Traps to call out
- `partial_step` at 1:35: choice B stops at the bags, and choice C skips the bags step. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- None from traps.csv at 1:35: choice D rounds in the middle of the chain instead of keeping the exact value.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A top view of a rectangular field labeled "120 m" and "80 m". The last sentence gets a box: "? dollars".
- 0:15 The field fills with a light grid; label "9,600 square meters".
- 0:40 The field is split into small squares labeled "50 square meters = 1 bag", with a counter running to "192 bags".
- 1:00 "192 bags x $14 per bag = $2,688" with "bags" crossed out. Choice A highlighted. Ace drags seed bags onto the field, nonverbal.
- 1:20 Estimate bubble: "about 200 x 14 = about 2,800".
- 1:35 Red labels: B "bags, not dollars", C "skipped the bags", D "rounded too early".
- 2:25 Card: "On the ACT: 4 choices | Calculator for the arithmetic, you for the plan".
- 2:45 Recap: "Area, then bags, then dollars. Units cancel along the chain." Practice prompt card.

## Desmos segment
- Type `120*80*14/50`: Desmos shows = 2688, a one-line check of the whole chain. (Nothing is typed after the 50, so the value is right however Desmos groups the fraction.)

## Practice prompt
A rectangular patio is 18 feet long and 12 feet wide. One gallon of sealant covers 40 square feet, sealant is sold only in whole gallons, and each gallon costs $23. What is the least cost to seal the whole patio, in dollars?
Answer: 138. Area: 18 x 12 = 216 square feet. Gallons: 216 / 40 = 5.4, so buy 6 whole gallons (5 would cover only 200 square feet). Cost: 6 x $23 = $138.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
