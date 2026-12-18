---
video_id: ACT-MATH-U02-S03-WALK-01
title: Inverse functions: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the inverse of a function written as a fraction by swapping x and y and solving one step at a time, then check it with one number in both directions.

## Concepts
- Write y = f(x), then swap x and y.
- Clear the fraction first by multiplying both sides by its denominator.
- Undo the remaining steps one at a time, and divide every term when you divide.
- Check: pick a number a, find f(a) = b, then confirm f^-1(b) = a.

## Prerequisites
ACT-MATH-U02-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:10 Step 1: write y = (3x - 4)/5.
- 0:20 Step 2: swap x and y.
- 0:35 Step 3: solve for y. Multiply by 5, add 4, divide by 3.
- 1:10 Step 4: check with x = 3 in both directions.
- 1:30 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Write y = (3x - 4)/5. The function multiplies by 3, subtracts 4, then divides by 5.
- Swap the letters: x = (3y - 4)/5. Now y is the unknown.
- The fraction bar is the last thing done to y, so undo it first: multiply both sides by 5 to get 5x = 3y - 4.
- Add 4 to both sides: 5x + 4 = 3y.
- Divide both sides by 3. The whole left side gets divided, both the 5x and the 4: y = (5x + 4)/3.
- Check in both directions with one number. f(3) = (9 - 4)/5 = 5/5 = 1. Then f^-1(1) = (5 + 4)/3 = 9/3 = 3. It comes back to 3, so the inverse is right.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). The number check also eliminates wrong choices fast: put b = 1 into each and see which returns 3.

## Worked examples
### The problem
On screen: Let f(x) = (3x - 4)/5. Which expression gives f^-1(x)?
A. (5x - 4)/3
B. 5/(3x - 4)
C. 5x/3 + 4
D. (5x + 4)/3
- Write y = (3x - 4)/5 and swap: x = (3y - 4)/5.
- Multiply both sides by 5: 5x = 3y - 4.
- Add 4: 5x + 4 = 3y.
- Divide both sides by 3: y = (5x + 4)/3.
- Check: f(3) = 1, and (5(1) + 4)/3 = 3.
- Answer: D ((5x + 4)/3).
- A: subtracts 4 again instead of adding it. Check: (5 - 4)/3 = 1/3, not 3. B: is the reciprocal of f, 1/f(x). C: divides only the 5x by 3 and leaves the 4 undivided. Check: 5/3 + 4 = 17/3, not 3.

## Traps to call out
- `sign_error` at 1:30: choice A keeps the -4 instead of undoing it.
- `reciprocal_inverse` at 1:30: choice B flips f into 1/f.
- `partial_division` at 0:35 and 1:30: choice C divides only part of one side by 3.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:10 "y = (3x - 4)/5" with a step strip underneath: "x 3, then - 4, then / 5".
- 0:20 The x and y tiles trade places: "x = (3y - 4)/5".
- 0:35 Three solve lines, each with its operation in a side tag: "x 5", "+ 4", "/ 3". On the last line, a bracket covers all of "5x + 4" before dividing.
- 1:10 Round trip diagram: "3 -> f -> 1 -> f^-1 -> 3" with a green loop arrow. Choice D highlighted. Ace nods, nonverbal.
- 1:30 Red labels: A "subtracted again", B "1/f, not inverse", C "only 5x divided". Each shows its failed check value: 1/3 and 17/3.
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:45 Recap: "Swap. Undo the last step first. Divide everything. Check a round trip." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Let f(x) = (2x + 1)/x, where x is not 0. Which expression gives f^-1(x), for x not equal to 2?
A. 1/(x - 2)
B. x/(2x + 1)
C. (x - 1)/2
D. 1/(x + 2)
Answer: A (1/(x - 2)). Swap: x = (2y + 1)/y. Multiply by y: xy = 2y + 1. Collect the y terms: xy - 2y = 1, so y(x - 2) = 1 and y = 1/(x - 2). Check: f(1) = 3, and 1/(3 - 2) = 1. B is the reciprocal of f. C drops the y in the denominator and solves 2y + 1 = x. D flips the sign of the 2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
