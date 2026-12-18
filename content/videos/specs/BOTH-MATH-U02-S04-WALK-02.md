---
video_id: BOTH-MATH-U02-S04-WALK-02
title: Parallel and perpendicular lines: worked problem 2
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
The student can find an unknown coefficient that makes two lines in standard form perpendicular, by writing each slope and setting their product equal to -1.

## Concepts
- For a line Ax + By = C (with B not 0), the slope is -A/B, found by solving for y.
- A slope can contain a constant, such as k/6; treat k like a number.
- Perpendicular: the slopes multiply to -1. Parallel: the slopes are equal.
- Set up one equation in k and solve it; then check by substituting k back.

## Prerequisites
BOTH-MATH-U02-S02-EXP-01 (slope from standard form) and BOTH-MATH-U02-S04-EXP-01.

## Outline
- 0:00 The problem on screen (no title card); Ace sets the two slopes equal
- 0:15 Plan: slope of each line, then product = -1
- 0:30 Step 1: slope of 3x + 5y = 2
- 0:55 Step 2: slope of kx - 6y = 7, keeping k
- 1:25 Step 3: product = -1, solve for k
- 1:55 Check by substituting k = 10
- 2:15 Why each wrong choice is tempting
- 2:40 Recap and practice prompt

## Script notes
- Standard form is Ax + By = C. To read the slope, solve for y. Subtract the x term, then divide every term by the y coefficient.
- First line: 5y = -3x + 2, so y = (-3/5)x + 2/5. Slope -3/5.
- Second line: -6y = -kx + 7. Divide every term by -6: y = (k/6)x - 7/6. Slope k/6. Dividing -kx by -6 makes it positive.
- Perpendicular means the slopes multiply to -1: (-3/5)(k/6) = -1. Simplify the left side: -3k/30 = -k/10. So -k/10 = -1, and k = 10.
- Check: with k = 10, the second slope is 10/6 = 5/3, and (-3/5)(5/3) = -1.
- Ace set the slopes equal, which is the condition for parallel lines, not perpendicular ones. Read the relationship in the question before writing the equation.
- On the ACT: 4 choices. On the SAT: often an entered answer; here it would be typed as 10.

## Worked examples
### The problem
On screen: In the xy-plane, the graphs of 3x + 5y = 2 and kx - 6y = 7, where k is a constant, are perpendicular lines. What is the value of k?
A) -10
B) -18/5
C) 18/5
D) 10

- Step 1: 5y = -3x + 2, so y = (-3/5)x + 2/5. Slope -3/5.
- Step 2: -6y = -kx + 7, so y = (k/6)x - 7/6. Slope k/6.
- Step 3: (-3/5)(k/6) = -1, so -3k/30 = -1, so -k/10 = -1, so k = 10.
- Check: slope 10/6 = 5/3; (-3/5)(5/3) = -15/15 = -1.
- Answer: D) 10.

Why the wrong choices are wrong:
- A) -10: sets k/6 equal to -5/3 (flipped, sign kept). With k = -10 the slopes multiply to (-3/5)(-5/3) = 1, not -1.
- B) -18/5: sets the slopes equal, k/6 = -3/5, so k = -18/5. That makes the lines parallel.
- C) 18/5: sets k/6 = 3/5 (sign changed, not flipped). The slopes multiply to (-3/5)(3/5) = -9/25.

## Traps to call out
- `slope_rule` at 0:00 and 2:15: Ace uses the parallel condition (choice B); choices A and C each do only half of flip and negate.
- `sign_error` at 0:55: dividing -kx by -6 and writing the slope as -k/6 leads to k = -10, choice A.

## Visuals
- 0:00 Blueprint grid. Problem card with choices A to D. Ace writes "-3/5 = k/6" on a whiteboard and circles B.
- 0:15 Plan card: "slope 1, slope 2, product = -1".
- 0:30 Algebra for the first line, one line at a time; "slope -3/5" boxed.
- 0:55 Algebra for the second line; the two negatives in "-kx / -6" highlighted and merging into "+k/6". "slope k/6" boxed.
- 1:25 Equation card: "(-3/5)(k/6) = -1", then "-k/10 = -1", then "k = 10" boxed in green.
- 1:55 Graph, x from -3 to 4, y from -3 to 3 (equal scale): 3x + 5y = 2 and 10x - 6y = 7 drawn, a right-angle box where they cross. For contrast, Ace's parallel version (k = -18/5) appears as a faint dashed line that never meets the first line.
- 2:15 Wrong-choice panel: A "flipped only", B "parallel", C "negated only". Ace erases "=" between the slopes and writes "times = -1".
- 2:40 Recap card: "Slope of Ax + By = C is -A/B. Perpendicular: multiply to -1. Parallel: equal." Practice prompt card.

## Desmos segment
Optional check at 1:55:
1. Line 1 type: `3x+5y=2`.
2. Line 2 type: `kx-6y=7`. Desmos offers a slider for k; click "k" to add it.
3. Drag the slider to k = 10. The two lines cross at a right angle (default equal-scale view).
4. Drag to k = -3.6. Line 2 now runs parallel to line 1 and never meets it.

## Practice prompt
In the xy-plane, the graphs of 3x + ay = 5 and 9x - 6y = 4, where a is a constant, are parallel lines. What is the value of a?

Answer: -2. Second line: -6y = -9x + 4, so y = (3/2)x - 2/3, slope 3/2. First line: ay = -3x + 5, slope -3/a. Parallel lines have equal slopes: -3/a = 3/2, so 3a = -6 and a = -2. Check: 3x - 2y = 5 gives y = (3/2)x - 5/2, the same slope with a different intercept, so the lines are parallel and not the same line. Answering 2 drops the sign; answering 4.5 uses the perpendicular condition.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
