---
video_id: ACT-MATH-U04-S03-WALK-01
title: Polygons and their angles: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the number of sides of a regular polygon from one interior angle by going through the exterior angle.

## Concepts
- At each vertex, interior + exterior = 180 degrees.
- The exterior angles of any convex polygon add to 360 degrees, so a regular polygon has n = 360 / exterior.
- Check with the interior sum: (n - 2) x 180 / n should give back the interior angle.

## Prerequisites
ACT-MATH-U04-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: exterior angle, 180 - 140 = 40 degrees.
- 0:35 Step 2: number of sides, 360 / 40 = 9.
- 0:55 Check: (9 - 2) x 180 / 9 = 1,260 / 9 = 140 degrees.
- 1:20 Why each wrong choice is wrong.
- 2:20 On the ACT.
- 2:40 Recap and practice prompt.

## Script notes
- The interior angle is given, but the shortcut lives on the outside. Interior and exterior angles sit on a straight line at each vertex, so the exterior angle is 180 - 140 = 40 degrees.
- All the exterior angles of a convex polygon add to 360 degrees. In a regular polygon they are all equal, so the number of them, which is the number of sides, is 360 / 40 = 9.
- Check with the interior formula: a 9-sided polygon has an interior sum of (9 - 2) x 180 = 1,260 degrees, and 1,260 / 9 = 140 degrees. It matches.
- The number of sides must be a whole number. If your division gives a decimal, recheck which angle you divided.
- On the ACT: 4 choices. You could also plug in the answers with the interior formula, but the exterior route takes two short steps.

## Worked examples
### The problem
On screen: Each interior angle of a regular polygon measures 140 degrees. How many sides does the polygon have?
A. 9
B. 40
C. 7
D. 1,260
- Exterior angle: 180 - 140 = 40 degrees.
- Sides: 360 / 40 = 9.
- Check: (9 - 2) x 180 / 9 = 1,260 / 9 = 140 degrees.
- Answer: A (9).
- B: 40 is the exterior angle in degrees, one step short of the number of sides. C: 7 is 9 - 2, the number of triangles the polygon splits into, not the number of sides. D: 1,260 is the interior angle sum, in degrees, of the 9-sided polygon, not a count of sides.

## Traps to call out
- `partial_step` at 1:20: choice B stops at the exterior angle, one step early. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `wrong_quantity` at 1:20: choices C and D give a different quantity from the same work. (Mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. One corner of a polygon is drawn with its interior angle labeled "140".
- 0:15 The side is extended past the corner; the exterior angle appears labeled "40", and the straight line is marked "140 + 40 = 180".
- 0:35 A regular 9-sided polygon draws itself, each exterior angle "40", and the angles gather into a circle labeled "9 x 40 = 360". Choice A highlighted. Ace counts the corners on his fingers, nonverbal.
- 0:55 Check line with a green check: "(9 - 2) x 180 = 1,260, 1,260 / 9 = 140".
- 1:20 Red labels: B "that's the angle", C "triangles, not sides", D "that's the angle sum".
- 2:20 Card: "On the ACT: 4 choices | Go outside: 180 minus, then 360 over".
- 2:40 Recap: "Exterior first, then n = 360 / exterior." Practice prompt card.

## Desmos segment
None.

## Practice prompt
The interior angles of a regular polygon add up to 1,440 degrees. What is the measure of each exterior angle?
Answer: 36 degrees. (n - 2) x 180 = 1,440, so n - 2 = 8 and n = 10. Each exterior angle is 360 / 10 = 36 degrees. Check: each interior angle is 1,440 / 10 = 144, and 144 + 36 = 180.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
