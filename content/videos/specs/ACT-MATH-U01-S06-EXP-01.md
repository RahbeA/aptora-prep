---
video_id: ACT-MATH-U01-S06-EXP-01
title: Matrices
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S06]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can give a matrix's size, add and scale matrices, multiply two matrices row by column when the sizes allow it, and find a 2 x 2 determinant.

## Concepts
- Notation: a matrix is written row by row with a semicolon between rows, so [1 2; 3 4] has first row 1 2 and second row 3 4.
- Size is rows x columns. [1 2 0; -1 1 3] is 2 x 3.
- Add or subtract matrices of the same size entry by entry. A number times a matrix multiplies every entry.
- Multiply row by column: AB exists only when A's number of columns equals B's number of rows, and (m x n)(n x p) gives an m x p matrix.
- The determinant of [a b; c d] is ad - bc. If it is 0, the matrix has no inverse.

## Prerequisites
None.

## Outline
- 0:00 Hook: a 2 x 3 matrix and a 3 x 1 matrix side by side. "Can these multiply? What size comes out?"
- 0:20 Notation and size: rows x columns.
- 0:50 Adding and scaling, entry by entry.
- 1:20 Worked example 1 (easy): 2A + B.
- 2:10 Multiplying row by column; the inner sizes must match.
- 2:50 Worked example 2 (test level): a 2 x 3 times a 3 x 1.
- 3:50 The determinant ad - bc, and what 0 means.
- 4:30 Recap and practice prompt.

## Script notes
- A matrix is a rectangle of numbers. On screen we draw it as a grid; in text we write it row by row with a semicolon between rows: [2 -3; 1 4] means row 1 is 2, -3 and row 2 is 1, 4.
- Size is always rows first, then columns. A matrix with 2 rows and 3 columns is 2 x 3.
- Adding: same size only, and each entry adds to the entry in the same spot. Scaling: 2A doubles every entry of A, in every row.
- Multiplying AB: each entry of the product uses a whole row of A and a whole column of B. Multiply the pairs in order and add. The entry in row i, column j of AB comes from row i of A and column j of B.
- Size rule: write the sizes side by side, (2 x 3)(3 x 1). The inner numbers (3 and 3) must match. The outer numbers (2 and 1) give the size of the product, 2 x 1.
- Order matters: AB and BA are usually different, and one can exist while the other doesn't.
- Determinant of a 2 x 2 matrix [a b; c d]: ad - bc, the main diagonal product minus the other diagonal product. Example: [4 2; 6 3] has determinant 4(3) - 2(6) = 12 - 12 = 0, so it has no inverse.
- On the ACT: 4 choices per Math question. Matrix choices often include a product of the wrong size or an entry-by-entry product, so check the size first.

## Worked examples
### Worked example 1 (easy)
On screen: A = [2 -3; 1 4] and B = [-1 5; 6 0]. What is 2A + B?
A. [0 7; 13 4]
B. [2 4; 14 8]
C. [3 -1; 7 4]
D. [3 -1; 8 8]
- Scale A: 2A = [4 -6; 2 8].
- Add entry by entry: row 1 is 4 + (-1) = 3 and -6 + 5 = -1; row 2 is 2 + 6 = 8 and 8 + 0 = 8. So 2A + B = [3 -1; 8 8].
- Answer: D ([3 -1; 8 8]).
- A: is A + 2B, doubling the wrong matrix. B: is 2(A + B), doubling B as well. C: doubles only the first row of A, so the second row is 1 + 6 = 7 and 4 + 0 = 4.

### Worked example 2 (test level)
On screen: A = [1 2 0; -1 1 3] and B = [2; -1; 4]. What is the product AB?
A. AB is not defined.
B. [0 9]
C. [0; 9]
D. [0; 11]
- Sizes: A is 2 x 3 and B is 3 x 1. Inner numbers 3 and 3 match, so AB exists and is 2 x 1.
- Row 1 of A with the column of B: 1(2) + 2(-1) + 0(4) = 2 - 2 + 0 = 0.
- Row 2 of A with the column of B: -1(2) + 1(-1) + 3(4) = -2 - 1 + 12 = 9.
- AB = [0; 9], one column with entries 0 and 9.
- Answer: C ([0; 9]).
- A: assumes matrices must be the same size to multiply; only the inner sizes must match. B: has the right numbers in the wrong shape, 1 x 2 instead of 2 x 1. D: drops the negative in 1(-1), so row 2 is -2 + 1 + 12 = 11.

## Traps to call out
- `matrix_dimension_error` at 2:50: choice A in worked example 2 says the product is undefined, and choice B gives it the wrong size.
- `sign_error` at 2:50: choice D loses a negative in row 2.
- `wrong_quantity` at 1:20: choices A and B in worked example 1 compute A + 2B and 2(A + B) instead of 2A + B.

## Visuals
- 0:00 Blueprint grid background. Two bracketed grids: a 2 by 3 grid (1 2 0 / -1 1 3) and a 3 by 1 grid (2 / -1 / 4). A question mark between them. Ace tilts his head, nonverbal.
- 0:20 The 2 by 3 grid with "2 rows" down the side and "3 columns" across the top; label "2 x 3". The text form [1 2 0; -1 1 3] appears under it, with the semicolon highlighted as "next row".
- 0:50 Two 2 by 2 grids adding cell by cell; then "2 x" sweeping across every cell of a grid.
- 1:20 Worked example 1 card with grids for A and B; 2A appears, then the sum fills in cell by cell; D highlighted.
- 2:10 Size check: "(2 x 3)(3 x 1)" with the inner 3s circled green and the outer 2 and 1 joined into "2 x 1".
- 2:50 Worked example 2 card. Row 1 of A slides over the column of B, pairs light up and multiply, sum 0. Then row 2, sum 9. Result grid [0; 9]; C highlighted.
- 3:50 Grid [a b; c d] with a blue arrow on a to d and an orange arrow on b to c: "ad - bc". Example [4 2; 6 3]: "12 - 12 = 0, no inverse".
- 4:30 Recap card: "Size = rows x columns. Add and scale entry by entry. Multiply row by column; inner sizes match. det = ad - bc." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
What is the determinant of the matrix [7 -2; 3 1]?
Answer: 13. ad - bc = 7(1) - (-2)(3) = 7 - (-6) = 7 + 6 = 13. Losing the negative on -2 gives 7 - 6 = 1.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
