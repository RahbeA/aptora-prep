---
video_id: BOTH-MATH-U08-S01-TRAP-01
title: Trap: Sort before you find the median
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
The student always puts the data in order before taking the median, and never takes the middle of the list as it is printed.

## Concepts
The median is the middle value of the data after it is sorted from least to greatest.
The middle of the list as printed is only the median by luck.
With an odd count, the median is the single middle value; with an even count, it is the mean of the two middle values.
Crossing off one value from each end of the sorted list until you meet in the middle is a safe way to find it.

## Prerequisites
BOTH-MATH-U08-S01-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace circles the 4th number in the list as printed, 22, and picks B
- 0:25 Reveal: 22 is the fastest time of all, so it can't be the middle
- 0:45 Why: the list was never sorted
- 1:00 The fix, worked in full: sort, then cross off from both ends
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The median splits the data in half: as many values at or below it as at or above it. That only makes sense once the values are in order.
- Ace's 22 is the 4th number as printed, but it is the smallest time in the set. Nothing is below it, so it can't be the middle.
- Sorting: 22, 26, 29, 31, 33, 35, 40. Seven values, so the median is the 4th: 31.
- Crossing off: remove 22 and 40, then 26 and 35, then 29 and 33. One value is left: 31.
- Test writers print data out of order on purpose, and the unsorted middle is almost always a choice.
- The fix in one sentence: sort first, every time, then count in from both ends.

## Worked examples
### Worked example 1 (test level)
On screen:
Seven runners finished a race in these times, in minutes: 31, 26, 40, 22, 35, 29, 33.
What is the median finishing time, in minutes?
A) 18
B) 22
C) 29
D) 31

Steps:
1. Sort from least to greatest: 22, 26, 29, 31, 33, 35, 40.
2. There are 7 values, so the median is the 4th value.
3. The 4th value is 31.
4. Check: three times (22, 26, 29) are below 31 and three (33, 35, 40) are above it.

Answer: D) 31.

Why the wrong choices are wrong:
- A) 18: the range, 40 - 22, a measure of spread, not of center.
- B) 22: the 4th number in the list as printed, before sorting.
- C) 29: the 3rd value of the sorted list, an off-by-one count.

## Traps to call out
- `unsorted_median` at 0:12 and 0:45: Ace takes the middle of the printed list (choice B).

## Visuals
- 0:00 Blueprint grid background. Question card with the seven times and choices A to D, and a 5 second countdown ring.
- 0:12 Ace taps along the printed list, stops on the 4th number, 22, circles it and taps B confidently.
- 0:25 A number line from 20 to 42 with a dot for each time. The dot for 22 sits at the far left end; a red label reads "fastest, not middle". Ace's smile drops.
- 0:45 The printed list with arrows scrambling into sorted order.
- 1:00 Sorted list 22, 26, 29, 31, 33, 35, 40. Pairs cross off from both ends in three beats; 31 is left, boxed in green. Choice D highlighted.
- 1:30 Fix card: "Sort first. Then count in from both ends."

## Desmos segment
None.

## Practice prompt
Six numbers are listed: 9, 3, 14, 6, 11, 4. Find their median.
A) 6
B) 7.5
C) 10
D) 11

Answer: B) 7.5. Sort: 3, 4, 6, 9, 11, 14. Six values, so the median is the mean of the 3rd and 4th: (6 + 9) / 2 = 7.5. A takes only the 3rd sorted value. C averages the two middle values of the unsorted list, 14 and 6. D is the range, 14 - 3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
