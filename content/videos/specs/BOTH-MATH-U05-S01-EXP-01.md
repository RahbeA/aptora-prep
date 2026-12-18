---
video_id: BOTH-MATH-U05-S01-EXP-01
title: Solving quadratics by factoring
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a quadratic equation by setting it equal to zero, factoring it, and setting each factor equal to zero, including quadratics whose leading coefficient is not 1.

## Concepts
A quadratic equation has a squared variable as its highest power, such as x^2 - 13x + 42 = 0.
Standard form is ax^2 + bx + c = 0: everything on one side, zero on the other.
Zero product property: if two numbers multiply to 0, at least one of them is 0.
When the x^2 term has coefficient 1, look for a pair whose product is c and whose sum is b.
When a is not 1, look for a pair whose product is a times c and whose sum is b, then split the middle term and group.
Each factor gives one solution; a quadratic can have two solutions.

## Prerequisites
BOTH-MATH-U04-S03 (factoring).

## Outline
- 0:00 Hook: the test-level equation 3x^2 + 5x - 12 = 0 on screen with four choices; Ace tries plugging in 1, 2, 3 and sweats
- 0:20 What a quadratic equation is, and standard form
- 0:45 The zero product property with a two-box picture
- 1:15 Worked example 1 (easy): x^2 - 13x + 42 = 0
- 2:15 Leading coefficient not 1: the a times c method
- 2:40 Worked example 2 (test level): 3x^2 + 5x - 12 = 0
- 3:55 Check by substitution and why each wrong choice is tempting
- 4:30 Recap and practice prompt

## Script notes
- A quadratic equation is an equation where the highest power of the variable is 2. Standard form is ax^2 + bx + c = 0, where a, b and c are numbers and a is not 0.
- A solution (also called a root) is a value of x that makes the equation true.
- Zero product property: if A times B equals 0, then A = 0 or B = 0. This only works when one side is 0, which is why the first move is always to get zero on one side.
- Factoring means rewriting a sum as a product. For x^2 - 13x + 42, we want a pair with product 42 and sum -13: -6 and -7. So x^2 - 13x + 42 = (x - 6)(x - 7).
- When a is not 1, multiply a times c. For 3x^2 + 5x - 12, a times c is -36. The pair 9 and -4 has product -36 and sum 5. Split 5x into 9x - 4x, then group.
- Setting a factor like 3x - 4 equal to 0 still takes two steps: add 4, then divide by 3. Stopping at 3x = 4 is a classic slip.
- Always check one answer in the original equation; it takes ten seconds.

## Worked examples
### Worked example 1 (easy)
On screen:
What are the solutions to x^2 - 13x + 42 = 0?
A) x = -7 and x = -6
B) x = -42 and x = -1
C) x = 1 and x = 42
D) x = 6 and x = 7

Steps:
1. The equation is already in standard form with 0 on the right.
2. List pairs with product 42: (1, 42), (2, 21), (3, 14), (6, 7). Both numbers must be negative to give a sum of -13, so the pair is -6 and -7.
3. Factor: (x - 6)(x - 7) = 0.
4. Set each factor to 0: x - 6 = 0 gives x = 6; x - 7 = 0 gives x = 7.
5. Check x = 6: 36 - 78 + 42 = 0. Check x = 7: 49 - 91 + 42 = 0.

Answer: D) x = 6 and x = 7.

Why the wrong choices are wrong:
- A) -7 and -6: reads the numbers inside the factors (x - 6)(x - 7) as the solutions instead of changing their signs. Check x = -6: 36 + 78 + 42 = 156, not 0.
- B) -42 and -1: a pair with product 42 but sum -43, not -13.
- C) 1 and 42: product 42 but sum 43, and the wrong signs for the factors. Check x = 1: 1 - 13 + 42 = 30, not 0.

### Worked example 2 (test level)
On screen:
3x^2 + 5x - 12 = 0
If x > 0, what value of x satisfies the equation above?
A) 4/3
B) 3
C) 4
D) 3/4

Steps:
1. a = 3, b = 5, c = -12. Multiply a times c: 3 times -12 = -36.
2. The pair 9 and -4 has product -36 and sum 5.
3. Split the middle term: 3x^2 + 9x - 4x - 12 = 0.
4. Group: 3x(x + 3) - 4(x + 3) = 0, so (3x - 4)(x + 3) = 0.
5. Set each factor to 0: 3x - 4 = 0 gives 3x = 4, so x = 4/3. x + 3 = 0 gives x = -3.
6. The positive solution is 4/3.
7. Check: 3(16/9) + 5(4/3) - 12 = 16/3 + 20/3 - 36/3 = 0.

Answer: A) 4/3.

Why the wrong choices are wrong:
- B) 3: factors as (3x + 4)(x - 3), which expands to 3x^2 - 5x - 12, with the wrong sign on the middle term. Its positive root, 3, gives 27 + 15 - 12 = 30, not 0.
- C) 4: stops at 3x = 4 and never divides by 3.
- D) 3/4: divides the wrong way, writing x = 3/4 from 3x = 4.

## Traps to call out
- `partial_step` at 3:55: stopping at 3x = 4 and choosing 4 (choice C).
- `missed_root` at 1:15: listing only one of the two solutions; each factor gives its own root.

## Visuals
- 0:00 Question card for worked example 2 with choices A to D. Ace plugs 1, 2, 3 into a calculator, frowns at each result, and wipes his forehead.
- 0:20 Standard form callout: "ax^2 + bx + c = 0" with a, b, c each in its own colored box.
- 0:45 Two empty boxes multiplied together equal 0; a 0 drops into the first box, then into the second, with the caption "One of them has to be 0."
- 1:15 Factor table for 42: rows (1, 42), (2, 21), (3, 14), (6, 7) with sums 43, 23, 17, 13; the row 6, 7 lights up, then both signs flip to negative.
- 2:15 The a times c box: "3 times -12 = -36", then the pair 9 and -4 with "sum 5" checkmark.
- 2:40 Split and group, four lines, factors (3x - 4) and (x + 3) in two colors.
- 3:55 Check panel showing 16/3 + 20/3 - 36/3 = 0. Ace gives a small thumbs up.
- 4:30 Recap card: "Zero on one side. Factor. Each factor = 0. Finish the division."

## Desmos segment
None.

## Practice prompt
2x^2 = 18x. What is the sum of all solutions to this equation?

Answer: 9. Move everything to one side: 2x^2 - 18x = 0. Factor out 2x: 2x(x - 9) = 0. So x = 0 or x = 9, and the sum is 0 + 9 = 9. Dividing both sides by x at the start would lose the solution x = 0; here the sum happens to be the same, but the solution list would be incomplete.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
