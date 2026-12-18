---
video_id: BOTH-MATH-U03-UNIT-01
title: Unit review: Systems of Equations
type: UNIT
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S01, BOTH-MATH-U03-S02, BOTH-MATH-U03-S03, BOTH-MATH-U03-S04, BOTH-MATH-U03-S05]
target_minutes: 14
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve every type of problem in the Systems of Equations unit (two linear equations, special-case systems, word-problem systems, systems of inequalities, and line-and-curve systems) and avoid the main trap in each.

## Concepts
A solution of a system makes every equation true at once; on a graph it is where the graphs cross.
Elimination: scale equations so one variable cancels when you add or subtract; substitution: replace a variable with an equal expression.
Same slope with different intercepts means parallel lines and no solution; the same line means infinitely many solutions.
Word problems: name each unknown in words, write one equation per fact, then answer the exact question asked.
Systems of inequalities: the solutions are the overlap of the shaded regions; a solution must pass every inequality.
Line and curve: substitute, set the quadratic equal to 0, factor; there can be 0, 1 or 2 solutions.

## Prerequisites
BOTH-MATH-U00-S03 (video BOTH-MATH-U00-S03-DESMOS-01) is helpful. The five explainers are the deeper versions of each segment: BOTH-MATH-U03-S01-EXP-01, BOTH-MATH-U03-S02-EXP-01, BOTH-MATH-U03-S03-EXP-01, BOTH-MATH-U03-S04-EXP-01, BOTH-MATH-U03-S05-EXP-01.

## Outline
- 0:00 Hook: problem 5 on screen; Ace picks C; "we will come back to this one"
- 0:30 Segment 1, solving two linear equations (BOTH-MATH-U03-S01-EXP-01)
- 1:40 Segment 2, no solution or infinitely many (BOTH-MATH-U03-S02-EXP-01)
- 2:50 Segment 3, systems from word problems (BOTH-MATH-U03-S03-EXP-01)
- 4:00 Segment 4, systems of linear inequalities (BOTH-MATH-U03-S04-EXP-01)
- 5:10 Segment 5, a line and a nonlinear equation (BOTH-MATH-U03-S05-EXP-01)
- 6:20 Problem 1: elimination
- 7:40 Problem 2: no solution
- 9:00 Problem 3: savings plans (words to system)
- 10:20 Problem 4: food truck (inequalities)
- 11:40 Problem 5: back to the hook
- 13:00 Recap and practice prompt

## Script notes
- Segment 1: a system is two equations that must both be true. Elimination: add or subtract the equations so one variable disappears, scaling first if needed. Substitution: if one equation already says x = or y =, put that expression into the other. Example on screen: x + y = 9 and x - y = 3; adding gives 2x = 12, x = 6, y = 3. Always check both equations.
- Segment 2: two lines can cross once, never (parallel: same slope, different intercepts) or everywhere (the same line). Example on screen: y = 5x + 1 and 10x - 2y = 7, which rewrites to y = 5x - 3.5. Same slope 5, different intercepts: no solution. If the equations are multiples of each other, every point on the line works: infinitely many solutions.
- Segment 3: name the unknowns in words, turn each fact into an equation (often one for a count and one for a total value), solve, check against the story, and then reread the question. It may want a difference, a total, or the other variable.
- Segment 4: a linear inequality shades a half-plane; dashed boundary for < or >, solid for <= or >=. The system's solutions are where the shadings overlap. To test a point, plug it into every inequality: one false one rules it out.
- Segment 5: a line and a parabola or circle can meet 0, 1 or 2 times. Substitute the line into the curve, move everything to one side, and factor. Each x gets its own y. A squared binomial like (x - 7)^2 has 3 terms: x^2 - 14x + 49. If the quadratic factors as a perfect square, the line just touches the curve once.
- Problems use our own wording. Both the SAT and the ACT test these skills; on the SAT, Desmos is built into Bluebook for the whole Math section, and on the ACT it is built in for online testers (paper testers bring an approved calculator).

