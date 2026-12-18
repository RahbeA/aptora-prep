---
video_id: BOTH-MATH-U01-S06-WALK-01
title: Absolute value equations and inequalities: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a strict absolute value inequality, write it as a between statement, and count the integers in the solution with the endpoints handled correctly.

## Concepts
|A| < k means -k < A < k: a between statement with strict signs.
Solve the three-part inequality by doing the same step to all three parts.
A strict sign leaves the endpoint out, so endpoints are not counted.
To count integers from m to n inclusive, use n - m + 1.

## Prerequisites
BOTH-MATH-U01-S03 (video BOTH-MATH-U01-S03-EXP-01). Video BOTH-MATH-U01-S06-EXP-01.

## Outline
- 0:00 The question on screen; Ace solves 2x - 3 < 9, gets x < 6, and picks D
- 0:15 Step 1: "less than" means between: -9 < 2x - 3 < 9
- 0:40 Step 2: add 3, divide by 2: -3 < x < 6
- 1:05 Step 3: strict signs, so -3 and 6 are out; list -2 through 5
- 1:30 Count: 5 - (-2) + 1 = 8
- 1:50 Why A, C and D are wrong
- 2:25 Quick Desmos check
- 2:45 Recap and practice prompt

## Script notes
- |2x - 3| < 9 says 2x - 3 is less than 9 units from zero, so it is between -9 and 9: -9 < 2x - 3 < 9.
- Add 3 to all three parts: -6 < 2x < 12. Divide all three parts by 2 (positive, so no flip): -3 < x < 6.
- Integer means a whole number, including negatives and zero. The signs are strict (<, not <=), so -3 and 6 are not included. The integers are -2, -1, 0, 1, 2, 3, 4, 5.
- Counting shortcut: from -2 to 5 inclusive is 5 - (-2) + 1 = 8. The "+ 1" counts the starting number; subtracting alone gives 7, one too few.
- Endpoint check: x = 6 gives |9| = 9, and 9 < 9 is false. x = -3 gives |-9| = 9, also false. Both endpoints are out.
- Solving only 2x - 3 < 9 gives x < 6, which includes x = -100. But |2(-100) - 3| = 203, which is not less than 9. The bars need both cases.

## Worked examples
### Worked example 1 (test level)
On screen:
How many integers x satisfy the inequality |2x - 3| < 9 ?
A) 7
B) 8
C) 10
D) Infinitely many

Steps:
1. Rewrite as a between statement: -9 < 2x - 3 < 9.
2. Add 3 to all three parts: -6 < 2x < 12.
3. Divide all three parts by 2: -3 < x < 6.
4. Integers strictly between -3 and 6: -2, -1, 0, 1, 2, 3, 4, 5.
5. Count: 5 - (-2) + 1 = 8.
6. Check an endpoint: x = 6 gives |9| = 9, not less than 9, so 6 is correctly left out.

Answer: B) 8

Why the wrong choices are wrong:
- A) Subtracts the endpoints of the list, 5 - (-2) = 7, and forgets to count the first integer.
- C) Treats < as <=, counting -3 and 6 too (from -3 to 6 inclusive is 10 integers). Both give |2x - 3| = 9, which is not less than 9.
- D) Ace's choice: solves only the first case, 2x - 3 < 9, giving x < 6, which seems to include infinitely many integers. x = -100 fails.

## Traps to call out
- `missed_root` at 0:00 and 1:50: solving only one case of the absolute value, which turns a bounded answer into an unbounded one.
- `off_by_one` at 1:30 and 1:50: counting 5 - (-2) = 7 instead of 8 (choice A), or counting the excluded endpoints -3 and 6 (choice C).

## Visuals
- 0:00 Question card with choices. Ace writes "2x - 3 < 9, x < 6," draws an arrow pointing left forever, and taps D.
- 0:15 Number line around 0 with a shaded band from -9 to 9 labeled "within 9 of zero"; "2x - 3" sits inside the band.
- 0:40 Three-column layout; "+3" under each column, then "/2" under each column.
- 1:05 Number line from -5 to 8: open dots at -3 and 6, shading between, and eight integer tick marks highlighted from -2 to 5, each with a small counter 1 to 8 above it.
- 1:50 Test card: "x = -100: |-203| = 203, not < 9" with a red cross. Ace looks at the card, erases his endless arrow, and moves his pick to B.
- 2:45 Recap card: "Less than: between. Strict sign: endpoints out. Count: last minus first plus 1."

## Desmos segment
1. Type `|2x-3|<9`. Desmos shades a vertical strip between dashed boundaries at x = -3 and x = 6.
2. Dashed boundaries mean the edges are not included, matching the strict sign.
3. Count the integer grid lines strictly inside the strip: -2 through 5, which is 8.

## Practice prompt
A thermostat keeps the temperature T of a room, in degrees Fahrenheit, within 2.5 degrees of 68 degrees. Which of the following inequalities gives all possible temperatures of the room?
A) |T - 68| <= 2.5
B) |T - 2.5| <= 68
C) |T - 68| >= 2.5
D) |T + 68| <= 2.5

Answer: A) |T - 68| <= 2.5. "Within 2.5 degrees of 68" means the distance between T and 68 is at most 2.5, and |T - 68| is that distance. Solving gives 65.5 <= T <= 70.5. B swaps the center and the allowed distance. C describes temperatures at least 2.5 degrees away from 68. D measures distance from -68.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
