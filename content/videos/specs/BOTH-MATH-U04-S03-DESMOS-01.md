---
video_id: BOTH-MATH-U04-S03-DESMOS-01
title: Factoring, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S03, BOTH-MATH-U00-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a factor of a quadratic in Desmos by graphing it, reading its zeros, and turning each zero into a linear factor.

## Concepts
A zero of a polynomial is an x value that makes it equal 0; on the graph it is an x-intercept.
Factor theorem link: if x = r is a zero, then (x - r) is a factor.
If a zero is a fraction p/q in lowest terms, then (qx - p) is a factor, because qx - p = 0 exactly when x = p/q.
Desmos shows zeros as decimals (1.333 for 4/3); convert repeating decimals to fractions before building the factor.
Confirm by graphing the factored form on top of the original.

## Prerequisites
BOTH-MATH-U00-S04 (video BOTH-MATH-U00-S04-DESMOS-01). BOTH-MATH-U04-S03 (video BOTH-MATH-U04-S03-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace tries product and sum with 6 times -12 = -72 and runs out of fingers
- 0:15 Idea: zeros on the graph become factors
- 0:30 Keystrokes: graph y = 6x^2 + x - 12
- 0:50 Click the curve: gray dots at (-1.5, 0) and (1.333, 0)
- 1:15 Turn zeros into factors: -1.5 = -3/2 gives 2x + 3; 1.333 = 4/3 gives 3x - 4
- 1:45 Confirm: graph (3x - 4)(2x + 3) on top
- 2:05 Why each wrong choice is wrong, and the by-hand check
- 2:35 Recap and practice prompt

## Script notes
- A zero is an input that makes the expression 0. In Desmos, click the graph and gray dots appear where it crosses the x-axis; click a dot to see its coordinates.
- If x = r makes the expression 0, then (x - r) is a factor. With fraction zeros, clear the fraction: x = 4/3 means 3x = 4, so 3x - 4 = 0, and 3x - 4 is the factor.
- Desmos rounds: 1.333 is 4/3 (one and one third). -1.5 is -3/2, so x = -3/2 means 2x + 3 = 0.
- Watch the sign: a positive zero gives a minus in the factor, a negative zero gives a plus.
- Watch which number goes where: 4/3 gives 3x - 4, not 4x - 3 (that one has zero 3/4 = 0.75).
- Final check: type the factored form as a second graph. If it lands exactly on the first curve, the factoring is right.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld, so know the by-hand method too.

## Worked examples
### Worked example 1 (test level)
On screen:
Which of the following is a factor of 6x^2 + x - 12?
A) 2x - 3
B) 3x - 4
C) 4x - 3
D) 3x + 4

Steps in Desmos:
1. Type y=6x^2+x-12. An upward parabola appears.
2. Click the curve. Gray dots appear at the x-intercepts: (-1.5, 0) and (1.333, 0).
3. Zero 1.333 is 4/3: 3x = 4, so 3x - 4 is a factor. Zero -1.5 is -3/2: 2x = -3, so 2x + 3 is a factor.
4. Only 3x - 4 is among the choices.
5. Confirm: type y=(3x-4)(2x+3). It draws exactly on top of the first curve.

Answer: B) 3x - 4.

By-hand check: a times c = 6 times -12 = -72; numbers with product -72 and sum 1 are 9 and -8. Split: 6x^2 + 9x - 8x - 12 = 3x(2x + 3) - 4(2x + 3) = (3x - 4)(2x + 3).

Why the wrong choices are wrong:
- A) 2x - 3: its zero is 1.5; it comes from reading the zero -1.5 and dropping the sign.
- C) 4x - 3: its zero is 3/4 = 0.75; it flips the fraction 4/3.
- D) 3x + 4: its zero is -4/3; it uses the right numbers with the wrong sign.

## Traps to call out
- `sign_error` at 2:05: turning a zero of -1.5 into the factor 2x - 3 (choice A), or 4/3 into 3x + 4 (choice D).
- `wrong_feature` at 0:50: reading the y-intercept (0, -12) instead of the x-intercepts.

## Visuals
- 0:00 Question card. Ace writes "-72" and lists factor pairs on his fingers, runs out, and slides the calculator icon toward himself.
- 0:30 Desmos screen, keystrokes in a ticker at the bottom. Window x from -3 to 3, y from -15 to 10. Parabola in blue.
- 0:50 Gray dots at (-1.5, 0), (1.333, 0), the y-intercept (0, -12) and the minimum near (-0.083, -12.042). The two x-intercepts get green rings; the other two get gray "not a zero" tags.
- 1:15 Conversion panel: "1.333 = 4/3, so 3x - 4 = 0" and "-1.5 = -3/2, so 2x + 3 = 0".
- 1:45 Second curve in dashed green laid over the blue one; a small "same graph" stamp.
- 2:05 Red tags on A, C and D with each choice's zero written beside it (1.5, 0.75, -1.333).
- 2:35 Recap card: "Zero at p/q means factor qx - p. Confirm by overlay."

## Desmos segment
1. Line 1 type: `y=6x^2+x-12`. After typing the exponent 2, press the right arrow to leave the exponent before typing +x-12. Students see an upward parabola.
2. Set the window if needed: x from -3 to 3, y from -15 to 10 (or zoom until both x-axis crossings show).
3. Click the curve. Gray dots appear. Click the dots on the x-axis: one reads (-1.5, 0), the other (1.333, 0).
4. Convert: 1.333 is 4/3, so the factor is 3x - 4. -1.5 is -3/2, so the factor is 2x + 3.
5. Line 2 type: `y=(3x-4)(2x+3)`. It lies exactly on line 1, confirming 6x^2 + x - 12 = (3x - 4)(2x + 3).
6. Optional: line 3 type `y=(4x-3)(2x+3)` to show choice C's version does not overlap.

## Practice prompt
Which of the following is a factor of 4x^2 - 4x - 15?
A) 2x + 5
B) 2x - 3
C) 5x - 2
D) 2x + 3

Answer: D) 2x + 3. Graph y = 4x^2 - 4x - 15 and click the curve: zeros at (-1.5, 0) and (2.5, 0). -1.5 = -3/2 gives 2x + 3; 2.5 = 5/2 gives 2x - 5. Only 2x + 3 is listed. Check: (2x + 3)(2x - 5) = 4x^2 - 10x + 6x - 15 = 4x^2 - 4x - 15. A has zero -2.5 (sign flipped), B has zero 1.5 (sign flipped), C has zero 0.4 (fraction flipped).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
