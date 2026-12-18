---
video_id: BOTH-MATH-U04-S02-WALK-01
title: Multiplying polynomials: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find one coefficient of a product of polynomials by collecting only the products that land on that power of x, and check it against the full expansion.

## Concepts
In ax^3 + bx^2 + cx + d, each letter is the coefficient of one power of x; d is the constant term.
A trinomial times a binomial gives 3 times 2 = 6 products.
To find one coefficient, find every product whose exponents add to that power.
Combine those products, keeping each sign.

## Prerequisites
BOTH-MATH-U04-S02-EXP-01.

## Outline
- 0:00 The question on screen with its four choices
- 0:15 What c means: the coefficient of x in the expanded product
- 0:35 Box model, 3 by 2: all six products
- 1:15 Which boxes make x terms: -3x times 1 and 2 times 2x
- 1:40 Combine: -3x + 4x = x, so c = 1
- 2:00 Full expansion as a check, and why each wrong choice is tempting
- 2:40 Recap and practice prompt

## Script notes
- Coefficient: the number in front of a variable part. In ax^3 + bx^2 + cx + d, c is the number multiplying x.
- Only products whose exponents add to 1 make an x term. x^2 times anything gives x^2 or higher, so the x^2 row cannot make an x term.
- In the -3x row: -3x times 2x is -6x^2 and -3x times 1 is -3x. In the 2 row: 2 times 2x is 4x and 2 times 1 is 2.
- So the x terms are -3x and 4x, which combine to x. The coefficient is 1 (when no number is written in front of x, the coefficient is 1).
- Full expansion as a check: 2x^3 + x^2 - 6x^2 - 3x + 4x + 2 = 2x^3 - 5x^2 + x + 2. Check with x = 1: (1 - 3 + 2)(3) = 0 and 2 - 5 + 1 + 2 = 0. Check with x = 2: (0)(5) = 0 and 16 - 20 + 2 + 2 = 0. One more with x = -1: (6)(-1) = -6 and -2 - 5 - 1 + 2 = -6.

## Worked examples
### Worked example 1 (test level)
On screen:
The expression (x^2 - 3x + 2)(2x + 1) can be written as ax^3 + bx^2 + cx + d, where a, b, c and d are constants. What is the value of c?
A) 1
B) -3
C) 4
D) 7

Steps:
1. Set up a 3 by 2 box: side x^2, -3x, 2; top 2x and 1.
2. Fill the boxes: 2x^3, x^2; -6x^2, -3x; 4x, 2.
3. The x terms are -3x and 4x.
4. Combine: -3x + 4x = 1x. So c = 1.
5. Full expansion: 2x^3 - 5x^2 + x + 2. Check with x = -1: (1 + 3 + 2)(-1) = -6 and -2 - 5 - 1 + 2 = -6.

Answer: A) 1.

Why the wrong choices are wrong:
- B) -3: drops the 4x product from the 2 row.
- C) 4: drops the -3x product from the -3x row.
- D) 7: writes -3x times 1 as +3x, so 3x + 4x = 7x.

## Traps to call out
- `dropped_term` at 1:15 and 2:00: leaving out one of the two x products (choices B and C).
- `sign_error` at 2:00: the -3x losing its negative (choice D).

## Visuals
- 0:00 Question card with choices A to D.
- 0:15 The target form ax^3 + bx^2 + cx + d with the c highlighted and an arrow labeled "number on x".
- 0:35 3 by 2 box model filling in one cell at a time; "6 products" counter ticks to 6.
- 1:15 The -3x and 4x cells glow green; every other cell dims.
- 1:40 -3x + 4x = x, with a small "1" appearing in front of x.
- 2:00 Full expansion line and check panel (x = -1, both sides -6). Ace reaches for choice D, sees the -3x cell turn red when he flips its sign, and pulls his hand back.
- 2:40 Recap card: "Find the boxes that make the power you want. Keep their signs."

## Desmos segment
None.

## Practice prompt
The expression (x + 3)(x^2 - x + 4) can be written as x^3 + bx^2 + cx + d, where b, c and d are constants. What is the value of b?
A) -1
B) 4
C) 2
D) 3

Answer: C) 2. The x^2 terms come from x times -x = -x^2 and 3 times x^2 = 3x^2. Combine: -x^2 + 3x^2 = 2x^2, so b = 2. Full expansion: x^3 - x^2 + 4x + 3x^2 - 3x + 12 = x^3 + 2x^2 + x + 12. Check with x = 1: (4)(4) = 16 and 1 + 2 + 1 + 12 = 16. A drops 3x^2. D drops -x^2. B writes x times -x as +x^2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
