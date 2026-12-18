---
video_id: BOTH-MATH-U04-S03-WALK-01
title: Factoring: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can factor a trinomial with a common factor by pulling out the GCF first and then factoring the simpler trinomial that is left.

## Concepts
Pull out the greatest common factor before anything else; the remaining trinomial is easier.
When the x^2 coefficient is 1, look for a pair whose product is the constant term and whose sum is the x coefficient.
Keep the GCF in front of the final answer.
Check by multiplying back out or by plugging in a value.

## Prerequisites
BOTH-MATH-U04-S03-EXP-01.

## Outline
- 0:00 The question on screen with its four choices
- 0:15 Plan: every coefficient is even, so pull out 2
- 0:35 2(x^2 + 4x - 77): product -77, sum 4
- 1:05 The pair 11 and -7, so 2(x + 11)(x - 7)
- 1:30 Check by expanding, and a plug-in check with x = 1
- 1:55 Why each wrong choice is tempting
- 2:35 Recap and practice prompt

## Script notes
- 2, 8 and -154 are all even, so 2 is a common factor: 2x^2 + 8x - 154 = 2(x^2 + 4x - 77).
- Now x^2 + 4x - 77: product -77, sum 4. The sum is positive, so the larger number in size is the positive one. 77 = 7 times 11, so the pairs are (77, -1) sum 76 and (11, -7) sum 4. The pair is 11 and -7.
- So x^2 + 4x - 77 = (x + 11)(x - 7), and the full answer is 2(x + 11)(x - 7).
- Expand to check: (x + 11)(x - 7) = x^2 - 7x + 11x - 77 = x^2 + 4x - 77; times 2 gives 2x^2 + 8x - 154.
- Plug-in check with x = 1: original 2 + 8 - 154 = -144; 2(12)(-6) = -144.
- The 2 matters: (x + 11)(x - 7) alone is half the original expression, so it is not equivalent.

## Worked examples
### Worked example 1 (test level)
On screen:
Which expression is equivalent to 2x^2 + 8x - 154?
A) 2(x + 11)(x - 7)
B) 2(x - 11)(x + 7)
C) (2x + 11)(x - 14)
D) (x + 11)(x - 7)

Steps:
1. GCF: 2. Write 2(x^2 + 4x - 77).
2. A pair with product -77 and sum 4: 11 and -7.
3. x^2 + 4x - 77 = (x + 11)(x - 7).
4. Answer: 2(x + 11)(x - 7).
5. Check by expanding: 2(x^2 + 4x - 77) = 2x^2 + 8x - 154. Check with x = 1: both give -144.

Answer: A) 2(x + 11)(x - 7).

Why the wrong choices are wrong:
- B) 2(x - 11)(x + 7): signs swapped; it expands to 2x^2 - 8x - 154.
- C) (2x + 11)(x - 14): the constants multiply to -154, but it expands to 2x^2 - 28x + 11x - 154 = 2x^2 - 17x - 154.
- D) (x + 11)(x - 7): drops the GCF 2; it expands to x^2 + 4x - 77, half the original.

## Traps to call out
- `sign_error` at 1:55: the right pair with flipped signs (choice B).
- `dropped_term` at 1:55: the common factor 2 left off the final answer (choice D).

## Visuals
- 0:00 Question card with choices A to D.
- 0:15 The coefficients 2, 8 and -154 each get a small "even" tag; the 2 slides out in front of new parentheses.
- 0:35 Product and sum table for -77: two rows, the row 11 and -7 (sum 4) lights green.
- 1:30 Expansion in a 2 by 2 box (x^2, -7x, 11x, -77), then times 2. Side panel: x = 1 check, both sides -144.
- 1:55 Red tags on B, C and D. Ace picks up choice D, notices the 2 lying on the floor, and puts D back.
- 2:35 Recap card: "GCF first, keep it in the answer. Then product and sum."

## Desmos segment
Optional check (BOTH-MATH-U04-S03 is desmos_able):
1. Line 1 type: `y=2x^2+8x-154` (press the right arrow after the exponent 2). A parabola opening up appears, crossing the x-axis at (-11, 0) and (7, 0). Zoom out until the bottom at (-2, -162) shows.
2. Line 2 type: `y=2(x+11)(x-7)`. It draws exactly on top of line 1, so the two expressions are equivalent.
3. Line 3 type: `y=(x+11)(x-7)`. This one is a wider parabola with the same x-intercepts but y-intercept -77 instead of -154, so it does not lie on top of line 1, showing choice D is not equivalent.

## Practice prompt
Which expression is equivalent to 5x^2 - 45?
A) 5(x - 3)^2
B) 5(x - 9)(x + 9)
C) 5(x + 3)(x - 3)
D) (5x - 3)(x + 3)

Answer: C) 5(x + 3)(x - 3). GCF 5: 5(x^2 - 9). x^2 - 9 is a difference of squares: (x + 3)(x - 3). Check: 5(x^2 - 9) = 5x^2 - 45. A expands to 5x^2 - 30x + 45. B expands to 5x^2 - 405. D expands to 5x^2 + 12x - 9.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
