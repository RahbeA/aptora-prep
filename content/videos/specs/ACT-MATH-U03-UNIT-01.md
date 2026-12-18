---
video_id: ACT-MATH-U03-UNIT-01
title: Unit review: Trigonometry
type: UNIT
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S01, ACT-MATH-U03-S02, ACT-MATH-U03-S03, ACT-MATH-U03-S04]
target_minutes: 12
priority: 2
visual_style: blueprint-lab
---

## Goal
The student reviews all four skills of the unit (sine and cosine graphs, trig identities, the laws of sines and cosines with triangle area, and solving trig equations) and solves one test-level problem for each, choosing the right tool from what the question gives.

## Concepts
- Graphs: for y = a sin(bx) + d or y = a cos(bx) + d, amplitude |a|, period 2 pi / |b|, midline y = d, maximum d + |a| and minimum d - |a|.
- Identities: sin^2 x + cos^2 x = 1, tan x = sin x / cos x, and the reciprocals csc, sec and cot. Simplify by rewriting in sin and cos; the quadrant sets the sign.
- Triangles: law of sines for an angle with its opposite side; law of cosines c^2 = a^2 + b^2 - 2ab cos C for SAS and SSS; area (1/2)ab sin C.
- Equations: isolate the trig function, find the reference angle, and place it in every quadrant with the right sign.

## Prerequisites
ACT-MATH-U03-S01-EXP-01, ACT-MATH-U03-S02-EXP-01, ACT-MATH-U03-S03-EXP-01, ACT-MATH-U03-S04-EXP-01.

## Outline
- 0:00 Hook: four cards on screen: a wave, a unit circle, a triangle with no right angle, and an equation with "0 <= x < 360". "Four tools. Which one does each question need?"
- 0:20 Skill 1, graphs of sine and cosine (see ACT-MATH-U03-S01-EXP-01).
- 1:20 Skill 2, trig identities (see ACT-MATH-U03-S02-EXP-01).
- 2:20 Skill 3, law of sines, law of cosines and triangle area (see ACT-MATH-U03-S03-EXP-01).
- 3:20 Skill 4, solving trig equations and reciprocal functions (see ACT-MATH-U03-S04-EXP-01).
- 4:20 Problem 1 (lowest value of a wave).
- 6:00 Problem 2 (simplify an expression).
- 7:40 Problem 3 (law of cosines with an obtuse angle).
- 9:20 Problem 4 (solve an equation).
- 11:00 Recap and practice prompt.

## Script notes
- Graphs: the number in front of the trig function is the amplitude only up to sign. In y = 3 - 5 cos(2x), the amplitude is 5 and the midline is y = 3; the minus sign just flips the wave.
- Identities: when the choices are single functions, rewrite everything in sin and cos and cancel. Dividing by sin^2 x leaves one sin x on the bottom, which is csc x.
- Triangles: two sides and the angle between them means the law of cosines for the third side. cos 120 = -1/2, so subtracting 2ab cos C adds ab.
- Equations: the reference angle comes from the special triangles. sin 60 = sqrt(3)/2. A negative sine puts the angles in quadrants III and IV: 180 + r and 360 - r.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (check degree or radian mode). Online testers have Desmos built in; paper testers bring a permitted calculator. Don't count on a formula sheet (check act.org for your test).

## Worked examples
### Problem 1
On screen: What is the minimum value of y = 3 - 5 cos(2x)?
A. -5
B. 3
C. -2
D. 8
- Rewrite: y = -5 cos(2x) + 3. Amplitude |-5| = 5, midline y = 3.
- Minimum: 3 - 5 = -2. (Maximum: 3 + 5 = 8.)
- Check: when cos(2x) = 1, at x = 0, y = 3 - 5 = -2, and cosine is never more than 1, so y is never lower.
- Answer: C (-2).
- A: -5 ignores the midline. B: 3 is the midline, not the minimum. D: 8 is the maximum; the minus sign flips the wave, but it does not change which value is the lowest.

### Problem 2
On screen: For all values of x where the expression is defined, (tan x)(cos x) / sin^2 x is equal to which of the following?
A. sin x
B. sec x
C. 1
D. csc x
- Rewrite: tan x cos x = (sin x / cos x)(cos x) = sin x.
- Divide: sin x / sin^2 x = 1 / sin x.
- 1 / sin x = csc x.
- Answer: D (csc x).
- A: flips the last fraction, sin^2 x / sin x, instead of sin x / sin^2 x. B: matches 1 / sin x to sec x instead of csc x. C: cancels the sin x on top against the whole sin^2 x, as if the bottom were sin x.

