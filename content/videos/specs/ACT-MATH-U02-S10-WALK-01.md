---
video_id: ACT-MATH-U02-S10-WALK-01
title: The binomial theorem: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S10]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the coefficient of a term with two variables, such as x^2 y^3 in (2x - y)^5, by finding k, writing the general term, raising every part to its power and tracking the sign.

## Concepts
- Find k from the power you want: k is the power of the second part of the binomial.
- Write the term as C(n, k) a^(n - k) b^k, with a and b in parentheses.
- Raise every number to its power, including the coefficient 2 in 2x.
- A negative second part, -y, gives a negative term when its power is odd.

## Prerequisites
ACT-MATH-U02-S10-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: name a, b and n, and find k from y^3.
- 0:40 Step 2: write the term C(5, 3)(2x)^2(-y)^3.
- 1:05 Step 3: raise every part: 10(4)(-1).
- 1:30 Step 4: the sign, and a quick check.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Write the binomial as (a + b)^n with a = 2x, b = -y and n = 5. Putting the minus sign inside b is what keeps the sign right later.
- Step 1: the term has y^3, so b = -y is used 3 times: k = 3. Then a = 2x is used 5 - 3 = 2 times. Check: 2 + 3 = 5.
- Step 2: the term is C(5, 3)(2x)^2(-y)^3.
- Step 3: C(5, 3) = 10. (2x)^2 = 4x^2, because the 2 gets squared too. (-y)^3 = -y^3, because an odd power of a negative is negative.
- Multiply the numbers: 10 times 4 times (-1) = -40. The term is -40x^2 y^3, and the coefficient is -40.
- Quick check on the sign: in (2x - y)^5 the signs alternate by the power of y: y^0 positive, y^1 negative, y^2 positive, y^3 negative. So the y^3 term must be negative.
- On the ACT: 4 choices, and a calculator is allowed on Math. Online testers can check 10 times 4 times (-1) in the built-in Desmos with nCr.

## Worked examples
### The problem
On screen: What is the coefficient of x^2 y^3 in the expansion of (2x - y)^5?
A. 40
B. -20
C. -80
D. -40
- a = 2x, b = -y, n = 5. The power of y is 3, so k = 3, and 2x gets power 2.
- Term: C(5, 3)(2x)^2(-y)^3 = 10(4x^2)(-y^3) = -40x^2 y^3.
- Answer: D (-40).
- A: 40 drops the sign; (-y)^3 is negative. B: -20 is 10(2)(-1), multiplying by 2 instead of 2^2. C: -80 is 10(2^3)(-1), cubing the 2 as if 2x had the power 3.

## Traps to call out
- `binomial_power_dropped` at 1:05 and 1:50: choice B uses 2 where (2x)^2 needs 4.
- `sign_error` at 1:30 and 1:50: choice A drops the negative sign of (-y)^3. Ace picks A.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Labels: "a = 2x", "b = -y", "n = 5". A tile reading "y^3" points to "k = 3", and "5 - 3 = 2" points to the power of 2x.
- 0:40 Term card: "C(5, 3)(2x)^2(-y)^3" with each factor in its own colored box.
- 1:05 The boxes evaluate one by one: "10", "4x^2" (with the 2 squared flashing), "-y^3".
- 1:30 Ace had circled A (40) and is smiling. A sign row appears above the expansion: "+, -, +, -, +, -" for y^0 to y^5, with the y^3 slot glowing "-". Ace's smile drops and he moves his circle to D.
- 1:50 Red one-line labels: A "sign dropped", B "2 not squared", C "2 cubed instead of squared".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "k from the power of b. C(n, k) a^(n - k) b^k. Every number gets its power. Odd power of a negative: negative." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Type `nCr(5,3)*2^2*(-1)^3`: Desmos shows = -40.

## Practice prompt
What is the coefficient of x^3 in the expansion of (1 + 2x)^6? (Enter your answer.)
Answer: 160. Here a = 1, b = 2x and n = 6. The x^3 term has k = 3: C(6, 3)(1)^3(2x)^3 = 20(8x^3) = 160x^3. A common slip is 20(2) = 40, which forgets to cube the 2.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
