---
video_id: BOTH-MATH-U04-S03-EXP-01
title: Factoring: common factors, difference of squares and trinomials
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can factor an expression completely by pulling out the greatest common factor first, then using the difference of squares or the trinomial pattern on what remains.

## Concepts
Factoring is multiplying in reverse: rewrite a sum as a product that is equivalent to it.
Step 1, always: pull out the greatest common factor (GCF), the largest number and variable part that divides every term.
Difference of squares: a^2 - b^2 = (a - b)(a + b). A sum of squares such as x^2 + 16 does not factor this way.
Trinomial with leading coefficient 1: look for a pair whose product is the constant term and whose sum is the x coefficient; those two numbers go into the two binomials.
Trinomial ax^2 + bx + c with a not 1: look for a pair whose product is a times c and whose sum is b, split the middle term, and group.
Completely factored means no factor can be factored further.
Check by multiplying the factors back out.

## Prerequisites
BOTH-MATH-U04-S02 (video BOTH-MATH-U04-S02-EXP-01).

## Outline
- 0:00 Hook: x^2 + 3x - 40 and four factored choices; viewer picks
- 0:20 Factoring is multiplying backward; check by expanding
- 0:40 The product and sum hunt when the x^2 coefficient is 1
- 1:15 Worked example 1 solved, wrong choices explained
- 1:55 Greatest common factor first
- 2:25 Difference of squares pattern, and why x^2 + 16 does not factor
- 2:55 Worked example 2 (test level): GCF, then difference of squares
- 3:50 "Completely": why stopping early is wrong
- 4:15 Leading coefficient not 1: split the middle term (practice prompt setup)
- 4:35 Recap and practice prompt

## Script notes
- To factor is to write an expression as a product. Every factoring answer can be checked by multiplying back out.
- Greatest common factor: the biggest number and the highest power of each variable that divide every term. In 3x^3 - 48x, every term has a 3 and an x, so the GCF is 3x: 3x^3 - 48x = 3x(x^2 - 16).
- Difference of squares: something squared minus something squared. x^2 - 16 is x^2 - 4^2, so it factors as (x - 4)(x + 4). The middle products -4x and +4x cancel when you expand, which is why there is no middle term.
- A sum of squares, x^2 + 16, does not factor using real numbers.
- When the x^2 coefficient is 1, list factor pairs of the constant term and look for the pair whose sum is the x coefficient. For x^2 + 3x - 40, the constant is -40 and the x coefficient is 3: the pair 8 and -5 has product -40 and sum 3. So x^2 + 3x - 40 = (x + 8)(x - 5).
- Signs: if c is negative, one number is positive and one negative; the larger one in size takes the sign of b.
- For ax^2 + bx + c with a not 1, multiply a times c, find two numbers with that product and sum b, split bx into two terms, then factor by grouping. Example method for 2x^2 + 7x - 15 is the practice prompt.
- Completely factored: after the GCF, look again. 3x(x^2 - 16) is equivalent but not complete, because x^2 - 16 still factors.

## Worked examples
### Worked example 1 (easy)
On screen:
Which expression is equivalent to x^2 + 3x - 40?
A) (x - 8)(x + 5)
B) (x + 8)(x - 5)
C) (x + 10)(x - 4)
D) (x + 20)(x - 2)

Steps:
1. Look for a pair with product -40 and sum 3.
2. Factor pairs of -40 with the negative on the smaller number: (40, -1) sum 39; (20, -2) sum 18; (10, -4) sum 6; (8, -5) sum 3. Found it: 8 and -5.
3. So x^2 + 3x - 40 = (x + 8)(x - 5).
4. Check: (x + 8)(x - 5) = x^2 - 5x + 8x - 40 = x^2 + 3x - 40.

Answer: B) (x + 8)(x - 5).

Why the wrong choices are wrong:
- A) (x - 8)(x + 5): product -40 but sum -3; signs swapped.
- C) (x + 10)(x - 4): product -40 but sum 6.
- D) (x + 20)(x - 2): product -40 but sum 18.

### Worked example 2 (test level)
On screen:
Which expression is the complete factorization of 3x^3 - 48x?
A) 3x(x - 4)^2
B) 3x(x^2 - 16)
C) 3x(x - 4)(x + 4)
D) 3(x - 4)(x + 4)

Steps:
1. GCF: every term has 3 and x. Pull out 3x: 3x^3 - 48x = 3x(x^2 - 16).
2. x^2 - 16 = x^2 - 4^2, a difference of squares: (x - 4)(x + 4).
3. Complete factorization: 3x(x - 4)(x + 4).
4. Check: (x - 4)(x + 4) = x^2 - 16, and 3x(x^2 - 16) = 3x^3 - 48x.

Answer: C) 3x(x - 4)(x + 4).

Why the wrong choices are wrong:
- A) 3x(x - 4)^2: (x - 4)^2 = x^2 - 8x + 16, not x^2 - 16, so this is not even equivalent.
- B) 3x(x^2 - 16): equivalent, but x^2 - 16 still factors, so it is not complete.
- D) 3(x - 4)(x + 4): drops the x from the GCF; it expands to 3x^2 - 48.

## Traps to call out
- `sign_error` at 1:15: the right numbers with the wrong signs (choice A in example 1).
- `partial_step` at 3:50: stopping at 3x(x^2 - 16) (choice B in example 2).
- `dropped_term` at 3:50: losing the x from the common factor (choice D in example 2).

## Visuals
- 0:00 Question card for worked example 1 with a short countdown ring.
- 0:20 Two-way arrow: "multiply" pointing right from (x + 8)(x - 5) to x^2 + 3x - 40, "factor" pointing left.
- 0:40 Product and sum table for -40: four rows of pairs with their sums; the row 8 and -5 (sum 3) lights green.
- 1:55 3x^3 - 48x with 3x highlighted in both terms, then pulled out in front of the parentheses.
- 2:25 Pattern card: "a^2 - b^2 = (a - b)(a + b)". Below it, x^2 + 16 with a gray "does not factor (real numbers)" stamp.
- 2:55 Worked example 2 card; three steps appear in sequence.
- 3:50 Choice B shown with a magnifying glass over x^2 - 16 and the label "still factors". Ace taps B, the magnifying glass appears, and he shrugs and moves to C.
- 4:15 Split the middle card for 2x^2 + 7x - 15: "a times c = -30; find two numbers with product -30 and sum 7".
- 4:35 Recap card: "GCF first. Then difference of squares or product and sum. Check by multiplying."

## Desmos segment
None.

## Practice prompt
Which expression is a factor of 2x^2 + 7x - 15?
A) x - 5
B) 2x + 3
C) x + 3
D) 2x - 3

Answer: D) 2x - 3. a times c = 2 times -15 = -30. Two numbers with product -30 and sum 7: 10 and -3. Split: 2x^2 + 10x - 3x - 15. Group: 2x(x + 5) - 3(x + 5) = (2x - 3)(x + 5). Check: 2x^2 + 10x - 3x - 15 = 2x^2 + 7x - 15. The zeros of 2x^2 + 7x - 15 are 3/2 and -5, so A (zero 5), B (zero -3/2) and C (zero -3) are not factors.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
