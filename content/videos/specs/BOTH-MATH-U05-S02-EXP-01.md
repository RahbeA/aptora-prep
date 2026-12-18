---
video_id: BOTH-MATH-U05-S02-EXP-01
title: The quadratic formula and the discriminant
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve any quadratic equation with the quadratic formula, simplify the result, and use the discriminant to tell how many real solutions an equation has without solving it.

## Concepts
Standard form: ax^2 + bx + c = 0, with a not 0.
Quadratic formula: x = (-b plus or minus the square root of (b^2 - 4ac)) / (2a).
The discriminant is b^2 - 4ac, the part under the square root.
Discriminant positive: two real solutions. Zero: exactly one real solution. Negative: no real solutions.
Simplify radicals and divide every term of the numerator by the denominator.

## Prerequisites
BOTH-MATH-U05-S01 (video BOTH-MATH-U05-S01-EXP-01). Helpful: BOTH-MATH-U04-S05 (radicals).

## Outline
- 0:00 Hook: the test-level question with k on screen; Ace tries k = 1, 2, 3 by guessing and shrugs
- 0:20 When factoring fails: the quadratic formula, and reading a, b, c
- 0:50 Worked example 1 (easy): x^2 + 6x + 4 = 0
- 2:00 The discriminant: three cases with three parabolas
- 2:40 Worked example 2 (test level): exactly one real solution
- 3:50 Why each wrong choice is tempting
- 4:30 Recap and practice prompt

## Script notes
- Some quadratics do not factor nicely, like x^2 + 6x + 4 (no two whole numbers multiply to 4 and add to 6). The quadratic formula always works.
- First write the equation in standard form and read a, b and c with their signs. In x^2 + 6x + 4 = 0, a = 1, b = 6, c = 4.
- The formula: x equals negative b, plus or minus the square root of b squared minus 4ac, all over 2a. The fraction bar covers the whole top, so both -b and the square root get divided by 2a.
- Simplifying a radical means pulling out perfect square factors: the square root of 20 is the square root of 4 times 5, which is 2 times the square root of 5.
- The discriminant, b^2 - 4ac, is what sits under the square root. A positive number has two square roots (plus and minus), so two solutions. Zero gives one solution. A negative number has no real square root, so no real solutions.
- On the graph of y = ax^2 + bx + c, the number of real solutions is the number of times the parabola meets the x-axis: twice, once (touching at the vertex) or never.

## Worked examples
### Worked example 1 (easy)
On screen:
Which of the following gives the solutions to x^2 + 6x + 4 = 0?
A) x = -3 plus or minus the square root of 5
B) x = 3 plus or minus the square root of 5
C) x = -6 plus or minus the square root of 5
D) x = -3 plus or minus 2 times the square root of 5

Steps:
1. a = 1, b = 6, c = 4.
2. Discriminant: 6^2 - 4(1)(4) = 36 - 16 = 20.
3. x = (-6 plus or minus the square root of 20) / 2.
4. Square root of 20 = 2 times the square root of 5, so x = (-6 plus or minus 2 times the square root of 5) / 2.
5. Divide both terms by 2: x = -3 plus or minus the square root of 5.
6. Check with decimals: -3 + 2.236 = -0.764; (-0.764)^2 + 6(-0.764) + 4 is about 0.584 - 4.584 + 4 = 0.

Answer: A) x = -3 plus or minus the square root of 5.

Why the wrong choices are wrong:
- B) 3 plus or minus the square root of 5: uses +b instead of -b on top.
- C) -6 plus or minus the square root of 5: divides only the radical term by 2 and leaves -6 undivided.
- D) -3 plus or minus 2 times the square root of 5: divides only the -6 by 2 and leaves the radical term undivided.

### Worked example 2 (test level)
On screen:
In the equation 2x^2 - 12x + k = 0, k is a constant. If the equation has exactly one real solution, what is the value of k?
A) 6
B) 12
C) 18
D) 36

Steps:
1. Exactly one real solution means the discriminant equals 0.
2. a = 2, b = -12, c = k.
3. b^2 - 4ac = (-12)^2 - 4(2)(k) = 144 - 8k.
4. Set it to 0: 144 - 8k = 0, so 8k = 144 and k = 18.
5. Check: 2x^2 - 12x + 18 = 2(x^2 - 6x + 9) = 2(x - 3)^2, which is 0 only at x = 3.

Answer: C) 18.

Why the wrong choices are wrong:
- A) 6: the x-value of the vertex doubled, or half of 12; it does not make the discriminant 0 (144 - 48 = 96, two solutions).
- B) 12: copies the size of b. 144 - 96 = 48, still two solutions.
- D) 36: leaves a = 2 out of 4ac, solving 144 - 4k = 0. With k = 36 the discriminant is 144 - 288 = -144, so no real solutions.

## Traps to call out
- `formula_error` at 3:50: dropping a from 4ac gives choice D in worked example 2.
- `partial_division` at 0:50: dividing only one term of the numerator by 2a (choices C and D in worked example 1).
- `sign_error` at 0:50: using +b instead of -b (choice B in worked example 1).

## Visuals
- 0:00 Question card for worked example 2 with choices A to D. Ace writes k = 1? k = 2? on a notepad and shrugs.
- 0:20 Formula card: x = (-b plus or minus the square root of (b^2 - 4ac)) / (2a), with the discriminant shaded in yellow and labeled "discriminant".
- 0:50 a, b, c read off in three colored boxes, then the formula filled in line by line. Arrows from the 2 in the denominator reach both -6 and 2 times the square root of 5.
- 2:00 Three small graphs, x from -2 to 8, y from -4 to 8: y = x^2 - 6x + 5 crossing twice (discriminant 16), y = x^2 - 6x + 9 touching at (3, 0) (discriminant 0), y = x^2 - 6x + 13 above the axis (discriminant -16). Labels "2 solutions", "1 solution", "0 real solutions".
- 2:40 Discriminant set to 0, solved in three lines, 18 boxed.
- 3:50 Wrong-choice panel with each choice's discriminant value. Ace gives a small thumbs up at 18.
- 4:30 Recap card: "Read a, b, c with signs. Divide the whole top by 2a. b^2 - 4ac tells you how many."

## Desmos segment
None.

## Practice prompt
How many real solutions does the equation 5x^2 - 3x + 1 = 0 have?

Answer: 0. The discriminant is (-3)^2 - 4(5)(1) = 9 - 20 = -11. It is negative, so there are no real solutions; the parabola y = 5x^2 - 3x + 1 stays above the x-axis.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
