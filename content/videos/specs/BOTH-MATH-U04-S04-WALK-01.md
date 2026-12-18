---
video_id: BOTH-MATH-U04-S04-WALK-01
title: Exponent rules: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve an equation with powers of different bases by rewriting both sides with the same base and setting the exponents equal.

## Concepts
Rewrite every power with a common base (here 2, since 4 = 2^2).
Use the power of a power rule to rewrite 4^3 as 2^6.
Use the product rule to combine the left side into one power of 2.
If 2^m = 2^n, then m = n.

## Prerequisites
BOTH-MATH-U04-S04-EXP-01.

## Outline
- 0:00 The question on screen with its four choices
- 0:15 Plan: 4 is a power of 2, so write everything in base 2
- 0:35 4^3 = (2^2)^3 = 2^6
- 1:00 Product rule: 2^x * 2^6 = 2^(x + 6)
- 1:20 Set exponents equal: x + 6 = 11, so x = 5
- 1:40 Check by computing both sides
- 1:55 Why each wrong choice is tempting
- 2:35 Recap and practice prompt

## Script notes
- Common base: two powers can be compared exponent to exponent only when their bases match. 4 = 2^2, so 4 is a power of 2.
- 4^3 = (2^2)^3. Power of a power multiplies: 2^(2 * 3) = 2^6. Quick sense check: 4^3 = 64 and 2^6 = 64.
- Left side: 2^x * 2^6 = 2^(x + 6), product rule.
- Now 2^(x + 6) = 2^11, so x + 6 = 11 and x = 5.
- Check: 2^5 * 4^3 = 32 * 64 = 2048, and 2^11 = 2048.

## Worked examples
### Worked example 1 (test level)
On screen:
2^x * 4^3 = 2^11
What is the value of x?
A) 5
B) 8
C) 17
D) 6

Steps:
1. Rewrite 4 as 2^2: 4^3 = (2^2)^3 = 2^6.
2. Combine the left side: 2^x * 2^6 = 2^(x + 6).
3. Set exponents equal: x + 6 = 11.
4. Subtract 6: x = 5.
5. Check: 32 * 64 = 2048 = 2^11.

Answer: A) 5.

Why the wrong choices are wrong:
- B) 8: treats 4^3 as if it were 2^3, so x + 3 = 11.
- C) 17: adds 6 to 11 instead of subtracting.
- D) 6: rewrites (2^2)^3 as 2^(2 + 3) = 2^5, so x + 5 = 11.

## Traps to call out
- `exponent_rule` at 1:55: choice D adds the exponents in a power of a power, and choice B ignores that 4 is 2^2.

## Visuals
- 0:00 Equation card 2^x * 4^3 = 2^11 with choices A to D.
- 0:15 The 4 glows and transforms into 2^2 inside parentheses.
- 0:35 (2^2)^3 expands to three groups of two 2's, counter shows 6. Side note: 64 = 64.
- 1:00 Left side collapses into 2^(x + 6); the two bases line up with the right side's 2.
- 1:20 Exponents drop down into the equation x + 6 = 11; x = 5 boxed.
- 1:40 Check panel: 32 * 64 = 2048 beside 2^11 = 2048, green check. Ace nods once.
- 1:55 Tags on B, C and D.

## Desmos segment
None.

## Practice prompt
For x greater than 1, (x^a)^3 * x^2 = x^14. What is the value of a?
A) 9
B) 12
C) 16/3
D) 4

Answer: D) 4. (x^a)^3 = x^(3a), and x^(3a) * x^2 = x^(3a + 2). So 3a + 2 = 14, 3a = 12, a = 4. A adds 3 instead of multiplying (a + 3 + 2 = 14). B stops at 3a = 12. C adds 2 to 14 instead of subtracting (3a = 16).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
