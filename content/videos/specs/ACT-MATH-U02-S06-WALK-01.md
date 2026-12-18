---
video_id: ACT-MATH-U02-S06-WALK-01
title: Arithmetic and geometric sequences and series: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S06]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can model a word problem as an arithmetic series and find its sum, counting steps correctly and finishing with the sum rather than the last term.

## Concepts
- Rows that grow by the same number each time form an arithmetic sequence.
- The last term: a_n = a_1 + (n - 1)d.
- The total: S_n = n(a_1 + a_n) / 2.
- The first row gets no extra seats; only the rows after it do.

## Prerequisites
ACT-MATH-U02-S06-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Spot the type: +3 every row means arithmetic, d = 3. The question asks for a total, so it is a series.
- 0:35 Step 1: seats in row 25.
- 1:05 Step 2: the sum formula.
- 1:35 Why each wrong choice is wrong, with Ace's trap.
- 2:30 Desmos check for online testers.
- 2:45 Recap and practice prompt.

## Script notes
- The rows make a sequence: 18, 21, 24, ... Each row has 3 more than the row before, so it is arithmetic with a_1 = 18 and d = 3.
- "How many seats in all" means add the rows: that is a series.
- Step 1: row 25 is 24 steps after row 1, so a_25 = 18 + 24(3) = 18 + 72 = 90.
- Step 2: S_25 = 25(18 + 90) / 2 = 25(108) / 2 = 25(54) = 1,350.
- Why the average works: pair row 1 with row 25 (18 + 90 = 108), row 2 with row 24 (21 + 87 = 108), and so on. Every pair averages 54, so the total is 25 rows x 54 seats.
- Sanity check: the rows go from 18 to 90, so the average row is somewhere in between and the total is between 25 x 18 = 450 and 25 x 90 = 2,250. 1,350 fits.
- On the ACT this is multiple choice with 4 choices; online testers can check it in the built-in Desmos.

## Worked examples
### The problem
On screen: An auditorium has 18 seats in the first row. Each row after the first has 3 more seats than the row in front of it. The auditorium has 25 rows. How many seats are in the auditorium?
A. 90
B. 1,350
C. 1,425
D. 2,250
- Arithmetic sequence: a_1 = 18, d = 3, n = 25.
- Last row: a_25 = 18 + (25 - 1)(3) = 18 + 72 = 90.
- Total: S_25 = 25(18 + 90) / 2 = 25(54) = 1,350.
- Answer: B (1,350).
- A: 90 is the number of seats in the last row, not the total. C: 1,425 adds 3 seats to every row including the first (rows of 21, 24, ..., 93), one step too many in each row: 25(21 + 93) / 2 = 1,425. D: 2,250 is 25 x 90, as if every row had as many seats as the last row.

## Traps to call out
- `partial_step` at 1:35: Ace picks A (90), stopping at the last row instead of adding all the rows.
- `off_by_one` at 1:35: choice C uses 25 steps of 3 instead of 24, giving row 1 extra seats it does not have.

## Visuals
- 0:00 Blueprint grid background. The problem card with all four choices. A side view of an auditorium with rows stepping up.
- 0:15 Row labels appear: "Row 1: 18", "Row 2: 21", "Row 3: 24", then "...", then "Row 25: ?". "+3" arrows between rows. Callout: "a_1 = 18, d = 3, n = 25".
- 0:35 Fence-post strip with 25 posts and "24 steps" over the gaps. "a_25 = 18 + 24(3) = 90".
- 1:05 Pairing picture: row 1 and row 25 bracketed "18 + 90 = 108", row 2 and row 24 bracketed "21 + 87 = 108". Then "S_25 = 25 x 54 = 1,350". Choice B highlighted.
- 1:35 Ace had circled A and is pointing proudly at the back row. The whole auditorium fills with seats, and the counter climbs past 90 to 1,350. Ace's jaw drops. Red one-line labels on the wrong choices: A "last row only", C "row 1 got +3 too", D "every row as big as the last".
- 2:30 Desmos screen (see Desmos segment).
- 2:45 Recap: "Find the last term with n - 1 steps. Sum = number of terms x average of first and last." Then the practice prompt card.

## Desmos segment
- Type `total([18,21,...,90])`. Desmos builds the list 18, 21, 24, ..., 90 (25 numbers) and shows = 1,350 (displayed as 1350).
- Type `length([18,21,...,90])` to confirm the list has 25 terms: Desmos shows = 25.

## Practice prompt
A geometric sequence has first term 2 and common ratio -3. What is the 6th term of the sequence?
A. -486
B. -13
C. 486
D. 1,458
Answer: A (-486). a_6 = 2 x (-3)^(6 - 1) = 2 x (-3)^5 = 2 x (-243) = -486. B treats the sequence as arithmetic: 2 + 5(-3) = -13. C drops the negative sign: an odd power of a negative number is negative. D uses 6 steps instead of 5: 2 x (-3)^6 = 1,458.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
