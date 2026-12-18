---
video_id: BOTH-MATH-U03-S05-EXP-01
title: Systems with a linear and a nonlinear equation
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a system made of a line and a parabola or circle by substitution, find every solution, and check each one in both equations.

## Concepts
A line and a curve can cross at 0, 1 or 2 points; each crossing is a solution of the system.
Substitution: replace y in the curve's equation with the line's expression for y.
Move everything to one side to get a quadratic equal to 0, then factor.
Each x-value gives its own y-value: put it back into the line (the simpler equation).
When substituting a binomial into a square, expand it fully: (x + 7)^2 = x^2 + 14x + 49.
Check each pair in both original equations.

## Prerequisites
BOTH-MATH-U03-S01 (video BOTH-MATH-U03-S01-EXP-01). BOTH-MATH-U05-S01.

## Outline
- 0:00 Hook: worked example 1 on screen; Ace picks B because it fits the line
- 0:20 Picture: a line and a parabola can meet 0, 1 or 2 times
- 0:50 Substitution: set the two expressions for y equal
- 1:20 Worked example 1 (easy): factor, find both x-values, find each y
- 2:30 Worked example 2 (test level): a circle and a line; expand the square fully
- 4:20 Recap and practice prompt

## Script notes
- A nonlinear equation is one whose graph is not a straight line: here a parabola (from an x^2 term) or a circle. A system with one line and one curve asks where the two graphs meet.
- A line can miss a parabola, touch it once, or cross it twice. So expect up to two solutions, and look for both.
- Substitution: if both equations say "y = ...", the two right sides must be equal at a crossing. Set them equal and you have one equation in x.
- Bring every term to one side so the other side is 0. That gives a quadratic, which you can factor. Each factor set to 0 gives one x-value.
- Each x needs its own y. Use the line: it is quicker and less error-prone than the curve.
- For a circle like x^2 + y^2 = 169 (all the points 13 units from the origin), replace y with the line's expression in parentheses and square the whole binomial. (x + 7)^2 is x^2 + 14x + 49, not x^2 + 49: the middle term is easy to lose.
- A pair is a solution only if it is true in both equations. A point that fits one graph is just a point on that graph.
- On the SAT and the online ACT, Desmos can show the crossings; video BOTH-MATH-U03-S05-DESMOS-01 shows how.

## Worked examples
### Worked example 1 (easy)
On screen:
y = x^2 - 7x - 21
y = 2x + 1
Which ordered pair (x, y) is a solution to the system of equations above?
A) (-11, -21)
B) (3, 7)
C) (11, 0)
D) (11, 23)

Steps:
1. Set the right sides equal: x^2 - 7x - 21 = 2x + 1.
2. Subtract 2x and subtract 1: x^2 - 9x - 22 = 0.
3. Factor: two numbers that multiply to -22 and add to -9 are -11 and 2, so (x - 11)(x + 2) = 0, and x = 11 or x = -2.
4. Find y from the line: x = 11 gives y = 23; x = -2 gives y = -3. The solutions are (11, 23) and (-2, -3).
5. Check (11, 23) in the parabola: 121 - 77 - 21 = 23. True.

Answer: D) (11, 23)

Why the wrong choices are wrong:
- A) (-11, -21): from factoring with the signs swapped, giving x = -11. It fits the line (-22 + 1 = -21) but the parabola gives 121 + 77 - 21 = 177, not -21.
- B) (3, 7): Ace's pick. It is on the line (6 + 1 = 7) but not on the parabola (9 - 21 - 21 = -33).
- C) (11, 0): uses x = 11 but takes y from x^2 - 9x - 22 = 0, which is not one of the original equations. The line gives y = 23.

### Worked example 2 (test level)
On screen:
x^2 + y^2 = 169
y = x + 7
Which ordered pair (x, y) is a solution to the system of equations above?
A) (12, 5)
B) (-5, -12)
C) (-12, -5)
D) (2 sqrt(15), 2 sqrt(15) + 7)