### Problem 3
On screen: Two sides of a triangle measure 4 and 7, and the angle between them measures 120 degrees. What is the length of the third side?
A. sqrt(93)
B. sqrt(37)
C. sqrt(65)
D. 11
- Law of cosines: c^2 = 4^2 + 7^2 - 2(4)(7) cos 120.
- cos 120 = -1/2, so 2(4)(7)(-1/2) = -28.
- c^2 = 16 + 49 - (-28) = 65 + 28 = 93, so c = sqrt(93), about 9.64.
- Sense check: the angle is obtuse, so the third side must be longer than the Pythagorean sqrt(65), about 8.06, and shorter than 4 + 7 = 11.
- Answer: A (sqrt(93)).
- B: uses cos 120 = +1/2, subtracting 28 instead of adding it. C: leaves out the cosine term. D: just adds the two sides, which would only happen if the angle were 180 degrees.

### Problem 4
On screen: What are all the solutions of 2 sin x + sqrt(3) = 0 for 0 <= x < 360 degrees?
A. 60 degrees and 120 degrees
B. 240 degrees and 300 degrees
C. 210 degrees and 330 degrees
D. 120 degrees and 240 degrees
- Isolate: sin x = -sqrt(3)/2.
- Reference angle: sin 60 = sqrt(3)/2, so r = 60 degrees.
- Sine is negative in quadrants III and IV: 180 + 60 = 240 and 360 - 60 = 300.
- Answer: B (240 degrees and 300 degrees).
- A: drops the negative sign and solves sin x = sqrt(3)/2. C: uses the 30 degree reference angle, which goes with 1/2. D: uses quadrants II and III.

## Traps to call out
- `amplitude_sign` at 4:20: choices A and D in Problem 1 ignore the midline or let the sign of a decide the bottom.
- `identity_mixup` at 6:00: choice B in Problem 2 uses sec for 1 / sin x.
- `sign_error` at 7:40 and 9:20: choice B in Problem 3 uses cos 120 = +1/2; choice A in Problem 4 drops the negative sign.
- `dropped_term` at 7:40: choice C in Problem 3 leaves out the cosine term.
- `wrong_angle` at 9:20: choice C in Problem 4 uses the 30 degree reference angle.

## Visuals
- 0:00 Blueprint grid background. Four cards: a wave, a unit circle, a triangle with no right angle, an equation with a range.
- 0:20 to 3:20 One summary card per skill with its rule and an "EXP" tag with its video ID.
- 4:20 Problem 1 card. Graph of y = 3 - 5 cos(2x) in radians, x from -1 to 7, y from -3 to 9, with the dashed midline y = 3 and arrows of length 5 up to 8 and down to -2. C highlighted. Red labels on A, B, D.
- 6:00 Problem 2 card. The expression rewritten in sin and cos, the cos x pair crossed out in orange, then "sin x / sin^2 x = 1 / sin x = csc x". D highlighted.
- 7:40 Problem 3 card. Triangle with sides 4 and 7 and a wide 120 degree angle, the third side marked "?". "c^2 = 16 + 49 + 28 = 93". A highlighted. Ace points at B, then sees the obtuse angle and the "+ 28" and moves to A.
- 9:20 Problem 4 card. Unit circle with a horizontal line at height -sqrt(3)/2 meeting the circle at 240 and 300 degrees. B highlighted.
- 11:00 Recap card with the four tools. Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
- Switch the wrench menu to Degrees. Type `sqrt(16+49-56cos(120))`: Desmos shows about 9.64, and `sqrt(93)` shows the same, the check for Problem 3.
- Type `y=2sin(x)+sqrt(3)` with the window x from 0 to 360: clicking the curve shows x-intercepts at (240, 0) and (300, 0), the check for Problem 4.

## Practice prompt
Two sides of a triangle measure 9 and 14, and the angle between them measures 40 degrees. What is the area of the triangle, to the nearest tenth? (Enter your answer.)
Answer: 40.5. Area = (1/2)(9)(14) sin 40 = 63 sin 40. With a calculator in degree mode, sin 40 is about 0.6428, so the area is about 40.49, which rounds to 40.5. Forgetting the 1/2 gives about 81.0, and using cos 40 instead of sin 40 gives about 48.3.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
