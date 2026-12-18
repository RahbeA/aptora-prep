---
video_id: BOTH-MATH-U08-S02-EXP-01
title: Spread: range, standard deviation and outliers
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a range and an IQR, compare standard deviations by eye, test a value with the 1.5 x IQR outlier rule, and say how an outlier or a change to every value affects the center and the spread.

## Concepts
- Spread measures how far apart the values are. Center (mean, median) and spread are separate questions.
- Range = maximum - minimum. One extreme value controls it.
- Interquartile range: IQR = Q3 - Q1, the width of the middle half of the data.
- Standard deviation (SD) is the typical distance of the values from the mean. Values bunched near the mean give a small SD; values far out on both sides give a large one. All values equal gives SD 0.
- Two data sets can share a mean and a range and still have different standard deviations.
- Outlier rule: a value below Q1 - 1.5 x IQR or above Q3 + 1.5 x IQR is an outlier. The fences are built from the quartiles, not the median.
- An outlier pulls the mean, range and SD strongly; the median and IQR barely move.
- Adding the same number to every value moves the center but not the spread. Multiplying every value by a positive number multiplies the center and the spread by it.

## Prerequisites
BOTH-MATH-U08-S01-EXP-01.

## Outline
- 0:00 Hook: two rows of dots with the same mean and the same range. "Same middle, same ends. Same spread?"
- 0:20 Range and IQR, with a quick number line.
- 0:50 Standard deviation as typical distance from the mean, by eye.
- 1:30 Worked example 1 (easy): comparing two standard deviations.
- 2:20 The outlier rule, built in three steps.
- 2:50 Worked example 2 (test level): is 62 an outlier?
- 3:50 What outliers and changes to every value do to center and spread.
- 4:20 On the ACT / On the SAT.
- 4:35 Recap and practice prompt.

## Script notes
- Center answers "what is a typical value?" Spread answers "how far apart are the values?" A question about one says nothing about the other.
- Range is the distance from the smallest value to the largest. It is quick, but one unusual value decides it.
- Quartiles split the sorted data into four parts with about a quarter of the values in each. Q1 is the middle of the lower half, Q3 the middle of the upper half, and the IQR, Q3 - Q1, is the width of the middle half.
- Standard deviation is a measure of the typical distance of the values from the mean. The tests almost never ask you to calculate it. They ask you to compare: which set's values sit farther from its mean?
- In worked example 1, both sets have mean 30 and range 40. Set X has six of its seven values 20 away from the mean; Set Y has five of its seven values within 2 of the mean. So Set X has the larger SD.
- The outlier rule has three parts, and each is a place to slip: (1) IQR = Q3 - Q1, (2) multiply by 1.5, (3) subtract from Q1 and add to Q3. Never build the fences from the median.
- Outlier effects: removing a very high value lowers the mean; removing a very low value raises it. The median shifts at most a little either way.
- Changing every value: add 5 to every value and the whole set slides right; the gaps stay the same, so the range, IQR and SD stay the same. Multiply every value by 2 and every gap doubles, so the spread doubles.
- On the ACT: 4 choices per Math question. On the SAT: questions often compare standard deviations from two displays without numbers, and some are student-produced responses. Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: Set X: 10, 10, 10, 30, 50, 50, 50. Set Y: 10, 28, 30, 30, 30, 32, 50. Both sets have a mean of 30 and a range of 40. Which statement about their standard deviations is true?
A. The two sets have the same standard deviation, because they have the same mean.
B. The two sets have the same standard deviation, because they have the same range.
C. Set Y has the larger standard deviation.
D. Set X has the larger standard deviation.
- Check the claim: Set X sums to 210 and Set Y sums to 210, so both means are 210 / 7 = 30. Both ranges are 50 - 10 = 40.
- Distances from 30 in Set X: 20, 20, 20, 0, 20, 20, 20. Six of the seven values are 20 away.
- Distances from 30 in Set Y: 20, 2, 0, 0, 0, 2, 20. Most values are within 2.
- Set X's values are typically much farther from the mean, so its SD is larger.
- Answer: D (Set X has the larger standard deviation).
- A: the mean is the center; it says nothing about spread. B: the range only looks at the two end values. C: Set Y's values are bunched near the mean, which is a small SD.

