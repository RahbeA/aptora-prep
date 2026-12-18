---
video_id: BOTH-MATH-U02-S03-WALK-01
title: Writing the equation of a line: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write the equation of a line from a table of points, convert it to standard form, and confirm it with a second point.

## Concepts
- Any two rows of a linear table give the slope.
- Point-slope form, then clear fractions to reach standard form Ax + By = C.
- An equation that fits one point is not enough; check a second point.

## Prerequisites
BOTH-MATH-U02-S03-EXP-01. Skills: BOTH-MATH-U02-S01, BOTH-MATH-U02-S02.

## Outline
- 0:00 The question and table on screen.
- 0:15 Plan: slope from two rows, equation from one point, check with another.
- 0:30 Step 1: slope from (4, 1) and (10, 5) is 4/6 = 2/3.
- 0:55 Step 2: y - 1 = (2/3)(x - 4), so y = (2/3)x - 5/3.
- 1:25 Step 3: multiply by 3 and rearrange to 2x - 3y = 5.
- 1:45 Step 4: check (16, 9).
- 1:55 Why each wrong choice is wrong, with Ace's trap.
- 2:35 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- The table lists points on the line: (4, 1), (10, 5) and (16, 9).
- Slope from the first two rows: (5 - 1) / (10 - 4) = 4/6 = 2/3. The last two rows give (9 - 5) / (16 - 10) = 4/6 too, so the table really is linear.
- Point-slope with (4, 1): y - 1 = (2/3)(x - 4). Distribute: y - 1 = (2/3)x - 8/3. Add 1, which is 3/3: y = (2/3)x - 5/3.
- To reach standard form, multiply every term by 3 to clear the fractions: 3y = 2x - 5. Move 2x: -2x + 3y = -5. Multiply by -1: 2x - 3y = 5.
- Check all three rows: 2(4) - 3(1) = 5, 2(10) - 3(5) = 5, 2(16) - 3(9) = 5.
- Ace's trap: he checks choice B with only the first row. 3(4) - 2(1) = 10, so he stops. The second row gives 3(10) - 2(5) = 20.
- On the ACT: 4 choices; plugging two rows into each choice is a reliable backup. On the SAT: the question might instead ask for one constant, such as the value of C.

## Worked examples
### The problem
On screen: The table shows three points on a line in the xy-plane.

| x | 4 | 10 | 16 |
|-|-|-|-|
| y | 1 | 5 | 9 |

Which equation represents the line?
A. 2x - 3y = -5
B. 3x - 2y = 10
C. 2x - 3y = 5
D. 2x + 3y = 11
- Step 1: slope = (5 - 1) / (10 - 4) = 2/3.
- Step 2: y - 1 = (2/3)(x - 4), so y = (2/3)x - 5/3.
- Step 3: 3y = 2x - 5, so 2x - 3y = 5.
- Step 4: check (10, 5): 20 - 15 = 5; check (16, 9): 32 - 27 = 5.
- Answer: C.
- A: right slope, wrong sign on the constant: at (4, 1), 2(4) - 3(1) = 5, not -5. B: uses the slope upside down, 3/2, through (4, 1). It fits the first row only: at (10, 5) it gives 20, not 10. D: slope -2/3 (sign lost) through (4, 1): at (10, 5) it gives 35, not 11.

## Traps to call out
- `partial_check` at 1:55: Ace picks B after checking only the first row of the table.
- `reversed_ratio` at 1:55: choice B has slope 3/2 instead of 2/3.
- `sign_error` at 1:55: choices A and D each flip one sign.

## Visuals
- 0:00 Blueprint grid background. Problem card with the table and all four choices.
- 0:15 Plan in three boxes: "slope", "equation", "check".
- 0:30 Rows 1 and 2 of the table highlighted; "rise 4, run 6, slope 2/3". Then rows 2 and 3 highlighted with the same result.
- 0:55 Point-slope lines appear step by step, with 1 rewritten as 3/3.
- 1:25 "3y = 2x - 5" then "2x - 3y = 5"; choice C highlighted.
- 1:45 Check marks next to each table row.
- 1:55 Ace, who circled B with one check mark beside row 1, watches row 2 turn red ("20, not 10"). He pulls his hat down over his eyes, then moves his circle to C. One-line labels: A "constant sign", B "one row only, slope flipped", D "slope sign".
- 2:35 Two-column card: "On the ACT: test two rows in each choice" | "On the SAT: may ask for one constant".
- 2:45 Recap: "Slope from two rows. Point-slope. Clear fractions. Check a second point." Then the practice prompt card.

## Desmos segment
- Optional check: type a table (+ menu, table) with x_1 values 4, 10, 16 and y_1 values 1, 5, 9. The three points appear.
- On a new line type `2x-3y=5`. The line passes through all three points.

## Practice prompt
The table shows three points on a line in the xy-plane.

| x | -2 | 2 | 6 |
|-|-|-|-|
| y | 7 | 4 | 1 |

Which equation represents the line?
A. 4x + 3y = 20
B. 3x + 4y = 22
C. 3x - 4y = -10
D. 3x + 4y = 11

Answer: B. Slope = (4 - 7) / (2 - (-2)) = -3/4. With (2, 4): y - 4 = (-3/4)(x - 2), so y = (-3/4)x + 11/2. Multiply by 4: 4y = -3x + 22, so 3x + 4y = 22. Check (-2, 7): -6 + 28 = 22; (6, 1): 18 + 4 = 22. A has slope -4/3 and fits only (2, 4). C has slope 3/4 and fits only (2, 4). D uses 11 from 11/2 without multiplying it by 4 when clearing the fraction.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
