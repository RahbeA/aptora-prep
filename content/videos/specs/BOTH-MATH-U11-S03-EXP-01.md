---
video_id: BOTH-MATH-U11-S03-EXP-01
title: Radians, degrees and the unit circle
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can convert between degrees and radians and find sine and cosine values on the unit circle using a reference angle and the quadrant's signs.

## Concepts
- 180 degrees = pi radians. A full turn is 360 degrees = 2 pi radians.
- Degrees to radians: multiply by pi/180. Radians to degrees: multiply by 180/pi.
- The unit circle has radius 1 and center (0, 0). The point at angle theta, measured counterclockwise from the positive x-axis, is (cos theta, sin theta).
- Negative angles turn clockwise. Adding or subtracting 2 pi lands on the same point (a coterminal angle).
- The reference angle is the acute angle between the terminal side and the x-axis. It gives the size of sine and cosine.
- The quadrant gives the signs: cosine is the x-coordinate and sine is the y-coordinate.

## Prerequisites
BOTH-MATH-U11-S01-EXP-01.

## Outline
- 0:00 Hook: a point slides around a circle of radius 1 and stops. "Where is it, exactly?"
- 0:20 180 degrees = pi radians, and the two conversion factors.
- 1:00 Worked example 1 (easy): 330 degrees to radians.
- 2:00 The unit circle: (cos theta, sin theta), reference angles, signs by quadrant.
- 2:50 Worked example 2 (test level): cos(-5 pi/4).
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A radian is the angle that cuts off an arc as long as the radius. A full turn is 2 pi radians, so half a turn, 180 degrees, is pi radians.
- To get radians, multiply degrees by pi/180. To get degrees, multiply radians by 180/pi. If your radian answer has no pi and is huge, you used the wrong factor.
- On the unit circle, the point at angle theta has x = cos theta and y = sin theta.
- Key reference values: 30 degrees (pi/6) gives (sqrt(3)/2, 1/2). 45 degrees (pi/4) gives (sqrt(2)/2, sqrt(2)/2). 60 degrees (pi/3) gives (1/2, sqrt(3)/2).
- Signs: quadrant I both positive, quadrant II x negative, quadrant III both negative, quadrant IV y negative.
- A negative angle turns clockwise. -5 pi/4 is -225 degrees: a quarter turn clockwise reaches straight down, a half turn reaches the negative x-axis, and 45 degrees more lands in quadrant II.
- Adding 2 pi gives the same spot: -5 pi/4 + 2 pi = 3 pi/4, which is 135 degrees, in quadrant II.
- On the ACT: 4 choices; unit circle values are tested. On the SAT: radian conversions are common, and Desmos is available for the whole Math section (check that it is in radian mode if you evaluate trig there).

## Worked examples
### Worked example 1 (easy)
On screen: What is the measure of an angle of 330 degrees, in radians?
A. 6 pi/11
B. 11 pi/12
C. 11 pi/6
D. about 18,908
- Multiply by pi/180: 330 pi / 180.
- Divide top and bottom by 30: 11 pi / 6.
- Check: 330 degrees is 30 degrees short of a full turn, and 2 pi - pi/6 = 11 pi/6.
- Answer: C (11 pi/6).
- A: 6 pi/11 is the fraction upside down. B: 11 pi/12 divides by 360 instead of 180. D: about 18,908 is 330 x 180 / pi, the wrong factor.

### Worked example 2 (test level)
On screen: What is the value of cos(-5 pi/4)?
A. -sqrt(2)/2
B. sqrt(2)/2
C. -1/2
D. -1
- Add 2 pi for the same position: -5 pi/4 + 8 pi/4 = 3 pi/4, which is 135 degrees.
- 135 degrees is in quadrant II. Reference angle: 180 - 135 = 45 degrees.
- cos 45 degrees = sqrt(2)/2, and cosine (the x-coordinate) is negative in quadrant II.
- cos(-5 pi/4) = -sqrt(2)/2. The point is (-sqrt(2)/2, sqrt(2)/2).
- Answer: A (-sqrt(2)/2).
- B: sqrt(2)/2 has the right size but ignores the quadrant's sign. C: -1/2 uses a 60 degree reference angle instead of 45. D: -1 is tan(-5 pi/4), y divided by x, not the x-coordinate.

## Traps to call out
- `reversed_ratio` at 1:00: choice A in example 1 flips the fraction.
- `wrong_operation` at 1:00: choice D multiplies by 180/pi instead of pi/180.
- `quadrant_sign` at 2:50: choice B in example 2 keeps the positive value without checking the quadrant.
- `identity_mixup` at 2:50: choice D gives the tangent instead of the cosine.

## Visuals
- 0:00 Blueprint grid background. A unit circle on axes from -1.5 to 1.5. A dot slides around and stops at 330 degrees. Ace stands at the origin and points along the radius, nonverbal.
- 0:20 Card: "180 degrees = pi radians". Two arrows: "x pi/180: degrees to radians" and "x 180/pi: radians to degrees".
- 1:00 Worked example 1 card; "330 pi/180 = 11 pi/6"; C highlighted. A circle with the 30 degree gap below the positive x-axis shaded.
- 2:00 Unit circle with the points at pi/6, pi/4 and pi/3 labeled with their coordinates, and quadrant labels "I: + +", "II: - +", "III: - -", "IV: + -".
- 2:50 Worked example 2 card. A clockwise arrow from the positive x-axis sweeping -225 degrees into quadrant II; a second, counterclockwise arrow to 135 degrees landing on the same point. Point label "(-sqrt(2)/2, sqrt(2)/2)"; A highlighted.
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: radians common; Desmos for all of Math".
- 4:30 Recap card: "pi = 180 degrees. Point = (cos, sin). Reference angle for size, quadrant for sign." Practice prompt card.

## Desmos segment
None.

## Practice prompt
An angle measures 5 pi/9 radians. What is its measure in degrees?
Answer: 100. Multiply by 180/pi: (5 pi/9)(180/pi) = 5 x 20 = 100 degrees.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
