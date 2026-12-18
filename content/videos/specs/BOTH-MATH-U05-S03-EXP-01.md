---
video_id: BOTH-MATH-U05-S03-EXP-01
title: Completing the square
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can complete the square to rewrite a quadratic expression as (x + h)^2 + k, and use that form to solve a quadratic equation exactly.

## Concepts
A perfect square trinomial is x^2 + bx + (b/2)^2, which equals (x + b/2)^2.
To complete the square: take half of b, square it, add it and subtract it.
The result (x + h)^2 + k is called vertex form.
To solve (x + h)^2 = q, take the square root of both sides: x + h = plus or minus the square root of q.

## Prerequisites
BOTH-MATH-U04-S02 (squaring binomials). Helpful: BOTH-MATH-U05-S02 (video BOTH-MATH-U05-S02-EXP-01).

## Outline
- 0:00 Hook: the test-level equation on screen; Ace tries to factor x^2 - 12x + 29, finds no pair, and frowns
- 0:20 Perfect squares: (x + 4)^2 = x^2 + 8x + 16, and the pattern "half, then square"
- 1:00 Worked example 1 (easy): rewrite x^2 + 8x + 3
- 2:10 Solving by completing the square
- 2:30 Worked example 2 (test level): x^2 - 10x + 18 = 0
- 3:50 Why each wrong choice is tempting
- 4:30 Recap and practice prompt

## Script notes
- A perfect square trinomial is a three-term expression that is a binomial squared. (x + 4)^2 = x^2 + 8x + 16: the middle coefficient 8 is twice 4, and the last term 16 is 4 squared.
- So for x^2 + bx, the missing piece is (b/2)^2: half of b, then square it.
- Adding a number changes the expression, so add it and subtract it in the same step. The value stays the same; only the look changes.
- Vertex form (x + h)^2 + k is useful because the squared part is never negative, and because it solves easily.
- To solve, isolate the square, then take square roots. A positive number has two square roots, one positive and one negative, so keep the plus or minus.

## Worked examples
### Worked example 1 (easy)
On screen:
Which expression is equivalent to x^2 + 8x + 3?
A) (x + 4)^2 + 19
B) (x + 8)^2 - 61
C) (x + 4)^2 - 13
D) (x - 4)^2 - 13

Steps:
1. b = 8. Half of 8 is 4; 4^2 = 16.
2. Add and subtract 16: x^2 + 8x + 16 - 16 + 3.
3. Group: (x + 4)^2 - 16 + 3 = (x + 4)^2 - 13.
4. Check by expanding: x^2 + 8x + 16 - 13 = x^2 + 8x + 3.

Answer: C) (x + 4)^2 - 13.

Why the wrong choices are wrong:
- A) (x + 4)^2 + 19: adds 16 instead of subtracting it. Expands to x^2 + 8x + 35.
- B) (x + 8)^2 - 61: uses all of 8 instead of half. Expands to x^2 + 16x + 3.
- D) (x - 4)^2 - 13: wrong sign inside. Expands to x^2 - 8x + 3.

### Worked example 2 (test level)
On screen:
What are the solutions to x^2 - 12x + 29 = 0?
A) x = 6 plus or minus the square root of 7
B) x = -6 plus or minus the square root of 7
C) x = 6 plus or minus the square root of 65
D) x = 12 plus or minus the square root of 7

Steps:
1. Move the constant: x^2 - 12x = -29.
2. Half of -12 is -6; (-6)^2 = 36. Add 36 to both sides: x^2 - 12x + 36 = 7.
3. Write the square: (x - 6)^2 = 7.
4. Square roots: x - 6 = plus or minus the square root of 7.
5. Add 6: x = 6 plus or minus the square root of 7.
6. Check with decimals: 6 + 2.646 = 8.646; 8.646^2 is about 74.75, and 74.75 - 103.75 + 29 = 0.

Answer: A) x = 6 plus or minus the square root of 7.

Why the wrong choices are wrong:
- B) -6 plus or minus the square root of 7: the sign flip; the square (x - 6)^2 is centered at 6, not -6.
- C) 6 plus or minus the square root of 65: adds 36 to the left side only, then 36 + 29 = 65.
- D) 12 plus or minus the square root of 7: uses the whole coefficient 12 instead of half.

## Traps to call out
- `sign_error` at 3:50: writing x = -6 from (x - 6)^2 (choice B in worked example 2) or (x - 4)^2 (choice D in worked example 1).
- `dropped_term` at 1:00: adding 16 to make the square but not subtracting it back (choice A in worked example 1).

## Visuals
- 0:00 Question card for worked example 2. Ace writes "( x  )( x  )", tries pairs for 18, crosses them out, and frowns.
- 0:20 Area model: an x by x square, two 4 by x strips, and the missing 4 by 4 corner shaded yellow with the label "16". Caption: "Half of 8, then square it".
- 1:00 Three lines building the rewrite, with +16 and -16 in matching yellow.
- 2:30 Steps of worked example 2, one per line; "plus or minus" shown as a bold callout at step 4.
- 3:50 Wrong-choice panel, each choice with a one-line reason. Ace gives a thumbs up at choice A.
- 4:30 Recap card: "Half of b. Square it. Add it and take it away. Keep plus or minus."

## Desmos segment
None.

## Practice prompt
The expression x^2 + 14x + 40 can be written as (x + h)^2 + k, where h and k are constants. What is the value of k?

Answer: -9. Half of 14 is 7 and 7^2 = 49. x^2 + 14x + 40 = (x^2 + 14x + 49) - 49 + 40 = (x + 7)^2 - 9. Check: x^2 + 14x + 49 - 9 = x^2 + 14x + 40.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
