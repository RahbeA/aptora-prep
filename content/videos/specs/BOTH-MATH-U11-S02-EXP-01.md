---
video_id: BOTH-MATH-U11-S02-EXP-01
title: Arc length and sector area
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find an arc length or a sector area from the radius and central angle, in degrees or radians, and work backward to the angle.

## Concepts
- A central angle has its vertex at the center of the circle. It cuts off an arc (part of the edge) and a sector (a pie slice).
- The fraction of the circle is angle / 360 in degrees, or angle / (2 pi) in radians.
- Arc length = fraction x circumference = (angle / 360) x 2 pi r.
- Sector area = fraction x area = (angle / 360) x pi r^2.
- In radians the formulas shorten: arc length s = r theta, sector area = (1/2) r^2 theta.
- Arc length is a length; sector area is in square units.

## Prerequisites
BOTH-MATH-U11-S01-EXP-01.

## Outline
- 0:00 Hook: a pie with one slice pulled out. "How long is the crust on that slice? How much pie is it?"
- 0:20 Central angle, arc and sector; the fraction of the circle.
- 1:00 Worked example 1 (easy): arc length in degrees.
- 2:00 The radian versions, s = r theta and (1/2) r^2 theta.
- 2:50 Worked example 2 (test level): working backward to an angle in radians.
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- Every arc and sector problem is "what fraction of the whole circle?" A 90 degree angle is 90/360 = 1/4 of the circle.
- The crust of the slice is the arc: that fraction of the circumference. The slice itself is the sector: that fraction of the area.
- A full turn is 360 degrees, not 180. 180 degrees is only half the circle.
- Radians: a full turn is 2 pi radians. The fraction is theta / (2 pi). Arc length = (theta / (2 pi)) x 2 pi r = r theta. Sector area = (theta / (2 pi)) x pi r^2 = (1/2) r^2 theta.
- Theta (written theta on screen) is the usual letter for an angle.
- Working backward: if you know the sector area and the radius, solve the formula for theta.
- On the ACT: 4 choices; sectors show up in word problems like sprinklers and wipers. On the SAT: radians are common; Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A central angle of 75 degrees is drawn in a circle whose radius is 12 centimeters. The angle cuts off an arc of the circle. What is the length of the arc, in centimeters?
A. 5 pi
B. 30 pi
C. 24 pi
D. 10 pi
- Fraction: 75/360 = 5/24.
- Circumference: 2 pi (12) = 24 pi.
- Arc: (5/24)(24 pi) = 5 pi.
- Answer: A (5 pi).
- B: 30 pi is (5/24)(144 pi), the sector area, not the arc. C: 24 pi is the whole circumference; the fraction was never applied. D: 10 pi uses 75/180, as if a full turn were 180 degrees.

### Worked example 2 (test level)
On screen: A sector of a circle with radius 4 has an area of 6 pi. What is the measure of the sector's central angle, in radians?
A. 3 pi/8
B. 3 pi/2
C. 3 pi/4
D. 135
- Sector area in radians: (1/2) r^2 theta = (1/2)(16) theta = 8 theta.
- 8 theta = 6 pi, so theta = 6 pi / 8 = 3 pi/4.
- Check in degrees: 3 pi/4 is 135 degrees, and (135/360)(16 pi) = (3/8)(16 pi) = 6 pi.
- Answer: C (3 pi/4).
- A: 3 pi/8 leaves out the 1/2: 16 theta = 6 pi. B: 3 pi/2 uses the arc formula, 4 theta = 6 pi. D: 135 is the angle in degrees; the question asks for radians.

## Traps to call out
- `formula_error` at 1:00 and 2:50: choice B in example 1 gives the sector area for an arc; choices A and B in example 2 misuse the radian formulas.
- `wrong_total` at 1:00: choice D in example 1 treats 180 degrees as the full circle.
- `wrong_quantity` at 2:50: choice D in example 2 answers in degrees.

## Visuals
- 0:00 Blueprint grid background. A round pie from above with one slice pulled out; its crust glows orange (arc) and its filling glows blue (sector). Ace reaches for the slice, nonverbal.
- 0:20 Labeled circle: center, two radii, the angle marked "75 degrees", the arc in orange and the sector in blue. Text: "fraction = angle / 360".
- 1:00 Worked example 1 card; "75/360 = 5/24", "2 pi (12) = 24 pi", "(5/24)(24 pi) = 5 pi"; A highlighted.
- 2:00 Card: "radians: s = r theta, area = (1/2) r^2 theta", with "full turn = 2 pi" under it.
- 2:50 Worked example 2 card; "(1/2)(16) theta = 6 pi", "theta = 3 pi/4"; C highlighted. A small check line: "3 pi/4 = 135 degrees".
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: radians common; Desmos for all of Math".
- 4:30 Recap card: "Fraction of the circle. Arc: of 2 pi r. Sector: of pi r^2." Practice prompt card.

## Desmos segment
None.

## Practice prompt
The minute hand of a clock is 10 centimeters long. How far does the tip of the minute hand travel in 20 minutes? Give an exact answer and a decimal to the nearest tenth.
Answer: 20 pi/3, about 20.9 centimeters. In 20 minutes the hand turns 20/60 = 1/3 of a full turn. The tip travels 1/3 of the circumference: (1/3)(2 pi)(10) = 20 pi/3, about 20.94.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
