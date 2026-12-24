---
video_id: BOTH-MATH-U00-S04-EXP-01
title: Zeros, vertex, maximum and minimum
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S04]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can graph a function in Desmos, click the curve, and read the right feature (a zero, the y-intercept, or the vertex) for what the question asks.

## Concepts
Clicking a curve shows gray dots at its x-intercepts, its y-intercept and any turning point.
A zero is an input that makes the function equal 0: a dot on the x-axis, answered with its x.
The y-intercept is the output at x = 0.
A parabola's vertex is its turning point: a minimum if it opens up, a maximum if it opens down.
A maximum or minimum value is the y-coordinate; where or when it happens is the x-coordinate.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01); BOTH-MATH-U05-S04 (helpful).

## Outline
- 0:00 Hook: worked example 2 on screen; Ace clicks the top of the curve and circles 10
- 0:20 Concept: one click shows every feature; name the feature before you click
- 0:50 Worked example 1 (easy): the positive zero of a parabola
- 1:45 Concept: value means y, when or where means x; zoom out to see the turning point
- 2:05 Worked example 2 (test level): maximum profit
- 3:20 Recap and practice prompt

## Script notes
- A zero (also called a root or an x-intercept) is an x-value where f(x) = 0. On the graph it is a point on the x-axis, so its y-coordinate is 0 and the answer is its x-coordinate.
- The y-intercept is where the graph meets the y-axis, the output when x = 0. In a word problem it is the starting value.
- The vertex of a parabola is the point where it turns. If the parabola opens up, the vertex is the lowest point (the minimum). If it opens down, it is the highest point (the maximum).
- "What is the maximum value" asks for the y-coordinate of the vertex. "At what x" or "how many units" or "when" asks for the x-coordinate.
- Desmos graphs y in terms of x. A function written with another letter, like P(n), is retyped with x.
- Say the feature out loud before clicking, because the gray dots appear all at once.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
Let f(x) = x^2 - 6x - 27. What is the positive zero of f?
A) 9
B) -36
C) -27
D) 3

Steps:
1. Type y=x^2, right arrow, -6x-27. Click the curve.
2. Gray dots: (-3, 0), (0, -27), (3, -36), (9, 0).
3. Zeros are the dots on the x-axis: x = -3 and x = 9. The positive zero is 9.
4. By hand: the factors of -27 that add to -6 are -9 and 3, so the zeros are 9 and -3.

Answer: A) 9.

Why the wrong choices are wrong:
- B) -36: the minimum value, the y-coordinate of the vertex (3, -36).
- C) -27: the y-intercept, f(0).
- D) 3: the x-coordinate of the vertex, where the minimum happens.

### Worked example 2 (test level)
On screen:
The daily profit P, in dollars, from selling x units of a product is given by P(x) = -2x^2 + 40x - 72. What is the maximum daily profit, in dollars?
A) 10
B) 18
C) 128
D) -72

Steps:
1. Retype with x: y=-2x^2, right arrow, +40x-72.
2. The first window shows only part of the curve. Zoom out until the top shows: x from -2 to 22, y from -80 to 150.
3. Click the curve. Gray dots: (0, -72), (2, 0), (10, 128), (18, 0).
4. The parabola opens down, so the top dot (10, 128) is the maximum. The question asks for the profit, the y-coordinate: 128.
5. By hand: x = -40/(2(-2)) = 10, and P(10) = -200 + 400 - 72 = 128.

Answer: C) 128.

Why the wrong choices are wrong:
- A) 10: the number of units that gives the maximum, the x-coordinate of the vertex.
- B) 18: the larger zero, where the profit drops back to 0.
- D) -72: the y-intercept, the profit at 0 units.

## Traps to call out
- `wrong_quantity` at 0:50: choice B in worked example 1 is the vertex's y-coordinate, not a zero, and choice D is the vertex's x-coordinate.
- `wrong_quantity` at 2:05: choice A in worked example 2 is the x-coordinate 10 when the question asks for the maximum value, 128.
- In words (no code), at 2:05: grabbing a different dot, such as the zero 18 (choice B) or the y-intercept -72 (choice D).

## Visuals
- Blueprint grid background; Desmos expression list on the left, graph on the right.
- 0:00 Question card for worked example 2. Ace (official rig) clicks the top gray dot, reads (10, 128) and circles the 10, nonverbal.
- 0:20 One parabola with four labeled dots: "zero", "y-intercept", "vertex", "zero". A card: "Name the feature first."
- 0:50 Window x from -6 to 12, y from -40 to 8. The two dots on the x-axis glow; (9, 0) gets a green check.
- 1:45 Table card: "maximum or minimum value: y of the turning point | when or where: x of the turning point | zero: x on the x-axis | starting value: y at x = 0".
- 2:05 Zoom out to x from -2 to 22, y from -80 to 150. Gray dots at (0, -72), (2, 0), (10, 128), (18, 0). The 128 is highlighted. Ace looks at the table card and moves his circle from 10 to 128.
- 3:20 Recap card: "Value: read y. When: read x." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `y=x^2`, right arrow, `-6x-27`. Click the curve; four gray dots appear. Click (9, 0).
2. Replace line 1 with `y=-2x^2`, right arrow, `+40x-72`.
3. Zoom out until the top of the curve shows, then click the curve. Click the top dot: (10, 128).

## Practice prompt
The function g is defined by g(x) = x^2 + 8x + 7. For what value of x does g reach its minimum?
A) -9
B) -7
C) 7
D) -4

Answer: D) -4. Graph y = x^2 + 8x + 7 and click the curve: the vertex is (-4, -9). The question asks where the minimum happens, so read x: -4. By hand: x = -8/(2(1)) = -4. A) -9 is the minimum value, the y-coordinate. B) -7 is a zero: (-7)^2 + 8(-7) + 7 = 0. C) 7 is the y-intercept.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
