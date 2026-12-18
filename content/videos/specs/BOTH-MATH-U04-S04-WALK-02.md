---
video_id: BOTH-MATH-U04-S04-WALK-02
title: Exponent rules: worked problem 2
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can simplify an expression with negative exponents and a negative outside power, tracking every sign.

## Concepts
A negative exponent means reciprocal: y^(-2) = 1 / y^2.
Power of a power still multiplies, and a negative times a negative is positive.
Combine same bases with the product rule, then rewrite any negative exponent as a fraction.

## Prerequisites
BOTH-MATH-U04-S04-EXP-01.

## Outline
- 0:00 The question on screen with its four choices
- 0:15 Plan: handle the outside power first, one variable at a time
- 0:35 x: (-2)(-2) = 4; y: (3)(-2) = -6
- 1:00 Multiply by x^5 y^4: x^9 and y^(-2)
- 1:20 Rewrite y^(-2) as 1 / y^2
- 1:35 Check with x = 2, y = 2
- 1:55 Why each wrong choice is tempting
- 2:35 Recap and practice prompt

## Script notes
- Negative exponent: x^(-n) is 1 / x^n. It does not make the number negative.
- (x^(-2) y^3)^(-2): every factor gets the outside exponent. x: (-2)(-2) = +4. y: (3)(-2) = -6. So x^4 y^(-6).
- Multiply by x^5 y^4: x^(4 + 5) = x^9, y^(-6 + 4) = y^(-2).
- x^9 y^(-2) = x^9 / y^2.
- Check with x = 2, y = 2: inside is (1/4)(8) = 2, and 2^(-2) = 1/4. Times 32 * 16 = 512 gives 128. And 2^9 / 2^2 = 512/4 = 128. Choice B gives 2/4 = 1/2, so the check tells them apart.

## Worked examples
### Worked example 1 (test level)
On screen:
For nonzero x and y, which expression is equivalent to (x^(-2) y^3)^(-2) * x^5 y^4 ?
A) x^9 y^10
B) x / y^2
C) x^9 / y^2
D) x y^5

Steps:
1. Apply the outside exponent to x: (x^(-2))^(-2) = x^4.
2. Apply it to y: (y^3)^(-2) = y^(-6).
3. Multiply x's: x^4 * x^5 = x^9.
4. Multiply y's: y^(-6) * y^4 = y^(-2).
5. Rewrite: x^9 y^(-2) = x^9 / y^2.
6. Check at x = 2, y = 2: both sides equal 128 (choice B would give 1/2).

Answer: C) x^9 / y^2.

Why the wrong choices are wrong:
- A) x^9 y^10: takes (3)(-2) as +6, so y^(6 + 4).
- B) x / y^2: takes (-2)(-2) as -4, so x^(-4 + 5) = x.
- D) x y^5: adds -2 to each exponent instead of multiplying (x^(-4), y^1).

## Traps to call out
- `exponent_rule` at 1:55: choice D adds the outside exponent instead of multiplying.
- `sign_error` at 1:55: choices A and B each flip one sign when multiplying exponents.

## Visuals
- 0:00 Expression card with choices A to D.
- 0:15 Outside exponent -2 drawn in orange; arrows to x^(-2) and to y^3.
- 0:35 Two small sign multiplications: (-)(-) = + for x, (+)(-) = - for y.
- 1:00 Columns for x and y; exponents add down each column.
- 1:20 y^(-2) slides below a fraction bar and becomes y^2. Answer boxed.
- 1:35 Check panel with x = 2, y = 2: 128 = 128, and choice B gives 1/2. Ace taps the check mark.
- 1:55 Tags on A, B and D.

## Desmos segment
None.

## Practice prompt
For m not 0, which expression is equivalent to (6m^5) / (2m^(-3)) ?
A) 3m^8
B) 3m^2
C) 4m^8
D) 3m^(-15)

Answer: A) 3m^8. Coefficients: 6 / 2 = 3. Exponents: m^(5 - (-3)) = m^8. B subtracts 3 instead of -3. C subtracts the coefficients. D multiplies the exponents.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
