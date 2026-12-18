---
video_id: BOTH-MATH-U00-S08-DESMOS-01
title: Desmos keystrokes: Circles and their equations
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S08]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can graph a circle's equation in any form in Desmos, read its center and radius from the grid, and confirm the reading exactly by overlaying the standard-form equation.

## Concepts
The standard form of a circle is (x - h)^2 + (y - k)^2 = r^2, with center (h, k) and radius r.
Desmos graphs a circle typed in expanded form, such as x^2 + y^2 - 12x + 6y - 4 = 0, exactly as printed.
The center is halfway between the leftmost and rightmost points (and the top and bottom); the radius is the distance from the center to the edge.
Confirm a guess by typing the standard form with that center and radius: if it lands exactly on top of the first circle, it is the same circle.
The number on the right of standard form is r^2, not r.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U11-S04.

## Outline
- 0:00 Hook: the question on screen; Ace reads "4" off the equation and picks it
- 0:15 Standard form: center (h, k), radius r, and the right side is r^2
- 0:35 Keystrokes: type the expanded equation as printed; a circle appears
- 1:00 Read it from the grid: left edge x = -1, right edge x = 13, so center x = 6 and radius 7; top y = 4, bottom y = -10, so center y = -3
- 1:30 Confirm: type (x-6)^2+(y+3)^2=49; it lands exactly on the first circle
- 1:55 By-hand check by completing the square, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Standard form (x - h)^2 + (y - k)^2 = r^2 says: every point on the circle is r units from the center (h, k). Watch the signs: (y + 3)^2 means k = -3.
- The right side is r squared. If it says 49, the radius is 7.
- Desmos draws any circle equation you type, even the expanded kind. Reading the edges against the gridlines gives a strong guess for the center and radius. Zoom in on an edge if it is not clearly on a gridline.
- Do not rely on Desmos to label a circle's center; it is not a point on the curve. Confirm a guess by typing the standard form: an exact overlay means the equations describe the same circle.
- Completing the square: group x terms and y terms, add (half the x coefficient)^2 and (half the y coefficient)^2 to both sides.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld and complete the square.

## Worked examples
### Worked example 1 (test level)
On screen:
The equation x^2 + y^2 - 12x + 6y - 4 = 0 defines a circle in the xy-plane. What is the radius of the circle?
A) 2
B) 7
C) 4
D) 49

Steps:
1. Type x^2+y^2-12x+6y-4=0 (right arrow after each exponent). A circle appears.
2. Read the edges: leftmost point at x = -1, rightmost at x = 13, top at y = 4, bottom at y = -10.
3. Center: ((-1 + 13)/2, (4 + (-10))/2) = (6, -3). Radius: 13 - 6 = 7.
4. Confirm: type (x-6)^2+(y+3)^2=49. It lies exactly on the first circle.

Answer: B) 7.

By-hand check: (x^2 - 12x + 36) + (y^2 + 6y + 9) = 4 + 36 + 9, so (x - 6)^2 + (y + 3)^2 = 49 and r = sqrt(49) = 7.

Why the wrong choices are wrong:
- A) 2: the square root of the constant 4 from the expanded equation, without completing the square.
- C) 4: the constant from the expanded equation, which is neither r nor r^2.
- D) 49: this is r^2; the radius is its square root.

## Traps to call out
- `forgot_root` at 1:55: choice D gives r^2 = 49 instead of r = 7.
- `dropped_term` at 1:55: choices A and C skip the 36 and 9 added when completing the square.
- `sign_error` at 0:15: reading (y + 3)^2 as center y = 3 instead of -3.

## Visuals
- 0:00 Question card. Ace circles the 4 in the equation and points to choice C.
- 0:15 Standard-form card with h, k and r color-coded, and an arrow at the right side: "this is r squared".
- 0:35 Desmos, square window x from -4 to 16, y from -13 to 7, gridlines every 1. One circle.
- 1:00 Four tick marks on the edges with labels x = -1, x = 13, y = 4, y = -10; a dot drawn at the center (6, -3) by the video (not by Desmos); radius segment labeled 7.
- 1:30 Second circle typed in a different color, overlapping exactly; the two colors blend into one ring. Ace watches the overlay snap together, shrugs, and moves from C to B.
- 1:55 Completing the square in three lines, with +36 and +9 highlighted on both sides.
- Recap card: "Right side = r^2. Signs flip inside. Overlay to confirm."

## Desmos segment
1. Line 1 type: `x^2` right arrow `+y^2` right arrow `-12x+6y-4=0`. Students see a circle.
2. Zoom so the whole circle shows with clear gridlines. Read the left and right edges (x = -1 and x = 13) and the top and bottom (y = 4 and y = -10). Zoom in on an edge if needed to see it touch the gridline.
3. Line 2 type: `(x-6)^2` right arrow `+(y+3)^2` right arrow `=49`. Students see a second circle drawn exactly on top of the first.
4. Optional: type `(6,-3)` to plot the center as a point.

## Practice prompt
The equation x^2 + y^2 + 6x - 14y + 54 = 0 defines a circle in the xy-plane. What are the coordinates of the center of the circle?
A) (3, -7)
B) (-3, 7)
C) (6, -14)
D) (-6, 14)

Answer: B) (-3, 7). In Desmos the circle runs from x = -5 to x = -1 and from y = 5 to y = 9, so the center is (-3, 7) and the radius is 2; the overlay (x + 3)^2 + (y - 7)^2 = 4 matches exactly. By hand: (x + 3)^2 + (y - 7)^2 = -54 + 9 + 49 = 4. A) keeps the signs of 6 and -14 instead of flipping them. C) uses the full coefficients with their signs unflipped. D) flips the signs correctly but uses the full coefficients instead of half of them.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
