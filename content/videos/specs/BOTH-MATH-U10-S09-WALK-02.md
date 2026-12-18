---
video_id: BOTH-MATH-U10-S09-WALK-02
title: Distance, midpoint and partitioning a segment: worked problem 2
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S09]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the distance between two points with negative coordinates, handling the signs of the changes and squaring before adding.

## Concepts
- The legs of the right triangle are the change in x and the change in y.
- Subtracting a negative is adding: 2 - (-3) = 5.
- A negative change is fine: squaring makes it positive.
- Square, add, then take the square root.

## Prerequisites
BOTH-MATH-U10-S09-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: the legs, 2 - (-3) = 5 and -7 - 5 = -12.
- 0:45 Step 2: square and add, 25 + 144 = 169.
- 1:05 Step 3: square root, 13.
- 1:20 Check: 5-12-13 is a triple; the negative leg turned positive when squared.
- 1:40 Why each wrong choice is wrong.
- 2:20 Desmos check.
- 2:35 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- Plot the points: (-3, 5) is up and to the left, (2, -7) is down and to the right. The segment between them is the hypotenuse of a right triangle with a horizontal leg and a vertical leg.
- Horizontal leg: change in x = 2 - (-3) = 2 + 3 = 5.
- Vertical leg: change in y = -7 - 5 = -12. The minus sign just means "down". Its length is 12.
- Square and add: 5^2 + (-12)^2 = 25 + 144 = 169. Note (-12)^2 = 144, positive.
- Square root: sqrt(169) = 13.
- It doesn't matter which point you start from: the changes flip sign, and the squares are the same.
- On the ACT: 4 choices. On the SAT: this could be a student-produced response where you enter 13.

## Worked examples
### The problem
On screen: In the xy-plane, a segment joins (-3, 5) to (2, -7). How long is the segment?
A. 169
B. 17
C. 13
D. sqrt(17)
- Legs: 2 - (-3) = 5 and -7 - 5 = -12.
- Square and add: 25 + 144 = 169.
- Square root: sqrt(169) = 13.
- Answer: C (13).
- A: 169 is the sum of the squares, before the square root. B: 17 is 5 + 12, adding the leg lengths. D: sqrt(17) is sqrt(5 + 12), adding the legs without squaring them.

## Traps to call out
- `forgot_root` at 1:05 and 1:40: choice A stops at 169.
- `forgot_square` at 1:40: choice D adds the legs before squaring.
- `wrong_quantity` at 1:40: choice B is the walking distance along the grid, not the straight-line distance.

## Visuals
- 0:00 Blueprint grid background. Problem card with choices A to D. Coordinate plane, x from -6 to 6 and y from -10 to 8, gridlines every 1 unit, labels every 2. Points (-3, 5) and (2, -7) plotted and joined by a segment.
- 0:15 A horizontal leg from (-3, 5) to (2, 5) labeled "2 - (-3) = 5" and a vertical leg from (2, 5) down to (2, -7) labeled "-7 - 5 = -12", with a right angle mark at (2, 5).
- 0:45 "5^2 + (-12)^2 = 25 + 144 = 169". The (-12)^2 term flashes and becomes +144.
- 1:05 "sqrt(169) = 13". C highlighted. Ace stretches a measuring tape along the segment that reads 13, nonverbal.
- 1:20 Check card: "5-12-13 triple", green check.
- 1:40 Red labels: A "forgot the root", B "walked the grid", D "forgot to square".
- 2:20 Desmos screen (see Desmos segment).
- 2:35 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer".
- 2:45 Recap: "Changes, square (negatives turn positive), add, root." Practice prompt card.

## Desmos segment
- Line 1 type: `A=(-3,5)`. A point appears at (-3, 5).
- Line 2 type: `B=(2,-7)`. A point appears at (2, -7).
- Line 3 type: `distance(A,B)`. Desmos shows the value 13 at the right of the line.
- By hand fallback: the steps above, sqrt(5^2 + 12^2) = 13.
- Script notes: confirm while recording that the distance() function shows exactly 13 on line 3.

## Practice prompt
Point M is at (1, -6) and point N is at (-6, 18) in the xy-plane. How long is segment MN?
Answer: 25. Changes: -6 - 1 = -7 and 18 - (-6) = 24. Square and add: 49 + 576 = 625. sqrt(625) = 25. Check: 7-24-25 is a triple.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
