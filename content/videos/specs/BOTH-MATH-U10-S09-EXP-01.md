---
video_id: BOTH-MATH-U10-S09-EXP-01
title: Distance, midpoint and partitioning a segment
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S09]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the distance between two points with a right triangle, find a midpoint by averaging coordinates, and find the point that splits a segment in a given ratio.

## Concepts
- Distance: the change in x and the change in y are the legs of a right triangle, and the segment is its hypotenuse.
- Square the two changes, add them, and take the square root.
- Midpoint: average the x-coordinates and average the y-coordinates.
- A ratio of a:b splits a segment into a + b equal parts. The point is a/(a + b) of the way from the first endpoint.

## Prerequisites
BOTH-MATH-U10-S03-EXP-01.

## Outline
- 0:00 Hook: two points on a grid joined by a slanted segment. "How long is it, and where is its middle?"
- 0:20 Midpoint: average each coordinate.
- 0:50 Worked example 1 (easy): a midpoint.
- 1:40 Distance: build the right triangle.
- 2:20 Worked example 2 (test level): a distance.
- 3:20 Partitioning: a ratio a:b means a + b equal parts.
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A point (x, y) gives its left-right position first, then up-down.
- Midpoint: the point exactly halfway between two endpoints. Average the x's and average the y's: ((x_1 + x_2)/2, (y_1 + y_2)/2).
- Distance: draw a horizontal leg and a vertical leg from one point to the other. The horizontal leg is the change in x, the vertical leg is the change in y, and the segment is the hypotenuse. So distance = sqrt((change in x)^2 + (change in y)^2).
- The sign of a change does not matter for distance, because squaring makes it positive.
- Partitioning: a point that divides segment AB in the ratio a:b (from A to B) is a/(a + b) of the way from A to B. Find the changes from A to B, take that fraction of each, and add the results to A.
- Partition example on the worked example 2 points: the point that splits the segment from (-2, -3) to (6, 12) in the ratio 1:3 is 1/4 of the way. The changes are 8 and 15, a quarter of each is 2 and 3.75, so the point is (-2 + 2, -3 + 3.75) = (0, 0.75).
- On the ACT: 4 choices per Math question. On the SAT: multiple choice or a student-produced response, and Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: Segment CD has endpoints C(-4, 7) and D(10, -1). Which point is the midpoint of segment CD?
A. (3, 3)
B. (7, -4)
C. (6, 6)
D. (-7, 4)
- Average the x's: (-4 + 10) / 2 = 6 / 2 = 3.
- Average the y's: (7 + (-1)) / 2 = 6 / 2 = 3.
- Midpoint: (3, 3).
- Check: from (-4, 7) to (3, 3) the changes are +7 and -4; from (3, 3) to (10, -1) they are +7 and -4 again. Same step both halves.
- Answer: A ((3, 3)).
- B: (7, -4) is half of each change, (14/2, -8/2), not added to an endpoint. C: (6, 6) adds the coordinates but forgets to divide by 2. D: (-7, 4) is half of each change with the signs flipped.

### Worked example 2 (test level)
On screen: In the xy-plane, point E is at (-2, -3) and point F is at (6, 12). What is the length of segment EF?
A. 289
B. 23
C. 17
D. sqrt(23)
- Change in x: 6 - (-2) = 8. Change in y: 12 - (-3) = 15.
- Square and add: 8^2 + 15^2 = 64 + 225 = 289.
- Square root: sqrt(289) = 17.
- Check: 8-15-17 is a Pythagorean triple.
- Answer: C (17).
- A: 289 is the sum of the squares, before the square root. B: 23 is 8 + 15, adding the legs as if you walked along the grid. D: sqrt(23) adds the changes without squaring them.

## Traps to call out
- `forgot_root` at 2:20: choice A in worked example 2 stops at 289.
- `forgot_square` at 2:20: choice D in worked example 2 takes the root of 8 + 15.
- `partial_step` at 0:50: choice C in worked example 1 adds but does not divide by 2.

## Visuals
- 0:00 Blueprint grid background. Coordinate plane, x from -6 to 12 and y from -6 to 14, gridlines every 1 unit, labels every 2. Points (-2, -3) and (6, 12) joined by a segment. Ace stands at one end looking along it, nonverbal.
- 0:20 Two points on a number line, 2 and 8, with the halfway point 5 marked: "average". Then the same idea in x and y separately.
- 0:50 Worked example 1 card with choices; the points (-4, 7) and (10, -1) plotted, the midpoint (3, 3) appearing halfway. A highlighted.
- 1:40 Back to (-2, -3) and (6, 12): a horizontal leg from (-2, -3) to (6, -3) labeled 8 and a vertical leg from (6, -3) to (6, 12) labeled 15, with a right angle mark at (6, -3).
- 2:20 Worked example 2 card, "64 + 225 = 289", "sqrt(289) = 17". C highlighted.
- 3:20 The segment from (-2, -3) to (6, 12) split into 4 equal parts with tick marks; the first tick labeled (0, 0.75) and "1 : 3".
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: multiple choice or enter your answer; Desmos for all of Math".
- 4:30 Recap card: "Distance: legs, square, add, root. Midpoint: average. Ratio a:b: a + b parts." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Point P lies on the segment from A(0, 0) to B(10, 15) and divides it so that AP : PB = 2 : 3. What are the coordinates of P?
Answer: (4, 6). The ratio 2:3 makes 5 equal parts, so P is 2/5 of the way from A. The changes are 10 and 15; 2/5 of each is 4 and 6. Adding to A gives (4, 6). Check: from P to B the changes are 6 and 9, which is 3/5 of the way.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
