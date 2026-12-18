---
video_id: ACT-MATH-U02-S01-EXP-01
title: Domain and range
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a function's domain by ruling out zero denominators and negative square roots, and can read a parabola's range from its vertex.

## Concepts
- Domain: the x-values that work, meaning every input for which the function gives a real output.
- Polynomials take every real number; restrictions come from fractions and even roots.
- A denominator can never be 0: set the bottom equal to 0, solve, and remove those x-values.
- A square root needs a nonnegative inside: set the inside >= 0 and solve. Zero is allowed under a root.
- A square root in a denominator needs both rules at once, so its inside must be strictly greater than 0.
- Range: the y-values that come out of the function.
- In vertex form (a number a times the square of x minus h, plus k), the vertex is (h, k). If a > 0 the parabola opens up and the range is y >= k; if a < 0 it opens down and the range is y <= k.

## Prerequisites
BOTH-MATH-U06-S01 (function notation), video BOTH-MATH-U06-S01-EXP-01. BOTH-MATH-U05-S01 (factoring quadratics), soft prerequisite.

## Outline
- 0:00 Hook: worked example 1 on screen. Ace points at the 3 in the numerator and reaches for choice A.
- 0:20 Domain means "which x-values work"; the two things that break a function on the ACT: a zero denominator and a negative square root.
- 1:00 Worked example 1 (easy): a fraction whose bottom factors.
- 2:00 Square roots: inside >= 0, and why zero is fine. A root on the bottom needs > 0.
- 2:40 Range means "which y-values come out"; the vertex sets the limit for a parabola.
- 3:10 Worked example 2 (test level): range from vertex form, written in a shuffled order.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- The domain of a function is the set of x-values you are allowed to put in. The range is the set of y-values the function actually produces.
- Most functions on the ACT take every real number. Look for two things that break a function: dividing by zero and taking the square root of a negative number.
- Fractions: only the bottom matters for the domain. The top can be 0; that just makes the whole fraction 0. Set the denominator equal to 0, solve, and those x-values are left out.
- Square roots: the inside must be 0 or more. sqrt(0) = 0 is perfectly fine, so the boundary value is included. Write inside >= 0 and solve it like any inequality.
- If the root sits in a denominator, the inside can't be 0 either (that would divide by 0), so the condition becomes inside > 0.
- Range of a parabola: rewrite or read it in vertex form: a times a squared part, plus k. The squared part is never negative. If a is positive, a times the squared part is at least 0, so y is at least k. If a is negative, a times the squared part is at most 0, so y is at most k.
- The vertex's x-value, h, has nothing to do with the range. Range is about y.
- On the ACT: 4 answer choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Graphing the function and looking for gaps and the highest or lowest point is a good check, covered in the Desmos video for this skill.

## Worked examples
### Worked example 1 (easy)
On screen: What is the domain of g(x) = (x - 3)/(x^2 - 2x - 35)?
A. all real numbers except 3
B. all real numbers except -7 and 5
C. all real numbers except 7 and -5
D. x > 7
- Only the bottom can break the function. Set it equal to 0: x^2 - 2x - 35 = 0.
- Factor: (x - 7)(x + 5) = 0, so x = 7 or x = -5.
- Check: 7^2 - 2(7) - 35 = 49 - 14 - 35 = 0, and (-5)^2 - 2(-5) - 35 = 25 + 10 - 35 = 0.
- There is no root, so nothing else is restricted.
- Answer: C (all real numbers except 7 and -5).
- A: 3 makes the top 0, and g(3) = 0/(9 - 6 - 35) = 0/(-32) = 0, which is allowed. B: the signs are flipped; x = -7 gives 49 + 14 - 35 = 28, not 0. D: treats the expression like a square root and keeps only values to one side, but x = 0 works fine: g(0) = -3/(-35) = 3/35.

### Worked example 2 (test level)
On screen: What is the range of the function f(x) = 4 - 2(x + 3)^2?
A. y <= 4
B. y >= 4
C. y <= -3
D. all real numbers
- Reorder into vertex form: f(x) = -2(x + 3)^2 + 4, so a = -2, h = -3, k = 4. The vertex is (-3, 4).
- a is negative, so the parabola opens down and the vertex is the highest point.
- -2(x + 3)^2 is never more than 0, so f(x) is never more than 4. Every value at or below 4 is reached.
- Check: f(-3) = 4 - 0 = 4, and f(-2) = 4 - 2 = 2, which is lower.
- Answer: A (y <= 4).
- B: has the parabola opening up; the -2 in front makes it open down. C: uses the vertex's x-coordinate, -3, which is a domain idea, not a range value. D: a parabola always has a highest or lowest point, so its range is never all real numbers.

## Traps to call out
- `domain_error` at 0:00 and 1:00: choice A in worked example 1 rules out the zero of the numerator; choice D treats a fraction like a root.
- `sign_error` at 1:00: choice B in worked example 1 flips the signs of the zeros.
- `wrong_inequality` at 3:10: choice B in worked example 2 points the inequality the wrong way.
- `domain_range_swap` at 3:10: choice C in worked example 2 gives an x-value as the range.

## Visuals
- 0:00 Blueprint grid background. Worked example 1 card with choices A to D. Ace taps the "x - 3" on top and drifts toward A, nonverbal.
- 0:20 Two "broken machine" icons: a fraction with a red 0 in the bottom, and a root symbol with a red negative number inside. Labels: "bottom != 0" and "inside >= 0".
- 1:00 The denominator factored: "(x - 7)(x + 5) = 0". The number line with open circles at -5 and 7. Small check line: "g(3) = 0/(-32) = 0 (allowed)".
- 2:00 Text card: "sqrt(0) = 0 is fine: use >=". Then "root on the bottom: inside > 0".
- 2:40 Graph of y = -2(x + 3)^2 + 4, x from -7 to 1, y from -6 to 6, vertex (-3, 4) marked with a dot, a horizontal dashed line at y = 4 and the region below it shaded, labeled "range: y <= 4".
- 3:10 Worked example 2 card, then "4 - 2(x + 3)^2 = -2(x + 3)^2 + 4" with a = -2, h = -3, k = 4 circled. The -3 is crossed out with the label "x, not y".
- 4:10 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online; paper testers bring a permitted calculator."
- 4:30 Recap card: "Domain: bottom != 0, root inside >= 0. Range: vertex y, up or down." Practice prompt card.

## Desmos segment
None. (The skill's Desmos video, ACT-MATH-U02-S01-DESMOS-01, covers reading domain and range off a graph.)

## Practice prompt
What is the domain of h(x) = 7/sqrt(x - 2)?
A. x >= 2
B. x > 2
C. x != 2
D. all real numbers
Answer: B (x > 2). The root needs x - 2 >= 0, and because the root is in the denominator it can't equal 0, so x - 2 > 0 and x > 2. A allows x = 2, which gives 7/0. C forgets the root: x = 0 would mean sqrt(-2). D ignores both restrictions.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
