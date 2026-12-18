---
video_id: BOTH-MATH-U03-S05-WALK-01
title: Systems with a linear and a nonlinear equation: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a line-and-parabola system, keep both solutions, and combine them to answer a question about the y-values.

## Concepts
Set the two expressions for y equal and move everything to one side.
Factor the quadratic; two factors mean two x-values and two solutions.
Get each y from the line.
The question asks about y-values, so add the y-values, not the x-values.

## Prerequisites
BOTH-MATH-U05-S01. Video BOTH-MATH-U03-S05-EXP-01.

## Outline
- 0:00 The question on screen; Ace finds x = 2, gets y = 1, and picks C
- 0:15 Step 1: set the right sides equal
- 0:35 Step 2: move to one side and factor
- 1:00 Step 3: two x-values, two y-values from the line
- 1:30 Step 4: check both points in the parabola
- 1:50 Step 5: add the y-values
- 2:05 Why B, C and D are wrong
- 2:25 Graph: two crossings
- 2:45 Recap and practice prompt

## Script notes
- The system has a parabola (the x^2 equation) and a line. Their two crossing points are the two solutions, which the question calls (x1, y1) and (x2, y2). The little 1 and 2 are just labels for "first" and "second."
- Both equations say y = something, so at a crossing the right sides are equal: x^2 - 8x + 13 = 3x - 5.
- Subtract 3x and add 5 to both sides: x^2 - 11x + 18 = 0. Factor: two numbers that multiply to 18 and add to -11 are -9 and -2, so (x - 9)(x - 2) = 0.
- So x = 2 or x = 9. Use the line for y: 3(2) - 5 = 1 and 3(9) - 5 = 22.
- Check in the parabola: 4 - 16 + 13 = 1 and 81 - 72 + 13 = 22. Both match.
- The question wants y1 + y2 = 1 + 22 = 23. Stopping at the first solution, or adding the x-values, gives a choice that is waiting for you.
- Shortcut idea for later: since y = 3x - 5 on the line, y1 + y2 = 3(x1 + x2) - 10 = 3(11) - 10 = 23. Same answer.

## Worked examples
### Worked example 1 (test level)
On screen:
y = x^2 - 8x + 13
y = 3x - 5
The system of equations above has two solutions, (x1, y1) and (x2, y2). What is the value of y1 + y2?
A) 23
B) 11
C) 1
D) 22

Steps:
1. Set the right sides equal: x^2 - 8x + 13 = 3x - 5.
2. Subtract 3x and add 5: x^2 - 11x + 18 = 0.
3. Factor: (x - 9)(x - 2) = 0, so x = 9 or x = 2.
4. y from the line: x = 2 gives y = 6 - 5 = 1; x = 9 gives y = 27 - 5 = 22.
5. Check in the parabola: 2^2 - 8(2) + 13 = 1 and 9^2 - 8(9) + 13 = 22. Both true.
6. Add: y1 + y2 = 1 + 22 = 23.

Answer: A) 23

Why the wrong choices are wrong:
- B) 11: the sum of the x-values, 2 + 9, not the y-values.
- C) 1: Ace's pick, the y-value of only the solution (2, 1).
- D) 22: the y-value of only the solution (9, 22).

## Traps to call out
- `missed_root` at 0:00 and 1:00: stopping after x = 2 gives only one solution and choice C.
- `partial_step` at 1:50: choice B adds the x-values and stops before finding the y-values.

## Visuals
- 0:00 Question card with choices. Ace factors, writes "x = 2", computes "y = 1", and taps C without looking at the other factor.
- 0:15 The two equations slide together into "x^2 - 8x + 13 = 3x - 5".
- 0:35 Algebra lines: "x^2 - 11x + 18 = 0", then "(x - 9)(x - 2) = 0". Both factors light up, one blue and one green.
- 1:00 Two branches: blue "x = 2, y = 1" and green "x = 9, y = 22". The green branch gets a "do not forget me" tag. Ace notices the green branch, scratches his head, and erases his A.
- 1:30 Check card with two green checks.
- 1:50 "y1 + y2 = 1 + 22 = 23" in large type.
- 2:05 Choices B, C, D each get a one-line reason.
- 2:25 Grid, x from -2 to 11 and y from -6 to 26: parabola y = x^2 - 8x + 13 (vertex at (4, -3)) and line y = 3x - 5, crossing at (2, 1) and (9, 22), both dots labeled.
- 2:45 Recap card: "Two factors, two solutions. y from the line. Answer with the values they asked for."

## Desmos segment
Optional check:
1. Type `y=x^2-8x+13` and `y=3x-5`.
2. Click the two crossings: (2, 1) and (9, 22). Add the y-values: 23.

## Practice prompt
y = x^2 - 6x - 6
y = 2x + 3
The system of equations above has two solutions, (x1, y1) and (x2, y2). What is the value of y1 + y2?
A) 1
B) 8
C) 21
D) 22

Answer: D) 22. Set equal: x^2 - 6x - 6 = 2x + 3, so x^2 - 8x - 9 = 0 and (x - 9)(x + 1) = 0. x = 9 gives y = 21; x = -1 gives y = 1. Check in the parabola: 81 - 54 - 6 = 21 and 1 + 6 - 6 = 1. Sum: 21 + 1 = 22. A and C each use only one solution. B is the sum of the x-values.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
