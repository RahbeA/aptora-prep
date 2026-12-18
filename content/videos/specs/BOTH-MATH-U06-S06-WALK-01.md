---
video_id: BOTH-MATH-U06-S06-WALK-01
title: Graph transformations: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student finds a key point (the y-intercept) of a shifted exponential graph by evaluating the transformed rule directly.

## Concepts
- The y-intercept of a graph is the point where it crosses the y-axis, where x = 0.
- For y = h(x - 1) + 4, the y-intercept is h(0 - 1) + 4 = h(-1) + 4.
- A shift right moves the y-intercept to a new height; it is not just the old intercept plus the vertical shift.
- A negative exponent means a reciprocal: 2^(-1) = 1/2.

## Prerequisites
BOTH-MATH-U06-S06-EXP-01 (Graph transformations). Helpful: BOTH-MATH-U04-S04 (exponent rules).

## Outline
- 0:00 The problem on screen.
- 0:20 Step 1: the y-intercept means x = 0. Write it as h(0 - 1) + 4.
- 0:50 Step 2: h(-1) = 2^(-1) = 1/2.
- 1:20 Step 3: add 4 to get 9/2.
- 1:45 Picture check: the original curve, moved right 1 and up 4.
- 2:15 Why each wrong choice is tempting.
- 2:40 Recap and practice prompt.

## Script notes
- Do not try to slide the whole picture in your head. Substitute x = 0 into the new rule.
- Inside the parentheses, 0 - 1 = -1. So we need h(-1), the value of 2 to the power -1.
- A negative exponent means "one over": 2^(-1) = 1/2.
- Then the outside + 4: 1/2 + 4 = 9/2, which is 4.5.
- The old y-intercept of y = 2^x is (0, 1). Shifting right 1 moves that point to (1, 1), off the y-axis. The new curve crosses the y-axis at a different point of the original, the one that was at x = -1.

## Worked examples
### Worked example 1 (test level)
On screen: The function h is defined by h(x) = 2^x. The graph of y = h(x - 1) + 4 crosses the y-axis at the point (0, b). What is the value of b?
A. 1/2
B. 5
C. 6
D. 9/2
- On the y-axis, x = 0: b = h(0 - 1) + 4 = h(-1) + 4.
- h(-1) = 2^(-1) = 1/2.
- b = 1/2 + 4 = 9/2.
- Answer: D (9/2).
- A: 1/2 is h(-1) alone; the + 4 was dropped. B: 5 is the old intercept 1 plus 4, ignoring the horizontal shift. C: 6 is 2^1 + 4, shifting the wrong way (using x + 1 inside).

## Traps to call out
- `partial_step` at 1:20: choice A stops before adding 4.
- `sign_error` at 0:50: choice C evaluates h(1) instead of h(-1).

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices. Ace points at choice B and nods.
- 0:20 Callout: "y-axis means x = 0". The rule y = h(x - 1) + 4 with x replaced by (0).
- 0:50 "2^(-1) = 1/2" with a small reminder: "negative exponent = one over".
- 1:20 "1/2 + 4 = 9/2 = 4.5" with 9/2 boxed.
- 1:45 Graph, x from -3 to 5, y from 0 to 14: y = 2^x in gray, y = 2^(x - 1) + 4 in blue, with a dashed horizontal line y = 4 (the new asymptote). The point (0, 4.5) marked on the blue curve; the gray point (-1, 1/2) with an arrow to (0, 4.5) labeled "right 1, up 4". Ace switches from B to D.
- 2:15 Choice strip with one-line reasons under A, B and C.
- 2:40 Recap card: "Key point of a shifted graph? Plug the x-value into the new rule." Then the practice prompt card.

## Desmos segment
- Type `h(x)=2^x`, then `y=h(x-1)+4`. Click where the blue curve crosses the y-axis: Desmos shows (0, 4.5).
- Optional: on a new line type `h(-1)+4`; Desmos shows = 4.5.

## Practice prompt
The function h is defined by h(x) = 3^x. What is the y-coordinate of the y-intercept of the graph of y = h(x + 2) - 5? (Enter your answer.)
Answer: 4. At x = 0: h(0 + 2) - 5 = 3^2 - 5 = 9 - 5 = 4.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
