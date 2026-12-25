---
video_id: BOTH-MATH-U00-S08-EXP-01
title: Circles and their equations
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S08]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can find a circle's center, radius and edge points from its equation, in standard or expanded form, by reading the graph in Desmos and confirming with a standard form overlay.

## Concepts
A circle is every point at the same distance (the radius) from one point (the center).
Standard form: (x - h)^2 + (y - k)^2 = r^2, with center (h, k) and radius r.
Signs flip inside the parentheses: (y + 2)^2 means k = -2.
The right side is r^2, so the radius is its square root.
The top, bottom, left and right edges of the circle sit one radius from the center, straight up, down, left and right.
Desmos graphs a circle in any form, even when x^2 and y^2 both have a coefficient like 2; by hand, divide every term by that coefficient first.
An overlay of your standard form that lands exactly on the first circle confirms the answer.

## Prerequisites
BOTH-MATH-U00-S01 (typing in Desmos, video BOTH-MATH-U00-S01-EXP-01). The distance formula is helpful.

## Outline
- 0:00 Hook: worked example 2 on screen; Ace answers 25 and folds his arms
- 0:20 What standard form says: center, radius, and the flipped signs
- 0:50 Worked example 1 (easy): the highest point of a circle in standard form
- 1:40 Expanded form: graph it, read the edges
- 2:00 Worked example 2 (test level): radius from an expanded equation with a leading 2, confirmed by an overlay and by completing the square
- 3:20 Recap and practice prompt

## Script notes
- The center is a point (h, k); the radius r is how far every point of the circle sits from that center.
- Standard form comes from the distance formula: a point (x, y) is on the circle when its distance from (h, k) is r, so (x - h)^2 + (y - k)^2 = r^2.
- Signs flip because the form subtracts h and k. (y + 2) means k = -2, because the form subtracts k and adding 2 is subtracting -2. (x - 6) means h = 6.
- The number on the right is the radius squared. If it is 16, the radius is 4, not 16.
- Edge points: the highest point is straight above the center, one radius up: (h, k + r). The lowest is (h, k - r), the leftmost (h - r, k) and the rightmost (h + r, k). Desmos shows them on the grid.
- Expanded form has the squares multiplied out, like 2x^2 + 2y^2 + 8x - 12y - 24 = 0. Desmos draws it directly, whatever the coefficient of x^2 and y^2. Read the leftmost and rightmost x values on the grid: the center's x is their midpoint and the radius is half their distance. Do the same with the top and bottom for the center's y.
- Overlay check: type your standard form on a new line. If it lands exactly on top of the first circle, it is the same circle.
- By hand: if x^2 and y^2 have the same coefficient other than 1, divide every term by it. Then complete the square: add (half the x coefficient)^2 and (half the y coefficient)^2 to both sides.

## Worked examples
### Worked example 1 (easy)
On screen:
(x - 6)^2 + (y + 2)^2 = 16
The equation above describes a circle in the xy-plane. Which point is the highest point of the circle?
A) (6, 14)
B) (-6, 6)
C) (10, -2)
D) (6, 2)

Steps:
1. Flip the signs inside the parentheses: x - 6 gives h = 6, y + 2 gives k = -2. Center (6, -2).
2. The right side is r^2 = 16, so r = 4.
3. The highest point is one radius straight up from the center: (6, -2 + 4) = (6, 2).
4. Desmos check: the circle runs from y = -6 to y = 2, and its top sits at x = 6.

Answer: D) (6, 2).

Why the wrong choices are wrong:
- A) (6, 14): moves up 16, which is r^2, instead of the radius 4.
- B) (-6, 6): keeps the signs from inside the parentheses, using center (-6, 2), then moves up 4.
- C) (10, -2): this is the rightmost point, one radius to the right, not the highest.

### Worked example 2 (test level)
On screen:
In the xy-plane, the graph of 2x^2 + 2y^2 + 8x - 12y - 24 = 0 is a circle. How long is its radius?
A) sqrt(12)
B) 5
C) sqrt(76)
D) 25

