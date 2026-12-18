---
video_id: ACT-MATH-U02-S04-WALK-01
title: Logarithms and solving exponential equations: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve an exponential equation whose bases are a fraction and a whole number by writing both as powers of the same base, multiplying out the exponents, and setting them equal.

## Concepts
- Write both sides with the same base. A fraction like 1/2 is a power with a negative exponent: 1/2 = 2^-1.
- Raising a power to another power: (2^a)^b = 2^(ab), so the exponents get multiplied, every term of them.
- With the same base on both sides, the exponents must be equal.
- Check by substituting the answer back into the original equation.

## Prerequisites
ACT-MATH-U02-S04-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:10 Step 1: write both bases as powers of 2: 1/2 = 2^-1 and 16 = 2^4.
- 0:35 Step 2: multiply out the exponents: 2^(-x) = 2^(4x - 20).
- 1:00 Step 3: match the exponents: -x = 4x - 20, so x = 4.
- 1:20 Step 4: check: (1/2)^4 = 1/16 and 16^(-1) = 1/16.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- The two bases look unrelated, 1/2 and 16, but both are powers of 2. 16 = 2^4. And 1/2 = 2^-1, because a negative exponent means "one over": 2^-1 = 1/2.
- Left side: (1/2)^x = (2^-1)^x = 2^(-x). The negative sign comes along.
- Right side: 16^(x - 5) = (2^4)^(x - 5) = 2^(4(x - 5)) = 2^(4x - 20). The 4 multiplies both the x and the -5.
- Same base, so the exponents match: -x = 4x - 20. Add x to both sides: 0 = 5x - 20. So 5x = 20 and x = 4.
- Check: (1/2)^4 = 1/16. And 16^(4 - 5) = 16^(-1) = 1/16. Equal.
- Taking logs of both sides works too, but matching bases keeps everything exact here.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Plugging each choice into both sides on a calculator is a fine backup.

## Worked examples
### The problem
On screen: What value of x satisfies the equation (1/2)^x = 16^(x - 5)?
A. 4
B. 1
C. 20/3
D. 10/3
- Rewrite with base 2: 1/2 = 2^-1 and 16 = 2^4.
- Left: (2^-1)^x = 2^(-x). Right: (2^4)^(x - 5) = 2^(4x - 20).
- Set the exponents equal: -x = 4x - 20.
- Solve: 20 = 5x, so x = 4.
- Check: (1/2)^4 = 1/16 and 16^(-1) = 1/16.
- Answer: A (4).
- B: multiplies only the x by 4 and writes 4x - 5, so -x = 4x - 5 and x = 1. C: drops the negative and writes the left side as 2^x, so x = 4x - 20 and x = 20/3. D: writes 16 as 2^2 instead of 2^4, so -x = 2x - 10 and x = 10/3.

## Traps to call out
- `distribution_error` at 0:35 and 1:40: choice B multiplies only part of x - 5 by 4.
- `sign_error` at 0:10 and 1:40: choice C loses the negative exponent from 1/2 = 2^-1.
- `arithmetic_error` at 1:40: choice D uses the wrong power of 2 for 16.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:10 Two conversion tiles: "1/2 = 2^-1" and "16 = 2^4 (2 x 2 x 2 x 2)".
- 0:35 Exponent lines: "(2^-1)^x = 2^(-x)" and "(2^4)^(x - 5) = 2^(4x - 20)", with two arrows from the 4 to the x and to the -5.
- 1:00 The two exponents boxed and set equal: "-x = 4x - 20", then "20 = 5x", then "x = 4".
- 1:20 Check card: "(1/2)^4 = 1/16" and "16^(-1) = 1/16" with green checks. Choice A highlighted. Ace balances two 1/16 tiles on a scale, nonverbal.
- 1:40 Red labels: B "4 hit only the x", C "lost the negative", D "16 is 2^4, not 2^2".
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:45 Recap: "Same base. Multiply out the exponents. Set them equal. Check." Practice prompt card.

## Desmos segment
None.

## Practice prompt
What value of x satisfies the equation 8^(2x) = 32^(x + 3)?

Answer: 15. Base 2: 8 = 2^3 and 32 = 2^5. Left: 2^(6x). Right: 2^(5x + 15). Set equal: 6x = 5x + 15, so x = 15. Check: 8^30 = 2^90 and 32^18 = 2^90. Writing 5(x + 3) as 5x + 3 gives the wrong answer 3.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
