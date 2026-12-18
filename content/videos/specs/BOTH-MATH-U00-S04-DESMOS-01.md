---
video_id: BOTH-MATH-U00-S04-DESMOS-01
title: Desmos keystrokes: Zeros, vertex, maximum and minimum
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S04]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can graph a function in Desmos, click it to reveal its zeros, y-intercept and maximum or minimum, and pick the feature the question actually asks for.

## Concepts
A zero (x-intercept) of a function is an input that makes the output 0; on the graph it is where the curve meets the x-axis.
The vertex of a parabola is its turning point; it is the maximum if the parabola opens down and the minimum if it opens up.
The maximum value of a function is the y-coordinate of its highest point; "when" it happens is the x-coordinate.
Clicking a graph shows gray dots at intercepts and at maximum or minimum points; clicking a dot shows its coordinates.
Desmos graphs in x and y, so retype a function of t (or any other letter) using x.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U05-S04.

## Outline
- 0:00 Hook: the question on screen; three candidate numbers (2, 5, 144) flash beside it
- 0:15 The features: zero, y-intercept, vertex as maximum or minimum
- 0:35 Keystrokes: retype h(t) using x, zoom out to see the top
- 1:10 Click the curve: gray dots at (-1, 0), (0, 80), (2, 144), (5, 0)
- 1:35 Match the feature to the question: "maximum height" is the y-coordinate of the vertex, 144
- 1:55 By-hand check with the vertex formula, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- A zero is an input that makes the function equal 0. On a height model, a zero is a time when the object is on the ground.
- A parabola's vertex is its turning point. When the x^2 coefficient is negative, the parabola opens down and the vertex is the highest point, the maximum.
- Maximum value means the biggest output, which is the y-coordinate of the vertex. The time it happens is the x-coordinate. Questions on both tests ask for one or the other, so say it out loud before clicking: "they want a height, so I want the y."
- Desmos treats t in y = -16t^2 + ... as an unknown letter (it offers to make it a slider) and does not draw the parabola. Retype it with x instead; the graph is the same function.
- The default view usually cuts off a top at 144, so zoom out until the turning point is on screen.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld.

## Worked examples
### Worked example 1 (test level)
On screen:
A ball is thrown upward from a platform. Its height, in feet, t seconds after it is thrown is given by h(t) = -16t^2 + 64t + 80. What is the maximum height, in feet, the ball reaches?
A) 2
B) 5
C) 80
D) 144

Steps:
1. Type y=-16x^2+64x+80 (x stands for t).
2. Zoom out until the top of the curve and both x-intercepts show.
3. Click the curve. Gray dots appear at (-1, 0), (0, 80), (2, 144) and (5, 0). Click the top dot: (2, 144).
4. "Maximum height" is the y-coordinate: 144.

Answer: D) 144.

By-hand check: vertex at t = -b/(2a) = -64/(2(-16)) = 2. Then h(2) = -16(4) + 64(2) + 80 = -64 + 128 + 80 = 144.

Why the wrong choices are wrong:
- A) 2: the time of the maximum (the vertex's x-coordinate), not the height.
- B) 5: the positive zero, the time the ball lands.
- C) 80: the y-intercept, the starting height on the platform.

## Traps to call out
- `wrong_feature` at 1:35: choosing the zero (5) or the y-intercept (80) instead of the vertex.
- `wrong_quantity` at 1:35: giving the vertex's x-coordinate (2) when the height was asked.

## Visuals
- 0:00 Question card. Ace looks at three sticky notes (2, 5, 144), picks up 5 and starts to walk off; he stops at 1:35.
- 0:35 Desmos screen, window x from -2 to 6, y from -20 to 160, y gridlines every 20.
- 1:10 Four gray dots labeled: (-1, 0) zero, (0, 80) y-intercept, (2, 144) maximum, (5, 0) zero. Each label gets a small tag word.
- 1:35 Callout: "maximum height = the y of the top point". Ace drops the 5 and picks up 144.
- 1:55 Vertex formula work in three lines.
- Recap card: "Zero: y = 0. Vertex: the turn. Max VALUE: the y. WHEN: the x."

## Desmos segment
1. Line 1 type: `y=-16x^2` then the right arrow, then `+64x+80`. Students see a downward parabola.
2. Zoom out (scroll or the minus button) until the top near y = 144 and the x-axis crossings are visible.
3. Click the curve. Gray dots appear at the x-intercepts, the y-intercept and the maximum. Click each: (-1, 0), (0, 80), (2, 144), (5, 0).
4. Show what happens with t: typing `y=-16t^2+64t+80` does not draw this parabola, because Desmos treats t as an unknown letter (it offers to make it a slider). Delete it and keep the x version.

## Practice prompt
The function f is defined by f(x) = 2x^2 + 4x - 30. What is the minimum value of f?
A) -1
B) -5
C) -30
D) -32

Answer: D) -32. Graph y = 2x^2 + 4x - 30 and click the curve: the minimum dot is (-1, -32), and the minimum value is the y-coordinate. By hand: x = -4/(2 times 2) = -1, and f(-1) = 2 - 4 - 30 = -32. A) -1 is where the minimum occurs. B) -5 is a zero (the zeros are -5 and 3). C) -30 is the y-intercept.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
