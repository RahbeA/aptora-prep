---
video_id: ACT-MATH-U01-S05-EXP-01
title: Complex numbers
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can add, subtract, multiply and divide complex numbers in a + bi form and simplify any power of i.

## Concepts
- A complex number is a + bi, where a is the real part, b is the imaginary part, and i squared equals -1.
- Add and subtract part by part: real with real, imaginary with imaginary.
- Multiply like binomials (every term times every term), then replace i^2 with -1 and combine.
- Divide by multiplying the top and bottom by the conjugate of the bottom; the bottom becomes a real number.
- Powers of i cycle every 4: i, -1, -i, 1. For i^n, use the remainder when n is divided by 4.

## Prerequisites
BOTH-MATH-U04-S02-EXP-01.

## Outline
- 0:00 Hook: "i x i = ?" on screen. Ace writes +1. "Not even close."
- 0:20 What i is, and the form a + bi.
- 0:50 Adding and subtracting part by part.
- 1:15 Multiplying like binomials, then replacing i^2 with -1.
- 1:40 Worked example 1 (easy): a product.
- 2:30 Dividing with the conjugate.
- 3:00 Worked example 2 (test level): a quotient.
- 4:00 Powers of i cycle every 4.
- 4:30 Recap and practice prompt.

## Script notes
- i is a number defined so that i squared equals -1. No real number squares to a negative, so i is called imaginary. A complex number has a real part and an imaginary part: in 3 - 2i, the real part is 3 and the imaginary part is -2.
- Adding: (4 + 3i) + (1 - 5i) = (4 + 1) + (3 - 5)i = 5 - 2i. Subtracting: a minus sign in front of parentheses changes both parts.
- Multiplying: use the distributive property, every term in the first times every term in the second, exactly like (x + 2)(x - 3). Then replace every i^2 with -1. That flips the sign of that term and moves it into the real part.
- The conjugate of a + bi is a - bi: same real part, opposite imaginary part. (a + bi)(a - bi) = a^2 - b^2 i^2 = a^2 + b^2, a real number.
- Dividing: you can't leave i in a denominator. Multiply the top and the bottom by the conjugate of the bottom. The bottom becomes a^2 + b^2; then split the top into a real part and an imaginary part over it.
- Powers of i: i^1 is i, i^2 is -1, i^3 is i^2 times i, which is -i, and i^4 is i^2 times i^2, which is 1. Then it repeats. For i^n, divide n by 4 and use the remainder: remainder 1 gives i, 2 gives -1, 3 gives -i, 0 gives 1.
- On the ACT: 4 choices per Math question, and complex answers are usually listed in a + bi form, so finish by combining into that form.

## Worked examples
### Worked example 1 (easy)
On screen: Which of the following is equal to (3 - 2i)(2 + 5i)? (Note: i squared is -1.)
A. -4 + 11i
B. 16 + 11i
C. 16
D. 16 + 19i
- Every term times every term: 3(2) + 3(5i) + (-2i)(2) + (-2i)(5i) = 6 + 15i - 4i - 10i^2.
- Replace i^2 with -1: -10i^2 = -10(-1) = +10.
- Combine: real parts 6 + 10 = 16; imaginary parts 15i - 4i = 11i.
- Answer: B (16 + 11i).
- A: treats i^2 as +1, so -10i^2 becomes -10 and 6 - 10 = -4. C: multiplies only the first parts and the last parts, 6 + 10 = 16, skipping 15i and -4i. D: drops the negative on -4i, so the imaginary part is 15 + 4 = 19.

### Worked example 2 (test level)
On screen: Which of the following equals (5 + 5i) / (1 + 2i)? (Note: i squared is -1.)
A. -1 - i
B. 5 + (5/2)i
C. -5 + (5/3)i
D. 3 - i
- Multiply the top and bottom by the conjugate of the bottom, 1 - 2i.
- Top: (5 + 5i)(1 - 2i) = 5 - 10i + 5i - 10i^2 = 5 - 5i + 10 = 15 - 5i.
- Bottom: (1 + 2i)(1 - 2i) = 1^2 + 2^2 = 5.
- Divide each part: (15 - 5i) / 5 = 3 - i.
- Check: (3 - i)(1 + 2i) = 3 + 6i - i - 2i^2 = 3 + 5i + 2 = 5 + 5i.
- Answer: D (3 - i).
- A: treats -10i^2 in the top as -10, so the top is -5 - 5i. B: divides part by part, 5/1 and 5i/(2i), which is not how division works. C: gets the bottom as 1 - 4 = -3 instead of 1 + 4 = 5.

## Traps to call out
- `sign_error` at 0:00 and 1:40: Ace's i x i = +1, and choice A in each example, treats i^2 as +1.
- `dropped_term` at 1:40: choice C in worked example 1 leaves out the two middle products.
- `i_power_cycle` at 4:00: using the wrong step of the cycle i, -1, -i, 1.

## Visuals
- 0:00 Blueprint grid background. "i x i = ?" on a card. Ace writes "+1" and gives a thumbs up; a red "-1" stamps over it. Ace blinks.
- 0:20 A complex number "3 - 2i" with labels "real part 3" and "imaginary part -2", and the rule "i squared is -1" boxed.
- 0:50 Two colored lanes: real parts in blue, imaginary parts in orange. (4 + 3i) + (1 - 5i) slides together lane by lane into 5 - 2i.
- 1:15 A 2 by 2 multiplication grid: rows 3 and -2i, columns 2 and 5i, filled with 6, 15i, -4i, -10i^2.
- 1:40 Worked example 1 card; the -10i^2 cell turns into +10 and slides to the blue lane; B highlighted.
- 2:30 Conjugate card: "a + bi  and  a - bi", "(a + bi)(a - bi) = a^2 + b^2".
- 3:00 Worked example 2 card; top and bottom each multiplied by (1 - 2i); "15 - 5i over 5" splits into "3" and "- i"; D highlighted.
- 4:00 A four-spoke wheel: i, -1, -i, 1, with an arrow going round. "i^n: remainder of n / 4".
- 4:30 Recap card: "i squared is -1. Part by part to add. Multiply every term. Conjugate to divide. Cycle of 4 for powers." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
Which of the following is equal to i^31?
A. -i
B. i
C. -1
D. 1

Answer: A (-i). 31 divided by 4 is 7 with remainder 3, so i^31 = (i^4)^7 x i^3 = 1 x i^3 = -i. B, C and D are i^1, i^2 and i^4, the other places in the cycle, from using the wrong remainder.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
