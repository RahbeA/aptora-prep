---
video_id: BOTH-MATH-U10-S06-TRAP-01
title: Trap: The almost-right formula
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S06, BOTH-MATH-U10-S07, BOTH-MATH-U11-S02, BOTH-MATH-U05-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student picks the formula that measures what the question asks for (a length, an area or a volume) and checks it by its units before using it.

## Concepts
Many formulas look alike: 2 pi r and pi r^2 both use pi and r.
A length formula has one length in it (like 2 pi r). An area formula multiplies two lengths (like pi r^2). A volume formula multiplies three.
Before you calculate, ask what kind of answer you need, then check that the formula gives that kind.
The same habit catches a missing one half in a triangle, a missing one third in a cone, and a slip in the quadratic formula.

## Prerequisites
BOTH-MATH-U10-S06-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace uses 2 pi r for the area and picks B
- 0:25 Reveal: 12 pi is the distance around the circle, not the space inside
- 0:45 Why: 2 pi r is the circumference; the area squares the radius
- 1:00 The fix, worked in full, with a unit check
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The radius runs from the middle of a circle out to its edge. The diameter, all the way across, is twice as long.
- Circumference (the distance around) is 2 pi r. Area (the space inside) is pi r^2.
- Ace knows both formulas but grabs the wrong one: 2 pi (6) = 12 pi. That is a length, in plain units, the distance around the circle.
- Area needs square units, so it must multiply two lengths: pi x 6 x 6 = 36 pi, about 113 square feet.
- Unit check: r is in feet. 2 pi r is in feet (a length). pi r^2 is in square feet (an area).
- Another slip: squaring the diameter instead of the radius, pi x 12^2 = 144 pi, four times too big.
- The fix in one sentence: say what you are measuring, then check that the formula's units match before you plug in.

## Worked examples
### Worked example 1 (test level)
On screen:
A circular rug has a radius of 6 feet. How many square feet of floor does the rug cover?
A. 6 pi
B. 12 pi
C. 36 pi
D. 144 pi

Steps:
1. The question asks how much floor is covered: area, the space inside, in square feet.
2. The area formula multiplies two lengths: A = pi r^2.
3. Plug in r = 6: A = pi x 6^2 = 36 pi.
4. Check: 36 pi is about 113 square feet. A square 12 feet on a side (just big enough to hold the rug) has area 144, so 113 is a sensible fit.

Answer: C (36 pi).

Why the wrong choices are wrong:
- A. 6 pi: pi r, which is half the circumference.
- B. 12 pi: 2 pi r, the circumference (a length), not the area.
- D. 144 pi: squares the diameter, 12, instead of the radius.

## Traps to call out
- `formula_error` at 0:12 and 0:45: Ace uses the circumference formula for area (choice B); choice D squares the diameter.
- `forgot_double` at 1:00: choice A, pi r, drops the 2 from the circumference formula.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. A round rug seen from above, its center marked and a radius drawn and labeled 6 ft.
- 0:12 Ace writes "2 pi r = 2 pi (6) = 12 pi" on a whiteboard and taps B confidently.
- 0:25 A string wraps around the edge of the circle and is laid out straight, labeled "12 pi ft: around". The inside of the circle stays empty. Red flash. Ace's smile drops.
- 0:45 Two cards side by side: "around: 2 pi r (ft)" and "inside: pi r^2 (square ft)". The inside of the circle fills with a grid of small squares.
- 1:00 Correct solve, "pi x 6^2 = 36 pi (about 113)", C highlighted, green check. A 12 by 12 square drawn around the circle for the size check.
- 1:30 Fix card: "What am I measuring? Check the units, then plug in."

## Desmos segment
None.

## Practice prompt
A circle has a circumference of 18 pi inches. What is its area, in square inches?

Answer: 81 pi. Circumference is 2 pi r, so 2 pi r = 18 pi gives r = 9. Area is pi r^2 = pi x 81 = 81 pi. Using the circumference formula again, or squaring 18, are the almost-right slips: 18 pi is a length, and pi x 18^2 = 324 pi squares the diameter.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
