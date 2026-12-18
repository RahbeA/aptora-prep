---
video_id: BOTH-MATH-U06-S06-WALK-02
title: Graph transformations: worked problem 2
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
The student moves a point through a combined transformation (a horizontal shift plus a vertical stretch and reflection) by handling the inside and the outside separately.

## Concepts
- In y = a f(x - h) + k, the inside (x - h) changes x-coordinates and the outside (a and k) changes y-coordinates.
- To move the point (p, q): the new x solves x - h = p; the new y is a times q, then plus k.
- A negative a reflects over the x-axis; its size stretches (if bigger than 1) or shrinks (if between 0 and 1) vertically.

## Prerequisites
BOTH-MATH-U06-S06-EXP-01 (Graph transformations).

## Outline
- 0:00 The problem on screen.
- 0:20 Step 1: split the rule into inside (x + 1) and outside (-2 times).
- 0:50 Step 2: the x-coordinate. Solve x + 1 = 3.
- 1:20 Step 3: the y-coordinate. Multiply -2 by -2.
- 1:50 Check by plugging back in.
- 2:15 Why each wrong choice is tempting.
- 2:40 Recap and practice prompt.

## Script notes
- The original graph passes through (3, -2), so f(3) = -2.
- The new graph needs an input where f gets fed 3. Inside is x + 1, so x + 1 = 3 and x = 2. The point moves left 1.
- The outside multiplies the output by -2: -2 times f(3) = -2 times -2 = 4. A negative times a negative is positive.
- New point: (2, 4).
- Check: at x = 2, y = -2 f(2 + 1) = -2 f(3) = -2(-2) = 4.
- A vertical stretch by factor 2 doubles the distance from the x-axis; the minus sign flips which side of the axis the point is on.

## Worked examples
### Worked example 1 (test level)
On screen: The point (3, -2) lies on the graph of y = f(x). Which point must lie on the graph of y = -2f(x + 1)?
A. (4, 4)
B. (2, -4)
C. (2, 4)
D. (4, -4)
- Inside: x + 1 = 3, so x = 2.
- Outside: y = -2 f(3) = -2(-2) = 4.
- New point: (2, 4).
- Check: -2 f(2 + 1) = -2 f(3) = 4. True.
- Answer: C (2, 4).
- A shifts right instead of left (solving x = 3 + 1). B gets x right but multiplies by 2 instead of -2, dropping the reflection. D makes both mistakes.

## Traps to call out
- `sign_error` at 0:50 and 1:20: shifting the wrong direction for x + 1, or dropping the negative in -2.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices. Ace sketches an arrow to the right and reaches for A.
- 0:20 The rule "y = -2 f(x + 1)" with "x + 1" boxed in blue (labeled "inside: x") and "-2" boxed in orange (labeled "outside: y").
- 0:50 "x + 1 = 3, so x = 2". Arrow from 3 to 2 on a small number line labeled "left 1".
- 1:20 "-2 times -2 = 4".
- 1:50 Coordinate grid, x from -2 to 6, y from -6 to 6: point (3, -2) in gray, point (2, 4) in blue, a curved arrow between them labeled "left 1, flip, stretch by 2". Ace rubs out his arrow and taps C.
- 2:15 Choice strip with one-line reasons under A, B and D.
- 2:40 Recap card: "Inside moves x (opposite). Outside moves y (as written)." Then the practice prompt card.

## Desmos segment
None

## Practice prompt
The point (-1, 6) lies on the graph of y = f(x). Which point must lie on the graph of y = (1/2)f(x - 3)?
A. (2, 3)
B. (-4, 3)
C. (2, 12)
D. (-1, 3)
Answer: A (2, 3). Inside: x - 3 = -1, so x = 2. Outside: (1/2)(6) = 3. B shifts left instead of right. C multiplies by 2 instead of 1/2. D forgets the horizontal shift.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
