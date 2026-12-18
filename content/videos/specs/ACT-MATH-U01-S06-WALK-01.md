---
video_id: ACT-MATH-U01-S06-WALK-01
title: Matrices: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can multiply two 2 x 2 matrices entry by entry of the product, using a row of the first matrix and a column of the second for each entry.

## Concepts
- Check that the inner sizes match before multiplying; (2 x 2)(2 x 2) gives a 2 x 2 product.
- Each entry in row i, column j of AB uses row i of A and column j of B.
- Multiply the pairs in order and add them.
- Write the four entries in their places, in the right size.

## Prerequisites
ACT-MATH-U01-S06-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: check the sizes, (2 x 2)(2 x 2), so the product is 2 x 2.
- 0:30 Step 2: row 1 with column 1, then row 1 with column 2.
- 1:00 Step 3: row 2 with column 1, then row 2 with column 2.
- 1:25 Step 4: write the product, [10 -3; -6 15].
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Notation reminder: [2 -1; 0 3] means row 1 is 2, -1 and row 2 is 0, 3.
- Sizes: both matrices are 2 x 2. The inner numbers match (2 and 2), so the product exists, and the outer numbers say it is 2 x 2: four entries to find.
- Row 1, column 1: row 1 of the first matrix is (2, -1); column 1 of the second is (4, -2). Pairs: 2 x 4 = 8 and (-1) x (-2) = 2. Add: 10.
- Row 1, column 2: (2, -1) with (1, 5): 2 x 1 = 2 and (-1) x 5 = -5. Add: -3.
- Row 2, column 1: (0, 3) with (4, -2): 0 and -6. Add: -6.
- Row 2, column 2: (0, 3) with (1, 5): 0 and 15. Add: 15.
- A negative times a negative is positive: (-1)(-2) = +2. That is the easiest place to slip.
- Order matters: the second matrix times the first gives a different answer, so keep the matrices in the order written.
- On the ACT: 4 choices per Math question. If you only need one entry, compute just that one; here the choices differ in several entries, so find all four.

## Worked examples
### The problem
On screen: Which of the following is equal to the matrix product [2 -1; 0 3] x [4 1; -2 5]?
A. [8 -1; 0 15]
B. [8 -1; -4 17]
C. [10 -3; -6 15]
D. [6 -3; -6 15]
- Sizes: (2 x 2)(2 x 2), product is 2 x 2.
- Row 1, column 1: 2(4) + (-1)(-2) = 8 + 2 = 10.
- Row 1, column 2: 2(1) + (-1)(5) = 2 - 5 = -3.
- Row 2, column 1: 0(4) + 3(-2) = 0 - 6 = -6.
- Row 2, column 2: 0(1) + 3(5) = 0 + 15 = 15.
- Answer: C ([10 -3; -6 15]).
- A: multiplies matching entries (2 x 4, -1 x 1, 0 x -2, 3 x 5), which is not matrix multiplication. B: multiplies in the other order, [4 1; -2 5] x [2 -1; 0 3]. D: treats (-1)(-2) as -2, so the first entry is 8 - 2 = 6.

## Traps to call out
- `entrywise_multiply` at 1:45: choice A multiplies entry by entry.
- `wrong_order` at 1:45: choice B multiplies the matrices in the reverse order.
- `sign_error` at 0:30 and 1:45: choice D gets (-1)(-2) wrong.

## Visuals
- 0:00 Blueprint grid background. Problem card with both matrices drawn as grids and all four choices.
- 0:15 Size tags "2 x 2" under each matrix; the inner 2s link with a green arc; an empty 2 by 2 answer grid appears.
- 0:30 Row 1 of the first matrix glows orange and column 1 of the second glows blue; the pairs "2 x 4" and "-1 x -2" appear, then "8 + 2 = 10" drops into the top-left cell. Repeat for column 2: "-3".
- 1:00 Row 2 glows; "-6" and "15" drop into the bottom cells.
- 1:25 Finished grid [10 -3; -6 15]; choice C highlighted. Ace slides the row across the column with his finger, nonverbal.
- 1:45 Red labels: A "matching entries, not row by column", B "reversed order", D "negative x negative = positive".
- 2:30 Card: "On the ACT: 4 choices."
- 2:45 Recap: "Sizes first, row by column, multiply pairs and add, place each entry." Practice prompt card.

## Desmos segment
None.

## Practice prompt
What is the product [1 4; 2 -1] x [3; 2]?
Answer: [11; 4], a 2 x 1 matrix. Sizes: (2 x 2)(2 x 1) gives 2 x 1. Row 1: 1(3) + 4(2) = 3 + 8 = 11. Row 2: 2(3) + (-1)(2) = 6 - 2 = 4.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
