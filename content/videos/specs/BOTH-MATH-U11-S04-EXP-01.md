---
video_id: BOTH-MATH-U11-S04-EXP-01
title: Equation of a circle
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read the center and radius from a circle's equation in standard form, find points like the leftmost point, and rewrite an expanded equation in standard form by completing the square.

## Concepts
- A circle is every point at the same distance r (the radius) from a center (h, k).
- Standard form: (x - h)^2 + (y - k)^2 = r^2. It comes from the distance formula.
- The center's coordinates are the numbers being subtracted, so the signs flip: (y + 7) means k = -7.
- The right side is r^2. The radius is its square root.
- The leftmost and rightmost points are r units left and right of the center; the highest and lowest are r units up and down.
- Expanded form, such as x^2 + y^2 + Dx + Ey + F = 0, becomes standard form by completing the square in x and in y, adding the same amounts to both sides.

## Prerequisites
BOTH-MATH-U10-S09 (distance and midpoint). BOTH-MATH-U04-S02 (multiplying polynomials).

## Outline
- 0:00 Hook: a circle on a grid and its equation; Ace reads 121 as the radius and stretches a ruler far off the screen.
- 0:20 Where the equation comes from: distance r from (h, k).
- 1:00 Worked example 1 (easy): reading center and radius, then the leftmost point.
- 2:00 Completing the square, one variable at a time.
- 2:50 Worked example 2 (test level): radius from an expanded equation.
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A point (x, y) is on the circle when its distance to the center is r. Squaring the distance formula gives (x - h)^2 + (y - k)^2 = r^2.
- Read the center by asking "what makes each parenthesis zero?" (x - 10) is zero at x = 10. (y + 7) is zero at y = -7. Center (10, -7).
- The right side, 121, is r^2. r = sqrt(121) = 11.
- The leftmost point has the center's y and the x moved r to the left: (10 - 11, -7) = (-1, -7).
- Completing the square: for x^2 - 16x, take half of -16, which is -8, and square it: 64. x^2 - 16x + 64 = (x - 8)^2. Whatever you add on the left you add on the right.
- Move the plain number to the right side first, changing its sign.
- On the ACT: 4 choices. On the SAT: circle equations show up as multiple choice or a student-produced response, and Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A circle in the xy-plane has the equation (x - 10)^2 + (y + 7)^2 = 121. What are the coordinates of the leftmost point on the circle?
A. (-1, -7)
B. (10, -18)
C. (-111, -7)
D. (-21, 7)
- Center: (10, -7). Radius: sqrt(121) = 11.
- Leftmost point: same y as the center, x reduced by 11: (10 - 11, -7) = (-1, -7).
- Check: (-1 - 10)^2 + (-7 + 7)^2 = 121 + 0 = 121.
- Answer: A (-1, -7).
- B: (10, -18) is the lowest point, 11 below the center. C: (-111, -7) moves 121 to the left, using r^2 as the radius. D: (-21, 7) starts from (-10, 7), keeping the signs as printed, and then moves 11 left.

### Worked example 2 (test level)
On screen: The equation x^2 + y^2 - 16x + 10y + 53 = 0 defines a circle in the xy-plane. How long is the radius of this circle?
A. 36
B. sqrt(53)
C. 6
D. sqrt(142)
- Group and move the constant: (x^2 - 16x) + (y^2 + 10y) = -53.
- Complete the squares: add (16/2)^2 = 64 and (10/2)^2 = 25 to both sides.
- (x - 8)^2 + (y + 5)^2 = -53 + 64 + 25 = 36.
- r = sqrt(36) = 6. The center is (8, -5).
- Answer: C (6).
- A: 36 is r^2, not r. B: sqrt(53) treats the constant in the expanded equation as r^2. D: sqrt(142) moves 53 to the right side without changing its sign: 53 + 64 + 25 = 142.

## Traps to call out
- `forgot_root` at 0:00 and 2:50: reading r^2 as the radius (Ace in the hook; choice A in example 2; choice C in example 1).
- `sign_error` at 1:00 and 2:50: choice D in example 1 keeps the printed signs for the center; choice D in example 2 moves 53 without changing its sign.
- `wrong_feature` at 1:00: choice B in example 1 gives the lowest point instead of the leftmost.

## Visuals
- 0:00 Blueprint grid background. A circle on a grid, window x from -4 to 24, y from -20 to 6, with its equation (x - 10)^2 + (y + 7)^2 = 121 above it. Ace stretches a ruler 121 squares long, way past the circle.
- 0:20 A center dot (h, k), a radius segment r to a point (x, y), and a right triangle with legs x - h and y - k: "(x - h)^2 + (y - k)^2 = r^2".
- 1:00 Worked example 1 card; center (10, -7) marked; a radius segment pointing left to (-1, -7); A highlighted. The lowest point (10, -18) shown in gray for comparison.
- 2:00 Area-model squares: x^2 - 16x with a missing corner piece labeled "64"; the same for y^2 + 10y with "25".
- 2:50 Worked example 2 card; the three algebra lines with "+64" and "+25" highlighted on both sides; C highlighted.
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: multiple choice or enter your answer; Desmos for all of Math".
- 4:30 Recap card: "Signs flip for the center. Right side = r^2. Complete the square on both sides." Practice prompt card.

## Desmos segment
None. (The Desmos way is its own video, BOTH-MATH-U11-S04-DESMOS-01.)

## Practice prompt
A circle in the xy-plane has center (-11, 2) and radius 3 sqrt(2). Its equation can be written as (x + 11)^2 + (y - 2)^2 = c. What is the value of c?
Answer: 18. c = r^2 = (3 sqrt(2))^2 = 9 x 2 = 18. Writing 3 sqrt(2) itself, or 6, are the slips to avoid.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
