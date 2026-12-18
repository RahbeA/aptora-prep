---
video_id: BOTH-MATH-U11-S04-WALK-01
title: Equation of a circle: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write the equation of a circle from the two endpoints of a diameter, using the midpoint for the center and half the length for the radius.

## Concepts
- The center of a circle is the midpoint of any diameter.
- The radius is half the diameter's length, found with the distance formula.
- The right side of the equation is r^2, so square the radius at the end.

## Prerequisites
BOTH-MATH-U11-S04-EXP-01. BOTH-MATH-U10-S09 (distance and midpoint).

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: midpoint ((-7 + 3)/2, (3 + (-21))/2) = (-2, -9).
- 0:40 Step 2: diameter length sqrt(10^2 + 24^2) = 26, so r = 13.
- 1:05 Step 3: r^2 = 169; the equation is (x + 2)^2 + (y + 9)^2 = 169.
- 1:25 Check: plug in (3, -21): 25 + 144 = 169.
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- The diameter runs from (-7, 3) to (3, -21). Its middle point is the center.
- Midpoint: average the x's, (-7 + 3)/2 = -2, and average the y's, (3 - 21)/2 = -9. Center (-2, -9).
- Length of the diameter: the x's differ by 10 and the y's by 24. sqrt(100 + 576) = sqrt(676) = 26. (10, 24, 26 is the 5, 12, 13 right triangle doubled.)
- Radius: 26 / 2 = 13. Right side: 13^2 = 169.
- Center (-2, -9) gives (x + 2) and (y + 9): subtracting a negative.
- Shortcut for r^2: the squared distance from the center to an endpoint: (3 - (-2))^2 + (-21 - (-9))^2 = 25 + 144 = 169.
- On the ACT: 4 choices. On the SAT: this may be multiple choice, or ask for r^2 as an entered number.

## Worked examples
### The problem
On screen: In the xy-plane, the points (-7, 3) and (3, -21) are the endpoints of a diameter of a circle. Which equation describes the circle?
A. (x - 2)^2 + (y - 9)^2 = 169
B. (x + 2)^2 + (y + 9)^2 = 169
C. (x + 2)^2 + (y + 9)^2 = 676
D. (x + 2)^2 + (y + 9)^2 = 13
- Center: midpoint = (-2, -9).
- Diameter: sqrt(10^2 + 24^2) = 26. Radius: 13. r^2 = 169.
- Equation: (x + 2)^2 + (y + 9)^2 = 169.
- Check with (-7, 3): (-7 + 2)^2 + (3 + 9)^2 = 25 + 144 = 169.
- Answer: B ((x + 2)^2 + (y + 9)^2 = 169).
- A: puts the center at (2, 9), the signs flipped the wrong way. C: 676 is 26^2, using the diameter as the radius. D: 13 is r, not r^2.

## Traps to call out
- `sign_error` at 1:45: choice A writes (x - 2) and (y - 9) for a center of (-2, -9).
- `wrong_quantity` at 1:45: choice C squares the diameter instead of the radius.
- `forgot_square` at 1:45: choice D puts r on the right side instead of r^2.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A grid, x from -16 to 12 and y from -24 to 6, with the two endpoints plotted and a segment between them.
- 0:15 The midpoint drops onto the segment: "(-2, -9)".
- 0:40 A right triangle under the segment with legs "10" and "24" and hypotenuse "26". Ace snaps the segment in half like a breadstick, nonverbal: "r = 13".
- 1:05 The circle draws itself through both endpoints. "(x + 2)^2 + (y + 9)^2 = 169"; B highlighted.
- 1:25 Check line: "(-7 + 2)^2 + (3 + 9)^2 = 25 + 144 = 169" with a green check.
- 1:45 Red labels: A "center in the wrong quadrant", C "26 is the diameter", D "square the radius".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may ask for r^2 as a number".
- 2:45 Recap: "Midpoint = center. Half the length = r. Right side = r^2." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A circle in the xy-plane has center (-8, 6) and passes through the point (4, 1). Its equation can be written as (x + 8)^2 + (y - 6)^2 = c. What is the value of c?
Answer: 169. c = r^2 = (4 - (-8))^2 + (1 - 6)^2 = 144 + 25 = 169.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
