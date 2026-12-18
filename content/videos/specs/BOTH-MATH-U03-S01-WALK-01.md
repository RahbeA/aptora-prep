---
video_id: BOTH-MATH-U03-S01-WALK-01
title: Solving a system of two linear equations: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a test-level system that contains fractions by clearing the fractions first, then substituting, and can reject answer choices that satisfy only one equation.

## Concepts
Clear fractions by multiplying every term of the equation, constant included, by the least common denominator.
Substitution: solve the simpler equation for one variable and put that expression into the other equation.
A solution must make both original equations true.
Ordered pairs are written (x, y), x first.

## Prerequisites
BOTH-MATH-U03-S01 (video BOTH-MATH-U03-S01-EXP-01).

## Outline
- 0:00 The question on screen with four ordered-pair choices; Ace checks choice D in the second equation, nods, and circles it
- 0:15 Plan: clear the fractions, then substitute
- 0:35 Multiply the first equation by 6, every term
- 1:00 Solve x - y = 4 for x and substitute
- 1:35 Find y, then x; write the pair in (x, y) order
- 2:00 Check in both original equations; why each wrong choice is wrong
- 2:40 Recap and practice prompt

## Script notes
- The least common denominator (LCD) is the smallest number that every denominator divides into. For 2 and 3 it is 6.
- Multiply every term by 6, including the 7 on the right. Skipping the 7 is the most common slip here, and it leads straight to a trap choice.
- The second equation, x - y = 4, is the easy one to rearrange: add y to both sides to get x = y + 4.
- Substituting means writing (y + 4) in place of x, in parentheses, so the 3 multiplies both terms.
- Check in the original equations, not in the cleaned-up ones, so a slip in clearing fractions gets caught.
- An ordered pair lists x first. Choice B has the right numbers in the wrong order.

## Worked examples
### Worked example 1 (test level)
On screen:
(1/2)x + (1/3)y = 7
x - y = 4
Which ordered pair (x, y) is the solution to the system of equations above?
A) (3, -1)
B) (6, 10)
C) (10, 6)
D) (12, 8)

Steps:
1. The LCD of 2 and 3 is 6. Multiply every term of the first equation by 6: 3x + 2y = 42.
2. Solve the second equation for x: x = y + 4.
3. Substitute: 3(y + 4) + 2y = 42.
4. Distribute: 3y + 12 + 2y = 42.
5. Combine like terms: 5y + 12 = 42.
6. Subtract 12: 5y = 30, so y = 6.
7. Then x = 6 + 4 = 10. The pair is (10, 6).
8. Check in the originals: (1/2)(10) + (1/3)(6) = 5 + 2 = 7, true. 10 - 6 = 4, true.

Answer: C) (10, 6).

Why the wrong choices are wrong:
- A) (3, -1): multiplies the fraction terms by 6 but leaves the 7, getting 3x + 2y = 7. Then 5y + 12 = 7 gives y = -1 and x = 3. In the original first equation, (1/2)(3) + (1/3)(-1) = 3/2 - 1/3 = 7/6, not 7.
- B) (6, 10): the right numbers in the wrong order. With x = 6 and y = 10, x - y = -4, not 4.
- D) (12, 8): 12 - 8 = 4, so it passes the second equation, but (1/2)(12) + (1/3)(8) = 6 + 8/3 = 26/3, not 7.

## Traps to call out
- `partial_check` at 0:00 and 2:00: choice D passes x - y = 4 and fails the first equation.
- `partial_division` at 0:35: multiplying only the fraction terms by 6 and not the constant 7 (choice A).
- `substitution_error` at 1:35: putting the values in the wrong slots of the ordered pair (choice B).

## Visuals
- 0:00 Question card. Ace taps choice D, mouths "12 minus 8 is 4", and circles it.
- 0:35 Arrows from a "x 6" tag to each of the three terms of the first equation; the 7 flashes when its arrow lands. Result line: 3x + 2y = 42.
- 1:00 The expression y + 4 slides into the x slot of 3x + 2y = 42 inside parentheses.
- 1:35 Algebra lines stacked, each with its move in the margin. The pair (10, 6) appears with "x" and "y" labels above each number.
- 2:00 Check table: rows for the two original equations, columns for each choice A to D; only the C column has two green checks. The D column shows one green check and one red cross. Ace looks at his circled D, then erases the circle.
- 2:40 Recap card: "Clear every term. Substitute in parentheses. Check both equations."

## Desmos segment
Optional check after 2:00.
1. Line 1 type: `(1/2)x+(1/3)y=7`. Press the right arrow after each denominator to leave the fraction. A falling line appears through (14, 0) and (0, 21).
2. Line 2 type: `x-y=4`. A rising line appears through (4, 0) and (0, -4).
3. Use a window of x from -5 to 25 and y from -5 to 25. Click either line, then click the gray dot where they cross. Its label reads (10, 6).

## Practice prompt
x/4 + y/2 = 5
x + y = 13
What is the solution (x, y) of the system above?

Answer: (6, 7). Multiply the first equation by 4: x + 2y = 20. Subtract the second equation: (x + 2y) - (x + y) = 20 - 13, so y = 7. Then x = 13 - 7 = 6. Check: 6/4 + 7/2 = 1.5 + 3.5 = 5, and 6 + 7 = 13.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
