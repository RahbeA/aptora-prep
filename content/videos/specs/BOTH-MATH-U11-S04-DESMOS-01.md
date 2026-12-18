---
video_id: BOTH-MATH-U11-S04-DESMOS-01
title: Equation of a circle, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S04, BOTH-MATH-U00-S08]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph an expanded circle equation in Desmos, read the circle's width straight off the grid to get the diameter, and confirm the center and radius with a standard-form overlay.

## Concepts
Desmos graphs an expanded circle equation exactly as printed.
The distance from the leftmost point to the rightmost point is the diameter; half of it is the radius.
The center is halfway between the left and right edges and halfway between the top and bottom edges.
An exact overlay of the standard form confirms the reading.
The right side of standard form is r^2; the diameter is 2r, not 2r^2.

## Prerequisites
BOTH-MATH-U00-S08 (video BOTH-MATH-U00-S08-DESMOS-01). BOTH-MATH-U11-S04 (video BOTH-MATH-U11-S04-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace stares at the 72 and starts to complete the square, then looks at the calculator
- 0:15 Plan: graph it, read the edges, the width is the diameter
- 0:30 Keystrokes for the expanded equation
- 0:55 Read the edges: left x = -14, right x = -4, top y = 9, bottom y = -1
- 1:20 Diameter = -4 - (-14) = 10. Center (-9, 4), radius 5
- 1:40 Overlay (x+9)^2+(y-4)^2=25 to confirm
- 2:00 By-hand check by completing the square, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Type the equation as printed, with the right arrow after each exponent so the next term isn't stuck in the exponent.
- The circle's left edge touches x = -14 and its right edge touches x = -4. The width is -4 - (-14) = 10. That width is the diameter.
- The top touches y = 9 and the bottom touches y = -1; the height is also 10, as a circle's should be.
- Center: x halfway between -14 and -4 is -9; y halfway between -1 and 9 is 4. Center (-9, 4). Radius 5.
- Desmos draws the curve but does not label a circle's center. Confirm by typing the standard form with center (-9, 4) and r^2 = 25: it should sit exactly on top.
- If an edge isn't clearly on a gridline, zoom in on that edge.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld and complete the square.

## Worked examples
### Worked example 1 (test level)
On screen:
The equation x^2 + y^2 + 18x - 8y + 72 = 0 defines a circle in the xy-plane. What is the diameter of the circle?
A) 5
B) 10
C) 25
D) 50

Steps in Desmos:
1. Type x^2+y^2+18x-8y+72=0. A circle appears.
2. Read the left and right edges: x = -14 and x = -4.
3. Diameter: -4 - (-14) = 10.
4. Confirm: type (x+9)^2+(y-4)^2=25. It lies exactly on the first circle.

Answer: B) 10.

By-hand check: (x^2 + 18x + 81) + (y^2 - 8y + 16) = -72 + 81 + 16 = 25, so (x + 9)^2 + (y - 4)^2 = 25. r = 5 and the diameter is 2 x 5 = 10.

Why the wrong choices are wrong:
- A) 5: the radius, half of what was asked.
- C) 25: r^2, the right side of standard form.
- D) 50: doubles r^2 instead of r.

## Traps to call out
- `wrong_quantity` at 1:20: choice A gives the radius when the question asks for the diameter.
- `forgot_root` at 2:00: choices C and D use r^2 = 25 as if it were the radius.
- `sign_error` at 2:00: by hand, moving 72 to the right without making it -72.

## Visuals
- 0:00 Question card. Ace writes "+81" and "+16" on a notepad, frowns at the 72, and slides over to the calculator icon.
- 0:30 Desmos screen, keystrokes in a ticker at the bottom. The circle in blue.
- 0:55 Window x from -17 to -1, y from -4 to 12, gridlines every 1. Tick marks on the four edges labeled x = -14, x = -4, y = 9, y = -1.
- 1:20 A horizontal double arrow across the circle labeled "10 = diameter". A center dot at (-9, 4) drawn by the video (not by Desmos), radius segment labeled 5. Choice B highlighted.
- 1:40 The overlay circle typed in green lands exactly on the blue one. Ace gives a small nod.
- 2:00 By-hand panel: the completing-the-square line with +81 and +16 highlighted on both sides.
- 2:35 Recap card: "Width on the grid = diameter. Overlay to confirm. Right side = r^2."

## Desmos segment
1. Line 1 type: `x^2` right arrow `+y^2` right arrow `+18x-8y+72=0`. Students see a circle to the left of the y-axis.
2. Zoom so the whole circle shows with clear gridlines (about x from -17 to -1, y from -4 to 12). Read the left and right edges, x = -14 and x = -4, and the top and bottom, y = 9 and y = -1. Zoom in on an edge if it isn't clearly on a gridline.
3. Line 2 type: `(x+9)^2` right arrow `+(y-4)^2` right arrow `=25`. Students see a second circle drawn exactly on top of the first.
4. Optional: type `(-9,4)` to plot the center as a point.
- Script notes for recording: confirm the edges land on the gridlines at the chosen zoom, and that the two circles render as one ring.

## Practice prompt
The equation x^2 + y^2 - 4x + 22y + 61 = 0 defines a circle in the xy-plane. What is the y-coordinate of the lowest point on the circle?

Answer: -19. In Desmos the circle's top edge is at y = -3 and its bottom edge is at y = -19 (left and right edges at x = -6 and x = 10), so the lowest point is at y = -19; the overlay (x - 2)^2 + (y + 11)^2 = 64 matches exactly. By hand: (x - 2)^2 + (y + 11)^2 = -61 + 4 + 121 = 64, so the center is (2, -11), r = 8, and the lowest point is 8 below the center: -11 - 8 = -19.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