## Worked examples
### Problem 1 (S01, test level)
On screen:
2x + 3y = 1
4x - 5y = 35
If (x, y) is the solution to the system of equations above, what is the value of x + y?
A) -1
B) 5
C) 2
D) 8

Steps:
1. Multiply the first equation by 2: 4x + 6y = 2.
2. Subtract it from the second: (4x - 5y) - (4x + 6y) = 35 - 2, so -11y = 33 and y = -3.
3. Substitute: 2x + 3(-3) = 1, so 2x - 9 = 1, 2x = 10, x = 5.
4. Check the second equation: 4(5) - 5(-3) = 20 + 15 = 35. True.
5. x + y = 5 + (-3) = 2.

Answer: C) 2

Why the wrong choices are wrong:
- A) -1: a sign slip in step 2 gives y = 3, then 2x + 9 = 1 gives x = -4, and x + y = -1. The pair (-4, 3) fails the second equation: -16 - 15 = -31.
- B) 5: x alone; the question asks for x + y.
- D) 8: x - y = 5 - (-3), not x + y.

### Problem 2 (S02, test level)
On screen:
6x - 4y = 9
kx - 2y = 5
In the system of equations above, k is a constant. For what value of k does the system have no solution?
A) -3
B) 3/2
C) 3
D) 6

Steps:
1. Slope of the first line: -4y = -6x + 9, so y = (3/2)x - 9/4. Slope 3/2.
2. Slope of the second: -2y = -kx + 5, so y = (k/2)x - 5/2. Slope k/2.
3. No solution needs parallel lines: k/2 = 3/2, so k = 3.
4. Check the intercepts differ: with k = 3, the second line is y = (3/2)x - 5/2, and -5/2 is not -9/4. Another view: doubling 3x - 2y = 5 gives 6x - 4y = 10, which contradicts 6x - 4y = 9.

Answer: C) 3

Why the wrong choices are wrong:
- A) -3: slope -3/2, so the lines cross once.
- B) 3/2: the slope itself, not k. With k = 3/2 the second slope is 3/4, so the lines cross.
- D) 6: copies the 6 from the first equation without matching the y-coefficients. 6x - 2y = 5 has slope 3, so the lines cross.

### Problem 3 (S03, test level)
On screen:
Maya has $120 saved and adds $15 to her savings each week. Leo has $40 saved and adds $25 each week. If neither of them spends any money, after how many weeks will they have the same amount saved, and what will that amount be?
A) 8 weeks, $240
B) 8 weeks, $160
C) 16 weeks, $360
D) 4 weeks, $180

Steps:
1. Let w = number of weeks and s = dollars saved.
2. Maya: s = 120 + 15w. Leo: s = 40 + 25w.
3. Set equal: 120 + 15w = 40 + 25w. Subtract 15w and 40: 80 = 10w, so w = 8.
4. s = 120 + 15(8) = 240. Check Leo: 40 + 25(8) = 240.

Answer: A) 8 weeks, $240

Why the wrong choices are wrong:
- B) The right week, but the amount comes from 25(8) - 40, a sign slip on Leo's 40.
- C) Moves the 40 to the wrong side with the wrong sign (10w = 160), so w = 16; then Maya has 360 but Leo has 440.
- D) Fits only Maya: 120 + 15(4) = 180, but Leo has 40 + 100 = 140.

### Problem 4 (S04, test level)
On screen:
A food truck sells tacos for $4 each and bowls for $9 each. Tomorrow it can make at most 70 items in total, and the owner wants at least $360 in sales. Which of the following combinations meets both conditions?
A) 40 tacos and 20 bowls
B) 60 tacos and 10 bowls
C) 50 tacos and 25 bowls
D) 30 tacos and 30 bowls

Steps:
1. Let t = tacos and b = bowls. Items: t + b <= 70. Sales: 4t + 9b >= 360.
2. A: 60 items, fine; sales 160 + 180 = 340, short of 360.
3. B: 70 items, fine; sales 240 + 90 = 330, short.
4. C: 75 items, too many (sales 200 + 225 = 425 would be fine).
5. D: 60 items, fine; sales 120 + 270 = 390, at least 360. Both pass.

Answer: D) 30 tacos and 30 bowls