Steps:
1. Substitute y = x + 7 into the circle: x^2 + (x + 7)^2 = 169.
2. Expand fully: x^2 + x^2 + 14x + 49 = 169, so 2x^2 + 14x + 49 = 169.
3. Subtract 169: 2x^2 + 14x - 120 = 0. Divide by 2: x^2 + 7x - 60 = 0.
4. Factor: two numbers that multiply to -60 and add to 7 are 12 and -5, so (x + 12)(x - 5) = 0, and x = -12 or x = 5.
5. From the line: x = 5 gives y = 12; x = -12 gives y = -5. The solutions are (5, 12) and (-12, -5).
6. Check (-12, -5): 144 + 25 = 169, and -12 + 7 = -5. Both true.

Answer: C) (-12, -5)

Why the wrong choices are wrong:
- A) (12, 5): on the circle (144 + 25 = 169) but not on the line: 12 + 7 = 19, not 5.
- B) (-5, -12): on the circle, but -5 + 7 = 2, not -12.
- D) Comes from writing (x + 7)^2 as x^2 + 49, which gives 2x^2 = 120, x^2 = 60 and x = 2 sqrt(15). The point is on the line, but x^2 + y^2 = 60 + (109 + 28 sqrt(15)) = 169 + 28 sqrt(15), not 169.

## Traps to call out
- `partial_check` at 0:00 and 1:20: choice B in worked example 1, and choices A and B in worked example 2, fit only one of the two equations.
- `sign_error` at 1:20: factoring with the signs swapped gives x = -11 and choice A.
- `dropped_term` at 2:30: expanding (x + 7)^2 as x^2 + 49 loses the 14x term and leads to choice D.
- `missed_root` at 1:20: stopping after x = 11 misses the second solution (-2, -3).

## Visuals
- 0:00 Worked example 1 card. Ace plugs (3, 7) into y = 2x + 1, gets a match, and taps B.
- 0:20 Three small grids side by side, each with the same upward parabola and a different line: one missing it, one touching it, one crossing it twice. Labels "0", "1", "2 solutions".
- 0:50 The two "y =" equations slide together into "x^2 - 7x - 21 = 2x + 1".
- 1:20 Algebra lines one at a time; the factor pair (x - 11)(x + 2) glows; two branches lead to (11, 23) and (-2, -3). Grid, x from -5 to 13, y from -36 to 30: parabola y = x^2 - 7x - 21 and line y = 2x + 1 crossing at those two points (dots). Point (3, 7) shown on the line only, far above the parabola's value of -33 there. Ace looks at his point sitting off the parabola and switches to D.
- 2:30 Grid, x and y from -15 to 15: circle of radius 13 centered at the origin and line y = x + 7, crossing at (5, 12) and (-12, -5). Points (12, 5) and (-5, -12) shown on the circle but off the line.
- 3:10 Expansion callout: "(x + 7)^2 = x^2 + 14x + 49", with the 14x circled in orange and a "do not drop me" tag.
- 4:20 Recap card: "Substitute. Set = 0. Factor. Every x gets its own y. Check both equations."

## Desmos segment
Optional check, after worked example 2:
1. Type `x^2+y^2=169`. A circle of radius 13 appears (zoom out if needed).
2. Type `y=x+7`. Click the two crossings: (5, 12) and (-12, -5).

## Practice prompt
y = x^2 - 2x - 10
y = 3x - 4
If (a, b) is a solution to the system of equations above and a < 0, what is the value of b?

Answer: -7. Set equal: x^2 - 2x - 10 = 3x - 4, so x^2 - 5x - 6 = 0, and (x - 6)(x + 1) = 0. The solution with a negative x has x = -1, and the line gives y = 3(-1) - 4 = -7. Check in the parabola: 1 + 2 - 10 = -7. (The other solution is (6, 14).)

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
