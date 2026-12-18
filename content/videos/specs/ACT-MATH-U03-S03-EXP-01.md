---
video_id: ACT-MATH-U03-S03-EXP-01
title: Law of sines, law of cosines and triangle area
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can choose between the law of sines, the law of cosines and the area formula (1/2)ab sin C from what a triangle problem gives, and put each number in the right place.

## Concepts
- Label a triangle so each side's letter matches the angle opposite it: side a faces angle A, and so on.
- Law of sines: a / sin A = b / sin B = c / sin C. It needs one angle and the side opposite it, plus one more piece.
- Law of cosines: c^2 = a^2 + b^2 - 2ab cos C. Use it with two sides and the angle between them (SAS), or with all three sides (SSS).
- Only the 2ab term is multiplied by cos C. Work out 2ab cos C first, then subtract it from a^2 + b^2.
- Area = (1/2)ab sin C, using two sides and the angle between them.
- With two sides and an angle that is not between them (SSA), sin B can match two angles, B and 180 degrees - B, so check for a second triangle.

## Prerequisites
BOTH-MATH-U10-S05 (right triangle trigonometry). Video: BOTH-MATH-U10-S05-EXP-01. BOTH-MATH-U10-S01 (angles and triangle angle sums). Video: BOTH-MATH-U10-S01-EXP-01.

## Outline
- 0:00 Hook: a triangle with sides 4 and 6 and a 60 degree angle between them. "No right angle. How long is the third side?" Ace reaches for the Pythagorean theorem.
- 0:20 Labeling: each side faces its angle.
- 0:40 The law of cosines, and why only 2ab is multiplied by cos C.
- 1:20 Worked example 1 (easy): the hook triangle.
- 2:10 The law of sines: an angle and its opposite side.
- 2:40 Worked example 2 (test level): which expression gives a side.
- 3:40 Area with (1/2)ab sin C, and the SSA warning.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- Naming: put capital letters at the corners (angles) and the same lowercase letter on the side across from each corner. Side a is opposite angle A.
- The law of cosines is the Pythagorean theorem with a correction term. If angle C is 90 degrees, cos C = 0 and the formula becomes c^2 = a^2 + b^2. For other angles, subtract 2ab cos C. When C is obtuse, cos C is negative, so subtracting it makes c longer, which makes sense: a wider angle opens the triangle up.
- The order matters. Square a and b, then work out 2ab cos C as one number, then subtract. Multiplying the whole a^2 + b^2 - 2ab by cos C is a common slip that gives a far too small answer.
- Choosing a law: if you know an angle and the side across from it, use the law of sines. If you know two sides and the angle between them, or all three sides, use the law of cosines.
- With the law of sines, find the third angle first when you need it: the angles add to 180 degrees.
- Some questions give expressions as the answer choices, such as 50 sin 65 / sin 75. Then the job is just to set the law up correctly.
- Area: (1/2)ab sin C. It is (1/2)(base)(height) with the height worked out as b sin C. The angle must be the one between the two sides.
- SSA: knowing two sides and an angle not between them can fit two different triangles, because sin B = sin(180 degrees - B). Check whether each angle leaves room for the third.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Don't count on a formula sheet (check act.org for your test), so know both laws.

## Worked examples
### Worked example 1 (easy)
On screen: In triangle ABC, a = 4, b = 6 and the measure of angle C is 60 degrees. What is the length of side c?
A. sqrt(2)
B. 2 sqrt(13)
C. 2 sqrt(7)
D. 2 sqrt(19)
- Two sides and the angle between them: law of cosines.
- c^2 = 4^2 + 6^2 - 2(4)(6) cos 60 = 16 + 36 - 48(1/2).
- Work out the cosine term first: 48(1/2) = 24. Then c^2 = 52 - 24 = 28.
- c = sqrt(28) = sqrt(4 x 7) = 2 sqrt(7), about 5.29.
- Sense check: angles A and B add to 120 degrees, so the 60 degree angle C is between them in size, and side c should be between 4 and 6. 5.29 fits.
- Answer: C (2 sqrt(7)).
- A: multiplies the whole (16 + 36 - 48) by 1/2, giving c^2 = 2. B: drops the cosine term and uses the Pythagorean theorem, sqrt(52). D: adds the cosine term, sqrt(76), as if cos 60 were negative.

