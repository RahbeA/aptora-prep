---
video_id: BOTH-MATH-U11-S04-TRAP-01
title: Trap: Forgot to take the square root
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S04, BOTH-MATH-U10-S03, BOTH-MATH-U10-S09]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student takes the square root of the right side of a circle's equation (and of c^2 in the Pythagorean theorem and the distance formula) before using it as a length.

## Concepts
In (x - h)^2 + (y - k)^2 = r^2, the number on the right is the radius squared.
A length you add to or subtract from a coordinate must be r, not r^2.
The Pythagorean theorem and the distance formula end the same way: find the square, then take its root.
Sense check: a radius should look about right next to the grid and the center.

## Prerequisites
BOTH-MATH-U11-S04-EXP-01. BOTH-MATH-U10-S03 (Pythagorean theorem). BOTH-MATH-U10-S09 (distance formula).

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace adds 64 to the center's x and picks A
- 0:25 Reveal: plug (77, -2) into the equation and it doesn't fit
- 0:45 Why: 64 is r^2; r is 8
- 1:00 The fix, worked in full
- 1:30 Fix in one sentence, the distance-formula version, and practice prompt

## Script notes
- The center is (13, -2): flip the signs inside the parentheses.
- The right side, 64, is r^2. The radius is sqrt(64) = 8.
- The rightmost point is r to the right of the center: (13 + 8, -2) = (21, -2). The question asks for its x-coordinate, 21.
- Ace added 64 and got 77. Check it: (77 - 13)^2 = 64^2 = 4096, not 64. That point is far outside the circle.
- The same slip in the distance formula: the distance between two points is the square root of (change in x)^2 + (change in y)^2. Stopping before the root gives the distance squared.
- The fix in one sentence: when a square sits alone on one side, take its root before you use it as a length.

## Worked examples
### Worked example 1 (test level)
On screen:
A circle in the xy-plane has the equation (x - 13)^2 + (y + 2)^2 = 64. What is the x-coordinate of the rightmost point on the circle?
A) 77
B) 5
C) -5
D) 21

Steps:
1. Center: (13, -2).
2. Radius: sqrt(64) = 8.
3. Rightmost point: (13 + 8, -2) = (21, -2).
4. Check: (21 - 13)^2 + (-2 + 2)^2 = 64 + 0 = 64.

Answer: D) 21.

Why the wrong choices are wrong:
- A) 77: adds 64, the radius squared, instead of 8.
- B) 5: 13 - 8, the leftmost point.
- C) -5: starts from x = -13, keeping the sign as printed, and adds 8.

## Traps to call out
- `forgot_root` at 0:12 and 0:45: Ace uses r^2 = 64 as the radius (choice A).
- `sign_error` at 1:00: choice C reads the center's x as -13.
- `wrong_feature` at 1:00: choice B gives the leftmost point instead of the rightmost.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace writes "13 + 64 = 77" on a whiteboard and taps A confidently.
- 0:25 Grid with the circle centered at (13, -2), radius 8 (x from 3 to 25, y from -12 to 8). A dot at (77, -2) flies off the right edge of the screen. Ace's smile drops.
- 0:45 The equation with "= 64" boxed and the label "this is r^2"; an arrow to "r = 8".
- 1:00 Correct solve: radius segment from (13, -2) to (21, -2), labeled 8; D boxed with a green check.
- 1:30 Fix card: "Square alone on one side? Take the root before using it as a length." Below it: "distance = sqrt(dx^2 + dy^2)" with the sqrt flashing.

## Desmos segment
None.

## Practice prompt
In the xy-plane, how far apart are the points (-3, 5) and (9, 0)?

Answer: 13. Change in x: 12. Change in y: -5. Distance = sqrt(12^2 + 5^2) = sqrt(144 + 25) = sqrt(169) = 13. Stopping at 169 forgets the root.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
