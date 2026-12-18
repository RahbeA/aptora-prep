---
video_id: ACT-MATH-U05-S04-WALK-01
title: Expected value: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can turn a prize-and-fee situation into a table of net values and probabilities and find the expected net gain.

## Concepts
- Make a table of outcomes and their probabilities.
- A missing probability is 1 minus the others.
- Write losses and costs as negatives: net value = prize - cost.
- Multiply across each row, then add.
- Check that the probabilities add to 1.

## Prerequisites
ACT-MATH-U05-S04-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: list the outcomes: first prize, second prize, no prize. Fill in the missing probability: 1 - 0.02 - 0.10 = 0.88.
- 0:40 Step 2: net values: 200 - 10 = 190, 50 - 10 = 40, 0 - 10 = -10.
- 1:00 Step 3: multiply across: 3.8, 4.0, -8.8.
- 1:20 Step 4: add: 3.8 + 4.0 - 8.8 = -1.0.
- 1:35 Check: 0.02 + 0.10 + 0.88 = 1, and the shortcut 4 + 5 - 10 = -1.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Every entrant pays the $10 fee, winner or not. So the fee comes out of every row of the table.
- The question gives two probabilities. The third outcome, no prize, gets whatever is left: 1 - 0.02 - 0.10 = 0.88.
- Net values: first prize 200 - 10 = 190, second prize 50 - 10 = 40, no prize 0 - 10 = -10. The negative sign matters: most entrants lose $10.
- Multiply across: 190(0.02) = 3.8, 40(0.10) = 4.0, -10(0.88) = -8.8.
- Add: 3.8 + 4.0 - 8.8 = -1.0. On average, each entry loses $1.
- Shortcut check: the expected prize is 200(0.02) + 50(0.10) = 4 + 5 = 9, and 9 - 10 = -1.
- On the ACT: 4 choices. The table takes 20 seconds and makes each wrong choice easy to spot.

## Worked examples
### The problem
On screen: It costs $10 to enter a contest. An entrant has a 0.02 probability of winning the $200 first prize and a 0.10 probability of winning the $50 second prize. Otherwise the entrant wins nothing, and no entrant wins more than one prize. What is the expected net gain for one entry?
A. -$1.00
B. $9.00
C. $16.60
D. $73.33
- Missing probability: 1 - 0.02 - 0.10 = 0.88.
- Net values: 190, 40, -10.
- Products: 190(0.02) = 3.8, 40(0.10) = 4.0, -10(0.88) = -8.8.
- Sum: 3.8 + 4.0 - 8.8 = -1.0.
- Check: 9 - 10 = -1.
- Answer: A (-$1.00).
- B: $9.00 is the expected prize, 4 + 5; it never takes out the $10 fee. C: $16.60 is 3.8 + 4.0 + 8.8; it writes the $10 loss as a gain of $10. D: $73.33 is (190 + 40 - 10) / 3, rounded; it averages the three net values as if each outcome were equally likely.

## Traps to call out
- `partial_step` at 1:50: choice B stops at the expected prize.
- `sign_error` at 1:50: choice C turns the -10 into +10.
- `unweighted_mean` at 1:50: choice D averages the net values without weighting them.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A ticket labeled "Entry $10" and two ribbons labeled "$200" and "$50".
- 0:15 A table builds with columns "outcome", "probability", "net value", "product". Rows: "first prize | 0.02", "second prize | 0.10", "no prize | ?". The "?" becomes "1 - 0.02 - 0.10 = 0.88".
- 0:40 The net value column fills: 190, 40, -10 (the -10 in red). Ace stamps "-10" on the no-prize row, nonverbal.
- 1:00 The product column fills: 3.8, 4.0, -8.8.
- 1:20 Total under the product column: "-1.0". Choice A highlighted.
- 1:35 Check line: "0.02 + 0.10 + 0.88 = 1" and "9 - 10 = -1" with green checks.
- 1:50 Red labels: B "forgot the fee", C "loss written as a gain", D "not weighted".
- 2:30 Card: "On the ACT: 4 choices. Table first."
- 2:45 Recap: "Table, net values, multiply across, add, check the probabilities." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A spinner lands on red with probability 0.5, on blue with probability 0.3, and on green the rest of the time. Red wins $4, blue wins $1, and green loses $5. What is the expected value of one spin?
Answer: $1.30. Green: 1 - 0.5 - 0.3 = 0.2. Expected value: 4(0.5) + 1(0.3) + (-5)(0.2) = 2 + 0.3 - 1 = 1.3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
