---
video_id: BOTH-MATH-U10-S03-TRAP-01
title: Trap: Forgot to square
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S03, BOTH-MATH-U04-S02, BOTH-MATH-U10-S08]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student squares each side before adding or subtracting in the Pythagorean theorem, and checks the answer against the size of the hypotenuse.

## Concepts
The Pythagorean theorem adds the squares of the legs, not the legs themselves.
Find the hypotenuse (across from the right angle) before you start, so you know whether to add or subtract.
A leg is never longer than the hypotenuse, and the hypotenuse is longer than each leg.
Square first, add or subtract, and don't forget the square root at the end.

## Prerequisites
BOTH-MATH-U10-S03-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace adds 12 + 16 = 28, takes the square root and picks A
- 0:25 Reveal: 2 sqrt(7) is about 5.3, shorter than both legs, which is impossible for a hypotenuse
- 0:45 Why: the legs were added before they were squared
- 1:00 The fix, worked in full: square, add, root
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The hypotenuse is across from the right angle. Here the two given sides are the legs, so the hypotenuse is the one we want.
- Ace's version is sqrt(12 + 16) = sqrt(28) = 2 sqrt(7), about 5.3. The formula has squares on every side, and Ace skipped the squares on the legs.
- Size check: a hypotenuse must be longer than each leg. 5.3 is shorter than 12, so it cannot be right.
- Correct: 12^2 + 16^2 = 144 + 256 = 400, and sqrt(400) = 20. (This is the 3-4-5 triple times 4.)
- Two other slips to watch: stopping at 400 (forgot the root), and answering 28 (just adding the legs).
- The same rule shows up when expanding (a + b)^2 and when scaling areas: the square has to be applied, not skipped.
- The fix in one sentence: square each side first, then add or subtract, then take the square root.

## Worked examples
### Worked example 1 (test level)
On screen:
A right triangle has legs of length 12 and 16. What is the length of its hypotenuse?
A. 2 sqrt(7)
B. 20
C. 28
D. 400

Steps:
1. The missing side is across from the right angle: the hypotenuse. Add the squares of the legs.
2. Square: 12^2 = 144 and 16^2 = 256.
3. Add: 144 + 256 = 400.
4. Square root: sqrt(400) = 20.
5. Check: 20 is longer than 16 and shorter than 12 + 16 = 28. Also 12-16-20 is 3-4-5 times 4.

Answer: B (20).

Why the wrong choices are wrong:
- A. 2 sqrt(7): sqrt(12 + 16) = sqrt(28), adding the legs without squaring them. About 5.3, shorter than both legs.
- C. 28: 12 + 16, adding the legs with no squares or root at all.
- D. 400: the sum of the squares, before taking the square root.

## Traps to call out
- `forgot_square` at 0:12 and 0:45: Ace adds the legs before squaring (choice A).
- `forgot_root` at 1:00: choice D stops at 400.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. A right triangle with the right angle mark at the bottom left, the bottom leg labeled 12, the vertical leg labeled 16, the slanted side labeled "?".
- 0:12 Ace writes "12 + 16 = 28" then "sqrt(28) = 2 sqrt(7)" on a whiteboard and taps A confidently.
- 0:25 A segment of length about 5.3 is laid along the slanted side and covers less than half of it. Red "too short" flash. Ace's smile drops.
- 0:45 The formula a^2 + b^2 = c^2 with the little "2"s glowing. Ace's line is shown with the missing squares circled in red.
- 1:00 Squares drawn on each side: areas 144, 256 and 400. "144 + 256 = 400", "sqrt(400) = 20", B highlighted, green check.
- 1:30 Fix card: "Square, then add (or subtract), then root."

## Desmos segment
None.

## Practice prompt
A right triangle has a hypotenuse of length 26 and one leg of length 10. What is the length of the other leg?

Answer: 24. The hypotenuse is given, so subtract the squares: 26^2 - 10^2 = 676 - 100 = 576, and sqrt(576) = 24. Subtracting before squaring gives sqrt(26 - 10) = sqrt(16) = 4, which is the trap. Check: 10-24-26 is 5-12-13 times 2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
