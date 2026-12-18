---
video_id: BOTH-MATH-U06-S04-WALK-01
title: Polynomial and rational functions: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can factor a cubic with no constant term, find every x-intercept, and avoid dropping the zero that comes from the common factor x.

## Concepts
- Greatest common factor first: x^3 + 3x^2 - 28x = x(x^2 + 3x - 28).
- Then factor the quadratic: the pair with product -28 and sum 3 is 7 and -4.
- Every factor gives a zero, including the lone x, which gives x = 0.
- An x-intercept is written as a point (c, 0).

## Prerequisites
BOTH-MATH-U06-S04-EXP-01. Course prerequisite: BOTH-MATH-U05-S01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Plan: pull out x, factor the quadratic, set each factor to 0.
- 0:35 Step 1: x(x^2 + 3x - 28).
- 1:00 Step 2: x(x + 7)(x - 4).
- 1:25 Step 3: zeros 0, -7, 4; intercepts (0, 0), (-7, 0), (4, 0).
- 1:50 Why each wrong choice is wrong.
- 2:30 Desmos check.
- 2:45 Recap and practice prompt.

## Script notes
- No constant term means every term has an x, so x is a common factor. Pulling it out is not dividing by x; dividing would lose the zero at x = 0.
- Look for a pair with product -28 and sum 3: 7 and -4, since (7)(-4) = -28 and 7 + (-4) = 3.
- Check by expanding: (x + 7)(x - 4) = x^2 - 4x + 7x - 28 = x^2 + 3x - 28. Times x gives x^3 + 3x^2 - 28x.
- A cubic has at most 3 real zeros, so finding 3 tells you you are done.

## Worked examples
### The problem
On screen: The function p is defined by p(x) = x^3 + 3x^2 - 28x. Which of the following lists all the x-intercepts of the graph of y = p(x) in the xy-plane?
A. (7, 0) and (-4, 0)
B. (0, 0), (-7, 0), and (4, 0)
C. (0, 0), (7, 0), and (-4, 0)
D. (-7, 0) and (4, 0)
- Step 1: p(x) = x(x^2 + 3x - 28).
- Step 2: p(x) = x(x + 7)(x - 4).
- Step 3: x = 0, x + 7 = 0 gives -7, x - 4 = 0 gives 4.
- Answer: B.
- A: drops x = 0 and flips the signs of the other two.
- C: keeps x = 0 but flips the signs of -7 and 4. Check: p(7) = 343 + 147 - 196 = 294, not 0.
- D: correct quadratic zeros but drops x = 0, from dividing by x instead of factoring it out.

## Traps to call out
- `missed_root` at 1:50: choice D divides out x and loses the zero at 0.
- `sign_error` at 1:50: choices A and C read the numbers in the factors without flipping signs.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices.
- 0:15 Three-step plan: "pull out x", "factor", "each factor = 0".
- 0:35 "x^3 + 3x^2 - 28x" with the x in each term glowing, then "x(x^2 + 3x - 28)".
- 1:00 A small product-sum box: "product -28, sum 3: 7 and -4". Then "x(x + 7)(x - 4)".
- 1:25 Three factor bubbles: "x: 0", "(x + 7): -7", "(x - 4): 4". Graph of y = x^3 + 3x^2 - 28x, x from -9 to 6, y from -50 to 120, with points (-7, 0), (0, 0), (4, 0). Choice B highlights.
- 1:50 Ace had circled D. He looks at the graph, spots the curve passing through the origin, and moves to B. Red labels: A "dropped 0, signs flipped", C "signs flipped", D "dropped 0".
- 2:30 Desmos screen.
- 2:45 Recap: "Common factor first. Every factor is a zero." Practice card.

## Desmos segment
- Type `p(x)=x^3+3x^2-28x`. The cubic appears.
- Tap the gray x-intercepts: (-7, 0), (0, 0), (4, 0).

## Practice prompt
The function q is defined by q(x) = (x - 6)/(x^2 - 9). What is the x-coordinate of the x-intercept of the graph of y = q(x)? (Student-produced response.)
Answer: 6. q(x) = 0 when the numerator x - 6 = 0, so x = 6, and the denominator there is 36 - 9 = 27, not 0. The values 3 and -3 make the denominator 0; they are vertical asymptotes, not intercepts.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
