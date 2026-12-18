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
Desmos graphs a circle typed in expanded form, such as x^2 + y^2 - 6x + 4y - 12 = 0, exactly as printed.
The center is halfway between the leftmost and rightmost points (and the top and bottom); the radius is the distance from the center to the edge.
Confirm a guess by typing the standard form with that center and radius: if it lands exactly on top of the first circle, it is the same circle.
The number on the right of standard form is r^2, not r.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U11-S04.

## Outline
- 0:00 Hook: the question on screen; Ace reads "12" off the equation and picks it
- 0:15 Standard form: center (h, k), radius r, and the right side is r^2
- 0:35 Keystrokes: type the expanded equation as printed; a circle appears
- 1:00 Read it from the grid: left edge x = -2, right edge x = 8, so center x = 3 and radius 5; top y = 3, bottom y = -7, so center y = -2
- 1:30 Confirm: type (x-3)^2+(y+2)^2=25; it lands exactly on the first circle
- 1:55 By-hand check by completing the square, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Standard form (x - h)^2 + (y - k)^2 = r^2 says: every point on the circle is r units from the center (h, k). Watch the signs: (y + 2)^2 means k = -2.
- The right side is r squared. If it says 25, the radius is 5.
- Desmos draws any circle equation you type, even the expanded kind. Reading the edges against the gridlines gives a strong guess for the center and radius. Zoom in on an edge if it is not clearly on a gridline.
- Do not rely on Desmos to label a circle's center; it is not a point on the curve. Confirm a guess by typing the standard form: an exact overlay means the equations describe the same circle.
- Completing the square: group x terms and y terms, add (half the x coefficient)^2 and (half the y coefficient)^2 to both sides.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld and complete the square.

## Worked examples
### Worked example 1 (test level)
On screen:
The equation x^2 + y^2 - 6x + 4y - 12 = 0 defines a circle in the xy-plane. What is the radius of the circle?
A) 2 sqrt(3)
B) 5
C) 12
D) 25

Steps:
1. Type x^2+y^2-6x+4y-12=0 (right arrow after each exponent). A circle appears.
2. Read the edges: leftmost point at x = -2, rightmost at x = 8, top at y = 3, bottom at y = -7.
3. Center: ((-2 + 8)/2, (3 + (-7))/2) = (3, -2). Radius: 8 - 3 = 5.
4. Confirm: type (x-3)^2+(y+2)^2=25. It lies exactly on the first circle.

Answer: B) 5.

By-hand check: (x^2 - 6x + 9) + (y^2 + 4y + 4) = 12 + 9 + 4, so (x - 3)^2 + (y + 2)^2 = 25 and r = sqrt(25) = 5.

Why the wrong choices are wrong:
- A) 2 sqrt(3): this is sqrt(12); it uses the constant from the expanded equation without completing the square.
- C) 12: the constant from the expanded equation, which is neither r nor r^2.
- D) 25: this is r^2; the radius is its square root.

## Traps to call out
- `forgot_root` at 1:55: choice D gives r^2 = 25 instead of r = 5.
- `dropped_term` at 1:55: choices A and C skip the 9 and 4 added when completing the square.
- `sign_error` at 0:15: reading (y + 2)^2 as center y = 2 instead of -2.

## Visuals
- 0:00 Question card. Ace circles the 12 in the equation and points to choice C.
- 0:15 Standard-form card with h, k and r color-coded, and an arrow at the right side: "this is r squared".
- 0:35 Desmos, square window x from -6 to 12, y from -10 to 6, gridlines every 1. One circle.
- 1:00 Four tick marks on the edges with labels x = -2, x = 8, y = 3, y = -7; a dot drawn at the center (3, -2) by the video (not by Desmos); radius segment labeled 5.
- 1:30 Second circle typed in a different color, overlapping exactly; the two colors blend into one ring. Ace watches the overlay snap together, shrugs, and moves from C to B.
- 1:55 Completing the square in three lines, with +9 and +4 highlighted on both sides.
- Recap card: "Right side = r^2. Signs flip inside. Overlay to confirm."

## Desmos segment
1. Line 1 type: `x^2` right arrow `+y^2` right arrow `-6x+4y-12=0`. Students see a circle.
2. Zoom so the whole circle shows with clear gridlines. Read the left and right edges (x = -2 and x = 8) and the top and bottom (y = 3 and y = -7). Zoom in on an edge if needed to see it touch the gridline.
3. Line 2 type: `(x-3)^2` right arrow `+(y+2)^2` right arrow `=25`. Students see a second circle drawn exactly on top of the first.
4. Optional: type `(3,-2)` to plot the center as a point.

## Practice prompt
The equation x^2 + y^2 + 8x - 10y + 32 = 0 defines a circle in the xy-plane. What are the coordinates of the center of the circle?
A) (4, -5)
B) (-4, 5)
C) (8, -10)
D) (-8, 10)

Answer: B) (-4, 5). In Desmos the circle runs from x = -7 to x = -1 and from y = 2 to y = 8, so the center is (-4, 5) and the radius is 3; the overlay (x + 4)^2 + (y - 5)^2 = 9 matches exactly. By hand: (x + 4)^2 + (y - 5)^2 = -32 + 16 + 25 = 9. A) keeps the signs of 8 and -10 instead of flipping them. C) uses the full coefficients with their signs unflipped. D) flips the signs correctly but uses the full coefficients instead of half of them.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
