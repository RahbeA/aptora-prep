---
video_id: ACT-MATH-U01-S05-WALK-01
title: Complex numbers: worked problem 1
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
The student can simplify an expression that multiplies two complex numbers and then adds a third, getting every product and every sign right.

## Concepts
- Multiply out every pair of terms: two terms times two terms makes four products.
- Replace i^2 with -1 right away, so the sign flip is not forgotten.
- Combine real parts with real parts and imaginary parts with imaginary parts.
- Match the form of the answer choices; the imaginary part can cancel to 0, leaving a real number.

## Prerequisites
ACT-MATH-U01-S05-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: multiply out every pair, four products.
- 0:45 Step 2: replace i^2 with -1 right away.
- 1:05 Step 3: combine, then add 4 - 5i.
- 1:30 Step 4: match the form: the answer is the real number 9.
- 1:50 Why each wrong choice is wrong.
- 2:35 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Do the multiplication first; order of operations puts it before the addition.
- Four products, one for each pair: 1 x 2 = 2, 1 x (-i) = -i, 3i x 2 = 6i, 3i x (-i) = -3i^2.
- Replace i^2 with -1 as soon as it appears: -3i^2 = -3(-1) = +3. Writing the +3 immediately keeps it from being lost.
- Combine the product: real parts 2 + 3 = 5, imaginary parts -i + 6i = 5i. So (1 + 3i)(2 - i) = 5 + 5i.
- Add 4 - 5i part by part: 5 + 4 = 9 and 5i - 5i = 0i. The result is 9.
- A complex number with imaginary part 0 is just a real number, so a choice with no i can be correct. Don't hunt for an i that isn't there.
- On the ACT: 4 choices per Math question. Glance at the choices before you finish: here three of the four have an i, and the right one doesn't.

## Worked examples
### The problem
On screen: Which of the following is equal to (1 + 3i)(2 - i) + (4 - 5i)? (Note: i squared is -1.)
A. 9
B. 3
C. 9 - 5i
D. 9 + 2i
- Four products: 2, -i, 6i and -3i^2.
- -3i^2 = -3(-1) = 3.
- Product: (2 + 3) + (-i + 6i) = 5 + 5i.
- Add 4 - 5i: (5 + 4) + (5i - 5i) = 9 + 0i = 9.
- Answer: A (9).
- B: treats i^2 as +1, so the product is 2 - 3 + 5i = -1 + 5i, and adding 4 - 5i gives 3. C: multiplies only first times first and last times last (2 and 3), skipping -i and 6i, so the product is 5 and the sum is 9 - 5i. D: drops the negative on 1 x (-i), so the product is 5 + 7i and the sum is 9 + 2i.

## Traps to call out
- `sign_error` at 0:45 and 1:50: choice B treats i^2 as +1; choice D loses the negative on -i.
- `dropped_term` at 1:50: choice C leaves out the two middle products.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 A 2 by 2 grid: rows 1 and 3i, columns 2 and -i. The cells fill one at a time: 2, -i, 6i, -3i^2.
- 0:45 The -3i^2 cell flips to +3 with a small "i squared is -1" tag.
- 1:05 Blue lane (real): 2, 3, then + 4. Orange lane (imaginary): -i, 6i, then - 5i. Totals: 9 and 0i.
- 1:30 The 0i fades away, leaving 9. Choice A highlighted. Ace looks for an i, shrugs, and taps A, nonverbal.
- 1:50 Red labels: B "i^2 is not +1", C "skipped the middle", D "lost a minus".
- 2:35 Card: "On the ACT: 4 choices. Check the form of the choices."
- 2:45 Recap: "Four products, swap i^2 for -1 at once, combine lanes, match the form." Practice prompt card.

## Desmos segment
None.

## Practice prompt
When (6 - i)(1 + 2i) is written in the form a + bi, where a and b are real numbers, what is the value of a?
Answer: 8. Four products: 6, 12i, -i and -2i^2. -2i^2 = +2. Real parts: 6 + 2 = 8; imaginary parts: 12i - i = 11i. So the product is 8 + 11i and a = 8. Treating i^2 as +1 would give 6 - 2 = 4.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
