---
video_id: BOTH-MATH-U04-S04-TRAP-01
title: Trap: Add or multiply the exponents?
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S04, BOTH-MATH-U04-S05]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student decides correctly whether to add or multiply exponents when a power of a power and a product appear in the same expression.

## Concepts
Raising a power to another power: multiply the two exponents, (x^a)^b = x^(ab).
A product of the same base adds the exponents: x^a * x^b = x^(a + b).
Do the power of a power first, then the product.
The same rules hold for fractional exponents, which is why the next skill (radicals) uses them too.

## Prerequisites
BOTH-MATH-U04-S04-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace adds every exponent, 2 + 5 + 3, and picks A
- 0:25 Reveal: x^10 is wrong; count the factors in (x^2)^5
- 0:50 Correct solve: (x^2)^5 = x^10, then x^10 * x^3 = x^13
- 1:15 The other planted choices
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- (x^2)^5 means five copies of x^2 multiplied together, and each copy holds two x's. That is ten x's, so x^10. Two times five, not two plus five.
- Ace wrote 2 + 5 = 7 and then 7 + 3 = 10, so x^10. He treated the power of a power like a product.
- Correct: (x^2)^5 = x^(2 * 5) = x^10. Then x^10 * x^3 = x^(10 + 3) = x^13.
- The same rule covers fractional exponents: (x^(1/2))^4 = x^2. This is why the trap also shows up with radicals.
- Fix in one sentence: parentheses with a power outside means multiply; two powers side by side means add.

## Worked examples
### Worked example 1 (test level)
On screen:
Which expression is equivalent to (x^2)^5 * x^3 ?
A) x^10
B) x^30
C) x^13
D) x^21

Steps:
1. Power of a power: (x^2)^5 = x^(2 * 5) = x^10.
2. Product of the same base: x^10 * x^3 = x^(10 + 3) = x^13.
3. Check with x = 2: (4)^5 * 8 = 1024 * 8 = 8192, and 2^13 = 8192.

Answer: C) x^13.

Why the wrong choices are wrong:
- A) x^10: adds every exponent, 2 + 5 + 3.
- B) x^30: multiplies every exponent, 2 * 5 * 3.
- D) x^21: adds 2 + 5 inside, then multiplies by 3.

## Traps to call out
- `exponent_rule` at 0:12 and 0:25: adding the exponents in a power of a power (choice A).
- `exponent_rule` at 1:15: multiplying exponents in a product (choices B and D).

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace's whiteboard: 2 + 5 + 3 = 10 written quickly; he taps A confidently.
- 0:25 Five x^2 tiles in a row, each with two x's; a counter ticks up to 10 x's. Then the x^3 tiles join and the counter goes to 13. Ace's eyebrows go up.
- 0:50 Two line solve with labels "power of a power: multiply" and "product: add". x^13 boxed in green.
- 1:15 Tags on B and D naming each slip.
- 1:35 Fix card: "Power outside parentheses: multiply. Side by side: add."

## Desmos segment
None.

## Practice prompt
For y not 0, which expression is equivalent to (3y^4)^2 / y^3 ?
A) 9y^3
B) 9y^5
C) 6y^5
D) 3y^5

Answer: B) 9y^5. (3y^4)^2 = 3^2 * y^(4 * 2) = 9y^8. Then 9y^8 / y^3 = 9y^(8 - 3) = 9y^5. A adds 4 + 2 before subtracting 3. C multiplies 3 by 2 instead of squaring it. D forgets to square the 3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