### Worked example 2 (test level)
On screen: In a triangle, two of the angles measure 40 degrees and 65 degrees, and the side between those two angles is 50 meters long. Which of the following expressions gives the length, in meters, of the side opposite the 65 degree angle?
A. 50 sin 75 / sin 65
B. 50 sin 65 / sin 40
C. 50 sin 40 / sin 65
D. 50 sin 65 / sin 75
- Third angle: 180 - 40 - 65 = 75 degrees.
- The 50 meter side lies between the 40 and 65 degree angles, so it is opposite the 75 degree angle.
- Law of sines with the known pair (75 degrees, 50) and the wanted pair (65 degrees, x): x / sin 65 = 50 / sin 75.
- x = 50 sin 65 / sin 75, about 46.9 meters.
- Sense check: 65 degrees is smaller than 75 degrees, so x should be a bit shorter than 50. It is.
- Answer: D (50 sin 65 / sin 75).
- A: flips the ratio, giving about 53.3, longer than 50 even though it faces a smaller angle. B: pairs the 50 with the 40 degree angle, but 50 is not opposite 40 degrees. C: makes both mistakes, the wrong partner angle and the ratio flipped.

## Traps to call out
- `formula_error` at 0:40 and 1:20: choice A in worked example 1 multiplies every term by cos C.
- `dropped_term` at 1:20: choice B in worked example 1 leaves out the cosine term. Ace reaches for this one at 0:00.
- `wrong_angle` at 2:40: choices B and C in worked example 2 pair the side with the wrong angle.
- `reversed_ratio` at 2:40: choice A in worked example 2 flips the law of sines ratio.

## Visuals
- 0:00 Blueprint grid background. Triangle ABC drawn to scale: CA = 6, CB = 4, angle C = 60 degrees, side c marked "?". Ace starts writing "4^2 + 6^2" and pauses at the missing right angle mark.
- 0:20 Labeling animation: A, B, C at the corners; a, b, c slide to the opposite sides.
- 0:40 Law of cosines card "c^2 = a^2 + b^2 - 2ab cos C" with a box drawn around "2ab cos C" only. Side note: "C = 90 degrees: cos C = 0, Pythagorean theorem".
- 1:20 Worked example 1 card. "16 + 36 - 24 = 28", "c = 2 sqrt(7)". C highlighted. Red labels on A, B, D. Ace erases his Pythagorean line.
- 2:10 Law of sines card "a / sin A = b / sin B = c / sin C" with matching colors for each side and its opposite angle.
- 2:40 Worked example 2 card. Triangle with angles 40 and 65 degrees at the ends of a 50 m side, the third angle marked "75" after the subtraction, the 50 side and the 75 angle in the same color, the wanted side and the 65 angle in another. D highlighted.
- 3:40 Area card "(1/2)ab sin C" with the height b sin C drawn as a dashed line. Then a small SSA sketch: one side swinging to two positions, labeled "B or 180 - B".
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Angle and its opposite side: law of sines. SAS or SSS: law of cosines (only 2ab gets cos C). Area: (1/2)ab sin C." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Switch the wrench menu to Degrees.
- Type `sqrt(16+36-48cos(60))`: Desmos shows about 5.29, and `2sqrt(7)` shows the same value.
- Type `50sin(65)/sin(75)`: Desmos shows about 46.91.

## Practice prompt
Two sides of a triangle measure 6 and 9, and the angle between them measures 120 degrees. What is the area of the triangle?
A. 27 sqrt(3) / 2
B. 27 / 2
C. 27 sqrt(3)
D. 27
Answer: A (27 sqrt(3) / 2). Area = (1/2)(6)(9) sin 120 = 27(sqrt(3)/2) = 27 sqrt(3) / 2, about 23.4. sin 120 = sin 60 = sqrt(3)/2. B uses 1/2 for sin 120 (that is the size of cos 120). C forgets the 1/2 in front. D leaves out the sine.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
