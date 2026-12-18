---
video_id: ACT-MATH-U05-S05-EXP-01
title: Normal distributions
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can use the 68-95-99.7 rule on either side of the mean, compute and read a z-score, and describe how the standard deviation changes the shape of a normal curve.

## Concepts
- A normal distribution is a symmetric, bell-shaped curve centered at the mean. Half the data lie on each side of the mean.
- The standard deviation (SD) measures spread: the typical distance of a value from the mean.
- 68-95-99.7 rule: about 68% of the data fall within 1 SD of the mean, about 95% within 2 SD, and about 99.7% within 3 SD.
- One side of the mean gets half of each band: 34%, 47.5%, 49.85%.
- z-score: z = (x - mean) / SD, the number of SDs a value is from the mean. Positive is above, negative is below. z-scores compare values from different groups.
- A bigger SD makes the curve wider and flatter; a smaller SD makes it taller and narrower. The total area is always 100%.

## Prerequisites
BOTH-MATH-U08-S01 (mean, median and mode). Video: BOTH-MATH-U08-S01-EXP-01.

## Outline
- 0:00 Hook: a bell curve with the middle band shaded. "68% here. How much on the right half?"
- 0:20 The normal curve: symmetric, centered at the mean, SD as the step size.
- 0:50 The 68-95-99.7 rule and the one-side halves.
- 1:30 Worked example 1 (easy): plant heights.
- 2:15 z-scores: how many SDs from the mean.
- 2:45 Worked example 2 (test level): rice bags in the two tails.
- 3:50 Spread: bigger SD, wider and flatter.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A normal distribution is shaped like a bell: highest in the middle at the mean, falling off the same way on both sides. Because it is symmetric, the mean and the median are at the same place, and 50% of the data are on each side.
- The SD is the step size. Mark the mean, then step one SD to each side, then two, then three.
- 68-95-99.7 rule: within 1 SD of the mean on both sides together, about 68%. Within 2 SD, about 95%. Within 3 SD, about 99.7%.
- Each band runs on both sides of the mean. One side gets half: from the mean to 1 SD above is about 34%, to 2 SD above about 47.5%, to 3 SD above about 49.85%.
- Tails: outside 1 SD is 100% - 68% = 32%, split into 16% on each side. Outside 2 SD is 5%, so 2.5% on each side.
- z-score: subtract the mean, then divide by the SD. z = 1 means one SD above the mean; z = -2 means two SDs below. A z-score tells you where a value sits in its own group, so you can compare values from groups with different means and SDs.
- Spread: the total area under any normal curve is 100%. A bigger SD spreads that area out, so the curve is wider and flatter. A smaller SD squeezes it, so the curve is taller and narrower.
- Don't count on a formula sheet (check act.org for your test). If a question gives you a formula, use the one it gives.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). These questions use "about", because the 68-95-99.7 numbers are rounded.

## Worked examples
### Worked example 1 (easy)
On screen: The heights of a type of plant are normally distributed with a mean of 30 centimeters and a standard deviation of 4 centimeters. About what percent of the plants are between 22 and 38 centimeters tall?
A. 34%
B. 47.5%
C. 68%
D. 95%
- 22 is 30 - 8 = 2 SDs below the mean. 38 is 30 + 8 = 2 SDs above.
- Within 2 SDs on both sides: about 95%.
- Answer: D (95%).
- A: 34% is the share from the mean to 1 SD on one side only. B: 47.5% is half of the 95% band, from the mean to just one of the ends (30 to 38, or 22 to 30). C: 68% is the 1 SD band; it treats the 8 cm distance as one SD instead of two.

### Worked example 2 (test level)
On screen: The weights of bags of rice filled by a machine are normally distributed with a mean of 2.00 kilograms and a standard deviation of 0.05 kilogram. About what percent of the bags weigh less than 1.90 kilograms or more than 2.05 kilograms?
A. 2.5%
B. 18.5%
C. 37%
D. 81.5%
- z-scores: 1.90 gives (1.90 - 2.00) / 0.05 = -2. 2.05 gives (2.05 - 2.00) / 0.05 = 1.
- Below z = -2: outside the 95% band is 5%, and one side is 2.5%.
- Above z = 1: outside the 68% band is 32%, and one side is 16%.
- Add the two tails: 2.5% + 16% = 18.5%.
- Answer: B (18.5%).
- A: 2.5% is only the light bags; it leaves out the heavy ones. C: 37% is 5% + 32%; it uses both tails of each band when the question asks about only one side of each. D: 81.5% is 47.5% + 34%, the bags between 1.90 and 2.05 kilograms, which is the opposite of what was asked.

## Traps to call out
- `one_sided_band` at 0:50 and 2:45: choice C in worked example 2 uses the whole outside of each band when only one side of the mean was asked about.
- `wrong_quantity` at 2:45: choice D in worked example 2 gives the middle of the curve instead of the two tails.

## Visuals
- 0:00 Blueprint grid background. A bell curve with the band from 1 SD below to 1 SD above the mean shaded and labeled "68%". The right half of the band flashes with a "?".
- 0:20 A bell curve over a horizontal axis with tick marks labeled -3 SD, -2 SD, -1 SD, mean, +1 SD, +2 SD, +3 SD. A dashed vertical line at the mean with "50%" on each side.
- 0:50 Three nested shaded bands labeled 68%, 95% and 99.7%. Then the right half of each band labeled 34%, 47.5% and 49.85%, and the tails labeled 16% (beyond 1 SD) and 2.5% (beyond 2 SD) on each side.
- 1:30 Worked example 1 card with choices A to D. A bell curve with the axis labeled 18, 22, 26, 30, 34, 38, 42 (mean 30, SD 4) and the region from 22 to 38 shaded: "about 95%". D highlighted. Ace measures the two 8 cm gaps with a ruler, nonverbal.
- 2:15 Formula card: "z = (x - mean) / SD", with a number line showing z = -2 and z = 1 as dots.
- 2:45 Worked example 2 card. A bell curve with the axis labeled 1.85, 1.90, 1.95, 2.00, 2.05, 2.10, 2.15 (mean 2.00, SD 0.05). The left tail below 1.90 is shaded and labeled "2.5%"; the right tail above 2.05 is shaded and labeled "16%". "2.5% + 16% = 18.5%". B highlighted.
- 3:50 Two bell curves on the same axis, both centered at 100: one with SD 5 (tall and narrow) and one with SD 15 (short and wide). Label: "same area, 100%".
- 4:10 Card: "On the ACT: 4 choices. Count SDs from the mean, then use halves for one side."
- 4:30 Recap card: "68-95-99.7 is both sides. One side: half. z = (x - mean) / SD." Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
On a test with normally distributed scores and a standard deviation of 5 points, a score of 66 has a z-score of 1.2. What is the mean score on the test?
Answer: 60. A z-score of 1.2 means 66 is 1.2 SDs above the mean: 1.2 x 5 = 6 points above. So the mean is 66 - 6 = 60. Check: (66 - 60) / 5 = 1.2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
