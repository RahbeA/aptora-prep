---
video_id: BOTH-MATH-U03-S02-EXP-01
title: Systems with no solution or infinitely many solutions
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can tell, without solving, whether a system of two linear equations has one solution, no solution or infinitely many, and can find a missing constant that forces no solution or infinitely many.

## Concepts
Two lines in a plane meet once, never, or everywhere.
Different slopes: exactly one solution.
Same slope, different y-intercepts: parallel lines, no solution.
Same slope and same y-intercept: the same line, infinitely many solutions.
In standard form ax + by = c, one equation is a multiple of the other (every coefficient and the constant, by the same factor) exactly when the system has infinitely many solutions; if only the x and y coefficients match up by that factor, there is no solution.
Checking the slopes alone is not enough; also compare the intercepts or the constants.

## Prerequisites
BOTH-MATH-U03-S01 (video BOTH-MATH-U03-S01-EXP-01). BOTH-MATH-U02-S04 (parallel and perpendicular lines).

## Outline
- 0:00 Hook: worked example 1 on screen; Ace spots matching slopes in choice C and slams the buzzer
- 0:20 Three pictures: crossing lines, parallel lines, one line drawn twice
- 0:55 Rewrite in slope-intercept form and compare slope, then intercept
- 1:30 Worked example 1 (easy): which system has no solution
- 2:30 The multiple test for standard form
- 3:00 Worked example 2 (test level): find two constants for infinitely many solutions
- 4:10 Why each wrong choice is tempting
- 4:35 Recap and practice prompt

## Script notes
- Slope-intercept form is y = mx + b, where m is the slope (steepness) and b is the y-intercept (where the line crosses the y-axis).
- To rewrite 6x - 3y = 21 in that form: subtract 6x from both sides to get -3y = -6x + 21, then divide every term by -3 to get y = 2x - 7.
- Same slope means the lines are parallel or identical. The intercept decides which. Parallel and separate lines never meet, so there is no solution. Identical lines share every point, so there are infinitely many solutions.
- Standard form is ax + by = c. If you can multiply the whole first equation (x term, y term and constant) by one number and get the second equation exactly, the equations describe the same line.
- If the x and y coefficients match up under that multiplier but the constant does not, the lines are parallel: no solution.
- When a question has a missing constant, find the multiplier from the coefficients you know, then apply that same multiplier to every other part.
- Test questions may ask "how many solutions", "for what value of k", or describe the result in words ("no solution", "infinitely many solutions"). They are all this same check.

## Worked examples
### Worked example 1 (easy)
On screen:
Which of the following systems of equations has no solution?
A) y = 2x + 5 and y = -2x + 5
B) y = 2x + 5 and 6x - 3y = 21
C) y = 2x + 5 and 4x - 2y = -10
D) y = 2x + 5 and x - 2y = 5

Steps:
1. Every choice starts with y = 2x + 5: slope 2, y-intercept 5. Rewrite each second equation.
2. A) y = -2x + 5 has slope -2. Different slope, so one solution.
3. B) 6x - 3y = 21 becomes -3y = -6x + 21, then y = 2x - 7. Slope 2, intercept -7. Same slope, different intercept: parallel, no solution.
4. C) 4x - 2y = -10 becomes -2y = -4x - 10, then y = 2x + 5. Same line: infinitely many solutions.
5. D) x - 2y = 5 becomes -2y = -x + 5, then y = 0.5x - 2.5. Different slope, so one solution.

Answer: B).

Why the wrong choices are wrong:
- A): the y-intercepts match, but the slopes 2 and -2 differ, so the lines cross once, at (0, 5).
- C): the slopes match, which is where Ace stopped, but so do the intercepts. It is the same line, with infinitely many solutions.
- D): slope 0.5, not 2, so the lines cross once.

### Worked example 2 (test level)
On screen:
ax + 4y = 10
6x + 8y = b
In the system of equations above, a and b are constants. If the system has infinitely many solutions, what is the value of a + b?
A) 8
B) 13
C) 23
D) 32

Steps:
1. Infinitely many solutions means multiplying the whole first equation by a single number must produce the second one.
2. The y coefficients are both known: 4 becomes 8, so the multiplier is 2.
3. x coefficient: a times 2 = 6, so a = 3.
4. Constant: 10 times 2 = b, so b = 20.
5. a + b = 3 + 20 = 23.
6. Check: 3x + 4y = 10 times 2 is 6x + 8y = 20, the second equation exactly.

Answer: C) 23.

Why the wrong choices are wrong:
- A) 8: divides the constant by 2 instead of multiplying, so b = 5 and a + b = 3 + 5.
- B) 13: finds a = 3 but leaves b = 10, so a + b = 3 + 10. With b = 10 the lines are parallel and there is no solution.
- D) 32: multiplies 6 by 2 to get a = 12 instead of dividing, then adds b = 20.

## Traps to call out
- `partial_check` at 0:00 and 1:30: matching slopes without checking the intercepts (choice C in worked example 1).
- `wrong_operation` at 3:00 and 4:10: dividing where the multiplier should multiply, or the reverse (choices A and D in worked example 2).
- `sign_error` at 0:55: dividing -6x + 21 by -3 and keeping a sign, which flips the sign of the slope or of the intercept.

## Visuals
- 0:00 Question card for worked example 1. Ace sees "2x" in choice C, slams a buzzer, and freezes when a "same line?" tag appears.
- 0:20 Three small grids, x and y from -6 to 6: two lines crossing at one dot ("one solution"); y = 2x + 1 and y = 2x - 2 parallel ("no solution"); y = 2x + 1 drawn thick with a second copy traced on top ("infinitely many").
- 0:55 Rewrite panel for 6x - 3y = 21, three lines, with "divide every term by -3" in the margin.
- 1:30 Table with columns choice, slope, y-intercept, result. Rows: A (-2, 5, one), B (2, -7, none), C (2, 5, infinitely many), D (0.5, -2.5, one). Row B highlights.
- 2:30 Multiple-test card: "3x + 4y = 10" with "x 2" arrows to every term giving "6x + 8y = 20".
- 3:00 Worked example 2. The 4 and 8 glow first; a "x 2" tag appears between them, then slides to the a and the 10.
- 4:10 Ace holds a card reading "b = 10"; a parallel-lines picture pops up beside it and he swaps the card for "b = 20". This is the one celebration: a small confetti burst on choice C.
- 4:35 Recap card: "Slopes differ: one. Slopes same, intercepts differ: none. Everything matches: infinitely many."

## Desmos segment
None.

## Practice prompt
3x - 7y = c
-6x + 14y = 10
In the system above, c is a constant. For what value of c does the system have infinitely many solutions?

Answer: -5. The x coefficients go from 3 to -6 and the y coefficients from -7 to 14, so the multiplier is -2. The constant must follow: -2 times c = 10, so c = -5. Check: -2 times (3x - 7y = -5) gives -6x + 14y = 10. For any other value of c, the lines are parallel and there is no solution.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
