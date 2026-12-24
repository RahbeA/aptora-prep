---
video_id: BOTH-MATH-U00-S06-EXP-01
title: Sliders for 'what value of k' and solution-count questions
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S06]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can turn an unknown constant into a Desmos slider, drag it to see how the number of solutions changes, and set the slider to each answer choice to find the one that works.

## Concepts
A constant like k is a fixed number the question has not told you.
Type the equations with k in them, and Desmos offers an "add slider" button for k.
Drag the slider to see the pattern; then set the slider to each answer choice to test it exactly.
Two lines: crossing once is one solution, parallel and different is none, the same line is infinitely many.
Equal slopes are not the end of the check: compare the intercepts to tell "none" from "infinitely many."
A curve and a flat line y = k: two crossings, one touching point (at the curve's top, bottom or corner), or none.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01); BOTH-MATH-U03-S02 (helpful).

## Outline
- 0:00 Hook: worked example 2 on screen; Ace sees the flat line touch the V at k = -2 and picks choice A
- 0:20 Concept: a slider turns "what value of k" into "drag and look"
- 0:45 Worked example 1 (easy): slide a flat line until it just touches a circle
- 1:45 Concept: "meets the graph" is not the same as "meets it twice"; count the crossings
- 2:05 Worked example 2 (test level): a V-shaped graph and a flat line, exactly two solutions
- 3:25 Recap and practice prompt

## Script notes
- A constant is a number that does not change within the problem, even though the problem has not told you its value. A slider lets you try every value of the constant and watch the graph respond.
- Dragging shows the pattern: a line turning, a flat line sliding up and down. To test a choice exactly, set the slider to that choice: click the number next to k and type it in. You never have to stop a drag at the right spot by hand.
- Two lines with different slopes always cross once. Two lines with the same slope either never meet (different intercepts) or lie on top of each other (same intercept). On the graph, "same line" looks like one line, because the second sits exactly on the first.
- A flat line y = k and a circle can cross twice, touch once, or miss. It touches only at the very top or very bottom of the circle, so the touching value of k is the height of the top or bottom point. For a circle centered at the origin, that height is the radius r, the square root of the number on the right side.
- A V-shaped graph like y = |x + 1| - 2 works the same way: above the corner a flat line crosses twice, at the corner it touches once, below the corner it misses.
- By hand, the touching value comes from the graph's top, bottom or corner: no algebra beyond reading the equation.
- Setting the slider so two lines cross at a given x is another use of the same tool.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
x^2 + y^2 = 16
y = k
In the system of equations above, k is a positive constant. For what value of k does the system have exactly one solution?
A) 16
B) 4
C) 2
D) 8

Steps:
1. Line 1: x^2+y^2=16 (right arrow after each exponent). Line 2: y=k. Click "add slider" for k.
2. Drag k up from 0: the flat line crosses the circle twice, then just touches its top, then misses it.
3. Set the slider to each choice. At k = 4 the line touches the circle once, at (0, 4).
4. By hand: the circle is centered at (0, 0) with radius sqrt(16) = 4, so its top point is (0, 4). Check: y = 4 gives x^2 = 0, so x = 0 only.

Answer: B) 4.

Why the wrong choices are wrong:
- A) 16: the number on the right side, r^2, not the radius. The line y = 16 is far above the circle and never meets it.
- C) 2: half the radius. The line y = 2 crosses the circle twice.
- D) 8: the diameter. The line y = 8 misses the circle.

### Worked example 2 (test level)
On screen:
y = |x + 1| - 2
y = k
In the system of equations above, k is a constant. For which of the following values of k does the system have exactly two solutions?
A) -2
B) -3
C) 1
D) -4

Steps:
1. Line 1: y=|x+1|-2 (type abs( or the | key). Line 2: y=k. Add a slider for k.
2. Drag k: below the corner of the V, no crossings; at the corner, one touching point; above it, two crossings.
3. The corner is at (-1, -2). Set the slider to each choice: only k = 1 sits above -2, and the line crosses the V twice, at (-4, 1) and (2, 1).
4. By hand: |x + 1| - 2 = 1 gives |x + 1| = 3, so x + 1 = 3 or x + 1 = -3, giving x = 2 or x = -4. Two solutions.

Answer: C) 1.

Why the wrong choices are wrong:
- A) -2: the line meets the V, but only at its corner (-1, -2): one solution, not two.
- B) -3 and D) -4: the line sits below the corner and never meets the V: no solution. An absolute value is never negative, so |x + 1| - 2 is never below -2.

## Traps to call out
- `partial_check` at 0:00 and 2:05: choice A in worked example 2 makes the graphs meet, which checks only part of the condition; they meet once, and the question needs exactly two solutions.
- `forgot_root` at 0:45: choice A in worked example 1 uses 16, the radius squared, instead of the radius 4. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- Blueprint grid background; Desmos expression list with a slider on the left, graph on the right.
- 0:00 Question card for worked example 2. Ace (official rig) drags k, sees the flat line touch the corner of the V at k = -2, and points at choice A, nonverbal.
- 0:20 A slider bar under line 2 with the label k. The flat line slides up and down as the slider moves.
- 0:45 Window x from -6 to 6, y from -6 to 10. The circle x^2 + y^2 = 16. The slider is set to 2 (two gray dots), 8 and 16 (no dots, the line above the circle), then to 4: one gray dot at (0, 4) glows.
- 1:45 Card with three mini graphs of a V and a flat line: "above the corner: 2", "at the corner: 1", "below the corner: 0".
- 2:05 Window x from -7 to 5, y from -5 to 5. The V y = |x + 1| - 2 and the flat line. At k = -2 one dot at the corner; at k = 1 two dots, at (-4, 1) and (2, 1). Ace looks at the two dots and moves his pointer from A to C.
- 3:25 Recap card: "Slider, drag, then set it to each choice." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `x^2`, right arrow, `+y^2`, right arrow, `=16`. Line 2: `y=k`. Click "add slider" under line 2.
2. Click the slider's number and set it to each choice: 16, 4, 2, 8. Only 4 gives a single gray dot, at (0, 4).
3. Clear. Line 1: `y=abs(x+1)-2`. Line 2: `y=k`, add slider.
4. Drag k from -4 to 2, then set it to -2 (one dot at the corner) and to 1 (two dots, at (-4, 1) and (2, 1)).

## Practice prompt
y = 4x - 11
y = kx + 7
In the system of equations above, k is a constant. The graphs of the two equations intersect at a point with x-coordinate 6. What is the value of k?
A) 13
B) 6
C) 4
D) 1

Answer: D) 1. Make k a slider and set it to each choice: at k = 1 the lines cross at (6, 13). By hand: at x = 6 the first line has y = 4(6) - 11 = 13, so 13 = 6k + 7, and k = 1. A) 13 is the y-coordinate of the crossing. B) 6 is its x-coordinate. C) 4 copies the first line's slope; with equal slopes the lines are parallel and never cross.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
