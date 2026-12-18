---
video_id: ACT-MATH-U05-S05-WALK-01
title: Normal distributions: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the percent of a normal distribution between two values that sit different numbers of standard deviations from the mean, by splitting the region at the mean.

## Concepts
- Turn each end value into a number of SDs from the mean.
- Split the region at the mean into a left piece and a right piece.
- Each piece is one side of a band, so it gets half of that band: half of 68% is 34%, half of 95% is 47.5%.
- Add the pieces.

## Prerequisites
ACT-MATH-U05-S05-EXP-01.

## Outline
- 0:00 The question on screen, read once: battery life, mean 20 hours, SD 2 hours.
- 0:15 Step 1: count SDs. 18 is 1 SD below. 24 is 2 SDs above.
- 0:40 Step 2: split at the mean, 20.
- 0:55 Step 3: 18 to 20 is one side of the 68% band: 34%.
- 1:15 Step 4: 20 to 24 is one side of the 95% band: 47.5%.
- 1:30 Step 5: add: 34% + 47.5% = 81.5%.
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- The region from 18 to 24 is lopsided: it reaches 1 SD to the left of the mean and 2 SDs to the right. No single band of the 68-95-99.7 rule fits it.
- So cut it at the mean. The left piece, 18 to 20, is one side of the 68% band. One side is half: 34%.
- The right piece, 20 to 24, is one side of the 95% band: 47.5%.
- Add the two pieces: 34% + 47.5% = 81.5%.
- Using the whole 68% for the left piece would give 68% + 47.5% = 115.5%, more than all the batteries. That is the sign you used a whole band for one side.
- On the ACT: 4 choices. Each wrong choice here is one piece of the region instead of the whole thing.

## Worked examples
### The problem
On screen: The battery life of a type of phone is normally distributed with a mean of 20 hours and a standard deviation of 2 hours. About what percent of these phones have a battery life between 18 and 24 hours?
A. 95%
B. 34%
C. 47.5%
D. 81.5%
- 18 = 20 - 2, so 1 SD below the mean. 24 = 20 + 4, so 2 SDs above.
- 18 to 20: half of 68% = 34%.
- 20 to 24: half of 95% = 47.5%.
- Total: 34% + 47.5% = 81.5%.
- Answer: D (81.5%).
- A: 95% uses the whole 2-SD band for 18 to 24, but only the upper side reaches 2 SDs; the lower side stops at 1 SD. B: 34% is only the piece from 18 to 20. C: 47.5% is only the piece from 20 to 24.

## Traps to call out
- `one_sided_band` at 0:55: choice A uses the whole 95% band, though only the side above the mean reaches 2 SDs.
- `wrong_quantity` at 1:45: choices A, B and C each give one piece of the region, not the whole region from 18 to 24.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A phone with a battery icon.
- 0:15 A bell curve over an axis with tick marks 14, 16, 18, 20, 22, 24, 26 (mean 20, SD 2). Labels under the ticks: -3, -2, -1, 0, +1, +2, +3 SDs. Brackets mark 18 as "1 SD below" and 24 as "2 SDs above".
- 0:40 The region from 18 to 24 is shaded, and a dashed vertical line at 20 cuts it into a left piece and a right piece. Ace slices along the dashed line with a ruler, nonverbal.
- 0:55 The left piece (18 to 20) labeled "half of 68% = 34%".
- 1:15 The right piece (20 to 24) labeled "half of 95% = 47.5%".
- 1:30 "34% + 47.5% = 81.5%". Choice D highlighted.
- 1:45 Red labels on the curve: a bracket over the whole 16 to 24 band labeled "A: 95%", the left piece labeled "B: 34%", the right piece labeled "C: 47.5%".
- 2:30 Card: "On the ACT: 4 choices. Lopsided region? Cut at the mean."
- 2:45 Recap: "Count SDs, cut at the mean, half of each band, add." Practice prompt card.

## Desmos segment
None.

## Practice prompt
The delivery times for packages from a warehouse are normally distributed with a mean of 3 days and a standard deviation of 0.5 day. About what percent of packages take between 2.5 and 4.5 days?
Answer: 83.85%. 2.5 is 1 SD below the mean, so 2.5 to 3 is half of 68%: 34%. 4.5 is 3 SDs above the mean, so 3 to 4.5 is half of 99.7%: 49.85%. Total: 34% + 49.85% = 83.85%, or about 84%.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
