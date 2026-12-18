---
video_id: BOTH-MATH-U02-S04-WALK-01
title: Parallel and perpendicular lines: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a perpendicular line through a given point from two points on the original line, then read off the feature the question asks for (here, the x-intercept).

## Concepts
- Slope from two points: rise over run, subtracting in the same order.
- Perpendicular slope: flip the fraction and change the sign; the slopes multiply to -1.
- Point-slope form y - y1 = m(x - x1) writes the new line through the given point.
- The x-intercept is where y = 0; the y-intercept is where x = 0. Answer the one the question asks for.

## Prerequisites
BOTH-MATH-U02-S01-EXP-01 and BOTH-MATH-U02-S04-EXP-01. Helpful: BOTH-MATH-U02-S03-EXP-01.

## Outline
- 0:00 The problem on screen (no title card); Ace starts circling choice A
- 0:15 Plan: slope of p, perpendicular slope, line q, then set y = 0
- 0:30 Step 1: slope of p from the two points
- 0:55 Step 2: flip and negate; product check
- 1:20 Step 3: point-slope through (3, 1), simplify to slope-intercept form
- 1:50 Step 4: set y = 0 and solve for x
- 2:15 Why each wrong choice is tempting
- 2:40 Recap and practice prompt

## Script notes
- Slope is rise over run: the change in y divided by the change in x, subtracting both coordinates in the same order.
- Line p goes through (1, 4) and (5, -2): rise -2 - 4 = -6, run 5 - 1 = 4, slope -6/4 = -3/2.
- Perpendicular means meeting at a right angle. Flip -3/2 to -2/3, then change the sign: 2/3. Check: (-3/2)(2/3) = -1.
- Point-slope form uses a slope and one point: y - 1 = (2/3)(x - 3). Distribute: y - 1 = (2/3)x - 2. Add 1: y = (2/3)x - 1.
- The x-intercept is where the line crosses the x-axis, so y = 0 there: 0 = (2/3)x - 1, so (2/3)x = 1 and x = 3/2.
- Ace's choice A, -1, is the y-intercept of line q. It is a real feature of the line, just not the one asked for. Reread the last line of the question before choosing.
- On the ACT: 4 choices, as here. On the SAT: this could also be an entered answer, typed as 3/2 or 1.5.

## Worked examples
### The problem
On screen: In the xy-plane, line p passes through the points (1, 4) and (5, -2). Line q is perpendicular to line p and passes through the point (3, 1). Line q crosses the x-axis at the point (a, 0). What is the value of a?
A) -1
B) 3/2
C) 7/3
D) 9/2

- Step 1: slope of p = (-2 - 4) / (5 - 1) = -6/4 = -3/2.
- Step 2: perpendicular slope = 2/3. Check: (-3/2)(2/3) = -1.
- Step 3: y - 1 = (2/3)(x - 3), so y = (2/3)x - 2 + 1 = (2/3)x - 1.
- Step 4: set y = 0: (2/3)x = 1, so x = 3/2.
- Check: the point (3/2, 0) and the point (3, 1) give slope (1 - 0) / (3 - 3/2) = 1 / (3/2) = 2/3. Correct slope, and (3, 1) is on the line.
- Answer: B) 3/2.

Why the wrong choices are wrong:
- A) -1: the y-intercept of line q (set x = 0), not the x-intercept.
- C) 7/3: uses slope 3/2 (sign changed, not flipped): y - 1 = (3/2)(x - 3) gives y = (3/2)x - 7/2, and y = 0 gives x = 7/3.
- D) 9/2: uses slope -2/3 (flipped, sign kept): y - 1 = (-2/3)(x - 3) gives y = (-2/3)x + 3, and y = 0 gives x = 9/2.

## Traps to call out
- `slope_rule` at 0:55 and 2:15: choices C and D each do only half of flip and negate.
- `wrong_quantity` at 0:00 and 2:15: Ace circles A, the y-intercept, when the question asks for where the line crosses the x-axis.

## Visuals
- 0:00 Blueprint grid. Problem card with choices A to D. Ace circles A with a marker, then pauses with the marker in the air.
- 0:15 Four-step plan card: "slope of p, flip and negate, write q, set y = 0".
- 0:30 Graph, x from -2 to 7, y from -4 to 6 (equal scale): points (1, 4) and (5, -2) labeled, line p drawn through them, slope triangle "rise -6, run 4".
- 0:55 Card: "-3/2: flip to -2/3, negate to 2/3". "(-3/2)(2/3) = -1" in green.
- 1:20 Line q drawn through (3, 1) with slope 2/3, a right-angle box where p and q cross. Algebra lines appear one at a time.
- 1:50 Line q's crossing with the x-axis flashes at (3/2, 0); a smaller gray dot at (0, -1) on the y-axis is labeled "y-intercept: not asked".
- 2:15 Wrong-choice panel: A "y-intercept", C "negated only", D "flipped only". Ace crosses out his circle on A and circles B.
- 2:40 Recap card: "Slope, flip and negate, point-slope, then answer the feature asked for." Practice prompt card.

## Desmos segment
Optional check at 2:15:
1. Line 1 type: `y-4=(-3/2)(x-1)`. Line p appears, falling left to right.
2. Line 2 type: `y=(2/3)x-1`. Line q appears, crossing p at a right angle (default equal-scale view).
3. Click line 2 where it meets the x-axis: Desmos shows the gray point (1.5, 0). So a = 1.5, which is 3/2.

## Practice prompt
In the xy-plane, line m has the equation y = (5/2)x - 4. Line n is parallel to line m and passes through the point (-2, 3). What is the y-coordinate of the y-intercept of line n?

Answer: 8. Parallel lines have the same slope, 5/2. Line n: y = (5/2)x + b. Substitute (-2, 3): 3 = (5/2)(-2) + b = -5 + b, so b = 8. Check: (5/2)(-2) + 8 = 3. Answering -4 reuses line m's intercept; answering -2 forgets the sign of the product (3 = 5 + b).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
