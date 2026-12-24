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
The student can find a circle's center and radius from its equation, in standard or expanded form, by reading the graph in Desmos and confirming with a standard form overlay.

## Concepts
A circle is every point at the same distance (the radius) from one point (the center).
Standard form: (x - h)^2 + (y - k)^2 = r^2, with center (h, k) and radius r.
Signs flip inside the parentheses: (x + 7)^2 means h = -7.
The right side is r^2, so the radius is its square root.
Desmos graphs a circle in any form; the center is halfway between the leftmost and rightmost points (and the top and bottom), and the radius is how far any edge sits from the center.
An overlay of your standard form that lands exactly on the first circle confirms the answer.

## Prerequisites
BOTH-MATH-U00-S01 (typing in Desmos, video BOTH-MATH-U00-S01-EXP-01). The distance formula is helpful.

## Outline
- 0:00 Hook: worked example 2 on screen; Ace answers 25 and folds his arms
- 0:20 What standard form says: center, radius, and the flipped signs
- 0:50 Worked example 1 (easy): read center and radius from standard form
- 1:40 Expanded form: graph it, read the edges
- 2:00 Worked example 2 (test level): radius from an expanded equation, confirmed by an overlay and by completing the square
- 3:20 Recap and practice prompt

## Script notes
- The center is a point (h, k); the radius r is how far every point of the circle sits from that center.
- Standard form comes from the distance formula: a point (x, y) is on the circle when its distance from (h, k) is r, so (x - h)^2 + (y - k)^2 = r^2.
- Signs flip because the form subtracts h and k. (x + 7) is (x - (-7)), so h = -7. (y - 3) means k = 3.
- The number on the right is the radius squared. If it is 64, the radius is 8, not 64.
- Expanded form has x^2 and y^2 with coefficient 1 and the other terms multiplied out, like x^2 + y^2 + 12x - 2y - 12 = 0. Desmos draws it directly. Read the leftmost and rightmost x values on the grid: the center's x is their midpoint and the radius is half their distance. Do the same with the top and bottom for the center's y.
- Overlay check: type your standard form on a new line. If it lands exactly on top of the first circle, it is the same circle.
- By hand, completing the square turns expanded form into standard form: add (half the x coefficient)^2 and (half the y coefficient)^2 to both sides.

## Worked examples
### Worked example 1 (easy)
On screen:
(x + 7)^2 + (y - 3)^2 = 64
The equation above describes a circle. Give its center and its radius.
A) center (7, -3), radius 8
B) center (-7, 3), radius 64
C) center (7, -3), radius 64
D) center (-7, 3), radius 8

Steps:
1. Flip the signs inside the parentheses: x + 7 gives h = -7, y - 3 gives k = 3. Center (-7, 3).
2. The right side is r^2 = 64, so r = 8.
3. Desmos check: the circle runs from x = -15 to x = 1. The midpoint is (-15 + 1)/2 = -7, and 1 - (-7) = 8.

Answer: D) center (-7, 3), radius 8.

Why the wrong choices are wrong:
- A) keeps the signs from inside the parentheses instead of flipping them.
- B) has the right center but uses r^2 = 64 as the radius.
- C) makes both mistakes.

### Worked example 2 (test level)
On screen:
In the xy-plane, the graph of x^2 + y^2 + 12x - 2y - 12 = 0 is a circle. How long is its radius?
A) sqrt(12)
B) sqrt(19)
C) 7
D) 49

Steps:
1. Type x^2+y^2+12x-2y-12=0. Desmos draws a circle.
2. Read the edges: leftmost x = -13, rightmost x = 1; bottom y = -6, top y = 8.
3. Center: ((-13 + 1)/2, (-6 + 8)/2) = (-6, 1). Radius: 1 - (-6) = 7.
4. Overlay: type (x+6)^2+(y-1)^2=49. It lands exactly on top.
5. By hand: (x^2 + 12x + 36) + (y^2 - 2y + 1) = 12 + 36 + 1, so (x + 6)^2 + (y - 1)^2 = 49 and r = sqrt(49) = 7.

Answer: C) 7.

Why the wrong choices are wrong:
- A) sqrt(12): moves the 12 to the right side but never adds the 36 and the 1 that complete the squares.
- B) sqrt(19): adds half of each coefficient (6 and 1) without squaring them: 12 + 6 + 1 = 19.
- D) 49: this is r^2, the right side of the standard form, not the radius.

## Traps to call out
- `forgot_root` at 0:00 and 2:00: choice D in worked example 2 (49) is r^2; choice B in worked example 1 (radius 64) is the same mistake. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `sign_error` at 0:50: choice A in worked example 1 keeps the signs from inside the parentheses. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- Blueprint grid background; Desmos screens shown full frame.
- 0:00 Question card for worked example 2. Ace spots the 49 in his scratch work, circles choice D and folds his arms.
- 0:20 Standard form card with color tags: h and k in blue under the parentheses with a "flip the sign" arrow; r^2 in orange on the right with "square root for r".
- 0:50 Worked example 1. Desmos window x from -16 to 2, y from -6 to 12. The circle with a center dot at (-7, 3) and a radius segment to (1, 3) labeled 8.
- 1:40 Expanded equation typed into Desmos; the circle appears with no obvious center. Four edge markers appear at (-13, 1), (1, 1), (-6, -6) and (-6, 8).
- 2:00 Worked example 2. Window x from -14 to 2, y from -7 to 9. Midpoint arithmetic on screen, then the overlay in a second color sitting exactly on the first circle. Callout: "Exact overlay: same circle." Ace looks at the 49 in his notes, writes a square root sign over it, and erases D.
- 3:20 Recap card: "Flip the signs. Right side is r^2. Edges give center and radius." Ace gives one thumbs up (the only celebration). Then the practice prompt card.

## Desmos segment
1. Line 1: type `x^2` right arrow `+y^2` right arrow `+12x-2y-12=0`. Students see a circle.
2. Zoom so the whole circle shows (x from -14 to 2, y from -7 to 9). Read the grid: left edge at x = -13, right edge at x = 1, bottom at y = -6, top at y = 8.
3. Line 2: type `(x+6)^2` right arrow `+(y-1)^2` right arrow `=49`. Students see a second circle drawn exactly on top of the first.
4. For contrast, change 49 to 7 on line 2. The circle shrinks to radius about 2.65, showing that the right side is not the radius.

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
