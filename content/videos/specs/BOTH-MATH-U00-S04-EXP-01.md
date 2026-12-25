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
A turning point is a spot where a curve changes from falling to rising (a minimum) or from rising to falling (a maximum); a parabola's turning point is its vertex.
A maximum or minimum value is the y-coordinate; where or when it happens is the x-coordinate.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01); BOTH-MATH-U05-S04 (helpful).

## Outline
- 0:00 Hook: worked example 2 on screen; Ace clicks the top of the curve and circles 15
- 0:20 Concept: one click shows every feature; name the feature before you click
- 0:50 Worked example 1 (easy): the zero of an exponential function
- 1:45 Concept: value means y, when or where means x; zoom out to see the turning point
- 2:05 Worked example 2 (test level): the largest area a fence can enclose
- 3:20 Recap and practice prompt

## Script notes
- A zero (also called a root or an x-intercept) is an x-value where f(x) = 0. On the graph it is a point on the x-axis, so its y-coordinate is 0 and the answer is its x-coordinate.
- The y-intercept is where the graph meets the y-axis, the output when x = 0. In a word problem it is the starting value.
- The vertex of a parabola is the point where it turns. If the parabola opens up, the vertex is the lowest point (the minimum). If it opens down, it is the highest point (the maximum).
- "What is the maximum value" asks for the y-coordinate of the vertex. "At what x" or "how many units" or "when" asks for the x-coordinate.
- Desmos graphs y in terms of x. A function written with another letter, like A(w), is retyped with x.
- Say the feature out loud before clicking, because the gray dots appear all at once.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
Let f(x) = 2^x - 8. What is the zero of f?
A) 3
B) -7
C) 8
D) 4

Steps:
1. Type y=2^x, right arrow, -8. Click the curve.
2. Gray dots: (0, -7) and (3, 0). This curve has no turning point.
3. A zero is a dot on the x-axis: x = 3.
4. By hand: 2^x - 8 = 0 means 2^x = 8, and 2^3 = 8, so x = 3.

Answer: A) 3.

Why the wrong choices are wrong:
- B) -7: the y-intercept, f(0) = 1 - 8.
- C) 8: the number subtracted in the rule, not a zero. f(8) = 256 - 8 = 248.
- D) 4: reads 2^x as 2 times x, which gives 2x = 8. But f(4) = 16 - 8 = 8, not 0.

### Worked example 2 (test level)
On screen:
A rectangular pen is built with 60 feet of fencing. If one side of the pen is w feet long, the area of the pen, in square feet, is A(w) = w(30 - w). What is the greatest possible area of the pen, in square feet?
A) 15
B) 30
C) 225
D) 60

Steps:
1. Retype with x: y=x(30-x).
2. The first window shows only the part of the curve near (0, 0). Zoom out until the top shows: x from -2 to 32, y from -20 to 250.
3. Click the curve. Gray dots: (0, 0), (15, 225), (30, 0).
4. The parabola opens down, so the top dot (15, 225) is the maximum. The question asks for the area, the y-coordinate: 225.
5. By hand: the zeros are 0 and 30, and the vertex is halfway between them, at w = 15. A(15) = 15(15) = 225.

Answer: C) 225.

Why the wrong choices are wrong:
- A) 15: the side length that gives the greatest area, the x-coordinate of the vertex.
- B) 30: the larger zero, where the area drops back to 0.
- D) 60: the total fencing, a number from the question, not a feature of the graph.

## Traps to call out
- `wrong_quantity` at 0:50: choice B in worked example 1 is the y-intercept, a different dot from the zero.
- `wrong_quantity` at 2:05: choice A in worked example 2 is the x-coordinate 15 when the question asks for the greatest area, 225.
- In words (no code), at 2:05: grabbing a different dot, such as the zero 30 (choice B).

## Visuals
- Blueprint grid background; Desmos expression list on the left, graph on the right.
- 0:00 Question card for worked example 2. Ace (official rig) clicks the top gray dot, reads (15, 225) and circles the 15, nonverbal.
- 0:20 One parabola with four labeled dots: "zero", "y-intercept", "vertex", "zero". A card: "Name the feature first."
- 0:50 Window x from -4 to 6, y from -10 to 10. The curve y = 2^x - 8 with two gray dots; (3, 0) gets a green check and (0, -7) is labeled "y-intercept".
- 1:45 Table card: "maximum or minimum value: y of the turning point | when or where: x of the turning point | zero: x on the x-axis | starting value: y at x = 0".
- 2:05 A small rectangle sketch labeled w and 30 - w beside the graph. Zoom out to x from -2 to 32, y from -20 to 250. Gray dots at (0, 0), (15, 225), (30, 0). The 225 is highlighted. Ace looks at the table card and moves his circle from 15 to 225.
- 3:20 Recap card: "Value: read y. When: read x." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `y=2^x`, right arrow, `-8`. Click the curve; two gray dots appear. Click (3, 0).
2. Replace line 1 with `y=x(30-x)`.
3. Zoom out until the top of the curve shows, then click the curve. Click the top dot: (15, 225).

## Practice prompt
Let f(x) = x^4 - 8x^2. What is the minimum value of f?
A) 2
B) 0
C) -8
D) -16

Answer: D) -16. Graph y = x^4 - 8x^2 (right arrow after each exponent) and zoom out until the bottoms show. Click the curve: two low turning points, (-2, -16) and (2, -16), and a high turning point at (0, 0). The minimum value is the y-coordinate of the low points: -16. By hand: f(2) = 16 - 32 = -16. A) 2 is where a minimum happens, an x-coordinate. B) 0 is the high turning point between the two low ones (and the y-intercept). C) -8 is a coefficient in the rule, not a value of f.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
