---
video_id: BOTH-MATH-U00-S03-EXP-01
title: Systems by intersections
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S03]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can solve a system of two equations by graphing both, reading the crossing point, and then answering exactly what the question asks for.

## Concepts
A system is two equations that must both be true at the same time.
Each graph is every point that makes one equation true, so a point on both graphs solves the system.
Type each equation exactly as printed; Desmos graphs forms like 3x + 2y = 4 without solving for y.
The crossing gives x and y; the question may ask for x, y, or something built from them.
Count the crossings: one crossing is one solution, parallel lines give none, the same line gives infinitely many.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01); BOTH-MATH-U03-S01 (helpful).

## Outline
- 0:00 Hook: worked example 2 on screen; Ace clicks the crossing (4, -4) and reaches for choice C, 0
- 0:20 Concept: a point on both graphs makes both equations true
- 0:45 Worked example 1 (easy): two lines in y = form; the question asks for y
- 1:35 Concept: type standard form as printed; then finish the question
- 1:55 Worked example 2 (test level): standard form, and the question asks for y - x
- 3:10 Concept: one, none or infinitely many crossings
- 3:30 Recap and practice prompt

## Script notes
- A solution to a system is an ordered pair (x, y) that makes both equations true. A graph of an equation is the set of all points that make it true. So the point where the two graphs cross is the one point that is on both lists.
- Desmos accepts equations in any form. Typing 3x+2y=4 draws the line directly; solving for y first only adds chances to slip.
- Click either graph to show gray dots where it meets the other graph; click the dot to read (x, y).
- After reading the dot, reread the question. If it asks for y - x, subtract in that order. If it asks for x + y, add. The coordinates are a step, not always the answer.
- Lines with the same slope never cross unless they are the same line. Different intercepts: no solution. Same intercept: infinitely many.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
y = 2x - 7
y = -x + 11
If (x, y) is the solution to the system of equations above, what is the value of y?
A) 6
B) 11
C) 5
D) 4

Steps:
1. Line 1: y=2x-7. Line 2: y=-x+11.
2. Click a line, then the gray dot at the crossing: (6, 5).
3. The question asks for y: y = 5.
4. Check in both equations: 2(6) - 7 = 5 and -6 + 11 = 5.

Answer: C) 5.

Why the wrong choices are wrong:
- A) 6: the x-coordinate; the question asks for y.
- B) 11: the y-intercept of the second line, where it meets the y-axis, not where it meets the first line.
- D) 4: adds the two intercepts, -7 + 11; that point is on neither line.

### Worked example 2 (test level)
On screen:
3x + 2y = 4
x - 4y = 20
If (x, y) is the solution to the system of equations above, what is the value of y - x?
A) -8
B) 8
C) 0
D) -16

Steps:
1. Line 1: 3x+2y=4. Line 2: x-4y=20. Both lines appear without solving for y.
2. Click a line, then the gray dot: (4, -4).
3. The question asks for y - x: -4 - 4 = -8.
4. By hand: from the second equation, x = 20 + 4y. Then 3(20 + 4y) + 2y = 4, so 60 + 14y = 4, so y = -4 and x = 4.
5. Check: 3(4) + 2(-4) = 4 and 4 - 4(-4) = 20.

Answer: A) -8.

Why the wrong choices are wrong:
- B) 8: x - y, the subtraction in the wrong order.
- C) 0: x + y, adding instead of subtracting.
- D) -16: xy, the product of the coordinates.

## Traps to call out
- `wrong_quantity` at 0:45: choice A in worked example 1 gives x when the question asks for y.
- `wrong_quantity` at 1:55: choices B, C and D in worked example 2 build the wrong combination from (4, -4): x - y, x + y and xy.

## Visuals
- Blueprint grid background; Desmos expression list on the left, graph on the right.
- 0:00 Question card for worked example 2. Ace (official rig) clicks the gray dot (4, -4), adds 4 and -4 in his head, and points at choice C, nonverbal.
- 0:20 Two lines in two colors; the crossing point pulses. Two checkmarks pop beside it, one per equation.
- 0:45 Window x from -2 to 12, y from -8 to 12. Gray dot (6, 5). The y-coordinate is highlighted in green, the x in gray. Callout: "Asked for y."
- 1:55 Window x from -2 to 10, y from -8 to 4. Gray dot (4, -4). A finishing card below the graph: "y - x = -4 - 4 = -8". Ace looks at the card, then moves his pointer from C to A.
- 3:10 Three mini graphs labeled "cross once: 1", "parallel: 0", "same line: infinitely many".
- 3:30 Recap card: "Type as printed. Click the crossing. Answer what was asked." Ace gives one nod of approval (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `y=2x-7`. Line 2: `y=-x+11`. Click a line, then the gray dot: (6, 5).
2. Clear both lines. Line 1: `3x+2y=4`. Line 2: `x-4y=20`. Students see two lines drawn straight from standard form.
3. Click a line, then the gray dot: (4, -4).

## Practice prompt
y = 3x + 2
6x - 2y = 5
How many solutions does the system of equations above have?
A) Exactly one
B) Exactly two
C) Infinitely many
D) None

Answer: D) None. Graph both: the lines never cross. By hand, the second equation is y = 3x - 2.5. Both slopes are 3 and the intercepts are 2 and -2.5, so the lines are parallel and different. A) Exactly one would need different slopes. B) Two lines can't cross exactly twice. C) Infinitely many would need the same intercept too.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
