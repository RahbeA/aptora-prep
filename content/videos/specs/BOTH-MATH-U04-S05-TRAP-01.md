---
video_id: BOTH-MATH-U04-S05-TRAP-01
title: Trap: Roots don't add like that
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S05]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student simplifies each radical first and adds only like radicals, never adding the numbers under different square root signs.

## Concepts
The square root of (a + b) is not the square root of a plus the square root of b.
Simplify a square root by pulling out a perfect square factor: square root of 50 = square root of (25 * 2) = 5 times square root of 2.
Like radicals have the same number under the root; add their coefficients the way you add like terms.

## Prerequisites
BOTH-MATH-U04-S05-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace adds under the root, 50 + 18 = 68, and picks B
- 0:25 Reveal: square root of 68 is about 8.2, but the sum is about 11.3
- 0:45 Correct solve: 5 root 2 plus 3 root 2 = 8 root 2
- 1:10 The other planted choices
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- Quick test of Ace's idea with small numbers: square root of 9 plus square root of 16 is 3 + 4 = 7, but square root of 25 is 5. So adding under the root fails.
- Estimates: square root of 50 is a bit over 7 and square root of 18 is a bit over 4, so the sum is a bit over 11. Square root of 68 is a bit over 8. Too small.
- Simplify each: 50 = 25 * 2, so square root of 50 = 5 root 2. 18 = 9 * 2, so square root of 18 = 3 root 2.
- Like radicals: 5 root 2 + 3 root 2 = 8 root 2, the same way 5k + 3k = 8k.
- Fix in one sentence: simplify each root alone, then add only roots with the same number inside.

## Worked examples
### Worked example 1 (test level)
On screen:
Which expression is equivalent to (square root of 50) + (square root of 18) ?
A) 8 * (square root of 2)
B) square root of 68
C) 15 * (square root of 2)
D) 16

Steps:
1. Square root of 50 = square root of 25 * square root of 2 = 5 root 2.
2. Square root of 18 = square root of 9 * square root of 2 = 3 root 2.
3. Add like radicals: 5 root 2 + 3 root 2 = 8 root 2.
4. Check by decimals: 7.071 + 4.243 = 11.314, and 8 * 1.4142 = 11.314.

Answer: A) 8 * (square root of 2).

Why the wrong choices are wrong:
- B) square root of 68: adds the numbers under the roots (about 8.25).
- C) 15 * (square root of 2): multiplies the coefficients 5 and 3 instead of adding them.
- D) 16: adds 5 + 3 and also adds root 2 + root 2 into root 4 = 2, giving 8 * 2.

## Traps to call out
- `radical_error` at 0:12 and 0:25: combining 50 and 18 under one root (choice B).
- `radical_error` at 1:10: combining root 2 + root 2 into root 4 (choice D).

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace slides both radicands under one big root sign, writes 68, taps B.
- 0:25 Number line from 0 to 12: markers at about 7.07 and 4.24 stack to about 11.31; a red marker at about 8.25 for root 68 falls short. Ace stares at the gap.
- 0:45 50 splits into 25 * 2 and 18 into 9 * 2; the perfect squares hop out as 5 and 3. Like radicals glow the same color, then merge to 8 root 2.
- 1:10 Tags on B, C and D.
- 1:35 Fix card: "Simplify each root. Add only matching roots."

## Desmos segment
None.

## Practice prompt
For x > 0, which expression is equivalent to the square root of (9x^2 + 16x^2) ?
A) 7x
B) 25x
C) 5x
D) 5x^2

Answer: C) 5x. Combine like terms inside first: 9x^2 + 16x^2 = 25x^2. Square root of 25x^2 = 5x (x > 0). A takes the root of each term and adds, 3x + 4x, which is the same trap. B forgets the root on 25. D takes the root of 25 but not of x^2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
