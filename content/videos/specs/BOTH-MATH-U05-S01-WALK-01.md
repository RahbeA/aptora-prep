---
video_id: BOTH-MATH-U05-S01-WALK-01
title: Solving quadratics by factoring: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a factorable quadratic, keep track of both solutions, and use them to answer what the question actually asks.

## Concepts
Get zero on one side, factor, set each factor equal to 0.
When the x^2 term has coefficient 1, a pair with product c and sum b gives the factors.
A question about a combination of the solutions (a difference, a sum, a product) needs both solutions.
Read the final question line again before choosing.

## Prerequisites
BOTH-MATH-U05-S01-EXP-01.

## Outline
- 0:00 The question on screen; Ace circles "a > b" and nods
- 0:15 Step 1: the equation is already zero on one side
- 0:30 Step 2: find the factor pair for -35 that adds to 2
- 1:05 Step 3: factor and set each factor to 0
- 1:35 Step 4: name a and b, then compute a - b
- 2:05 Check and the wrong choices
- 2:40 Recap and practice prompt

## Script notes
- The solutions are the two values of x that make the equation true. The question names them a and b and says a is the larger one, so we need both.
- Factor pairs of -35: one number is positive and one is negative because the product is negative. The pairs are 1 and -35, -1 and 35, 5 and -7, -5 and 7. Only -5 and 7 add to 2.
- So x^2 + 2x - 35 = (x - 5)(x + 7). Setting x - 5 = 0 gives 5; setting x + 7 = 0 gives -7.
- a is the larger solution, so a = 5 and b = -7. Then a - b = 5 - (-7) = 12. Subtracting a negative means adding.
- The distance between the two roots is always a positive number, which is a quick sense check.

## Worked examples
### Worked example 1 (test level)
On screen:
x^2 + 2x - 35 = 0
The solutions to the equation above are a and b, where a > b. What is the value of a - b?
A) -2
B) 2
C) 12
D) 35

Steps:
1. The equation already has 0 on the right.
2. Find two numbers that multiply to -35 and add to 2: 7 and -5.
3. Factor: (x + 7)(x - 5) = 0.
4. x + 7 = 0 gives x = -7. x - 5 = 0 gives x = 5.
5. a is the larger: a = 5, b = -7.
6. a - b = 5 - (-7) = 5 + 7 = 12.
7. Check: 25 + 10 - 35 = 0 and 49 - 14 - 35 = 0.

Answer: C) 12.

Why the wrong choices are wrong:
- A) -2: computes 5 + (-7), the sum of the roots, instead of the difference.
- B) 2: treats 5 - (-7) as 5 - 7 and then drops the sign; the minus of a negative was not turned into a plus.
- D) 35: uses the constant term of the equation instead of solving it.

## Traps to call out
- `sign_error` at 1:35: writing 5 - (-7) as 5 - 7 leads to the 2 or -2 choices.
- `missed_root` at 1:05: finding only x = 5 leaves no b to subtract.

## Visuals
- 0:00 Question card with choices A to D. Ace circles "a > b" with a marker.
- 0:30 Factor pair table for -35: (1, -35), (-1, 35), (5, -7), (-5, 7) with sums -34, 34, -2, 2. The last row glows.
- 1:05 Factored form with each factor in its own color, arrows down to x = 5 and x = -7.
- 1:35 Number line from -10 to 10 with dots at -7 and 5 and a bracket labeled "12 units apart". Labels "b" under -7 and "a" under 5.
- 2:05 Check panel with both substitutions equal to 0.
- 2:40 Recap card: "Find both roots. Then answer the question asked."

## Desmos segment
None.

## Practice prompt
Find the product of the two solutions of x^2 - 11x + 28 = 0.

Answer: 28. The pair -4 and -7 has product 28 and sum -11, so (x - 4)(x - 7) = 0, giving x = 4 and x = 7. Their product is 4 times 7 = 28. Check: 16 - 44 + 28 = 0 and 49 - 77 + 28 = 0.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
