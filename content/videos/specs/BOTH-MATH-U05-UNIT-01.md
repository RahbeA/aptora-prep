---
video_id: BOTH-MATH-U05-UNIT-01
title: Unit review: Quadratics
type: UNIT
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S01, BOTH-MATH-U05-S02, BOTH-MATH-U05-S03, BOTH-MATH-U05-S04]
target_minutes: 12
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can choose and use the right tool for any quadratic question: factoring, the quadratic formula and discriminant, completing the square, or reading features from a function's form.

## Concepts
Factoring: write the quadratic equation, with 0 on one side, as a product, then set each factor to 0 (zero product property).
Quadratic formula: x = (-b plus or minus the square root of (b^2 - 4ac)) / (2a); the discriminant b^2 - 4ac counts real solutions.
Completing the square: half of b, square it, add and subtract; gives (x + h)^2 + k.
Function forms: vertex form shows the vertex, factored form shows the zeros, standard form shows the y-intercept.

## Prerequisites
BOTH-MATH-U05-S01-EXP-01, BOTH-MATH-U05-S02-EXP-01, BOTH-MATH-U05-S03-EXP-01, BOTH-MATH-U05-S04-EXP-01.

## Outline
- 0:00 Hook: four quadratics flash on screen; Ace sorts them into four bins labeled factor, formula, complete the square, read the graph
- 0:30 Skill 1, factoring (see BOTH-MATH-U05-S01-EXP-01)
- 1:30 Skill 2, quadratic formula and discriminant (see BOTH-MATH-U05-S02-EXP-01)
- 2:30 Skill 3, completing the square (see BOTH-MATH-U05-S03-EXP-01)
- 3:30 Skill 4, vertex, zeros and forms (see BOTH-MATH-U05-S04-EXP-01)
- 4:30 Problem 1 (factoring)
- 6:00 Problem 2 (quadratic formula)
- 7:30 Problem 3 (completing the square)
- 8:45 Problem 4 (maximum from factored form)
- 10:00 Problem 5 (vertex from standard form)
- 11:15 Recap and practice prompt

## Script notes
- Skill 1: a quadratic equation has x^2 as its highest power. Get 0 on one side, factor, and use the zero product property: if a product is 0, one factor is 0. Keep both solutions.
- Skill 2: when factoring is hard, the quadratic formula always works. Read a, b, c with their signs, and divide the whole numerator by 2a. The discriminant b^2 - 4ac is positive for two real solutions, 0 for one, negative for none.
- Skill 3: completing the square turns x^2 + bx into a perfect square by adding (b/2)^2, and subtracting it again so the value is unchanged.
- Skill 4: the vertex is the turning point; the zeros are the x-intercepts; the y-intercept is the output at x = 0. Name the feature the question asks for before computing.
- Choosing a method: factor when nice numbers appear, use the formula when they do not, and on the digital tests check with Desmos.

## Worked examples
### Problem 1 (skill 1)
On screen:
What is the positive solution to 2x^2 + 7x - 15 = 0?
A) 3/2
B) 5
C) 3
D) 2/3

Steps:
1. a times c = 2 times -15 = -30. The pair 10 and -3 multiplies to -30 and adds to 7.
2. Split: 2x^2 + 10x - 3x - 15 = 2x(x + 5) - 3(x + 5) = (2x - 3)(x + 5).
3. 2x - 3 = 0 gives x = 3/2; x + 5 = 0 gives x = -5.
4. Check 3/2: 2(9/4) + 21/2 - 15 = 9/2 + 21/2 - 30/2 = 0.

Answer: A) 3/2.

Why the wrong choices are wrong:
- B) 5: the other root with its sign flipped; the root is -5. Check: 50 + 35 - 15 = 70.
- C) 3: from 2x - 3 without dividing by 2. Check: 18 + 21 - 15 = 24.
- D) 2/3: divides the wrong way. Check: 8/9 + 14/3 - 15 is not 0.

### Problem 2 (skill 2)
On screen:
What are the solutions to 2x^2 - 4x - 3 = 0?
A) x = (4 plus or minus the square root of 10) / 2
B) x = (-2 plus or minus the square root of 10) / 2
C) x = 2 plus or minus the square root of 10
D) x = (2 plus or minus the square root of 10) / 2

Steps:
1. a = 2, b = -4, c = -3.
2. Discriminant: (-4)^2 - 4(2)(-3) = 16 + 24 = 40.
3. x = (4 plus or minus the square root of 40) / 4.
4. Square root of 40 = 2 times the square root of 10, so x = (4 plus or minus 2 times the square root of 10) / 4.
5. Divide top and bottom by 2: x = (2 plus or minus the square root of 10) / 2.
6. Decimal check: (2 + 3.162)/2 = 2.581; 2(6.662) - 10.324 - 3 is about 0.

