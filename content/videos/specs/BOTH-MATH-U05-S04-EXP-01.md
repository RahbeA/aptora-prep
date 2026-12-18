---
video_id: BOTH-MATH-U05-S04-EXP-01
title: Quadratic functions: vertex, zeros and forms
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read the vertex, zeros and y-intercept of a quadratic function from whichever form it is given in, and find the minimum or maximum value.

## Concepts
Three forms of a quadratic function:
- Standard form f(x) = ax^2 + bx + c: the y-intercept is c; the vertex x-coordinate is -b divided by 2a.
- Vertex form f(x) = a times (x - h)^2, plus k: the vertex is (h, k).
- Factored form f(x) = a(x - r)(x - s): the zeros are r and s; the vertex x-coordinate is halfway between them.
If a is positive the parabola opens up and k is the minimum value; if a is negative it opens down and k is the maximum.

## Prerequisites
BOTH-MATH-U05-S01 (video BOTH-MATH-U05-S01-EXP-01). Helpful: BOTH-MATH-U06-S01 (functions).

## Outline
- 0:00 Hook: the test-level question on screen; Ace points at the 3 and the 7 and hesitates
- 0:20 The three forms and what each one shows directly
- 1:10 Worked example 1 (easy): vertex from vertex form
- 2:10 Factored form: the vertex sits halfway between the zeros
- 2:40 Worked example 2 (test level): minimum value from factored form
- 3:50 Why each wrong choice is tempting
- 4:30 Recap and practice prompt

## Script notes
- A zero of a function is an input that makes the output 0; on the graph it is an x-intercept.
- The vertex is the turning point. Its y-coordinate is the minimum value of the function when the parabola opens up, or the maximum when it opens down.
- In vertex form, the sign inside flips: (x + 1)^2 means h = -1, because x + 1 = x - (-1).
- A parabola is symmetric, so the vertex is exactly halfway between the two zeros: average them.
- The y-intercept is the output at x = 0. In factored form it is a times r times s, which is a different number from the minimum.

## Worked examples
### Worked example 1 (easy)
On screen:
What is the vertex of the graph of y = 2(x + 1)^2 - 8 in the xy-plane?
A) (1, -8)
B) (-1, -8)
C) (-1, 8)
D) (2, -8)

Steps:
1. Match vertex form: x + 1 = x - (-1), so h = -1.
2. k = -8.
3. Vertex (-1, -8). Check: at x = -1, y = 2(0)^2 - 8 = -8, and every other x makes the squared part positive, so y is larger.

Answer: B) (-1, -8).

Why the wrong choices are wrong:
- A) (1, -8): reads h from x + 1 without flipping the sign.
- C) (-1, 8): flips the sign of k too; k is written as -8 already.
- D) (2, -8): uses a = 2 as the x-coordinate.

### Worked example 2 (test level)
On screen:
Let f(x) = (x - 3)(x + 7). What is the minimum value of f(x)?
A) -21
B) -2
C) -25
D) 25

Steps:
1. Zeros: x - 3 = 0 gives 3; x + 7 = 0 gives -7.
2. Vertex x-coordinate: (3 + (-7))/2 = -4/2 = -2.
3. Minimum value: f(-2) = (-2 - 3)(-2 + 7) = (-5)(5) = -25.
4. a = 1 is positive, so the parabola opens up and -25 is a minimum.
5. Check in standard form: x^2 + 4x - 21. The vertex x-value is -(4) divided by 2(1), which is -2, and 4 - 8 - 21 = -25.

Answer: C) -25.

Why the wrong choices are wrong:
- A) -21: the y-intercept, f(0) = (-3)(7).
- B) -2: the x-value where the minimum happens, not the minimum value.
- D) 25: drops the negative sign from (-5)(5).

## Traps to call out
- `wrong_feature` at 3:50: giving the y-intercept (choice A) or the x-coordinate of the vertex (choice B) when the question asks for the minimum value.
- `sign_error` at 1:10: reading (x + 1) as h = 1 (choice A in worked example 1).

## Visuals
- 0:00 Question card for worked example 2. Ace points at 3, then 7, then shrugs.
- 0:20 Three-column table: "Standard: ax^2 + bx + c | y-intercept c, vertex x-value is -b divided by 2a", "Vertex: a times (x - h)^2, plus k | vertex (h, k)", "Factored: a(x - r)(x - s) | zeros r and s".
- 1:10 y = 2(x + 1)^2 - 8 with "x + 1 = x - (-1)" callout.
- 2:10 Graph of y = (x - 3)(x + 7), x from -9 to 5, y from -28 to 6: zeros (-7, 0) and (3, 0), vertex (-2, -25), y-intercept (0, -21), dashed symmetry line x = -2.
- 3:50 Same graph with each wrong choice tagged to its point. Ace taps the vertex.
- 4:30 Recap card: "Vertex form shows the vertex. Factored form shows the zeros. Standard form shows the y-intercept."

## Desmos segment
None.

## Practice prompt
Let g(x) = x^2 - 10x + 16. What is the y-coordinate of the vertex of the graph of y = g(x)?

Answer: -9. The vertex x-coordinate is -(-10)/(2 times 1) = 5. g(5) = 25 - 50 + 16 = -9. Check: g factors as (x - 2) times (x - 8), zeros 2 and 8, halfway is 5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
