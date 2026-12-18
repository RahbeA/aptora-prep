---
video_id: BOTH-MATH-U08-S01-EXP-01
title: Mean, median and mode
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S01]
target_minutes: 5
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can find the mean, median and mode of a data set, and use "mean x count = sum" to work backward to a missing value.

## Concepts
- Mean: add all the values and divide by how many there are.
- Median: put the values in order; the middle one is the median.
- With an even number of values, the median is the mean of the two middle values.
- Mode: the value that appears most often (a data set can have more than one mode, or none).
- Mean x count = sum: the key move for missing-value and added-value questions.
- Range (largest minus smallest) measures spread, not center.

## Prerequisites
None.

## Outline
- 0:00 Hook: the trap. On screen "12, 7, 15, 7, 9. Median?" Ace points at 15, the middle of the list as written.
- 0:20 Mean, median, mode: one data set, three answers.
- 1:20 Worked example 1: median of 12, 7, 15, 7, 9 (sort first).
- 2:00 Even counts: the two middle values.
- 2:20 The sum trick: mean x count = sum.
- 2:40 Worked example 2: a seventh number changes the mean.
- 3:50 One more trap: averaging two averages (weighted mean preview).
- 4:10 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A data set is a list of numbers, called values. "Center" asks for one number that represents the list. The three measures of center are the mean, the median and the mode.
- Mean: the sum of the values divided by the number of values. For 12, 7, 15, 7, 9: the sum is 50 and there are 5 values, so the mean is 10.
- Median: first sort the values from least to greatest, then take the middle one. Sorted: 7, 7, 9, 12, 15. The median is 9. Never take the middle of an unsorted list.
- Even number of values: there are two middle values; the median is their mean. For 2, 4, 6, 8 the median is (4 + 6) / 2 = 5.
- Mode: the most frequent value. In 7, 7, 9, 12, 15, the mode is 7. A list can have two modes, or no mode if every value appears once.
- Mean x count = sum. If 6 numbers have a mean of 14, their sum is 84, even if you never see the numbers. This turns "missing value" questions into subtraction.
- Averaging averages: if two groups have different sizes, the combined mean is not halfway between the two means. Multiply each mean by its group size first. The walkthrough video does a full example.
- On the ACT: multiple choice with 4 choices; data may come as a list, a table, or a chart.
- On the SAT: the same skill may be multiple choice or a student-produced response where you enter the number yourself, and Desmos (available for the whole Math section in Bluebook) has mean and median functions.

## Worked examples
### Worked example 1 (easy)
On screen: What is the median of the data set 12, 7, 15, 7, 9?
A. 7
B. 9
C. 10
D. 15
- Sort: 7, 7, 9, 12, 15.
- There are 5 values, so the median is the 3rd one: 9.
- Answer: B (9).
- A: 7 is the mode. C: 10 is the mean (50 / 5). D: 15 is the middle of the list as written, before sorting.

### Worked example 2 (test level)
On screen: The mean of 6 numbers is 14. When a seventh number is added to the list, the mean of the 7 numbers is 15. What is the seventh number?
A. 1
B. 15
C. 21
D. 29
- Sum of the first 6: 6 x 14 = 84.
- Sum of all 7: 7 x 15 = 105.
- Seventh number: 105 - 84 = 21.
- Check: (84 + 21) / 7 = 105 / 7 = 15.
- Answer: C (21).
- A: 1 is the change in the mean (15 - 14), not the new number. B: 15 is the new mean; adding a 15 to numbers that average 14 would give a mean of 99 / 7, about 14.14, not 15. D: 29 is 14 + 15, adding the two means.

## Traps to call out
- `unsorted_median` at 0:00 and again at 1:20: Ace takes 15, the middle of 12, 7, 15, 7, 9 as written.
- `wrong_statistic` at 1:20: choices A (the mode) and C (the mean) answer a different measure of center than the one asked.
- `unweighted_mean` at 3:50: averaging two group means without weighting by group size.

## Visuals
- 0:00 Blueprint grid background. Five number tiles in a row: 12, 7, 15, 7, 9. Ace points at the middle tile, 15, and nods.
- 0:20 Three labeled cards: "Mean = sum / count", "Median = middle after sorting", "Mode = most often".
- 1:20 The tiles slide into sorted order: 7, 7, 9, 12, 15. The middle tile (9) glows. Small labels: "mean 10", "mode 7". Ace watches the 15 slide to the end and puts his hand on his head.
- 2:00 Four tiles 2, 4, 6, 8 with 4 and 6 bracketed: "(4 + 6) / 2 = 5".
- 2:20 Callout: "mean x count = sum".
- 2:40 Worked example 2 card. A stack of 6 boxes labeled "sum 84", then a 7th box "?" added and the stack relabeled "sum 105". "105 - 84 = 21".
- 3:50 Two groups of different sizes drawn as blocks: a block of 10 dots labeled "mean 80" and a block of 30 dots labeled "mean 60". The midpoint "70" appears with a red cross, and "65" appears with a green check. Caption: "Bigger group, bigger pull." ((10 x 80 + 30 x 60) / 40 = 2,600 / 40 = 65.)
- 4:10 Two-column card: "On the ACT: 4 choices; lists, tables, charts" | "On the SAT: may be enter-your-answer; Desmos for all of Math".
- 4:30 Recap card: "Sort before the median. Mean x count = sum. Read which measure is asked." Then the practice prompt card.

## Desmos segment
- Type `mean([12,7,15,7,9])`: Desmos shows = 10.
- Type `median([12,7,15,7,9])`: Desmos shows = 9. Desmos sorts the list for you, so this is a good check on a hand-sorted median.
- The mode is easiest to find by eye from the sorted list.

## Practice prompt
What is the median of the data set 5, 1, 8, 4, 10, 8?
A. 6
B. 6.5
C. 8
D. 9
Answer: B (6.5). Sort: 1, 4, 5, 8, 8, 10. There are 6 values, so the median is the mean of the 3rd and 4th: (5 + 8) / 2 = 6.5. A is the mean (36 / 6 = 6), and it is also what you get by averaging the two middle values of the unsorted list (8 and 4). C is the mode. D is the range (10 - 1).

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