Answer: D) x = (2 plus or minus the square root of 10) / 2.

Why the wrong choices are wrong:
- A) (4 plus or minus the square root of 10) / 2: divides only the radical part by 2. It equals about 3.58, and 2(12.82) - 14.32 - 3 = 8.3, not 0.
- B) (-2 plus or minus the square root of 10) / 2: uses +b instead of -b on top.
- C) 2 plus or minus the square root of 10: divides by 2 instead of 2a = 4.

### Problem 3 (skill 3, student-produced response)
On screen:
The equation x^2 + 10x + 3 = 0 is rewritten in the form (x + p)^2 = q, where p and q are constants. What is the value of q?

Steps:
1. Move the constant: x^2 + 10x = -3.
2. Half of 10 is 5; 5^2 = 25. Add 25 to both sides: x^2 + 10x + 25 = 22.
3. (x + 5)^2 = 22, so p = 5 and q = 22.
4. Check: (x + 5)^2 = 22 expands to x^2 + 10x + 25 = 22, which is x^2 + 10x + 3 = 0.

Answer: 22.

Common wrong entries: 28 (adds 25 to the left side only, then 3 + 25), and -3 (stops after moving the constant).

### Problem 4 (skill 4)
On screen:
Let f(x) = -(x - 1)(x - 9). What is the maximum value of f(x)?
A) 5
B) 16
C) -9
D) 9

Steps:
1. Zeros: 1 and 9. Vertex x-coordinate: (1 + 9)/2 = 5.
2. f(5) = -(5 - 1)(5 - 9) = -(4)(-4) = 16.
3. The leading coefficient is -1, so the parabola opens down and 16 is the maximum.

Answer: B) 16.

Why the wrong choices are wrong:
- A) 5: the x-value where the maximum happens.
- C) -9: the y-intercept, f(0) = -(-1)(-9) = -9.
- D) 9: a zero of f.

### Problem 5 (skills 3 and 4)
On screen:
What is the vertex of the graph of y = x^2 + 8x + 7 in the xy-plane?
A) (4, -9)
B) (-4, 7)
C) (-8, 7)
D) (-4, -9)

Steps:
1. Complete the square: half of 8 is 4, 4^2 = 16. y = (x^2 + 8x + 16) - 16 + 7 = (x + 4)^2 - 9.
2. x + 4 = x - (-4), so the vertex is (-4, -9).
3. Check: the vertex x-value is -8 divided by 2, which is -4, and (-4)^2 + 8(-4) + 7 = 16 - 32 + 7 = -9.

Answer: D) (-4, -9).

Why the wrong choices are wrong:
- A) (4, -9): reads h from x + 4 without flipping the sign.
- B) (-4, 7): pairs the correct x-coordinate with the y-intercept 7.
- C) (-8, 7): uses b and c directly as coordinates.

## Traps to call out
- `missed_root` at 4:30: stopping at one factor in problem 1 and not checking which root is positive.
- `partial_division` at 6:00: dividing only part of the numerator (choice A in problem 2).
- `dropped_term` at 7:30: adding 25 to one side only (the entry 28 in problem 3).
- `wrong_feature` at 8:45: giving the vertex x-value or the y-intercept instead of the maximum (choices A and C in problem 4).
- `sign_error` at 10:00: reading x + 4 as h = 4 (choice A in problem 5).

## Visuals
- 0:00 Four equation cards drop in; Ace sorts them into four labeled bins.
- 0:30 to 3:30 One summary card per skill with its key line: zero product property; the formula with the discriminant shaded yellow; the area model with the missing corner; the three-forms table.
- 4:30 Problem 1 card, then the a times c box and the grouping lines.
- 6:00 Problem 2 card; arrows from the denominator to both terms of the numerator.
- 7:30 Problem 3 card with "+25 on both sides" in yellow.
- 8:45 Graph of y = -(x - 1)(x - 9), x from -1 to 11, y from -12 to 20: zeros (1, 0) and (9, 0), vertex (5, 16), y-intercept (0, -9).
- 10:00 Graph of y = x^2 + 8x + 7, x from -9 to 1, y from -10 to 8: vertex (-4, -9), zeros (-7, 0) and (-1, 0), y-intercept (0, 7). Ace does one small fist pump at the end.
- 11:15 Recap card: "Factor if it is nice. Formula if it is not. Complete the square for vertex form. Name the feature before you answer."

## Desmos segment
None.

## Practice prompt
What is the positive solution to x^2 - 3x - 28 = 0?

Answer: 7. The pair -7 and 4 multiplies to -28 and adds to -3, so (x - 7)(x + 4) = 0, giving x = 7 or x = -4. Check: 49 - 21 - 28 = 0.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
