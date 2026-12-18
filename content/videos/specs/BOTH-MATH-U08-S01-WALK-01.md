---
video_id: BOTH-MATH-U08-S01-WALK-01
title: Mean, median and mode: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S01]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can combine the means of two groups of different sizes by weighting each mean by its group size.

## Concepts
- Mean x count = sum, for each group.
- Combined mean = (total of all sums) / (total count).
- When groups differ in size, the combined mean is closer to the bigger group's mean.
- Averaging the two means only works when the groups are the same size.

## Prerequisites
BOTH-MATH-U08-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Ace taps 80, halfway between 85 and 75. On-screen question: "Is it 80?"
- 0:30 Step 1: each group's total points.
- 1:00 Step 2: combine and divide by 20.
- 1:30 Sanity check: 81 is closer to 85 because that group is bigger.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT, and the Desmos check.
- 2:45 Recap and practice prompt.

## Script notes
- The mean of a group times the number of people in it gives the group's total. 12 students with a mean of 85 scored 12 x 85 = 1,020 points in all. 8 students with a mean of 75 scored 8 x 75 = 600 points in all.
- The whole class scored 1,020 + 600 = 1,620 points, and there are 12 + 8 = 20 students. The class mean is 1,620 / 20 = 81.
- Why not 80: 80 would be right only if both groups had the same number of students. Here 12 students pull toward 85 and only 8 pull toward 75, so the mean lands closer to 85.
- A quick check: the combined mean must be between the two group means, and closer to the larger group's mean.
- On the ACT: 4 choices. On the SAT: the same question could be a student-produced response where you enter 81 yourself, and Desmos is available for the whole Math section in Bluebook.

## Worked examples
### The problem
On screen: In a class, 12 students took a quiz and had a mean score of 85. The other 8 students in the class took the same quiz and had a mean score of 75. What is the mean quiz score of all 20 students?
A. 79
B. 80
C. 81
D. 85
- Group 1 total: 12 x 85 = 1,020.
- Group 2 total: 8 x 75 = 600.
- All 20 students: 1,020 + 600 = 1,620.
- Mean: 1,620 / 20 = 81.
- Answer: C (81).
- A: 79 swaps the group sizes: (8 x 85 + 12 x 75) / 20 = (680 + 900) / 20 = 1,580 / 20 = 79. B: 80 averages the two means, (85 + 75) / 2, ignoring that the groups are different sizes. D: 85 is only the larger group's mean.

## Traps to call out
- `unweighted_mean` at 0:15 and again at 1:50: Ace picks B (80), halfway between the two means.
- `wrong_statistic` at 1:50: choice D reports one group's mean instead of the combined mean.

## Visuals
- 0:00 Blueprint grid background. The problem card with all four choices.
- 0:15 A number line from 70 to 90 with 75 and 85 marked. Ace taps the midpoint, 80, and gives a thumbs-up.
- 0:30 Two blocks of student icons: 12 icons labeled "mean 85, total 12 x 85 = 1,020" and 8 icons labeled "mean 75, total 8 x 75 = 600".
- 1:00 The blocks merge into one group of 20 icons: "1,620 / 20 = 81". Choice C highlighted.
- 1:30 Back to the number line: a seesaw with 12 weights at 85 and 8 weights at 75 balances at 81. Ace's thumbs-up slowly turns sideways.
- 1:50 One-line red labels on the wrong choices: A "sizes swapped", B "averaged the averages", D "one group only".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer; Desmos for all of Math". Then the Desmos screen.
- 2:45 Recap: "Mean x count = total. Add totals, divide by everyone." Then the practice prompt card.

## Desmos segment
- Type `(12*85+8*75)/20`: Desmos shows = 81.
- Optional: type `(85+75)/2` to see 80, the wrong answer, next to it.

## Practice prompt
A data set has 4 values with a mean of 20. Three of the values are 14, 18 and 25. What is the fourth value?
A. 19
B. 20
C. 23
D. 57
Answer: C (23). The sum of all 4 values is 4 x 20 = 80. The three known values add to 14 + 18 + 25 = 57. The fourth value is 80 - 57 = 23. A is the mean of the three known values (57 / 3). B is the mean itself. D is the sum of the three known values.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
