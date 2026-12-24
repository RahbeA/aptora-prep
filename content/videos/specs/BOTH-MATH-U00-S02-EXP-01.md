---
video_id: BOTH-MATH-U00-S02-EXP-01
title: Solving one-variable equations by graphing both sides
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S02]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can solve a one-variable equation by graphing each side as its own y = equation and reading the x-coordinate of every crossing.

## Concepts
An equation says two expressions have the same value.
Graph y = (left side) and y = (right side) as two separate graphs.
Where the graphs cross, the two sides are equal, so every crossing is a solution.
The solution is the x-coordinate of the crossing; the y-coordinate is only the value both sides share.
The number of crossings is the number of real solutions, so zoom out before you count.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01).

## Outline
- 0:00 Hook: worked example 1 on screen; Ace clicks the crossing and circles 11
- 0:20 Concept: two sides, two graphs; a crossing is where the sides match
- 0:50 Worked example 1 (easy): a linear equation, read x = 4, not 11
- 1:45 Concept: count crossings; zoom out so none hide off screen
- 2:05 Worked example 2 (test level): a quadratic against a line, one crossing above the first window
- 3:25 Recap and practice prompt

## Script notes
- A solution of an equation is a value of x that makes the left side and the right side equal. Graph y = left side and y = right side. At a crossing, the two graphs have the same height at the same x, which is exactly "the two sides are equal."
- Every crossing point has two numbers. The x-coordinate is the solution. The y-coordinate is the shared value of the two sides, which the question did not ask for.
- Desmos marks crossings with gray dots when you click a graph. Clicking a dot shows its coordinates.
- Zoom out before counting. A crossing can sit outside the first window, and a missed crossing means a missed solution.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator and can use its graphing tools if it has them.

## Worked examples
### Worked example 1 (easy)
On screen:
What value of x satisfies the equation 4x - 5 = 2x + 3?
A) 11
B) -1
C) 4
D) 8

Steps:
1. Line 1: y = 4x - 5. Line 2: y = 2x + 3.
2. Click either line; a gray dot appears at the crossing. Click it: (4, 11).
3. The solution is the x-coordinate: x = 4.
4. By hand: subtract 2x from both sides: 2x - 5 = 3. Add 5: 2x = 8. Divide by 2: x = 4. Check: 4(4) - 5 = 11 and 2(4) + 3 = 11.

Answer: C) 4.

Why the wrong choices are wrong:
- A) 11: the y-coordinate of the crossing, the value both sides share.
- B) -1: moves the constants with the wrong signs, writing 2x = 3 - 5 = -2.
- D) 8: stops at 2x = 8 and forgets to divide by 2.

### Worked example 2 (test level)
On screen:
The equation x^2 - 5 = 3x + 13 has exactly one positive solution. What is it?
A) 31
B) 6
C) 3
D) 18

Steps:
1. Line 1: y = x^2 - 5 (right arrow after the exponent). Line 2: y = 3x + 13.
2. In the first window only one crossing shows, at (-3, 4). Zoom out: a second crossing appears at (6, 31).
3. Two crossings, so two real solutions: x = -3 and x = 6. The positive one is x = 6.
4. By hand: subtract 3x + 13 from both sides to get x^2 - 3x - 18 = 0, which factors as (x - 6)(x + 3) = 0, giving x = 6 or x = -3. Check x = 6: 36 - 5 = 31 and 3(6) + 13 = 31.

Answer: B) 6.

Why the wrong choices are wrong:
- A) 31: the y-coordinate of the crossing at (6, 31).
- C) 3: flips the sign of the negative solution, -3. Check: 3^2 - 5 = 4, but 3(3) + 13 = 22.
- D) 18: the constant from x^2 - 3x - 18 = 0, not a solution. Check: 18^2 - 5 = 319, but 3(18) + 13 = 67.

## Traps to call out
- `wrong_quantity` at 0:50: choice A in worked example 1 is the y-coordinate 11 instead of the x-coordinate 4.
- `wrong_quantity` at 2:05: choice A in worked example 2 is the y-coordinate 31 of the crossing at (6, 31).
- In words (no code), at 2:05: counting only the crossings in the first window; the crossing at (6, 31) is easy to miss until you zoom out.

## Visuals
- Blueprint grid background; Desmos graph panel on the right, expression list on the left.
- 0:00 Question card. Ace (official rig) clicks the crossing, sees (4, 11) and circles the 11, nonverbal.
- 0:20 Two lines drawn in two colors; a vertical dashed guide drops from the crossing to the x-axis, labeled "x = the solution". A horizontal guide to the y-axis is labeled "y = the shared value".
- 0:50 Window x from -2 to 8, y from -6 to 14. Gray dot at (4, 11). Callout: "Answer with x. 11 is just the height." Ace erases his circle around 11 and circles 4.
- 1:45 Card: "Number of crossings = number of real solutions. Zoom out first."
- 2:05 First window x from -10 to 10, y from -7 to 7 shows the parabola y = x^2 - 5 and the line y = 3x + 13 crossing once at (-3, 4). Zoom out to x from -6 to 9, y from -8 to 36: second gray dot at (6, 31).
- 3:25 Recap card: "Each side gets its own y =. Read x at every crossing." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `y=4x-5`. Line 2: `y=2x+3`. Click a line, then the gray dot: (4, 11).
2. Clear both lines. Line 1: `y=x^2`, right arrow, `-5`. Line 2: `y=3x+13`.
3. Click a graph: a gray dot at (-3, 4). Scroll out or press the minus button until a second gray dot shows at (6, 31).

## Practice prompt
Which of the following is a solution to the equation |x - 3| = 0.5x + 1?
A) 5
B) -2
C) 2
D) 8

Answer: D) 8. Graph y = |x - 3| (type abs( or the | key) and y = 0.5x + 1. They cross at (4/3, 5/3) and (8, 5). Check x = 8: |8 - 3| = 5 and 0.5(8) + 1 = 5. A) 5 is the y-coordinate of the crossing at (8, 5). B) -2 is not a crossing: |-2 - 3| = 5, but 0.5(-2) + 1 = 0. C) 2 is not a crossing: |2 - 3| = 1, but 0.5(2) + 1 = 2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
