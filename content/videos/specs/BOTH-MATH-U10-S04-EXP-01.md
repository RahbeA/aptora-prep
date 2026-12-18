---
video_id: BOTH-MATH-U10-S04-EXP-01
title: Special right triangles
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find every side of a 45-45-90 or 30-60-90 triangle from one side, and can spot these triangles hidden in squares and equilateral triangles.

## Concepts
- A 45-45-90 triangle has sides x, x and x sqrt(2). The hypotenuse is a leg times sqrt(2).
- A 30-60-90 triangle has sides x, x sqrt(3) and 2x.
- In a 30-60-90 triangle, the short leg x is across from the 30 degree angle, the long leg x sqrt(3) is across from the 60 degree angle, and the hypotenuse 2x is across from the right angle.
- A square's diagonal cuts it into two 45-45-90 triangles. An equilateral triangle's height cuts it into two 30-60-90 triangles.

## Prerequisites
BOTH-MATH-U10-S03-EXP-01.

## Outline
- 0:00 Hook: a square with a diagonal of 8 drawn across it. "What's its area?"
- 0:20 The 45-45-90 pattern, from half a square.
- 1:00 Worked example 1 (easy): a 45-45-90 hypotenuse.
- 1:45 The 30-60-90 pattern, from half an equilateral triangle.
- 2:40 Worked example 2 (test level): the square from the hook.
- 3:50 On the ACT / On the SAT.
- 4:20 Recap and practice prompt.

## Script notes
- 45-45-90: a right triangle with two 45 degree angles. Its two legs are equal. Call each leg x. The Pythagorean theorem gives x^2 + x^2 = 2x^2, so the hypotenuse is sqrt(2x^2) = x sqrt(2).
- Going backward: if you know the hypotenuse, divide by sqrt(2) to get a leg.
- 30-60-90: cut an equilateral triangle with side 2x down the middle. Each half has hypotenuse 2x, short leg x (half the base), and height x sqrt(3), from (2x)^2 - x^2 = 3x^2.
- Which side is which: the smallest angle (30) is across from the shortest side (x). The 60 degree angle is across from x sqrt(3). The hypotenuse 2x is across from the right angle.
- Strategy: find x first from whatever side you are given, then build the other sides from x.
- Hidden triangles: a square's diagonal makes two 45-45-90 triangles. The height of an equilateral triangle makes two 30-60-90 triangles.
- sqrt(2) is about 1.41 and sqrt(3) is about 1.73, handy for estimating which choice is reasonable.
- On the ACT: 4 choices per Math question. On the SAT: multiple choice or a student-produced response, and Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A 45-45-90 triangle has legs of length 9. What is the length of its hypotenuse?
A. 9
B. 9 sqrt(2)
C. 9 sqrt(3)
D. 18
- In a 45-45-90 triangle, the hypotenuse is a leg times sqrt(2).
- Hypotenuse = 9 sqrt(2), about 12.7.
- Check with the Pythagorean theorem: 9^2 + 9^2 = 162, and sqrt(162) = sqrt(81 x 2) = 9 sqrt(2).
- Answer: B (9 sqrt(2)).
- A: 9 is a leg; the hypotenuse must be longer. C: 9 sqrt(3) uses the 30-60-90 pattern. D: 18 doubles the leg, which is the 30-60-90 rule for the hypotenuse (2x), and only from the short leg.

### Worked example 2 (test level)
On screen: The diagonal of a square has length 8. What is the area of the square?
A. 4 sqrt(2)
B. 16
C. 32
D. 64
- The diagonal cuts the square into two 45-45-90 triangles, with the diagonal as the hypotenuse.
- Side: s sqrt(2) = 8, so s = 8 / sqrt(2) = 8 sqrt(2) / 2 = 4 sqrt(2).
- Area: s^2 = (4 sqrt(2))^2 = 16 x 2 = 32.
- Check another way: a square's area is (diagonal)^2 / 2 = 64 / 2 = 32.
- Answer: C (32).
- A: 4 sqrt(2) is the side, not the area. B: 16 uses a side of 4, dividing the diagonal by 2 instead of sqrt(2). D: 64 squares the diagonal as if it were a side.

## Traps to call out
- `special_ratio_mixup` at 1:00: choice C in worked example 1 uses sqrt(3) in a 45-45-90 triangle.
- `partial_step` at 2:40: choice A in worked example 2 stops at the side length.
- `formula_error` at 2:40: choice D squares the diagonal as if it were a side.

## Visuals
- 0:00 Blueprint grid background. A square with a diagonal drawn from the bottom left to the top right corner, labeled 8. Ace stands beside it holding a "?" card, nonverbal.
- 0:20 The square splits along the diagonal into two triangles. One triangle is pulled out: angles 45, 45, 90, legs x and x, hypotenuse x sqrt(2).
- 1:00 Worked example 1 card with choices, then the triangle with legs 9 and the hypotenuse "9 sqrt(2) (about 12.7)". B highlighted.
- 1:45 An equilateral triangle with sides 2x is cut by its height. One half is pulled out: angles 30, 60, 90, with the short leg x across from 30, the height x sqrt(3) across from 60, and the hypotenuse 2x across from 90, each side color matched to its angle.
- 2:40 Worked example 2 card, then "s sqrt(2) = 8", "s = 4 sqrt(2)", "area = 32". C highlighted.
- 3:50 Two-column card: "On the ACT: 4 choices" | "On the SAT: multiple choice or enter your answer; Desmos for all of Math".
- 4:20 Recap card: "45-45-90: x, x, x sqrt(2). 30-60-90: x, x sqrt(3), 2x. Short leg across from 30." Practice prompt card.

## Desmos segment
None.

## Practice prompt
In a 30-60-90 triangle, the shorter leg has length 5. What are the lengths of the longer leg and the hypotenuse?
Answer: longer leg 5 sqrt(3), hypotenuse 10. Here x = 5, so the long leg is x sqrt(3) = 5 sqrt(3) and the hypotenuse is 2x = 10. Check: 5^2 + (5 sqrt(3))^2 = 25 + 75 = 100 = 10^2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
