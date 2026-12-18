---
video_id: BOTH-MATH-U06-S07-WALK-01
title: Key features of graphs: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student finds the maximum of a quadratic model in context and reports the output (the height), not the input (the time).

## Concepts
- In h(t) = -16t^2 + 48t + 6, t is the input (seconds) and h(t) is the output (feet).
- A parabola that opens downward (negative t^2 coefficient) has a maximum at its vertex.
- The vertex's input is t = -b/(2a). The maximum value is the output there, h of that t.
- The y-intercept, h(0), is the starting height, not the maximum.

## Prerequisites
BOTH-MATH-U06-S07-EXP-01 (Interpreting graphs and key features of functions). Helpful: BOTH-MATH-U05-S04 (vertex form).

## Outline
- 0:00 The problem on screen.
- 0:20 Step 1: what is being asked. Maximum height means an output in feet.
- 0:45 Step 2: find the time of the maximum, t = -b/(2a) = 1.5.
- 1:20 Step 3: plug t = 1.5 into h(t) to get 42.
- 1:55 Picture check on the graph.
- 2:15 Why each wrong choice is tempting.
- 2:40 Recap and practice prompt.

## Script notes
- Before any math, underline the quantity asked for: maximum height, in feet. That is an output.
- In h(t) = at^2 + bt + c, here a = -16, b = 48 and c = 6. Because a is negative, the parabola opens downward and the vertex is the highest point.
- The vertex time: t = -b/(2a) = -48/(2(-16)) = -48/(-32) = 1.5 seconds.
- The maximum height: h(1.5) = -16(2.25) + 48(1.5) + 6 = -36 + 72 + 6 = 42 feet.
- 1.5 is when the maximum happens; 42 is what the maximum is.

## Worked examples
### Worked example 1 (test level)
On screen: A ball is thrown upward. Its height, in feet, t seconds after it is thrown is given by h(t) = -16t^2 + 48t + 6. What is the maximum height, in feet, the ball reaches?
A. 1.5
B. 6
C. 48
D. 42
- The maximum is at the vertex because a = -16 is negative.
- Time of the maximum: t = -48/(2(-16)) = 1.5.
- Height then: h(1.5) = -16(1.5)^2 + 48(1.5) + 6 = -36 + 72 + 6 = 42.
- Answer: D (42).
- A: 1.5 is the time of the maximum, not the height. B: 6 is h(0), the starting height (the y-intercept). C: 48 is the coefficient b, which is the starting upward speed, not a height.

## Traps to call out
- `wrong_quantity` at 1:20: choice A gives the time of the maximum instead of the height.
- `wrong_feature` at 2:15: choice B gives the y-intercept instead of the maximum.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices. Ace finds t = 1.5 quickly, grins, and reaches for A.
- 0:20 "maximum height, in feet" underlined in the stem, with a tag "output".
- 0:45 "t = -b/(2a) = -48/(-32) = 1.5" with "a = -16, b = 48, c = 6" labeled above.
- 1:20 "h(1.5) = -36 + 72 + 6 = 42". Ace's hand stops over A; he moves to D.
- 1:55 Graph of h(t), t from 0 to 3.5, h from 0 to 50. Points (0, 6) labeled "start", and (1.5, 42) labeled "max: 42 ft at 1.5 s". A dashed line drops from the vertex to t = 1.5 on the horizontal axis.
- 2:15 Choice strip with one-line reasons under A, B and C.
- 2:40 Recap card: "When it happens = input. What it is = output. Answer what was asked." Then the practice prompt card.

## Desmos segment
- Type `h(x)=-16x^2+48x+6` (Desmos graphs with x as the input). Click the top of the parabola: the maximum shows as (1.5, 42). The answer is the second coordinate, 42.

## Practice prompt
A stone is launched upward from a platform. Its height, in feet, t seconds after launch is h(t) = -16t^2 + 32t + 48. How many seconds after launch does the stone hit the ground? (Enter your answer.)
Answer: 3. Set h(t) = 0: -16t^2 + 32t + 48 = 0. Divide by -16: t^2 - 2t - 3 = 0, so (t - 3)(t + 1) = 0 and t = 3 or t = -1. Time cannot be negative, so t = 3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
