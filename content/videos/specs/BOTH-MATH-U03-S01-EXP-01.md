---
video_id: BOTH-MATH-U03-S01-EXP-01
title: Solving a system of two linear equations
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the one pair (x, y) that makes two linear equations true at once, using substitution or elimination, then check the pair in both equations, and report the exact quantity the question asks for.

## Concepts
A system of equations is two equations that must be true at the same time.
The solution of a system of two linear equations is the pair (x, y) that makes both equations true; on a graph it is where the two lines cross.
Substitution: when one equation already says y = (something) or x = (something), put that expression into the other equation.
Elimination: multiply one or both equations so one variable has opposite coefficients, then add the equations so that variable cancels.
After finding one variable, substitute back to find the other.
Check the pair in both original equations, then reread the stem for what it actually asks (x, y, x + y, x - y and so on).

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01).

## Outline
- 0:00 Hook: worked example 2 on screen with its four choices; Ace finds x = 6 and reaches for choice C
- 0:20 What a system is and what its solution means, with two crossing lines
- 0:50 Substitution, explained on worked example 1
- 1:50 Elimination: make one variable cancel
- 2:20 Worked example 2 (test level) by elimination
- 3:40 Check in both equations, then answer the question asked; why each wrong choice is tempting
- 4:30 Recap and practice prompt

## Script notes
- A system of equations is a set of equations that share the same variables and must all be true at once. Two linear equations in x and y each graph as a line, so the solution is the point where the lines cross.
- Substitution: if one equation is already solved for a variable, like y = x - 4, replace that variable in the other equation with the expression in parentheses. You are left with one equation in one variable, which you already know how to solve.
- Elimination: a coefficient is the number in front of a variable. If one equation has -2y and the other has +4y, multiply the first equation by 2 (every term, including the constant) to get -4y. Adding the equations then cancels y.
- Multiplying an equation by a number keeps it true only if every term on both sides is multiplied, the constant included.
- Once you know one variable, substitute it into either original equation to get the other.
- A pair that works in one equation is not enough. Check both equations.
- Many test questions ask for a combination such as x - y or x + y, or for only one variable. Finish by computing exactly that.
- Desmos can confirm the answer by graphing both lines (see BOTH-MATH-U03-S01-DESMOS-01), but the by-hand methods are needed for paper ACT testers and are often faster.

## Worked examples
### Worked example 1 (easy)
On screen:
y = x - 4
3x + y = 20
If (x, y) is the solution to the system of equations above, what is the value of y?
A) 0
B) 2
C) 6
D) 8

Steps:
1. The first equation is already solved for y, so substitute x - 4 for y in the second equation: 3x + (x - 4) = 20.
2. Combine like terms: 4x - 4 = 20.
3. Add 4 to both sides: 4x = 24.
4. Divide by 4: x = 6.
5. Substitute back: y = 6 - 4 = 2.
6. Check both equations: 2 = 6 - 4 is true, and 3(6) + 2 = 20 is true.

Answer: B) 2.

Why the wrong choices are wrong:
- A) 0: moves the -4 across without changing its sign, writing 4x = 20 - 4 = 16, so x = 4 and y = 4 - 4 = 0.
- C) 6: that is x, not y.
- D) 8: makes the same sign slip to get x = 4, then puts x = 4 into 3x + y = 20 to get y = 8. The pair (4, 8) fails y = x - 4.

### Worked example 2 (test level)
On screen:
3x + 4y = 10
5x - 2y = 34
If (x, y) is the solution to the system of equations above, what is the value of x - y?
A) -1
B) 4
C) 6
D) 8

Steps:
1. The y coefficients are 4 and -2. Multiply every term of the second equation by 2: 10x - 4y = 68.
2. Add it to the first equation: (3x + 10x) + (4y - 4y) = 10 + 68, so 13x = 78.
3. Divide by 13: x = 6.
4. Substitute into the first equation: 3(6) + 4y = 10, so 18 + 4y = 10.
5. Subtract 18: 4y = -8, so y = -2.
6. Check the second equation: 5(6) - 2(-2) = 30 + 4 = 34. True.
7. The question asks for x - y: 6 - (-2) = 8.

Answer: D) 8.

Why the wrong choices are wrong:
- A) -1: from 18 + 4y = 10, adds 18 instead of subtracting, getting 4y = 28 and y = 7, so x - y = 6 - 7 = -1.
- B) 4: computes x + y = 6 + (-2) instead of x - y.
- C) 6: that is x alone.

## Traps to call out
- `sign_error` at 0:50 and 3:40: moving a constant across the equals sign without changing its sign (choice A in both worked examples).
- `partial_check` at 0:50: the pair (4, 8) works in 3x + y = 20 but not in y = x - 4 (choice D in worked example 1).
- `substitution_error` at 0:50: substituting a wrong value back in, which is how (4, 8) is built.
- `wrong_quantity` at 3:40: answering x (choice C) or x + y (choice B) when the question asks for x - y.

## Visuals
- 0:00 Question card for worked example 2. Ace writes x = 6 on a sticky note, slaps it on choice C, and turns to leave.
- 0:20 Coordinate grid, x and y from -10 to 10, with two lines crossing; the crossing point pulses. Callout: "Solution = true in BOTH equations."
- 0:50 Worked example 1. The expression x - 4 lifts out of the first equation and drops into the y slot of the second, inside parentheses. Each algebra line appears under the last with the move written in the margin.
- 1:50 Elimination card: "-2y" and "+4y" highlighted; "x 2" arrows point to every term of the second equation, including the 34.
- 2:20 Worked example 2 algebra, lines stacked: 10x - 4y = 68, then 13x = 78, then x = 6, then 4y = -8, then y = -2.
- 3:40 Check table with two rows (one per equation) and columns "left side" and "right side" filled in for (6, -2). The stem's "x - y" glows; Ace peels his sticky note off choice C and moves it to D.
- 4:30 Recap card: "Substitute or eliminate. Check both. Answer what they asked."

## Desmos segment
None.

## Practice prompt
2x + 5y = 3
x - 3y = 7
If (x, y) is the solution to the system above, what is the value of x?

Answer: 4. From the second equation, x = 7 + 3y. Substitute: 2(7 + 3y) + 5y = 3, so 14 + 11y = 3, 11y = -11 and y = -1. Then x = 7 + 3(-1) = 4. Check: 2(4) + 5(-1) = 3 and 4 - 3(-1) = 7.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
