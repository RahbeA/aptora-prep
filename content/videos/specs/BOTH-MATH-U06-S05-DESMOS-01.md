---
video_id: BOTH-MATH-U06-S05-DESMOS-01
title: Rational and radical equations, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S05, BOTH-MATH-U00-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student solves a radical equation in Desmos by graphing each side and reading the intersection, which automatically leaves out extraneous solutions.

## Concepts
- Graph each side of the equation as its own y = line. The x-coordinate of each intersection is a solution.
- Desmos graphs the original equation, not the squared one, so an extraneous solution simply does not show up as an intersection.
- The answer is the x-coordinate, not the y-coordinate of the intersection point.

## Prerequisites
BOTH-MATH-U00-S02-DESMOS-01 (Desmos intersections), BOTH-MATH-U06-S05-EXP-01 (Rational and radical equations).

## Outline
- 0:00 The question on screen. Ace squares both sides by hand and gets two answers.
- 0:20 Type the left side as y = sqrt(x + 7).
- 0:40 Type the right side as y = x - 5. One intersection appears.
- 1:05 Click it: (9, 4). The answer is the x-coordinate, 9.
- 1:30 Why there is no second intersection at x = 2: the check by hand.
- 2:10 Bonus: graph the squared equation to see where the fake answer came from.
- 2:35 Recap and practice prompt.

## Script notes
- Desmos turns an equation into a picture. Put the left side in one graph and the right side in another; where they meet, the two sides are equal.
- An extraneous solution is a number that solves the squared equation but not the original. Ace squared both sides by hand and found 2 and 9. Desmos shows only one meeting point because it graphs the original square root, which is never negative.
- The intersection point is (9, 4). The question asks for x, so the answer is 9. The 4 is the value of each side there.
- By-hand check of x = 2: sqrt(9) = 3 but 2 - 5 = -3. Not equal.
- On the SAT, Desmos is in Bluebook for the whole Math section. On the ACT, online testers have it built in; paper testers use their own permitted calculator and solve by hand with a check.

## Worked examples
### Worked example 1 (test level)
On screen: What is the solution to the equation sqrt(x + 7) = x - 5?
A. 2
B. 4
C. 2 and 9
D. 9
- In Desmos: `y=sqrt(x+7)` and `y=x-5`.
- One intersection appears at (9, 4).
- The solution is the x-coordinate: x = 9.
- Check by hand: sqrt(16) = 4 and 9 - 5 = 4. True.
- Answer: D (9).
- A: 2 solves the squared equation x + 7 = (x - 5)^2 but fails the original: sqrt(9) = 3, not -3. B: 4 is the y-coordinate of the intersection, not x. C keeps the extraneous 2 along with 9.

## Traps to call out
- `extraneous_root` at 0:00 and 1:30: Ace keeps x = 2 from squaring by hand.
- `wrong_quantity` at 1:05: choice B gives the y-coordinate of the intersection instead of x.

## Visuals
- 0:00 Blueprint grid. Question card with all four choices. Ace scribbles "x = 2, x = 9" and reaches for C.
- 0:20 Desmos panel, window x from -8 to 14, y from -6 to 8. The square root curve starts at (-7, 0) and rises.
- 0:40 The line y = x - 5 appears, crossing the curve once.
- 1:05 Gray point labeled (9, 4). A callout arrow on the 9: "answer is x".
- 1:30 Vertical dashed line at x = 2: the curve is at height 3, the line at height -3. Label "3 vs -3: not equal". Ace looks between the two heights and switches to D.
- 2:10 Squared version graphed in a faded color: two intersections at x = 2 and x = 9. Label "squaring adds a fake meeting point".
- 2:35 Recap card: "Graph each side. Click the meeting point. Read x." Then the practice prompt card.

## Desmos segment
1. Line 1 type: `y=sqrt(x+7)` (type sqrt and Desmos makes the root symbol). A curve starts at (-7, 0) and rises slowly to the right.
2. Line 2 type: `y=x-5`. A straight line with slope 1 appears.
3. Click either graph. One gray intersection point appears; click it to show (9, 4). The solution is x = 9.
4. Optional, to show the extraneous answer: hide lines 1 and 2, then type `y=x+7` and `y=(x-5)^2`. Clicking shows two intersections, (2, 9) and (9, 16). Only x = 9 survives in the original graphs.

## Practice prompt
What value of x satisfies sqrt(2x + 10) = x + 1? (Enter your answer.)
Answer: 3. Graphing y = sqrt(2x + 10) and y = x + 1 gives one intersection at (3, 4). By hand: 2x + 10 = x^2 + 2x + 1, so x^2 = 9 and x = 3 or x = -3. Check x = -3: sqrt(4) = 2, but -3 + 1 = -2, so -3 is extraneous.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
