---
video_id: BOTH-MATH-U11-S02-WALK-01
title: Arc length and sector area: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the area swept by a band that turns through an angle, as a big sector minus a small sector.

## Concepts
- A sector between two radii is a fraction of a full circle's area.
- A band that starts away from the center sweeps a big sector minus a small sector (part of a ring).
- Both sectors use the same fraction of the circle, so area = fraction x pi (R^2 - r^2).

## Prerequisites
BOTH-MATH-U11-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:20 Step 1: draw it. Outer radius 50, inner radius 10, angle 120 degrees.
- 0:50 Step 2: fraction 120/360 = 1/3.
- 1:10 Step 3: (1/3) pi (50^2 - 10^2) = (1/3) pi (2400) = 800 pi.
- 1:35 Check: big sector 2500 pi/3, small sector 100 pi/3, difference 2400 pi/3 = 800 pi.
- 1:55 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- The setup in words: a wiper arm turns about a fixed pivot. The arm is 50 centimeters long. The rubber blade covers the outer 40 centimeters of the arm, from 10 centimeters away from the pivot out to 50 centimeters. The arm turns through an angle of 120 degrees.
- The blade sweeps a shape like a slice of a donut: the sector of radius 50 minus the sector of radius 10.
- Both sectors use the same angle, so the fraction is 120/360 = 1/3 for each.
- Big sector: (1/3) pi (50)^2 = 2500 pi/3. Small sector: (1/3) pi (10)^2 = 100 pi/3. Difference: 2400 pi/3 = 800 pi.
- The blade length, 40, is not a radius of either sector. Squaring it gives the wrong area.
- On the ACT: 4 choices, and this kind of real-world sector is common. On the SAT: you might enter 800 for "k pi".

## Worked examples
### The problem
On screen: A windshield wiper arm turns about a fixed pivot. The arm is 50 centimeters long, and its rubber blade covers the part of the arm from 10 centimeters to 50 centimeters away from the pivot. The arm turns through an angle of 120 degrees. What is the area, in square centimeters, that the blade sweeps?
A. 2400 pi
B. 800 pi
C. 2500 pi/3
D. 1600 pi/3
- Fraction: 120/360 = 1/3.
- Outer sector minus inner sector: (1/3) pi (50^2 - 10^2) = (1/3) pi (2500 - 100) = (1/3)(2400 pi) = 800 pi.
- Check: 800 pi is about 2,513 square centimeters, less than the big sector's 2500 pi/3, about 2,618, as it should be.
- Answer: B (800 pi).
- A: 2400 pi is the whole ring between the two circles, with the 1/3 never applied. C: 2500 pi/3 is the outer sector only, as if the blade ran all the way to the pivot. D: 1600 pi/3 is (1/3) pi (40)^2, treating the blade length as a radius.

## Traps to call out
- `partial_step` at 1:55: choice A finds the ring but never takes 1/3 of it; choice C finds the big sector but never subtracts the small one.
- `formula_error` at 1:55: choice D squares the blade length, which is not a radius.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A pivot dot with an arm drawn out to the right, labeled "50 cm", and the blade drawn as a thick band from "10 cm" to "50 cm".
- 0:20 The arm rotates 120 degrees counterclockwise, leaving a shaded band shaped like a donut slice. Labels: "R = 50", "r = 10", "120 degrees". Ace rides on the end of the wiper arm, nonverbal.
- 0:50 "120/360 = 1/3".
- 1:10 A big sector in light blue, then a small sector in white cut out of its tip. "(1/3) pi (2500 - 100) = 800 pi"; B highlighted.
- 1:35 Check line: "2500 pi/3 - 100 pi/3 = 2400 pi/3 = 800 pi" with a green check.
- 1:55 Red labels: A "forgot the 1/3", C "blade doesn't reach the pivot", D "40 isn't a radius".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer".
- 2:45 Recap: "Same angle, so one fraction. Big sector minus small sector." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Two circles share a center. The inner circle has radius 3 and the outer circle has radius 5. Two radii of the outer circle form a 90 degree angle. What is the area of the part of the region between the circles that lies inside that 90 degree angle? Give an exact answer.
Answer: 4 pi. The fraction is 90/360 = 1/4. The ring between the circles has area 25 pi - 9 pi = 16 pi. One quarter of it is 4 pi.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
