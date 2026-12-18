---
video_id: BOTH-MATH-U04-S02-TRAP-01
title: Trap: The term that went missing
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S02, BOTH-MATH-U04-S03, BOTH-MATH-U03-S03, BOTH-MATH-U11-S04, ACT-MATH-U02-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student expands squared binomials and other products without losing a term, especially the middle term of (a - b)^2.

## Concepts
(a - b)^2 means (a - b)(a - b), which has four products: a^2, -ab, -ab, b^2.
The two middle products combine into -2ab, so (a - b)^2 = a^2 - 2ab + b^2.
Squaring each term separately (a^2 + b^2 or a^2 - b^2) drops the middle term.
Count the products before combining so a missing one shows up.
Subtracting a whole product means the minus applies to every term of that product.

## Prerequisites
BOTH-MATH-U04-S02-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace squares 2x and -5 separately, drops the middle term, and picks A
- 0:25 Reveal: plug in x = 1 and his answer does not match
- 0:45 Where the term went: (2x - 5)(2x - 5) has four boxes, two of them -10x
- 1:05 Finish the problem: subtract all of x^2 - 9, and the other planted choices
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- The exponent applies to the whole binomial, not to each term separately. (2x - 5)^2 is (2x - 5) times (2x - 5).
- Four products: 2x times 2x = 4x^2; 2x times -5 = -10x; -5 times 2x = -10x; -5 times -5 = 25. Total 4x^2 - 20x + 25.
- Ace wrote 4x^2 + 25. The two -10x boxes are gone. That is the dropped term.
- (x + 3)(x - 3) = x^2 - 9. Here the middle products are +3x and -3x, which cancel; that is why the difference of squares has no middle term, and why students wrongly expect squares never to have one.
- Subtract all of x^2 - 9: 4x^2 - 20x + 25 - x^2 + 9 = 3x^2 - 20x + 34.
- Check with x = 1: (2 - 5)^2 - (4)(-2) = 9 + 8 = 17, and 3 - 20 + 34 = 17.
- The fix in one sentence: write the square as two factors and count four products before you combine.
- This trap also appears in factoring, systems word problems, circle equations and composite functions, wherever a binomial is squared or a product is expanded.

## Worked examples
### Worked example 1 (test level)
On screen:
Which expression is equivalent to (2x - 5)^2 - (x + 3)(x - 3)?
A) 3x^2 + 34
B) 3x^2 - 10x + 34
C) 3x^2 - 20x + 16
D) 3x^2 - 20x + 34

Steps:
1. Expand (2x - 5)^2 as (2x - 5)(2x - 5): 4x^2 - 10x - 10x + 25 = 4x^2 - 20x + 25.
2. Expand (x + 3)(x - 3): x^2 - 3x + 3x - 9 = x^2 - 9.
3. Subtract the whole product: 4x^2 - 20x + 25 - (x^2 - 9) = 4x^2 - 20x + 25 - x^2 + 9.
4. Combine: 3x^2 - 20x + 34.
5. Check with x = 1: original 9 - (4)(-2) = 17; answer 3 - 20 + 34 = 17.

Answer: D) 3x^2 - 20x + 34.

Why the wrong choices are wrong:
- A) 3x^2 + 34: squares 2x and -5 separately, dropping the -20x.
- B) 3x^2 - 10x + 34: keeps only one of the two -10x products instead of doubling.
- C) 3x^2 - 20x + 16: subtracts x^2 but not the -9, so -9 is added instead of +9.

## Traps to call out
- `dropped_term` at 0:12 and 0:45: the middle term -20x left out (choice A).
- `forgot_double` at 1:05: one -10x kept instead of -20x (choice B).
- `sign_error` at 1:05: the minus in front of (x^2 - 9) not applied to -9 (choice C).

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace writes 4x^2 + 25 with a confident flourish, finishes to 3x^2 + 34, and taps A.
- 0:25 Check panel with x = 1: original 17, Ace's answer 37. Red "not equal" sign. Ace leans in at the 37.
- 0:45 2 by 2 box model: top 2x and -5, side 2x and -5. Boxes 4x^2, -10x, -10x, 25. The two -10x boxes glow; a small -20x tile drops back into Ace's line.
- 1:05 Subtraction step with the minus sign shown multiplying both x^2 and -9 (two arrows). Final answer boxed with green check 17 = 17. Tags on A, B and C.
- 1:35 Fix card: "Square = two factors. Four boxes, then combine."

## Desmos segment
None.

## Practice prompt
The equation (x - 4)^2 = x^2 + bx + 16 is true for all values of x, where b is a constant. What is the value of b?

Answer: -8. (x - 4)(x - 4) = x^2 - 4x - 4x + 16 = x^2 - 8x + 16, so b = -8. Check with x = 1: (1 - 4)^2 = 9 and 1 - 8 + 16 = 9. Entering 0 comes from dropping the middle term; entering -4 keeps only one of the two -4x products.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
