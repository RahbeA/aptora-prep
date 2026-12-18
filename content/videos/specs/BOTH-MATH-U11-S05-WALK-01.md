---
video_id: BOTH-MATH-U11-S05-WALK-01
title: Angles, chords and tangents in circles: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a circle's radius from a tangent length and the gap between an outside point and the circle, using the right angle at the point of tangency.

## Concepts
- A tangent is perpendicular to the radius at the point of tangency, so O, T and P make a right triangle with the right angle at T.
- The hypotenuse is OP, the distance from the outside point to the center.
- The shortest distance from P to the circle lies along line PO, so OP = r + that gap.
- Write the Pythagorean theorem with r in it and solve.

## Prerequisites
BOTH-MATH-U11-S05-EXP-01. BOTH-MATH-U10-S03 (Pythagorean theorem).

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: draw the right triangle. Legs r and 20, hypotenuse r + 8.
- 0:45 Step 2: r^2 + 400 = (r + 8)^2 = r^2 + 16r + 64.
- 1:10 Step 3: 400 = 16r + 64, so 16r = 336 and r = 21.
- 1:30 Check: 21^2 + 20^2 = 441 + 400 = 841 = 29^2.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- The setup in words: a circle has center O. Point P is outside the circle. Segment PT is tangent to the circle at T, and PT = 20. The point of the circle closest to P is 8 units from P.
- The closest point of the circle to P lies on segment PO. So OP is a radius plus 8: OP = r + 8.
- The radius OT meets the tangent PT at a right angle. The right triangle OTP has legs OT = r and PT = 20 and hypotenuse OP = r + 8.
- Expand (r + 8)^2 with all four products: r^2 + 8r + 8r + 64 = r^2 + 16r + 64. The r^2 cancels from both sides.
- 400 = 16r + 64. Subtract 64: 336 = 16r. Divide: r = 21.
- On the ACT: 4 choices; work from the stated lengths, not from how a figure looks. On the SAT: you might enter 21.

## Worked examples
### The problem
On screen: Point P lies outside a circle with center O. Segment PT is tangent to the circle at point T, and PT = 20. The shortest distance from P to the circle is 8. What is the radius of the circle?
A. 12
B. 21
C. 29
D. about 21.5
- Right angle at T: OT^2 + PT^2 = OP^2, with OT = r and OP = r + 8.
- r^2 + 20^2 = (r + 8)^2, so r^2 + 400 = r^2 + 16r + 64.
- 400 = 16r + 64, so 16r = 336 and r = 21.
- Check: OP = 29, and 21^2 + 20^2 = 441 + 400 = 841 = 29^2.
- Answer: B (21).
- A: 12 is 20 - 8, subtracting lengths with no triangle. C: 29 is OP, the distance from P to the center, not the radius. D: about 21.5 is sqrt(20^2 + 8^2), treating the 8 as a leg of the right triangle.

## Traps to call out
- `wrong_quantity` at 1:50: choice C gives OP instead of the radius.
- `hypotenuse_as_leg` at 1:50: choice D puts the 8 in as a leg and adds the squares.
- `dropped_term` at 0:45: expanding (r + 8)^2 as r^2 + 64 loses the 16r and leaves no equation to solve.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A circle with center O, point P to the right, tangent segment PT going up and to the left, touching the circle at T, labeled "20". The gap on segment PO between the circle and P labeled "8".
- 0:15 Triangle OTP outlined in orange with a right-angle box at T. Labels: OT = r, PT = 20, OP = r + 8. Ace walks the 8 gap from P to the circle's edge, nonverbal.
- 0:45 "(r + 8)^2" as a 2 by 2 area model: r^2, 8r, 8r, 64.
- 1:10 "400 = 16r + 64", "16r = 336", "r = 21"; choice B highlighted.
- 1:30 Check line: "441 + 400 = 841 = 29^2" with a green check.
- 1:50 Red labels: A "no triangle", C "that's OP", D "8 isn't a leg".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer".
- 2:45 Recap: "Tangent: right angle at T. Hypotenuse = r + gap." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Point Q is 26 units from the center of a circle with radius 10. A line through Q is tangent to the circle at point R. What is the length of QR?
Answer: 24. The radius to R is perpendicular to the tangent, so the distance from Q to the center is the hypotenuse: QR^2 + 10^2 = 26^2, QR^2 = 676 - 100 = 576, QR = 24.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
