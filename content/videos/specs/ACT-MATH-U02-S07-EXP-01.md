---
video_id: ACT-MATH-U02-S07-EXP-01
title: Polynomial division and the remainder theorem
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S07]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the remainder of p(x) / (x - c) by evaluating p(c), use a remainder of 0 to spot a factor, and divide by x - c with synthetic division, writing a 0 for every missing power.

## Concepts
- Division of polynomials: p(x) = (divisor)(quotient) + remainder. Dividing by a linear divisor x - c leaves a number as the remainder.
- Remainder theorem: the remainder of p(x) / (x - c) is p(c).
- The c comes from setting the divisor equal to 0: x + 3 = 0 gives c = -3.
- Factor theorem: a remainder of 0 means x - c is a factor of p(x), and c is a zero of p.
- Synthetic division by x - c: write the coefficients, bring down the first, multiply by c, add down the column, repeat.
- Write a 0 for every missing power, or the columns slide out of line.
- Reading the result: the last number is the remainder; the others are the quotient's coefficients, one degree lower than p.

## Prerequisites
BOTH-MATH-U06-S01 (function notation). Video: BOTH-MATH-U06-S01-EXP-01.

## Outline
- 0:00 Hook: "What's left over when x^3 + 2x^2 - 5x + 4 is divided by x + 3?" Ace plugs in 3.
- 0:20 Division as "divisor times quotient plus remainder", with a number example: 17 = 5 x 3 + 2.
- 0:50 The remainder theorem, and where c comes from.
- 1:20 Worked example 1: the hook question.
- 2:10 Remainder 0 means a factor.
- 2:30 Synthetic division: bring down, multiply, add; a 0 for every missing power.
- 3:00 Worked example 2: synthetic division with a missing x^2 term.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- With whole numbers, 17 divided by 5 is 3 remainder 2, because 17 = 5 x 3 + 2. Polynomials work the same way: p(x) = (divisor)(quotient) + remainder.
- When the divisor is x - c, plug in x = c. The divisor becomes 0, so the whole (divisor)(quotient) part becomes 0, and what is left is the remainder. That is the remainder theorem: the remainder is p(c).
- Find c by setting the divisor equal to 0. For x + 3, that is x = -3. Plugging in +3 is the most common slip.
- Factor theorem: if p(c) = 0, the remainder is 0, so x - c divides p(x) evenly and is a factor.
- Synthetic division is a short form of long division for divisors like x - c. Write c in the corner and the coefficients in a row. Bring the first coefficient down. Multiply it by c, write the product under the next coefficient, add, and repeat to the end.
- Every power from the highest down to the constant needs a slot. 2x^3 - 7x + 3 has no x^2 term, so its row is 2, 0, -7, 3.
- The bottom row is read right to left: the last number is the remainder, and the rest are the quotient's coefficients. Dividing a cubic by x - c gives a quadratic quotient.
- Check any division by multiplying back: divisor times quotient plus remainder must rebuild p(x).
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Plugging in c is usually faster than dividing when only the remainder is asked.

## Worked examples
### Worked example 1 (easy)
On screen: What is the remainder when x^3 + 2x^2 - 5x + 4 is divided by x + 3?
A. 0
B. 34
C. 10
D. 4
- Set the divisor to 0: x + 3 = 0, so c = -3.
- Remainder theorem: p(-3) = (-3)^3 + 2(-3)^2 - 5(-3) + 4 = -27 + 18 + 15 + 4 = 10.
- Check with synthetic division by -3: row 1, 2, -5, 4. Bring down 1; 1 x (-3) = -3, 2 - 3 = -1; -1 x (-3) = 3, -5 + 3 = -2; -2 x (-3) = 6, 4 + 6 = 10. Remainder 10.
- Answer: C (10).
- A: 0 assumes x + 3 is a factor without checking. B: 34 is p(3), plugging in the wrong sign. D: 4 is just the constant term, which is p(0).

### Worked example 2 (test level)
On screen: What are the quotient and the remainder when 2x^3 - 7x + 3 is divided by x - 2?
A. 2x^2 - 4x + 1, remainder 1
B. 2x - 3, remainder -3
C. 2x^3 + 4x^2 + x, remainder 5
D. 2x^2 + 4x + 1, remainder 5
- c = 2. The row needs a 0 for the missing x^2 term: 2, 0, -7, 3.
- Bring down 2. 2 x 2 = 4, and 0 + 4 = 4. 4 x 2 = 8, and -7 + 8 = 1. 1 x 2 = 2, and 3 + 2 = 5.
- Bottom row 2, 4, 1 | 5: quotient 2x^2 + 4x + 1, remainder 5.
- Check: (x - 2)(2x^2 + 4x + 1) + 5 = 2x^3 + 4x^2 + x - 4x^2 - 8x - 2 + 5 = 2x^3 - 7x + 3. Also p(2) = 16 - 14 + 3 = 5.
- Answer: D (2x^2 + 4x + 1, remainder 5).
- A: divides by -2 instead of 2 (that bottom row is 2, -4, 1 | 1). B: leaves out the 0 for x^2, so the row 2, -7, 3 gives 2, -3 | -3. C: has the right numbers but keeps the quotient at degree 3; dividing by x - 2 lowers the degree by 1.

## Traps to call out
- `remainder_sign` at 0:00 and 1:20: Ace plugs in 3 for the divisor x + 3 and gets 34 (choice B in worked example 1).
- `dropped_term` at 3:00: choice B in worked example 2 leaves out the 0 for the missing x^2 term.
- `sign_error` at 3:00: choice A in worked example 2 divides by -2 instead of 2.

## Visuals
- 0:00 Blueprint grid background. The hook question. Ace writes "plug in 3" on a sticky note and gets 34.
- 0:20 Number card: "17 = 5 x 3 + 2", then its polynomial twin "p(x) = (x - c)(quotient) + remainder". At x = c the first part glows and turns to 0.
- 0:50 Callout: "x + 3 = 0, so c = -3". Ace peels off his sticky note and rewrites it as "plug in -3".
- 1:20 Worked example 1 card, the four-term substitution, and the synthetic division row as a check, remainder 10 boxed. C highlighted.
- 2:10 Card: "p(c) = 0 means x - c is a factor."
- 2:30 Synthetic division template with a corner box for c, a coefficient row, and animated arrows: down, multiply up-right, add down.
- 3:00 Worked example 2 card. The row "2, 0, -7, 3" with the 0 flashing yellow, then the bottom row "2, 4, 1 | 5" with "quotient" under 2, 4, 1 and "remainder" under 5. D highlighted. Red labels on A, B, C.
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Remainder = p(c). c makes the divisor 0. Remainder 0 means a factor. A 0 for every missing power." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers (Desmos is built into the online test).
- Type `p(x)=x^3+2x^2-5x+4`, then `p(-3)`: Desmos shows = 10.
- Type `q(x)=2x^3-7x+3`, then `q(2)`: Desmos shows = 5, the remainder from worked example 2.

## Practice prompt
Which of the following is a factor of x^3 - 3x^2 - 10x + 24?
A. x - 4
B. x + 2
C. x - 3
D. x + 4
Answer: A (x - 4). Test each choice with the factor theorem; x - c is a factor only if p(c) = 0. p(4) = 64 - 48 - 40 + 24 = 0, so x - 4 is a factor. B: p(-2) = -8 - 12 + 20 + 24 = 24. C: p(3) = 27 - 27 - 30 + 24 = -6. D: p(-4) = -64 - 48 + 40 + 24 = -48; 4 is a zero of p, but the factor for the zero 4 is x - 4, not x + 4.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
