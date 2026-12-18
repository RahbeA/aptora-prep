---
video_id: BOTH-MATH-U08-S01-WALK-02
title: Mean, median and mode: worked problem 2
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student finds the median of a data set with an even number of values by sorting it and averaging the two middle values.

## Concepts
- Sort the data before looking for the middle.
- With an even count n, the two middle values are in positions n/2 and n/2 + 1.
- The median is the mean of those two values, and it does not have to be one of the data values.
- The median and the mean are different measures, even when they land close together.

## Prerequisites
BOTH-MATH-U08-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: sort the 8 values.
- 0:40 Step 2: 8 values, so the middle pair is the 4th and 5th: 14 and 16.
- 1:00 Step 3: average them, (14 + 16) / 2 = 15.
- 1:20 Check: four values below 15, four above.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- Eight values have no single middle value. The middle falls between the 4th and 5th values once they are sorted.
- Sorted: 6, 9, 11, 14, 16, 18, 21, 29. The 4th is 14 and the 5th is 16.
- The median is halfway between them: 15. No student scored exactly 15, and that is fine.
- The mean is a different measure: the values add to 124, and 124 / 8 = 15.5. The 29 pulls the mean a little above the median.
- On the ACT: 4 choices. On the SAT: this could be a student-produced response where you enter 15. Desmos can check it: median([14,9,21,6,18,11,29,16]) gives 15.

## Worked examples
### The problem
On screen: Eight students reported the number of hours they spent reading last month: 14, 9, 21, 6, 18, 11, 29, 16. What is the median number of hours?
A. 12
B. 14
C. 15
D. 15.5
- Sort: 6, 9, 11, 14, 16, 18, 21, 29.
- 8 values, so the median is the mean of the 4th and 5th values: 14 and 16.
- Median: (14 + 16) / 2 = 15.
- Check: 6, 9, 11 and 14 are below 15; 16, 18, 21 and 29 are above it.
- Answer: C (15).
- A: 12 averages the 4th and 5th values of the unsorted list, 6 and 18. B: 14 takes only the 4th sorted value, as if the count were odd. D: 15.5 is the mean, 124 / 8, not the median.

## Traps to call out
- `unsorted_median` at 1:40: choice A uses the middle pair of the list as printed.
- `wrong_statistic` at 1:40: choice D is the mean, not the median.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Eight number tiles slide from printed order into sorted order: 6, 9, 11, 14, 16, 18, 21, 29.
- 0:40 Tiles cross off in pairs from both ends (6 and 29, 9 and 21, 11 and 18); 14 and 16 are left, highlighted.
- 1:00 "(14 + 16) / 2 = 15" with a small marker dropping onto a number line between the 14 and 16 tiles. Choice C highlighted. Ace nods, nonverbal.
- 1:20 Check line: four tiles left of the marker, four to the right, green check.
- 1:40 Red labels: A "unsorted middle", B "only one middle value", D "that's the mean".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer; Desmos median() checks it".
- 2:45 Recap: "Even count: sort, take the middle two, average them." Practice prompt card.

## Desmos segment
- Type `median([14,9,21,6,18,11,29,16])`: Desmos shows 15. Desmos sorts for you, so the unsorted order doesn't matter.
- Type `mean([14,9,21,6,18,11,29,16])`: Desmos shows 15.5, a different number.

## Practice prompt
A data set of five values is 4, 7, 10, x and 20, where x is greater than 10 and less than 20. The mean of the data set is 12. What is the value of x? (Enter your answer.)
Answer: 19. The total is 5 x 12 = 60. The known values add to 4 + 7 + 10 + 20 = 41, so x = 60 - 41 = 19. Check: sorted, 4, 7, 10, 19, 20, which has median 10 and mean 60 / 5 = 12.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