Steps:
1. Type 2x^2+2y^2+8x-12y-24=0. Desmos draws a circle; the 2s don't matter to the graph.
2. Read the edges: leftmost x = -7, rightmost x = 3; bottom y = -2, top y = 8.
3. Center: ((-7 + 3)/2, (-2 + 8)/2) = (-2, 3). Radius: 3 - (-2) = 5.
4. Overlay: type (x+2)^2+(y-3)^2=25. It lands exactly on top.
5. By hand: divide every term by 2: x^2 + y^2 + 4x - 6y - 12 = 0. Then (x^2 + 4x + 4) + (y^2 - 6y + 9) = 12 + 4 + 9, so (x + 2)^2 + (y - 3)^2 = 25 and r = sqrt(25) = 5.

Answer: B) 5.

Why the wrong choices are wrong:
- A) sqrt(12): divides by 2 and moves the 12 to the right side, but never adds the 4 and the 9 that complete the squares.
- C) sqrt(76): completes the squares from 8x and -12y without dividing by 2 first: 24 + 16 + 36 = 76.
- D) 25: this is r^2, the right side of the standard form, not the radius.

## Traps to call out
- `forgot_root` at 0:00 and 2:00: choice D in worked example 2 (25) is r^2; choice A in worked example 1 moves up 16, the same mistake. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `sign_error` at 0:50: choice B in worked example 1 keeps the signs from inside the parentheses. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `wrong_feature` at 0:50: choice C in worked example 1 is the rightmost point, not the highest. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- Blueprint grid background; Desmos screens shown full frame.
- 0:00 Question card for worked example 2. Ace spots the 25 in his scratch work, circles choice D and folds his arms.
- 0:20 Standard form card with color tags: h and k in blue under the parentheses with a "flip the sign" arrow; r^2 in orange on the right with "square root for r".
- 0:50 Worked example 1. Desmos window x from 0 to 12, y from -8 to 4. The circle with a center dot at (6, -2), a radius segment straight up to (6, 2) labeled 4, and a small flag on (6, 2) reading "top". The rightmost point (10, -2) gets a gray dot labeled "right, not top".
- 1:40 Expanded equation typed into Desmos; the circle appears with no obvious center. Four edge markers appear at (-7, 3), (3, 3), (-2, -2) and (-2, 8).
- 2:00 Worked example 2. Window x from -8 to 4, y from -3 to 9. Midpoint arithmetic on screen, then the overlay in a second color sitting exactly on the first circle. Callout: "Exact overlay: same circle." A side card shows the by hand route with "divide by 2 first" in orange. Ace looks at the 25 in his notes, writes a square root sign over it, and erases D.
- 3:20 Recap card: "Flip the signs. Right side is r^2. Edges sit one radius out." Ace gives one thumbs up (the only celebration). Then the practice prompt card.

## Desmos segment
1. Line 1: type `2x^2` right arrow `+2y^2` right arrow `+8x-12y-24=0`. Students see a circle.
2. Zoom so the whole circle shows (x from -8 to 4, y from -3 to 9). Read the grid: left edge at x = -7, right edge at x = 3, bottom at y = -2, top at y = 8.
3. Line 2: type `(x+2)^2` right arrow `+(y-3)^2` right arrow `=25`. Students see a second circle drawn exactly on top of the first.
4. For contrast, change 25 to 5 on line 2. The circle shrinks to radius about 2.24, showing that the right side is not the radius.

## Practice prompt
In the xy-plane, a circle is centered at (-3, 4), and the point (2, 16) lies on it. Which equation describes this circle?
A) (x + 3)^2 + (y - 4)^2 = 13
B) (x - 3)^2 + (y + 4)^2 = 169
C) (x - 2)^2 + (y - 16)^2 = 169
D) (x + 3)^2 + (y - 4)^2 = 169

Answer: D) (x + 3)^2 + (y - 4)^2 = 169. From (-3, 4) to (2, 16) is 5 across and 12 up, the legs of a 5, 12, 13 right triangle, so the radius is 13 and the right side is 13 squared, 169. In Desmos, type D and the point (2,16); the point sits on the circle. A) puts the radius 13 where its square belongs. B) flips the signs the wrong way, giving center (3, -4). C) centers the circle at the point on the circle instead of the center.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
