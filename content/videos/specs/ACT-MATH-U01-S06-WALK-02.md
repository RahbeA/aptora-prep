---
video_id: ACT-MATH-U01-S06-WALK-02
title: Matrices: worked problem 2
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the value of an unknown entry that makes a 2 x 2 matrix have no inverse, by setting its determinant equal to 0.

## Concepts
- The determinant of [a b; c d] is ad - bc.
- A matrix has no inverse exactly when its determinant is 0.
- Write the determinant with the unknown in it, set it equal to 0, and solve.
- Check by putting the value back and computing the determinant again.

## Prerequisites
ACT-MATH-U01-S06-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: find the determinant with ad - bc: 4(x + 2) - 6(3).
- 0:45 Step 2: "no inverse" means set it to 0.
- 1:00 Step 3: solve, x = 2.5.
- 1:20 Step 4: check, the determinant is 18 - 18 = 0.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Notation: [x+2 6; 3 4] means row 1 is x + 2 and 6, row 2 is 3 and 4. So a = x + 2, b = 6, c = 3, d = 4.
- The determinant is the main diagonal product minus the other diagonal product: ad - bc = (x + 2)(4) - (6)(3).
- The inverse of a 2 x 2 matrix involves dividing by its determinant, so when the determinant is 0 there is no inverse. "No inverse" is the cue to set the determinant equal to 0.
- Distribute the 4 to both terms: 4(x + 2) = 4x + 8. Then 4x + 8 - 18 = 4x - 10.
- Solve 4x - 10 = 0: 4x = 10, x = 10/4 = 2.5.
- Check: x = 2.5 makes the matrix [4.5 6; 3 4]. ad = 4.5 x 4 = 18 and bc = 6 x 3 = 18, so the determinant is 18 - 18 = 0.
- On the ACT: 4 choices per Math question. Plugging each choice back into ad - bc also works, since only one choice should give 0.

## Worked examples
### The problem
On screen: The matrix [x+2 6; 3 4] has no inverse. What is the value of x?
A. -6.5
B. 2.5
C. 4
D. 6
- Determinant: ad - bc = 4(x + 2) - 6(3) = 4x + 8 - 18 = 4x - 10.
- No inverse: 4x - 10 = 0.
- Solve: 4x = 10, so x = 2.5.
- Check: [4.5 6; 3 4] has determinant 4.5(4) - 6(3) = 18 - 18 = 0.
- Answer: B (2.5).
- A: adds the diagonal products, ad + bc: 4x + 8 + 18 = 0 gives x = -6.5. C: distributes the 4 only to x, 4x + 2 - 18 = 0, so x = 4. D: pairs the wrong entries, 3(x + 2) - 6(4) = 0, so x = 6.

## Traps to call out
- `sign_error` at 1:40: choice A uses ad + bc instead of ad - bc.
- `distribution_error` at 0:15 and 1:40: choice C multiplies only the x by 4, not the 2.
- `formula_error` at 1:40: choice D uses the wrong entries in the determinant formula ad - bc.

## Visuals
- 0:00 Blueprint grid background. Problem card with the matrix drawn as a grid and all four choices.
- 0:15 Diagonal arrows: blue from x + 2 to 4, orange from 6 to 3. "ad - bc = 4(x + 2) - 6(3)".
- 0:45 Callout: "no inverse means det = 0". The expression gets "= 0".
- 1:00 Lines: "4x + 8 - 18 = 0", "4x = 10", "x = 2.5". Choice B highlighted.
- 1:20 The grid refills with 4.5 in the top-left; "18 - 18 = 0" with a green check. Ace gives one firm nod, nonverbal.
- 1:40 Red labels: A "ad + bc", C "distribute to both terms", D "wrong diagonals".
- 2:30 Card: "On the ACT: 4 choices. You can plug each choice into ad - bc."
- 2:45 Recap: "ad - bc, set to 0, solve, check." Practice prompt card.

## Desmos segment
None.

## Practice prompt
The matrix [k 9; 4 k] has no inverse, and k is positive. What is k?
Answer: 6. Determinant: k(k) - 9(4) = k^2 - 36. Set it to 0: k^2 = 36, so k = 6 or k = -6. The positive value is 6. Check: 6(6) - 9(4) = 36 - 36 = 0.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
