---
video_id: ACT-MATH-U01-S02-TRAP-01
title: Trap: A small slip at the last step
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S02, ACT-MATH-U00-S07]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student protects a correct setup from a last-step calculation slip by checking the arithmetic backward or with the calculator.

## Concepts
A correct setup can still end in a wrong answer if one multiplication or subtraction slips.
Wrong choices are often exactly what a common slip produces, so a slipped answer is usually sitting in the choices.
Check the last step a different way: work backward from the answer, or break the multiplication apart.
On the ACT a calculator is allowed on Math, so the final arithmetic can be checked in seconds.

## Prerequisites
ACT-MATH-U01-S02-EXP-01, ACT-MATH-U00-S07-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace sets it up right, 17 x 24 - 39, then rushes the multiplication and picks A
- 0:25 Reveal: work backward from 359 and it does not fit 17 full rows
- 0:45 Why: 17 x 4 was written as 58, not 68
- 1:00 The fix, worked in full: break it apart, then check backward or on the calculator
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- Ace reads the problem well. Seats in all: 17 rows x 24 seats. Filled seats: all seats minus 39 empty ones. The setup 17 x 24 - 39 is right.
- Then he multiplies in his head: 17 x 20 = 340, and 17 x 4... he writes 58. 340 + 58 = 398, and 398 - 39 = 359. Choice A is waiting for him.
- Check backward: if 359 seats are filled and 39 are empty, there are 359 + 39 = 398 seats. But 398 / 24 is about 16.6, not a whole number of rows. Something slipped.
- The slip: 17 x 4 is 68, not 58. So 17 x 24 = 340 + 68 = 408, and 408 - 39 = 369.
- A second way to get 17 x 24: 17 x 25 = 425, minus one 17 gives 408. Two different routes landing on the same number is a strong check.
- A calculator is allowed on ACT Math, and online testers have Desmos built in. When the setup is done, typing the final line costs a few seconds and catches slips like this one.
- Last-digit checks don't help here: 359, 369 and 379 all end in 9. That is exactly why these choices were built.
- The fix in one sentence: once the setup is right, check the last calculation a second way before you pick.

## Worked examples
### Worked example 1 (test level)
On screen: A theater has 17 rows of seats with 24 seats in each row. At one show, 39 seats were empty and every other seat was filled. How many seats were filled?
A. 359
B. 369
C. 379
D. 447

Steps:
1. Total seats: 17 x 24.
2. Break it apart: 17 x 20 = 340 and 17 x 4 = 68, so 17 x 24 = 408.
3. Filled seats: 408 - 39 = 369.
4. Check backward: 369 + 39 = 408, and 408 / 24 = 17 rows exactly.
5. Check another route: 17 x 25 - 17 = 425 - 17 = 408.

Answer: B (369).

Why the wrong choices are wrong:
- A. 359: 17 x 4 slipped to 58, so the total came out 398 instead of 408. Ace's pick.
- C. 379: the total is right, but 408 - 39 slipped to 379 (subtracting 29 instead of 39).
- D. 447: adds the 39 empty seats instead of subtracting them, 408 + 39.

## Traps to call out
- `arithmetic_error` at 0:12 and 0:45: Ace sets up 17 x 24 - 39 correctly and then writes 17 x 4 as 58 (choice A); choice C is a slip in the subtraction.
- `wrong_operation` at 1:00: choice D adds the empty seats.

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D, a small sketch of rows of seats, and a 5 second countdown ring.
- 0:12 Ace at a whiteboard writes "17 x 24 - 39" with a green check (the setup is right), then "340 + 58 = 398", "398 - 39 = 359", and taps A confidently.
- 0:25 Check panel: "359 + 39 = 398" and "398 / 24 = 16.58...", with a red "not a whole row" stamp. Ace's smile drops.
- 0:45 Ace's line "17 x 4 = 58" zooms in; the 58 flashes red and turns into 68.
- 1:00 Correct solve: "17 x 24 = 340 + 68 = 408", "408 - 39 = 369", B boxed. Side panel: a calculator or Desmos screen showing "17*24-39 = 369" and "17 x 25 - 17 = 408".
- 1:35 Fix card: "Setup right? Check the last step a second way." Then the practice prompt card.

## Desmos segment
- Type `17*24-39`: Desmos shows = 369.
- Type `369+39`: Desmos shows = 408, and `408/24` shows = 17, the backward check.

## Practice prompt
A school buys 28 packs of markers. Each pack costs $6.75. What is the total cost?
A. $168.00
B. $179.00
C. $186.00
D. $189.00

Answer: D ($189.00). 28 x 6 = 168 and 28 x 0.75 = 21, so 28 x 6.75 = 168 + 21 = 189. Check another way: 28 x 7 = 196, minus 28 x 0.25 = 7, gives 189. A leaves out the 75 cents per pack. B slips 28 x 6 to 158. C slips 28 x 0.75 to 18. B and C are last-step slips with a correct setup.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
