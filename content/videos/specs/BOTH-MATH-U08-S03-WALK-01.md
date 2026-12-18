---
video_id: BOTH-MATH-U08-S03-WALK-01
title: Data displays: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find which interval of a histogram contains the median by locating the middle position and adding bar heights from the left.

## Concepts
- n = the sum of all the bar heights.
- With n = 50, the median is the mean of the 25th and 26th values in order.
- Add bar heights from the left (a running total) until it reaches the middle position.
- The tallest bar shows the most common interval, not the median.
- A histogram can't give the exact median, but it can tell which interval holds it.

## Prerequisites
BOTH-MATH-U08-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: count everyone, 50 customers.
- 0:35 Step 2: the middle is between the 25th and 26th values.
- 0:55 Step 3: running total from the left: 6, then 24, then 36.
- 1:20 The 25th and 26th values are both in 20 to 30 minutes.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- Each bar's height is how many customers spent a time in that interval. The bars add to 6 + 18 + 12 + 7 + 4 + 3 = 50.
- With 50 values in order, the middle falls between the 25th and 26th values, so the median is their mean.
- Running total from the left: the first bar holds customers 1 to 6; the second bar holds customers 7 to 24; the third bar holds customers 25 to 36.
- Both the 25th and the 26th customers are in the third bar, 20 to 30 minutes, so the median is in that interval.
- You can't say exactly what the median is, because the histogram hides the exact times. But the question only asks which interval.
- On the ACT: 4 choices. On the SAT: histogram questions often ask which interval holds the median, or how many values lie above or below a cutoff.

## Worked examples
### The problem
On screen: A histogram shows the number of minutes 50 customers spent in a store. The intervals include the left endpoint but not the right one. The bars are: 0 to 10 minutes, 6 customers; 10 to 20 minutes, 18 customers; 20 to 30 minutes, 12 customers; 30 to 40 minutes, 7 customers; 40 to 50 minutes, 4 customers; 50 to 60 minutes, 3 customers. Which interval contains the median time?
A. 10 to 20 minutes
B. 20 to 30 minutes
C. 30 to 40 minutes
D. It can't be determined without the exact times.
- n: 6 + 18 + 12 + 7 + 4 + 3 = 50.
- The median is the mean of the 25th and 26th values.
- Running total: 6 after the first bar, 6 + 18 = 24 after the second, 24 + 12 = 36 after the third.
- The 25th and 26th values are past 24 and within 36, so both are in the third bar.
- Answer: B (20 to 30 minutes).
- A: 10 to 20 is the tallest bar, the most common interval, not the middle position. C: 30 to 40 starts at 30, the middle of the axis from 0 to 60, which is not the middle of the data. D: the exact median is hidden, but the interval that contains it can be found from the counts.

## Traps to call out
- `ignored_frequency` at 1:40: choice A reads the tallest bar and choice C the middle of the axis instead of counting through the 50 values.
- `claim_beyond_display` at 1:40: choice D underestimates what the display shows; it does show which interval holds the median.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices and the histogram: x-axis "minutes in store" from 0 to 60 in steps of 10, y-axis "number of customers" from 0 to 20; bar heights 6, 18, 12, 7, 4, 3.
- 0:15 Each bar's height labeled on top; "6 + 18 + 12 + 7 + 4 + 3 = 50".
- 0:35 A row of 50 small person icons in order, with the 25th and 26th outlined.
- 0:55 Running total counter above each bar: 6, 24, 36, 43, 47, 50. The 25th and 26th icons drop into the third bar.
- 1:20 Third bar glows; choice B highlighted. Ace points at the third bar, nonverbal.
- 1:40 Red labels: A "tallest, not middle", C "middle of the axis", D "the counts do tell you".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: interval and cutoff questions".
- 2:45 Recap: "Find n. Find the middle position. Add bars from the left." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Using the same histogram, what percent of the 50 customers spent at least 30 minutes in the store? (Enter your answer.)
Answer: 28. At least 30 minutes covers the last three bars: 7 + 4 + 3 = 14 customers. 14 / 50 = 0.28 = 28%.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