Why the wrong choices are wrong: A and B pass the item limit but fail the sales goal; C passes the sales goal but breaks the item limit.

### Problem 5 (S05, test level; the hook)
On screen:
y = x^2 - 12x + 40
y = 2x - 9
How many solutions does the system of equations above have?
A) 0
B) Exactly 1
C) Exactly 2
D) Infinitely many

Steps:
1. Set equal: x^2 - 12x + 40 = 2x - 9.
2. Subtract 2x and add 9: x^2 - 14x + 49 = 0.
3. Factor: (x - 7)^2 = 0, so x = 7 is the only value.
4. y = 2(7) - 9 = 5. Check in the parabola: 49 - 84 + 40 = 5. True.
5. One x-value, one point: (7, 5). The line touches the parabola there without crossing.

Answer: B) Exactly 1

Why the wrong choices are wrong:
- A) 0: there is a solution, (7, 5), which checks in both equations.
- C) Exactly 2: Ace's pick. A line and a parabola often cross twice, but here the quadratic is a perfect square with one repeated root.
- D) Infinitely many: a line and a parabola can never coincide, so this is impossible.

## Traps to call out
- `sign_error` at 6:20 and 9:00: the sign slip in problem 1 (choice A) and in problem 3 (choices B and C).
- `partial_step` at 6:20: choices B and D in problem 1 answer x or x - y instead of x + y.
- `partial_check` at 9:00 and 10:20: problem 3 choice D fits only Maya; problem 4 choices A, B and C pass only one condition.
- `dropped_term` at 5:10: expanding (x - 7)^2 as x^2 + 49 drops the -14x.

## Visuals
- 0:00 Problem 5 card. Ace sketches a line slicing through a parabola twice and taps C. A "to be continued" sticky note goes on the card.
- 0:30 Grid with x + y = 9 and x - y = 3 crossing at (6, 3); the elimination lines stack beside it. Video ID callout.
- 1:40 Two lines y = 5x + 1 and y = 5x - 3.5 on a grid, x and y from -5 to 5, never meeting; label "same slope, different intercept: no solution". A second mini-grid shows one line drawn twice, labeled "same line: infinitely many". Video ID callout.
- 2:50 Story sentence with count words in blue and money words in green feeding two equation boxes. Callout: "Reread the question." Video ID callout.
- 4:00 Grid with a dashed and a solid line, two shadings and a darker overlap; a test point gets two checks. Video ID callout.
- 5:10 Three mini-grids: a line missing, touching and crossing a parabola, labeled 0, 1, 2. Callout "(x - 7)^2 = x^2 - 14x + 49" with the middle term circled. Video ID callout.
- 6:20 to 11:40 Each problem on its own card with choices; steps appear one line at a time; checks get a green check mark.
- 9:00 Graph, x from 0 to 12 (weeks) and y from 0 to 400 (dollars): s = 120 + 15w and s = 40 + 25w crossing at (8, 240).
- 10:20 Table with columns "tacos", "bowls", "items <= 70", "sales >= 360" and a check or cross in each cell for choices A to D; only row D has two checks.
- 11:40 The sticky note comes off problem 5. Grid, x from 2 to 12 and y from -6 to 16: parabola y = x^2 - 12x + 40 and line y = 2x - 9 touching at (7, 5). Ace sees the line touch once, and switches to B. One celebration only: a small spark burst on the final answer of problem 5.
- 13:00 Recap card with five lines, one per skill, matching the Concepts list.

## Desmos segment
Optional check for problem 5:
1. Type `y=x^2-12x+40` and `y=2x-9`.
2. The line touches the parabola at a single point; click it to read (7, 5). One point means exactly one solution.

## Practice prompt
x = 2y + 1
3x - 5y = 7
If (x, y) is the solution to the system of equations above, what is the value of y?

Answer: 4. Substitute x = 2y + 1 into the second equation: 3(2y + 1) - 5y = 7, so 6y + 3 - 5y = 7, y + 3 = 7, and y = 4. Then x = 2(4) + 1 = 9. Check: 3(9) - 5(4) = 27 - 20 = 7.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
