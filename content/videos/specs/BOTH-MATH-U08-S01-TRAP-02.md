---
video_id: BOTH-MATH-U08-S01-TRAP-02
title: Trap: Averaging averages
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S01]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student finds the mean of two combined groups by adding their totals and dividing by the total count, instead of averaging the two group means.

## Concepts
A group's total is its mean times its count.
The combined mean is (total of group 1 + total of group 2) / (count of group 1 + count of group 2).
Averaging the two means only works when the groups are the same size.
The combined mean always lands closer to the mean of the bigger group.

## Prerequisites
BOTH-MATH-U08-S01-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace adds 24 and 40, halves it, and picks B
- 0:25 Reveal: a seesaw with 30 customers on one side and 10 on the other does not balance in the middle
- 0:45 Why: averaging the means treats 10 customers as if they counted as much as 30
- 1:00 The fix, worked in full: totals first
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- A mean hides a total. 30 customers who spent a mean of $24 spent $720 in all. 10 customers who spent a mean of $40 spent $400 in all.
- All 40 customers together spent $1,120, so the combined mean is 1,120 / 40 = $28.
- Ace's $32 is the halfway point between $24 and $40. That would be right only if there were the same number of customers each day.
- Sense check: three out of every four customers came on Monday, so the combined mean must sit much closer to Monday's $24 than to Tuesday's $40. $28 does; $32 does not.
- The fix in one sentence: turn each mean into a total, add the totals, then divide by everyone.

## Worked examples
### Worked example 1 (test level)
On screen:
On Monday, 30 customers at a shop spent a mean of $24 each. On Tuesday, 10 customers spent a mean of $40 each. What is the mean amount spent per customer for all 40 customers?
A) $28
B) $32
C) $36
D) $40

Steps:
1. Monday total: 30 x 24 = 720.
2. Tuesday total: 10 x 40 = 400.
3. Combined total: 720 + 400 = 1,120.
4. Combined count: 30 + 10 = 40.
5. Combined mean: 1,120 / 40 = 28.
6. Check: 28 is between 24 and 40, and closer to 24, the bigger group's mean.

Answer: A) $28.

Why the wrong choices are wrong:
- B) $32: (24 + 40) / 2, averaging the two means as if the days had equal numbers of customers.
- C) $36: swaps the group sizes, (10 x 24 + 30 x 40) / 40 = 1,440 / 40.
- D) $40: Tuesday's mean alone.

## Traps to call out
- `unweighted_mean` at 0:12 and 0:45: Ace averages $24 and $40 without weighting by 30 and 10 customers (choice B).

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace writes "(24 + 40) / 2 = 32" on a whiteboard and taps B.
- 0:25 A seesaw on a number line from 20 to 44: a stack of 30 small figures at 24 and 10 figures at 40. The pivot placed at 32 tips hard toward 24. Ace tilts his head.
- 0:45 Two boxes: "30 customers" and "10 customers", the first drawn three times as big.
- 1:00 Three lines of work: "30 x 24 = 720", "10 x 40 = 400", "1,120 / 40 = 28". The pivot slides to 28 and the seesaw balances. Choice A highlighted.
- 1:30 Fix card: "Means to totals. Add the totals. Divide by everyone."

## Desmos segment
None.

## Practice prompt
A company has 18 part-time workers who work a mean of 20 hours a week and 27 full-time workers who work a mean of 40 hours a week. What is the mean number of hours worked per week by all 45 workers?
A) 28
B) 30
C) 32
D) 40

Answer: C) 32. Totals: 18 x 20 = 360 and 27 x 40 = 1,080. Combined: 1,440 / 45 = 32. A swaps the group sizes ((27 x 20 + 18 x 40) / 45 = 1,260 / 45). B averages the two means. D is the full-time mean alone.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
