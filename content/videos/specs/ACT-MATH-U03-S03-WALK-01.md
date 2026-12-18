---
video_id: ACT-MATH-U03-S03-WALK-01
title: Law of sines, law of cosines and triangle area: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the area of a triangle from two sides and an obtuse included angle with (1/2)ab sin C, using sin 150 degrees = sin 30 degrees = 1/2.

## Concepts
- Two sides and the angle between them: area = (1/2)ab sin C.
- The angle must be the included angle, the one between the two given sides.
- An obtuse angle and its supplement have the same sine: sin 150 = sin(180 - 150) = sin 30 = 1/2.
- Sense check: the area must be positive and less than (1/2)ab.

## Prerequisites
ACT-MATH-U03-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: two sides are 10 and 12, and the angle between them is 150 degrees.
- 0:35 Step 2: area = (1/2)(10)(12) sin 150.
- 1:00 Step 3: sin 150 = sin 30 = 1/2.
- 1:25 Step 4: area = 60 x 1/2 = 30.
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Step 1: the two sides, 10 and 12, meet at the 150 degree angle, so it is the included angle and the area formula applies directly.
- Step 2: area = (1/2)ab sin C = (1/2)(10)(12) sin 150 = 60 sin 150.
- Why the formula works: take 12 as the base. The height is the distance from the far end of the 10 side down to the line the base lies on. For an obtuse angle the height falls outside the triangle, and its length is 10 sin(180 - 150) = 10 sin 30 = 5.
- Step 3: sin 150 = sin(180 - 150) = sin 30 = 1/2. On the unit circle, 150 degrees and 30 degrees have the same height. Sine is positive in quadrant II.
- Step 4: area = 60 x 1/2 = 30. Check with base and height: (1/2)(12)(5) = 30.
- Sense check: the largest possible area with sides 10 and 12 is 60, when the angle is 90 degrees. A 150 degree angle squashes the triangle flatter, so the area should be well under 60. 30 fits.
- On the ACT: 4 choices, and a calculator is allowed on Math (in degree mode for degree angles).

## Worked examples
### The problem
On screen: Two sides of a triangle measure 10 and 12, and the angle between them measures 150 degrees. What is the area of the triangle?
A. 30 sqrt(3)
B. 30
C. 60
D. 120
- Included angle: area = (1/2)(10)(12) sin 150.
- sin 150 = sin 30 = 1/2.
- Area = 60 x 1/2 = 30.
- Answer: B (30).
- A: uses sqrt(3)/2 for sin 150, which is the size of cos 150, not its sine. C: 60 is (1/2)(10)(12) with the sine left out, as if the angle were 90 degrees. D: 120 is 10 x 12, with neither the 1/2 nor the sine.

## Traps to call out
- `identity_mixup` at 1:00 and 1:45: choice A uses the cosine value for the sine of 150 degrees.
- `formula_error` at 1:45: choices C and D leave parts of the formula out. Ace picks C.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A wide, flat triangle with sides 10 and 12 meeting at a 150 degree angle.
- 0:15 The 150 degree angle arc highlighted, with arrows along both sides labeled 10 and 12: "included angle".
- 0:35 Formula card: "(1/2)(10)(12) sin 150 = 60 sin 150".
- 1:00 Unit circle with points at 30 and 150 degrees and a horizontal line through both at height 1/2. Callout: "same height, same sine".
- 1:25 "60 x 1/2 = 30" boxed. The triangle redrawn with base 12 and a dashed height of 5 falling outside it, and "(1/2)(12)(5) = 30". B highlighted. Ace had written "60" (C) and circled it; he looks at the dashed height, crosses out 60 and writes 30.
- 1:45 Red one-line labels: A "that's cos-sized", C "sine left out", D "no 1/2, no sine".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "Two sides and the angle between: (1/2)ab sin C. sin of an obtuse angle = sin of its supplement." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Switch the wrench menu to Degrees. Type `0.5*10*12*sin(150)`: Desmos shows = 30.

## Practice prompt
In triangle ABC, AB = 6, AC = 8 and the measure of angle A is 135 degrees. What is the area of triangle ABC?
A. 12
B. 24 sqrt(2)
C. 12 sqrt(2)
D. 24
Answer: C (12 sqrt(2)). Angle A is between sides AB and AC, so area = (1/2)(6)(8) sin 135 = 24 sin 135. sin 135 = sin 45 = sqrt(2)/2, so the area is 24(sqrt(2)/2) = 12 sqrt(2), about 16.97. A uses 1/2 for sin 135. B forgets the 1/2 in front. D leaves out the sine.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
