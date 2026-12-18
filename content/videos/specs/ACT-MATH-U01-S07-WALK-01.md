---
video_id: ACT-MATH-U01-S07-WALK-01
title: Vectors: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write the vector between two points, add another vector to it, and find the magnitude of the result.

## Concepts
- Write each vector in component form first.
- The vector between two points is end minus start.
- Do the operations one component at a time.
- Find the magnitude last, with the Pythagorean theorem.

## Prerequisites
ACT-MATH-U01-S07-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: write vector PQ in component form, end minus start: <5, -12>.
- 0:45 Step 2: add w one component at a time: <15, -8>.
- 1:10 Step 3: magnitude last: sqrt(225 + 64) = 17.
- 1:35 Check with a sketch.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- The question mixes two kinds of information: two points and one vector. Turn everything into vectors before doing anything else.
- Vector PQ starts at P and ends at Q, so it is Q - P = <6 - 1, -8 - 4> = <5, -12>. Going 5 right and 12 down takes you from P to Q.
- Add w = <10, 4>: x-components 5 + 10 = 15, y-components -12 + 4 = -8. The sum is <15, -8>.
- Magnitude: sqrt(15^2 + (-8)^2) = sqrt(225 + 64) = sqrt(289) = 17.
- Do the magnitude last. Finding the length of PQ (13) and of w (sqrt(116)) and adding them does not give the length of the sum, because the arrows point in different directions.
- On the ACT: 4 choices per Math question. A square root choice like sqrt(281) is usually built from a reversed subtraction, so make sure it's end minus start.

## Worked examples
### The problem
On screen: In the standard (x, y) coordinate plane, point P is at (1, 4) and point Q is at (6, -8). Vector w = <10, 4>. What is the magnitude of the vector PQ + w, where PQ is the vector from P to Q?
A. 7
B. 17
C. sqrt(281)
D. 23
- PQ = Q - P = <6 - 1, -8 - 4> = <5, -12>.
- PQ + w = <5 + 10, -12 + 4> = <15, -8>.
- Magnitude: sqrt(15^2 + (-8)^2) = sqrt(225 + 64) = sqrt(289) = 17.
- Answer: B (17).
- A: adds the components of <15, -8>, 15 + (-8) = 7. C: uses start minus end, P - Q = <-5, 12>, so the sum is <5, 16> and the length is sqrt(25 + 256) = sqrt(281). D: adds the sizes of the components, 15 + 8 = 23.

## Traps to call out
- `magnitude_sum` at 1:10 and 1:50: choices A and D add the components instead of using the Pythagorean theorem.
- `wrong_order` at 0:15 and 1:50: choice C subtracts the points in the wrong order (start minus end).

## Visuals
- 0:00 Blueprint grid background, axes from -10 to 16 across and -10 to 6 up. Problem card with all four choices; points P(1, 4) and Q(6, -8) plotted.
- 0:15 Arrow from P to Q; dashed steps "5 right, 12 down"; label "Q - P = <5, -12>".
- 0:45 Arrow w = <10, 4> placed tip to tail at Q; the sum arrow from P to its end, labeled "<15, -8>". Components stack in an x column and a y column.
- 1:10 Right triangle under the sum arrow: legs 15 and 8, hypotenuse "sqrt(289) = 17". Choice B highlighted. Ace traces the hypotenuse with his finger, nonverbal.
- 1:35 Sketch check: the sum arrow runs mostly right and a little down, and 17 is a bit more than 15, which fits.
- 1:50 Red labels: A "added components", C "start minus end", D "added sizes".
- 2:30 Card: "On the ACT: 4 choices. End minus start."
- 2:45 Recap: "Components first, one at a time, end minus start, length last." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Point R is at (-2, 7). The vector from R to point S is <6, -3>. What are the coordinates of S?
Answer: (4, 4). The vector from R to S is S - R, so S = R + <6, -3> = (-2 + 6, 7 + (-3)) = (4, 4). Check: S - R = <4 - (-2), 4 - 7> = <6, -3>.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
