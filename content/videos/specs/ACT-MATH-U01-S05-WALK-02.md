---
video_id: ACT-MATH-U01-S05-WALK-02
title: Complex numbers: worked problem 2
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can divide by a complex number by multiplying the top and bottom by the conjugate, then write the result as a real part plus an imaginary part.

## Concepts
- A complex number in the denominator is the cue to use the conjugate.
- Multiply the top and the bottom by the conjugate of the bottom (a + bi becomes a - bi).
- The bottom becomes a^2 + b^2, a positive real number.
- Split the top over that number into a real part and an imaginary part.

## Prerequisites
ACT-MATH-U01-S05-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: spot the complex number in the denominator, 3 + 4i.
- 0:30 Step 2: multiply top and bottom by the conjugate, 3 - 4i.
- 1:00 Step 3: the bottom becomes 3^2 + 4^2 = 25.
- 1:15 Step 4: split into a real part and an imaginary part: 2/5 - (11/5)i.
- 1:40 Check by multiplying back.
- 2:00 Why each wrong choice is wrong.
- 2:35 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- A fraction with i in the bottom isn't in a + bi form yet. The conjugate of the bottom gets rid of the i, because (a + bi)(a - bi) = a^2 + b^2.
- Multiplying the top and the bottom by the same thing is multiplying by 1, so the value doesn't change.
- Top: (10 - 5i)(3 - 4i). Four products: 30, -40i, -15i, and (-5i)(-4i) = 20i^2 = -20. Combine: 30 - 20 = 10 and -40i - 15i = -55i. Top = 10 - 55i.
- Bottom: (3 + 4i)(3 - 4i) = 9 - 12i + 12i - 16i^2 = 9 + 16 = 25. The shortcut a^2 + b^2 gives the same 25. It is always a plus, never 9 - 16.
- Split: (10 - 55i) / 25 = 10/25 - (55/25)i = 2/5 - (11/5)i.
- Check: (2/5 - (11/5)i)(3 + 4i) = 6/5 + (8/5)i - (33/5)i - (44/5)i^2 = 6/5 + 44/5 - (25/5)i = 10 - 5i. That's the original top.
- On the ACT: 4 choices per Math question. The choices here are built from the three common slips: the wrong sign in the bottom, i^2 left as +1, and dividing part by part.

## Worked examples
### The problem
On screen: Which of the following is equal to (10 - 5i) / (3 + 4i)? (Note: i squared is -1.)
A. 2/5 - (11/5)i
B. -10/7 + (55/7)i
C. 2 - (11/5)i
D. 10/3 - (5/4)i
- Conjugate of the bottom: 3 - 4i.
- Top: (10 - 5i)(3 - 4i) = 30 - 40i - 15i + 20i^2 = 30 - 55i - 20 = 10 - 55i.
- Bottom: (3 + 4i)(3 - 4i) = 3^2 + 4^2 = 25.
- Split: 10/25 - (55/25)i = 2/5 - (11/5)i.
- Check: (2/5 - (11/5)i)(3 + 4i) = 10 - 5i.
- Answer: A (2/5 - (11/5)i).
- B: uses 9 - 16 = -7 for the bottom instead of 9 + 16 = 25. C: treats 20i^2 as +20, so the top is 50 - 55i and the real part is 50/25 = 2. D: divides part by part, real by real (10/3) and the i-coefficient by the i-coefficient (-5/4), keeping the i to get 10/3 - (5/4)i. Division by a sum doesn't split like that.

## Traps to call out
- `sign_error` at 1:00 and 2:00: choice B gets the bottom as 9 - 16; choice C treats i^2 as +1.
- `wrong_operation` at 2:00: choice D divides the real parts and the imaginary parts separately.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 The denominator 3 + 4i pulses orange with a tag "i in the bottom".
- 0:30 "x (3 - 4i) / (3 - 4i)" slides in next to the fraction, with a small "= 1" note.
- 1:00 Bottom: "3^2 + 4^2 = 25" with a green box. A crossed-out "9 - 16" fades beside it.
- 1:15 "(10 - 55i) / 25" splits into "10/25 = 2/5" and "-55/25 i = -(11/5)i". Choice A highlighted.
- 1:40 Check line: "(2/5 - (11/5)i)(3 + 4i) = 10 - 5i" with a green check. Ace gives a small nod, nonverbal.
- 2:00 Red labels: B "bottom is a^2 + b^2", C "i squared is -1", D "can't split a divisor".
- 2:35 Card: "On the ACT: 4 choices."
- 2:45 Recap: "Conjugate on top and bottom, bottom = a^2 + b^2, split the top." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Write (4 + 2i) / (1 - i) in the form a + bi.
Answer: 1 + 3i. Multiply the top and bottom by the conjugate 1 + i. Top: (4 + 2i)(1 + i) = 4 + 4i + 2i + 2i^2 = 2 + 6i. Bottom: 1^2 + 1^2 = 2. Split: 2/2 + (6/2)i = 1 + 3i. Check: (1 + 3i)(1 - i) = 1 - i + 3i - 3i^2 = 4 + 2i.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
