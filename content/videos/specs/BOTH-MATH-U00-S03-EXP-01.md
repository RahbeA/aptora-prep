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
Type each equation exactly as printed; Desmos graphs forms like x + 2y = 11 without solving for y.
The crossing gives x and y; the question may ask for x, y, or something built from them.
Count the crossings: one crossing is one solution, parallel lines give none, the same line gives infinitely many.
When a graph is not a line, there can be more than one crossing; pick the one the question describes.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01); BOTH-MATH-U03-S01 (helpful).

## Outline
- 0:00 Hook: worked example 2 on screen; Ace clicks the first gray dot he sees, (3, 4), and reaches for choice C
- 0:20 Concept: a point on both graphs makes both equations true
- 0:45 Worked example 1 (easy): two lines in y = form; the question asks for y
- 1:35 Concept: type each equation as printed; then finish the question
- 1:55 Worked example 2 (test level): a V-shaped graph and a line in standard form cross twice; the question picks one crossing
- 3:10 Concept: one, none or infinitely many crossings for two lines; more for curves
- 3:30 Recap and practice prompt

## Script notes
- A solution to a system is an ordered pair (x, y) that makes both equations true. A graph of an equation is the set of all points that make it true. So the point where the two graphs cross is the one point that is on both lists.
- Desmos accepts equations in any form. Typing x+2y=11 draws the line directly; solving for y first only adds chances to slip. Absolute value is typed with abs( or the | key.
- Click either graph to show gray dots where it meets the other graph; click the dot to read (x, y).
- After reading the dot, reread the question. If it asks for one coordinate, give that one. If the system has two crossings, use the condition in the question (such as x < 0) to choose the right one. The coordinates are a step, not always the answer.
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
y = |x| + 1
x + 2y = 11
The system of equations above has two solutions. What is the y-coordinate of the solution with x < 0?
A) 10
B) -9
C) 4
D) 1

Steps:
1. Line 1: y=|x|+1 (type abs( or the | key). Line 2: x+2y=11. The V shape and the line appear without solving for y.
2. Zoom out until both crossings show. Click a graph: gray dots at (-9, 10) and (3, 4).
3. The question wants the solution with x < 0: that is (-9, 10). It asks for the y-coordinate: 10.
4. By hand, for x < 0, |x| = -x, so y = -x + 1. Then x + 2(-x + 1) = 11 gives -x + 2 = 11, so x = -9 and y = 10.
5. Check: |-9| + 1 = 10 and -9 + 2(10) = 11.

Answer: A) 10.

Why the wrong choices are wrong:
- B) -9: the x-coordinate of the right crossing; the question asks for y.
- C) 4: the y-coordinate of the other solution, (3, 4), which has x > 0.
- D) 1: the bottom of the V at (0, 1), which is not on the line: 0 + 2(1) = 2, not 11.

## Traps to call out
- `wrong_quantity` at 0:45: choice A in worked example 1 gives x when the question asks for y.
- `wrong_quantity` at 1:55: choice B in worked example 2 gives the x-coordinate -9 when the question asks for y.
- `partial_check` at 0:00 and 1:55: choice C in worked example 2 comes from a real solution, (3, 4), but skips the condition x < 0.

## Visuals
- Blueprint grid background; Desmos expression list on the left, graph on the right.
- 0:00 Question card for worked example 2. Ace (official rig) clicks the first gray dot he sees, (3, 4), and points at choice C, nonverbal.
- 0:20 Two lines in two colors; the crossing point pulses. Two checkmarks pop beside it, one per equation.
- 0:45 Window x from -2 to 12, y from -8 to 12. Gray dot (6, 5). The y-coordinate is highlighted in green, the x in gray. Callout: "Asked for y."
- 1:55 Window x from -12 to 6, y from -2 to 12. The V shape y = |x| + 1 and the line x + 2y = 11. Gray dots at (-9, 10) and (3, 4). The region x < 0 is lightly shaded, so only the left dot sits in it. Ace looks at the shading, then moves his pointer from C to A.
- 3:10 Three mini graphs labeled "cross once: 1", "parallel: 0", "same line: infinitely many", plus a fourth with two curves crossing twice, labeled "curves: count the dots".
- 3:30 Recap card: "Type as printed. Click the crossing. Answer what was asked." Ace gives one nod of approval (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `y=2x-7`. Line 2: `y=-x+11`. Click a line, then the gray dot: (6, 5).
2. Clear both lines. Line 1: `y=abs(x)+1`. Line 2: `x+2y=11`. Students see a V shape and a line drawn straight from standard form.
3. Zoom out until both crossings show. Click a graph: gray dots at (-9, 10) and (3, 4).

## Practice prompt
y = 2^x
y = 1 - x
How many solutions does the system of equations above have?
A) None
B) Exactly two
C) Infinitely many
D) Exactly one

Answer: D) Exactly one. Graph both and click either graph: one gray dot, at (0, 1). Check: 2^0 = 1 and 1 - 0 = 1. The curve rises everywhere and the line falls everywhere, so once they cross they can never meet again. A) None misses the dot on the y-axis. B) Exactly two would need the graphs to turn back toward each other. C) Infinitely many would need the same graph twice.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
