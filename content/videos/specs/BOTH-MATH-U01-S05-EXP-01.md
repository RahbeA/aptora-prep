---
video_id: BOTH-MATH-U01-S05-EXP-01
title: Solving a formula for one variable
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can rearrange a formula to isolate any one variable, using the same inverse operations as in a one-variable equation, and can spot answer choices that divide only part of a side.

## Concepts
Solving a formula for a variable means getting that variable alone on one side; every other letter is treated like a number.
Undo operations in reverse order: first what was done last (added or subtracted terms), then multiplication or division.
A fraction in front of parentheses: multiply both sides by its reciprocal first.
When you divide, divide the whole side: (P - 2L)/2, not P/2 - 2L.
Check by plugging in easy numbers for the letters.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01).

## Outline
- 0:00 Hook: the perimeter question on screen; Ace picks A, W = P/2 - 2L
- 0:20 What "solve for W" means; letters other than W act like numbers
- 0:45 Side by side: 20 = 2(3) + 2W next to P = 2L + 2W, same steps
- 1:25 Worked example 1 solved; divide the whole side
- 2:00 Number check with L = 3, W = 7, P = 20
- 2:25 Worked example 2: trapezoid area, clear the one half first
- 3:40 Why each wrong choice fails, using numbers
- 4:30 Recap and practice prompt

## Script notes
- A formula is an equation with several letters, like P = 2L + 2W for the perimeter of a rectangle (P is the perimeter, L the length, W the width). "Solve for W" means rewrite it as W = (something without W).
- The trick: pretend every other letter is a number. If the formula were 20 = 6 + 2W, you would subtract 6, then divide by 2. Do exactly the same with letters: subtract 2L, then divide by 2.
- Inverse operations are operations that undo each other: adding undoes subtracting, multiplying undoes dividing.
- Dividing a side by 2 means every term on that side gets divided: (P - 2L)/2. That equals P/2 - L, which is also correct. Writing P/2 - 2L divides only the P and leaves 2L untouched.
- Number check: pick values that work, such as L = 3 and W = 7, so P = 2(3) + 2(7) = 20. A correct rearrangement must give back W = 7 when you plug in P = 20 and L = 3.
- In A = (1/2)h(b1 + b2) (area of a trapezoid with height h and parallel sides b1 and b2), multiply both sides by 2 to clear the one half, divide both sides by h, then subtract b1.

## Worked examples
### Worked example 1 (easy)
On screen:
P = 2L + 2W
For a rectangle, the formula above relates the perimeter P to the length L and the width W. Which of the following correctly expresses W in terms of P and L?
A) W = P/2 - 2L
B) W = (P - 2L)/2
C) W = (2L - P)/2
D) W = P - 2L

Steps:
1. Subtract 2L from both sides: P - 2L = 2W.
2. Divide both sides by 2: (P - 2L)/2 = W.
3. Check with L = 3, W = 7, P = 20: (20 - 6)/2 = 7.

Answer: B) W = (P - 2L)/2

Why the wrong choices are wrong:
- A) Divides only P by 2. Check: 20/2 - 6 = 4, not 7.
- C) Subtracts in the wrong order, which flips the sign. Check: (6 - 20)/2 = -7.
- D) Forgets to divide by 2. Check: 20 - 6 = 14.

### Worked example 2 (test level)
On screen:
A = (1/2)h(b1 + b2)
The formula above gives the area A of a trapezoid with height h and parallel sides of lengths b1 and b2. Which of the following correctly expresses b2 in terms of A, h, and b1?
A) b2 = (2A - b1)/h
B) b2 = A/(2h) - b1
C) b2 = 2A/h + b1
D) b2 = 2A/h - b1

Steps:
1. Multiply both sides by 2: 2A = h(b1 + b2).
2. Divide both sides by h: 2A/h = b1 + b2.
3. Subtract b1: b2 = 2A/h - b1.
4. Check with h = 4, b1 = 3, b2 = 5: A = (1/2)(4)(8) = 16. Then 2(16)/4 - 3 = 8 - 3 = 5.

Answer: D) b2 = 2A/h - b1

Why the wrong choices are wrong:
- A) Divides b1 by h too, as if b1 had been multiplied by h alone. Check: (32 - 3)/4 = 7.25.
- B) Divides by 2 instead of multiplying by 2 to undo the one half. Check: 16/8 - 3 = -1.
- C) Adds b1 instead of subtracting it. Check: 8 + 3 = 11.

## Traps to call out
- `partial_division` at 0:00 and 1:25: dividing only P by 2 in choice A of example 1.
- `sign_error` at 3:40: subtracting in the wrong order (choice C of example 1) or adding instead of subtracting (choice C of example 2).

## Visuals
- 0:00 Question card for example 1. Ace divides P by 2, leaves 2L alone, and taps A.
- 0:20 Spotlight on W; the other letters fade to gray "number" tiles.
- 0:45 Split screen: left "20 = 6 + 2W" solved in two steps; right "P = 2L + 2W" solved with the same two steps in the same colors.
- 1:25 The division bar grows to stretch under the whole "P - 2L". Callout: "Divide the WHOLE side."
- 2:00 Rectangle sketch labeled L = 3 and W = 7, perimeter 20. Each choice's check value appears in a column; only B shows 7. Ace sees his 4, shrugs, and moves to B.
- 2:25 Trapezoid diagram: bottom side b1 = 3, top side b2 = 5, dashed height h = 4. Subscripts shown as b with small 1 and 2.
- 3:40 Check table: choices A to D with values 7.25, -1, 11, 5; D glows.
- 4:30 Recap card: "Letters are numbers in disguise. Undo in reverse order. Divide the whole side. Check with numbers."

## Desmos segment
None

## Practice prompt
v = u + at
The equation above relates the final velocity v of an object to its initial velocity u, its constant acceleration a, and time t. Which of the following correctly expresses t in terms of v, u, and a?
A) t = v/a - u
B) t = (v - u)/a
C) t = (u - v)/a
D) t = a(v - u)

Answer: B) t = (v - u)/a. Subtract u from both sides: v - u = at. Divide both sides by a: t = (v - u)/a. Check with u = 2, a = 3, t = 4: v = 14, and (14 - 2)/3 = 4. A divides only v by a (gives 14/3 - 2, about 2.67). C flips the sign (gives -4). D multiplies instead of dividing (gives 36).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
