---
video_id: BOTH-MATH-U03-S04-WALK-01
title: Systems of linear inequalities: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find which values of an unknown coordinate put a point inside the solution region of a system of linear inequalities, flipping the sign correctly along the way.

## Concepts
A point is in the solution region only if it makes every inequality in the system true.
Substituting the known coordinate turns each inequality into a one-variable inequality in the unknown.
Dividing both sides by a negative reverses the direction of the sign.
The two results together give a range; strict signs leave the endpoints out.

## Prerequisites
BOTH-MATH-U01-S03 (video BOTH-MATH-U01-S03-EXP-01). Video BOTH-MATH-U03-S04-EXP-01.

## Outline
- 0:00 The question on screen; Ace solves without flipping and picks B
- 0:15 Plan: substitute x = 2 into both inequalities
- 0:30 Inequality 1: 16 - 2k < 6, then divide by -2 and flip
- 1:05 Inequality 2: 2 + k < 9
- 1:25 Combine: 5 < k < 7; endpoints out
- 1:45 Check the answer and the wrong choices
- 2:20 Picture: the vertical line x = 2 crossing the region
- 2:45 Recap and practice prompt

## Script notes
- The solution region of a system of inequalities is the set of points that make every inequality true at once.
- Here the point is (2, k): its x-coordinate is 2 and its y-coordinate is unknown. Put 2 in for x and k in for y in each inequality. Each one becomes an inequality with only k.
- First: 8(2) - 2k < 6 becomes 16 - 2k < 6. Subtract 16: -2k < -10. Dividing by -2 reverses the order of numbers, so the sign flips: k > 5.
- Second: 2 + k < 9, so k < 7.
- Both must hold: 5 < k < 7. Both signs are strict, so 5 and 7 themselves are not allowed. Among the choices, only 6 fits.
- Picture it: every point with x = 2 sits on a vertical line. That line enters the region at y = 5 and leaves at y = 7, and the boundaries are dashed, so only the open stretch between counts.
- If you forget to flip, you get k < 5, and together with k < 7 that says k < 5, which makes 4 look right. Plug 4 back in to catch it: 16 - 8 = 8, and 8 < 6 is false.

## Worked examples
### Worked example 1 (test level)
On screen:
8x - 2y < 6
x + y < 9
In the xy-plane, the point (2, k) lies in the solution region of the system of inequalities above. Which of the following could be the value of k?
A) 6
B) 4
C) 7
D) 8

Steps:
1. Substitute x = 2 and y = k into the first inequality: 8(2) - 2k < 6, so 16 - 2k < 6.
2. Subtract 16 from both sides: -2k < -10.
3. Divide by -2 and flip the sign: k > 5.
4. Substitute into the second inequality: 2 + k < 9, so k < 7.
5. Combine: 5 < k < 7.
6. Check k = 6: 16 - 12 = 4 < 6 is true, and 2 + 6 = 8 < 9 is true.

Answer: A) 6

Why the wrong choices are wrong:
- B) 4: Ace's pick. It comes from not flipping in step 3 (k < 5). Check: 16 - 8 = 8, and 8 < 6 is false.
- C) 7: the edge of the second inequality. 2 + 7 = 9, and 9 < 9 is false because the sign is strict.
- D) 8: passes the first inequality (16 - 16 = 0 < 6) but fails the second (2 + 8 = 10, not less than 9).

## Traps to call out
- `inequality_flip` at 0:00 and 0:30: dividing -2k < -10 by -2 without flipping gives k < 5 and leads to choice B.
- `partial_check` at 1:45: choice D passes one inequality and fails the other.

## Visuals
- 0:00 Question card with choices. Ace writes "-2k < -10, k < 5", underlines it twice, and taps B.
- 0:15 The point "(2, k)" with arrows: 2 into every x, k into every y, in two colors.
- 0:30 Algebra lines appear one at a time; at "/ (-2)" the < sign spins into > with a click and turns orange. Callout: "Divide by a negative: flip."
- 1:05 Second inequality solved in two lines.
- 1:25 Number line for k from 3 to 9: open circles at 5 and 7, the segment between shaded. Choices A to D drop onto the line as dots; only 6 lands in the shaded part.
- 1:45 Check table for k = 4, 6, 7, 8 with a row per inequality, checks and crosses. Ace sees the cross under 4 in row 1, rubs out his k < 5, and moves his pick to A.
- 2:20 Grid, x from -2 to 10 and y from -2 to 12. Dashed line y = 4x - 3 (region above shaded blue) and dashed line y = -x + 9 (region below shaded green); the overlap is darker teal, with its corner at (2.4, 6.6). A vertical gold line x = 2 crosses the teal region from (2, 5) to (2, 7), both ends shown as open dots.
- 2:45 Recap card: "Plug in what you know. Flip on a negative divide. Must pass every inequality."

## Desmos segment
None

## Practice prompt
2y - x < -2
3x + y < 22
In the xy-plane, the point (k, 1) lies in the solution region of the system of inequalities above. Which of the following could be the value of k?
A) 4
B) 5
C) 7
D) 8

Answer: B) 5. Substitute y = 1: 2 - k < -2, so -k < -4, and dividing by -1 flips the sign: k > 4. Second: 3k + 1 < 22, so 3k < 21 and k < 7. So 4 < k < 7, and only 5 is listed. A is the strict edge of the first inequality (2 - 4 = -2, not less than -2). C is the strict edge of the second (21 + 1 = 22, not less than 22). D fails the second (24 + 1 = 25).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
