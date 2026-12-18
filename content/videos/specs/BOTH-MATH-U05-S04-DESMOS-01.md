---
video_id: BOTH-MATH-U05-S04-DESMOS-01
title: Quadratic functions: vertex, zeros and forms, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S04, BOTH-MATH-U00-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a quadratic in Desmos, click to read its vertex, zeros and y-intercept, and pick the feature the question actually asks for.

## Concepts
The vertex is the turning point of the parabola; written (h, k), h is its x-coordinate and k its y-coordinate.
The zeros are the x-intercepts. The y-intercept is where the graph crosses the y-axis.
Clicking a parabola in Desmos shows gray dots at all of these points at once, so name the one you need before you click.
Desmos shows decimals; -12.5 is -25/2.

## Prerequisites
BOTH-MATH-U00-S04 (video BOTH-MATH-U00-S04-DESMOS-01). BOTH-MATH-U05-S04 (video BOTH-MATH-U05-S04-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace reaches for the calculator right away
- 0:15 Type y = 0.5x^2 - 3x - 8 and click the parabola
- 0:40 Four gray dots: name each feature
- 1:15 The question asks for k, the y-coordinate of the vertex: -12.5 = -25/2
- 1:40 By-hand check with the vertex shortcut (-b divided by 2a), and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Before you click, say what you want: here, the y-coordinate of the vertex.
- Clicking the parabola shows four gray dots: the vertex (3, -12.5), the zeros (-2, 0) and (8, 0), and the y-intercept (0, -8). Each one matches a wrong choice, so reading the right dot matters.
- k is the second coordinate of the vertex: -12.5, which is -25/2.
- By hand: the vertex x-coordinate is -b divided by 2a: -(-3)/(2 times 0.5) = 3. Plug in: 0.5(9) - 9 - 8 = 4.5 - 17 = -12.5.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld.

## Worked examples
### Worked example 1 (test level)
On screen:
In the xy-plane, the graph of y = 0.5x^2 - 3x - 8 is a parabola with vertex (h, k). What is the value of k?
A) -25/2
B) -8
C) 3
D) 8

Steps in Desmos:
1. Line 1: y = 0.5x^2 - 3x - 8.
2. Click the parabola. Click the lowest dot: (3, -12.5). That is the vertex.
3. k is the y-coordinate: -12.5 = -25/2.

Answer: A) -25/2.

By-hand check: the vertex x-value is -(-3) divided by 2(0.5), which is 3/1 = 3. y = 0.5(3)^2 - 3(3) - 8 = 4.5 - 9 - 8 = -12.5.

Why the wrong choices are wrong:
- B) -8: the y-intercept, the dot on the y-axis at (0, -8).
- C) 3: h, the x-coordinate of the vertex, not k.
- D) 8: the positive zero, the dot at (8, 0).

## Traps to call out
- `wrong_feature` at 1:15: reading the y-intercept (B), the x-coordinate of the vertex (C) or a zero (D) instead of k.

## Visuals
- 0:00 Question card with choices A to D. Ace cracks his knuckles and taps the calculator icon.
- 0:15 Desmos screen, key-press ticker at the bottom. Window x from -5 to 11, y from -15 to 5. Parabola in blue.
- 0:40 All four gray dots labeled with coordinates and a tag each: "vertex (3, -12.5)", "zero (-2, 0)", "zero (8, 0)", "y-intercept (0, -8)".
- 1:15 Callout: "Vertex (h, k): k is the y-value". The vertex label glows; "-12.5 = -25/2" slides onto choice A.
- 1:40 By-hand panel: vertex x-value = 3/1 = 3, then the substitution line. Each wrong choice is linked by an arrow to its dot.
- 2:35 Recap card: "Name the feature first. Then click the dot."

## Desmos segment
1. Line 1 type: `y=0.5x^2-3x-8`. Press the right arrow after the exponent 2. A blue upward parabola appears.
2. Set the window with the wrench icon: x from -5 to 11, y from -15 to 5.
3. Click the parabola. Gray dots appear at (-2, 0), (8, 0), (0, -8) and (3, -12.5).
4. Click the lowest dot to show its label: (3, -12.5). It is the vertex.
5. Read k = -12.5 and match it to choice A, -25/2.

## Practice prompt
The graph of y = -x^2 + 2x + 15 crosses the x-axis at two points. What is the positive x-intercept?

Answer: 5. In Desmos, graph y = -x^2 + 2x + 15 and click the x-axis dots: (-3, 0) and (5, 0). By hand: -x^2 + 2x + 15 = -(x^2 - 2x - 15) = -(x - 5)(x + 3), which is 0 at x = 5 and x = -3. Check: -25 + 10 + 15 = 0.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
