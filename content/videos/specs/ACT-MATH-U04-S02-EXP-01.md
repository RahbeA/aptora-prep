---
video_id: ACT-MATH-U04-S02-EXP-01
title: Geometric transformations
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can apply translations, reflections, rotations about the origin and dilations to points in the coordinate plane, and knows how a dilation changes lengths and areas.

## Concepts
- Translation: slide every point the same way. Right a and up b: (x, y) becomes (x + a, y + b).
- Reflection over the x-axis flips the sign of y: (x, -y). Over the y-axis it flips the sign of x: (-x, y). Over the line y = x the coordinates swap: (y, x).
- Rotation about the origin: 90 degrees counterclockwise sends (x, y) to (-y, x); 180 degrees sends it to (-x, -y).
- Dilation by a scale factor k about the origin: (kx, ky). Lengths are multiplied by k and areas by k squared.
- When unsure of a rule, test it on the point (1, 0), where you can picture the move.

## Prerequisites
None.

## Outline
- 0:00 Hook: a point on a grid jumps to four new spots, one after another. "Slide, flip, turn or stretch?"
- 0:20 Translations: add to x and y.
- 0:45 Reflections: which coordinate flips, and the swap for y = x.
- 1:20 Worked example 1 (easy): a reflection over y = x.
- 2:00 Rotations: the 90 degree counterclockwise and 180 degree rules, tested on (1, 0).
- 2:40 Dilations: lengths times k, areas times k squared.
- 3:10 Worked example 2 (test level): a rotation, then a dilation.
- 4:05 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A transformation moves every point of a figure by the same rule. The new figure is the image.
- Translation: "3 right and 2 down" adds 3 to x and subtracts 2 from y.
- Reflection: the mirror line stays put. Reflecting over the x-axis moves a point up or down across that axis, so y changes sign and x stays. Over the y-axis, x changes sign. Over y = x, the two coordinates trade places.
- Rotation about the origin, 90 degrees counterclockwise: (x, y) becomes (-y, x). Test on (1, 0): a quarter turn to the left lands on (0, 1), and the rule gives (-0, 1) = (0, 1). It checks. 180 degrees: both signs flip, (-x, -y). (A 90 degree clockwise turn, which is 270 counterclockwise, gives (y, -x).)
- Dilation about the origin by k: multiply both coordinates by k. A dilation by 3 makes every length 3 times as long and every area 3 x 3 = 9 times as large. Slides, flips and turns keep size and shape; a dilation keeps only the shape.
- Two moves in a row: do them in the order given, one at a time.
- On the ACT: 4 choices per Math question. A calculator is allowed on Math (Desmos built in for online testers; paper testers bring a permitted calculator), but a quick sketch is usually faster here.

## Worked examples
### Worked example 1 (easy)
On screen: In the xy-plane, point P(5, -2) is reflected over the line y = x. What are the coordinates of the image of P?
A. (5, 2)
B. (-5, -2)
C. (-2, 5)
D. (2, -5)
- Over the line y = x, (x, y) becomes (y, x).
- (5, -2) becomes (-2, 5).
- Check with a sketch: P is below the line y = x, in quadrant IV; its image is above the line, in quadrant II, the same distance from the line.
- Answer: C ((-2, 5)).
- A: (5, 2) flips the sign of y, which is the reflection over the x-axis. B: (-5, -2) flips the sign of x, which is the reflection over the y-axis. D: (2, -5) swaps and flips both signs, which is the rule for the line y = -x.

### Worked example 2 (test level)
On screen: In the xy-plane, point Q(3, -1) is rotated 90 degrees counterclockwise about the origin. The image is then dilated about the origin by a scale factor of 2. What are the coordinates of the final image?
A. (2, 6)
B. (-2, -6)
C. (-2, 6)
D. (3, 5)
- Rotate 90 degrees counterclockwise: (x, y) becomes (-y, x). (3, -1) becomes (-(-1), 3) = (1, 3).
- Dilate by 2: (1, 3) becomes (2, 6).
- Check the rotation on (1, 0): it goes to (0, 1), a quarter turn left. Q is in quadrant IV, and a quarter turn left puts it in quadrant I, where (1, 3) is.
- Answer: A ((2, 6)).
- B: (-2, -6) turns clockwise, using (y, -x), before dilating. C: (-2, 6) swaps the coordinates without changing a sign, which is the reflection over y = x, then dilates. D: (3, 5) adds 2 to each coordinate of (1, 3) instead of multiplying by 2.

## Traps to call out
- `wrong_transform_axis` at 1:20: choices A and B in worked example 1 flip over the wrong line.
- `wrong_transform_axis` at 3:10: choice B in worked example 2 turns in the wrong direction.
- `additive_reasoning` at 3:10: choice D in worked example 2 adds the scale factor instead of multiplying by it. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- 0:00 Blueprint grid background, x and y from -6 to 6. A dot at (2, 1) slides to (5, 3), flips to (5, -3), turns to (3, 5) and stretches to (6, 10) (the grid zooms out to fit). Ace follows the dot with his eyes, nonverbal.
- 0:20 Translation card: "(x, y) to (x + a, y + b)" with a dot sliding along an arrow.
- 0:45 Reflection card with three mini grids: x-axis "(x, -y)", y-axis "(-x, y)", line y = x "(y, x)", each with a dot and its mirror image and the mirror line in orange.
- 1:20 Worked example 1 card with choices. The line y = x drawn in orange, P at (5, -2), image at (-2, 5), and a dashed segment between them crossing the line at a right angle. Choice C highlighted; red labels on A "x-axis", B "y-axis", D "line y = -x".
- 2:00 Rotation card: (1, 0) on a grid turns a quarter left to (0, 1) along a curved arrow. Text: "90 counterclockwise: (-y, x)" and "180: (-x, -y)".
- 2:40 Dilation card: a 1 by 2 rectangle becomes a 3 by 6 rectangle. Labels "lengths x 3" and "area 2 to 18: x 9".
- 3:10 Worked example 2 card. Q at (3, -1) turns along a curved arrow to (1, 3), then stretches along a ray from the origin to (2, 6). Choice A highlighted. Ace drags the dot out along the ray, nonverbal.
- 4:05 Card: "On the ACT: 4 choices | Calculator allowed on Math | Sketch first".
- 4:30 Recap card: "Slide: add. Flip: one sign changes (or swap for y = x). Turn: test on (1, 0). Stretch: lengths x k, areas x k^2." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A rectangle with side lengths 2 and 5 is dilated about the origin by a positive scale factor. The area of the image is 90 square units. What is the scale factor of the dilation?
Answer: 3. The original area is 2 x 5 = 10. Areas are multiplied by k^2, so k^2 = 90 / 10 = 9 and k = 3 (a scale factor is positive). Check: the image is 6 by 15, and 6 x 15 = 90. Answering 9 gives the area factor, not the scale factor.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