### Worked example 2 (test level)
On screen: A data set has first quartile Q1 = 34, median 40 and third quartile Q3 = 46. Its largest value is 62. Using the rule that an outlier is more than 1.5 times the interquartile range below Q1 or above Q3, which statement is true?
A. 62 is an outlier, because it is greater than 46 + 12 = 58.
B. 62 is an outlier, because it is more than 18 above the median.
C. 62 is an outlier, because it is greater than 34 + 18 = 52.
D. 62 is not an outlier, because the upper fence is 46 + 18 = 64.
- IQR: 46 - 34 = 12.
- 1.5 x IQR: 1.5 x 12 = 18.
- Upper fence: Q3 + 18 = 46 + 18 = 64. Lower fence: Q1 - 18 = 34 - 18 = 16.
- 62 is less than 64, so it is not an outlier.
- Answer: D (62 is not an outlier).
- A: adds one IQR instead of 1.5 IQR. B: builds the fence from the median, 40 + 18 = 58. C: adds 1.5 IQR to Q1 instead of Q3.

## Traps to call out
- `spread_misjudged` at 1:30: choices A and B in worked example 1 judge the SD by the mean or by the range.
- `outlier_rule` at 2:50: choices A, B and C in worked example 2 each drop one part of the rule.
- `outlier_effect` at 3:50: shown on the number line, removing a low outlier raises the mean.
- `transform_spread` at 3:50: adding a constant to every value does not change the SD.

## Visuals
- 0:00 Blueprint grid background. Two dot plots on number lines from 0 to 60, one above the other. Set X: three dots at 10, one at 30, three at 50. Set Y: one dot at 10, one at 28, three at 30, one at 32, one at 50. A dashed vertical line at the mean, 30, through both. Ace looks from one to the other and shrugs, nonverbal.
- 0:20 Number line card: "range = max - min" and "IQR = Q3 - Q1" with brackets.
- 0:50 The same two dot plots with a short arrow from each dot to the mean line: long arrows in Set X, mostly tiny ones in Set Y. Text: "SD = typical distance from the mean".
- 1:30 Worked example 1 card with choices A to D; D highlighted.
- 2:20 Three-step card: "1. IQR = Q3 - Q1. 2. x 1.5. 3. Q1 minus it, Q3 plus it."
- 2:50 Worked example 2 card. A box plot sketch with Q1 34, median 40, Q3 46 on a number line from 10 to 70, fences drawn as dashed lines at 16 and 64, and a dot at 62 just inside the right fence. D highlighted.
- 3:50 Two quick animations. First: the data 2, 20, 21, 22, 23 on a number line; the 2 is removed, the mean marker jumps right from 17.6 to 21.5 and the median marker moves from 21 to 21.5. Second: every dot slides 5 to the right; a ruler shows the gaps unchanged, with the caption "center + 5, spread the same".
- 4:20 Two-column card: "On the ACT: 4 choices" | "On the SAT: compare spreads by eye; Desmos for all of Math".
- 4:35 Recap card: "Range: ends. IQR: middle half. SD: typical distance from the mean. Fences: quartiles plus or minus 1.5 IQR." Practice prompt card.

## Desmos segment
None.

## Practice prompt
The data set 6, 9, 11, 12, 14, 50 has one very large value. If 50 is removed, by how much does the mean decrease? (Enter your answer.)
Answer: 6.6. Before: the sum is 102, so the mean is 102 / 6 = 17. After: the sum is 52, so the mean is 52 / 5 = 10.4. The mean drops by 17 - 10.4 = 6.6. For contrast, the median only drops from (11 + 12) / 2 = 11.5 to 11.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
