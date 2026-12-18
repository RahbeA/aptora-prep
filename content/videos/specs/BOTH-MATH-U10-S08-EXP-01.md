---
video_id: BOTH-MATH-U10-S08-EXP-01
title: Scale factors and their effect on area and volume
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S08]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can scale lengths by k, areas by k^2 and volumes by k^3 for similar figures, and can work backward from an area or volume ratio to k with a square root or cube root.

## Concepts
- Similar figures have every length multiplied by the same scale factor k.
- Areas (including surface areas) are multiplied by k^2. Volumes are multiplied by k^3.
- From an area ratio, take the square root to get k.
- From a volume ratio, take the cube root to get k.

## Prerequisites
BOTH-MATH-U10-S02-EXP-01, BOTH-MATH-U10-S07-EXP-01.

## Outline
- 0:00 Hook: a 1 by 1 by 1 cube next to a 2 by 2 by 2 cube. "Twice as wide. How many small cubes fit inside?"
- 0:20 Lengths times k.
- 0:50 Areas times k^2: count the squares.
- 1:20 Volumes times k^3: count the cubes.
- 1:50 Worked example 1 (easy): a tripled triangle.
- 2:40 Working backward: square root for area, cube root for volume.
- 3:00 Worked example 2 (test level): from surface areas to volume.
- 4:10 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- The scale factor k is a length in the new figure divided by the matching length in the old one. If k = 3, every length (sides, heights, radii, perimeters) is 3 times as long.
- Area multiplies two lengths, so each one brings a factor of k: the area is k x k = k^2 times as big. A 1 by 1 square scaled by 2 becomes 2 by 2, which holds 4 unit squares.
- Volume multiplies three lengths, so it is k^3 times as big. A 1 by 1 by 1 cube scaled by 2 becomes 2 by 2 by 2, which holds 8 unit cubes.
- Surface area is an area, so it scales by k^2 even though it belongs to a solid.
- Working backward: if the areas are in the ratio 36 : 81, then k^2 = 81/36, so k = sqrt(81/36) = 9/6 = 1.5. If the volumes are in the ratio 8 : 27, then k^3 = 27/8, so k = 3/2.
- Quick check whenever you are unsure: try it on a 1 by 1 square or a 1 by 1 by 1 cube.
- On the ACT: 4 choices per Math question. On the SAT: multiple choice or a student-produced response, and Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A triangle has an area of 18 square inches. Each side of the triangle is tripled to make a similar triangle. What is the area of the new triangle, in square inches?
A. 21
B. 54
C. 162
D. 486
- Scale factor k = 3.
- Area is multiplied by k^2 = 9.
- New area: 18 x 9 = 162.
- Check: base and height both triple, so bh/2 becomes (3b)(3h)/2 = 9 x bh/2.
- Answer: C (162).
- A: 21 adds 3. B: 54 multiplies by 3, treating area like a length. D: 486 multiplies by 27 = 3^3, the volume rule.

### Worked example 2 (test level)
On screen: Two solids are similar. Their surface areas are 36 square centimeters and 81 square centimeters. The volume of the smaller solid is 40 cubic centimeters. What is the volume of the larger solid, in cubic centimeters?
A. 60
B. 90
C. 135
D. 202.5
- Surface areas scale by k^2: k^2 = 81 / 36 = 2.25.
- Square root: k = 1.5.
- Volumes scale by k^3 = 1.5^3 = 3.375.
- Larger volume: 40 x 3.375 = 135.
- Check with fractions: k = 3/2, k^3 = 27/8, and 40 x 27/8 = 135.
- Answer: C (135).
- A: 60 multiplies by k = 1.5. B: 90 multiplies by the area ratio 2.25, scaling volume like area. D: 202.5 multiplies by 2.25^2, squaring the area ratio instead of taking its root first.

## Traps to call out
- `forgot_square` at 1:50: choice B in worked example 1 scales the area by k instead of k^2.
- `forgot_root` at 3:00: choice D in worked example 2 never takes the square root of the area ratio.
- `additive_reasoning` at 1:50: choice A in worked example 1 adds 3.
- `formula_error` at 3:00: choice B in worked example 2 uses the area factor for a volume.

## Visuals
- 0:00 Blueprint grid background. A small 1 by 1 by 1 cube beside a 2 by 2 by 2 cube. Ace stacks small cubes into the big one, nonverbal; a counter ticks up to 8.
- 0:20 A segment of length 1 stretches to length 2: "length x k".
- 0:50 A 1 by 1 square becomes 2 by 2 with 4 unit squares inside, then 3 by 3 with 9: "area x k^2".
- 1:20 The cubes: 2 by 2 by 2 holds 8, 3 by 3 by 3 holds 27: "volume x k^3".
- 1:50 Worked example 1 card with choices; a small triangle and a triangle three times as large, "18 x 9 = 162". C highlighted.
- 2:40 Two-row card: "area ratio: square root gives k" | "volume ratio: cube root gives k".
- 3:00 Worked example 2 card; "k^2 = 81/36 = 2.25", "k = 1.5", "k^3 = 3.375", "40 x 3.375 = 135". C highlighted.
- 4:10 Two-column card: "On the ACT: 4 choices" | "On the SAT: multiple choice or enter your answer; Desmos for all of Math".
- 4:30 Recap card: "Length k. Area k^2. Volume k^3. Work back with roots." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Two cubes have volumes of 8 cubic inches and 125 cubic inches. What is the ratio of the edge length of the smaller cube to the edge length of the larger cube?
Answer: 2:5. Volumes scale by k^3, so k^3 = 125/8 and k = cube root of 125/8 = 5/2. Smaller edge to larger edge is 2 to 5. Check: the edges are 2 and 5 inches, and 2^3 = 8, 5^3 = 125.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
