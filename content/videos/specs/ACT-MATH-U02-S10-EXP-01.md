---
video_id: ACT-MATH-U02-S10-EXP-01
title: The binomial theorem
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S10]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find any single term or coefficient of (a + b)^n with C(n, k) a^(n - k) b^k, raising every number in the term to its power and keeping track of signs.

## Concepts
- (a + b)^n is n copies of (a + b) multiplied together. Each term of the expansion comes from choosing a or b from every copy.
- The coefficient C(n, k) counts the ways to choose which k copies give b. C(n, k) = n! / (k!(n - k)!).
- The general term is C(n, k) a^(n - k) b^k. In every term the powers of a and b add up to n.
- Raise every number in the term to its power: in (3x - 2)^4, the 3 and the -2 get powers, not just x.
- A minus sign inside, as in (a - b)^n, makes the terms with odd powers of b negative.
- The expansion has n + 1 terms, for k = 0 to n.
- Pascal's triangle lists the values C(n, 0) to C(n, n) in row n. Row 4 is 1, 4, 6, 4, 1; row 5 is 1, 5, 10, 10, 5, 1.

## Prerequisites
BOTH-MATH-U04-S02 (multiplying polynomials). Video: BOTH-MATH-U04-S02-EXP-01. ACT-MATH-U05-S02 (permutations and combinations). Video: ACT-MATH-U05-S02-EXP-01.

## Outline
- 0:00 Hook: "(x + 2)^5. What is the coefficient of x^3?" Ace writes 10 and stops.
- 0:20 Why the binomial coefficients appear: choosing from n copies.
- 1:00 The general term and Pascal's triangle.
- 1:40 Worked example 1 (easy): the hook question.
- 2:30 Raise every number; signs from a minus sign inside.
- 3:00 Worked example 2 (test level): the x term of (3x - 2)^4.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- (x + 2)^5 means five copies of the binomial x + 2, all multiplied together. To multiply it out, you pick either x or 2 from each of the 5 copies and multiply your picks. A term with x^3 comes from picking x from 3 copies and 2 from the other 2 copies.
- How many ways are there to choose which 2 copies give the 2? C(5, 2) = 5! / (2! 3!) = 10. Each way gives x^3 times 2^2, so the x^3 term is 10(4)x^3 = 40x^3.
- General term: C(n, k) a^(n - k) b^k, where k is the power of the second part b. The two powers always add to n.
- Find k from the power you want. If you want x^3 in (x + 2)^5, the 2 must have power 5 - 3 = 2.
- C(n, k) is the same as C(n, n - k), so C(5, 2) = C(5, 3) = 10. That is why Pascal's rows read the same both ways.
- The most common slip is to multiply C(n, k) by the bare number, as in 10(2) = 20, instead of 10(2^2). Every number in the term gets its power, including a coefficient stuck to x: (3x)^1 = 3x, (3x)^2 = 9x^2.
- With a minus sign, write the second part as a negative number in parentheses: (3x - 2)^4 = (3x + (-2))^4. An odd power of -2 is negative; an even power is positive.
- There are n + 1 terms, because k can be 0, 1, 2, ..., n.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Many calculators compute C(n, k) directly; online testers can use nCr in the built-in Desmos.

## Worked examples
### Worked example 1 (easy)
On screen: What is the coefficient of x^3 in the expansion of (x + 2)^5?
A. 10
B. 40
C. 20
D. 80
- n = 5. x^3 means x has power 3, so the 2 has power 5 - 3 = 2. k = 2.
- Term: C(5, 2) x^3 (2)^2 = 10(4)x^3 = 40x^3.
- Answer: B (40).
- A: 10 is only C(5, 2); the 2^2 was left out. C: 20 is 10(2), multiplying by 2 instead of 2^2. D: 80 is 10(2^3), giving the 2 the power 3, the same power as x.

### Worked example 2 (test level)
On screen: What is the coefficient of x in the expansion of (3x - 2)^4?
A. 96
B. -24
C. -96
D. -32
- Rewrite as (3x + (-2))^4. n = 4.
- The x term needs (3x)^1, so (-2) has power 4 - 1 = 3. k = 3.
- Term: C(4, 3) (3x)^1 (-2)^3 = 4(3x)(-8) = -96x.
- Answer: C (-96).
- A: 96 drops the negative sign; (-2)^3 = -8 is negative. B: -24 is 4(3)(-2), leaving the -2 without its power of 3. D: -32 is 4(-8), forgetting the 3 in 3x.

## Traps to call out
- `binomial_power_dropped` at 0:00 and 1:40: choice C in worked example 1 multiplies by 2 instead of 2^2; choice B in worked example 2 leaves -2 unpowered.
- `partial_step` at 0:00: Ace stops at C(5, 2) = 10 (choice A in worked example 1).
- `sign_error` at 3:00: choice A in worked example 2 drops the sign of (-2)^3.

## Visuals
- 0:00 Blueprint grid background. The hook question. Ace writes "C(5, 2) = 10" and taps it.
- 0:20 Five boxes in a row, each holding "(x + 2)". Three boxes light up "x" and two light up "2". Then the two glowing "2" boxes jump to other positions, one arrangement after another, with a counter reaching 10.
- 1:00 General term card: "C(n, k) a^(n - k) b^k" with "powers add to n" underneath. Pascal's triangle rows 0 to 5, with row 5 "1, 5, 10, 10, 5, 1" highlighted.
- 1:40 Worked example 1 card. "10(2^2) = 40" with the exponent 2 flashing yellow. B highlighted. Ace looks at his 10, then at the 2^2, and adds "(4)".
- 2:30 Card: "(3x)^2 = 9x^2, not 3x^2" and "(-2)^odd < 0, (-2)^even > 0".
- 3:00 Worked example 2 card. "(3x + (-2))^4", then "C(4, 3)(3x)^1(-2)^3", then "= 4(3)(-8) = -96". C highlighted. Red labels on A, B, D.
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Find k from the power. C(n, k) a^(n - k) b^k. Raise every number. Watch the minus sign." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Type `nCr(5,2)*2^2`: Desmos shows = 40.
- Type `nCr(4,3)*3*(-2)^3`: Desmos shows = -96.

## Practice prompt
What is the coefficient of x^4 in the expansion of (x - 3)^6?
A. -135
B. 45
C. 135
D. -45
Answer: C (135). x^4 means the -3 has power 6 - 4 = 2: C(6, 2) x^4 (-3)^2 = 15(9)x^4 = 135x^4. The power 2 is even, so the term is positive. A has the wrong sign. B and D multiply 15 by 3 or -3 without squaring.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
