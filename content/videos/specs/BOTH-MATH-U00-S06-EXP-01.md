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
The student can turn an unknown constant into a Desmos slider, drag it to see how the number of solutions changes, and type each answer choice into the slider to find the one that works.

## Concepts
A constant like k is a fixed number the question has not told you.
Type the equations with k in them, and Desmos offers an "add slider" button for k.
Drag the slider to see the pattern; type a value into the slider box to test it exactly.
Two lines: crossing once is one solution, parallel and different is none, the same line is infinitely many.
Equal slopes are not the end of the check: compare the intercepts to tell "none" from "infinitely many."
A parabola and a line: two crossings, one touching point, or none.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01); BOTH-MATH-U03-S02 (helpful).

## Outline
- 0:00 Hook: worked example 1 on screen; Ace matches the slopes, writes "no solution" and stops
- 0:20 Concept: a slider turns "what value of k" into "drag and look"
- 0:45 Worked example 1 (easy): infinitely many solutions; equal slopes and equal intercepts
- 1:50 Concept: counting crossings of a parabola and a line
- 2:10 Worked example 2 (test level): a line that just touches a parabola
- 3:25 Recap and practice prompt

## Script notes
- A constant is a number that does not change within the problem, even though the problem has not told you its value. A slider lets you try every value of the constant and watch the graph respond.
- Dragging shows the pattern: a line turning, a parabola sliding up and down. Typing a value into the box next to the slider tests one answer choice exactly, so you never have to stop a drag at the right spot by hand.
- Two lines with different slopes always cross once. Two lines with the same slope either never meet (different intercepts) or lie on top of each other (same intercept). On the graph, "same line" looks like one line, because the second sits exactly on the first.
- A line and a parabola can cross twice, touch once, or miss. "Exactly one solution" means the line just touches the parabola.
- By hand, a quadratic equation ax^2 + bx + c = 0 has exactly one solution when its discriminant b^2 - 4ac equals 0.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
2x + y = 4
6x + ky = 12
In the system of equations above, k is a constant. For what value of k does the system have infinitely many solutions?
A) 1/3
B) 3
C) 12
D) 6

Steps:
1. Line 1: 2x+y=4. Line 2: 6x+ky=12. Click "add slider" for k.
2. Drag k: for most values the lines cross once.
3. Type each choice into the slider box. At k = 3 the second line disappears onto the first: one line on screen.
4. By hand: 3 times the first equation is 6x + 3y = 12, which is the second equation when k = 3. Same line, so infinitely many solutions.

Answer: B) 3.

Why the wrong choices are wrong:
- A) 1/3: flips the scale factor. With k = 1/3 the second line has slope -18, so it crosses the first line once.
- C) 12: copies the constant on the right side. With k = 12 the second line is y = 1 - 0.5x, which crosses the first line once.
- D) 6: copies the x-coefficient. With k = 6 the second line is y = 2 - x, which crosses the first line once.

### Worked example 2 (test level)
On screen:
y = -x^2 + 6
y = 2x + k
In the system of equations above, k is a constant. For what value of k does the system have exactly one solution?
A) 5
B) -1
C) 6
D) 7

Steps:
1. Line 1: y=-x^2, right arrow, +6. Line 2: y=2x+k. Add a slider for k.
2. Drag k up from 0: two crossings, then a single touching point, then no crossings.
3. Type k = 7: the line touches the parabola once, at (-1, 5).
4. By hand: -x^2 + 6 = 2x + k gives x^2 + 2x + (k - 6) = 0. One solution when 2^2 - 4(1)(k - 6) = 0, so 4 = 4k - 24 and k = 7.
5. Check: x^2 + 2x + 1 = 0 gives x = -1 only, and y = -1 + 6 = 5.

Answer: D) 7.

Why the wrong choices are wrong:
- A) 5: the y-coordinate of the touching point, not the value of k.
- B) -1: the x-coordinate of the touching point.
- C) 6: the top of the parabola. With k = 6 the line passes through (0, 6) and crosses the parabola twice.

## Traps to call out
- `partial_check` at 0:00 and 0:45: in worked example 1, matching the slopes is only half the check; comparing intercepts decides between none and infinitely many. Choices A, C and D each match one number from the first equation without making the two lines the same.
- `wrong_quantity` at 2:10: choices A and B in worked example 2 are the coordinates of the touching point, not k.

## Visuals
- Blueprint grid background; Desmos expression list with a slider on the left, graph on the right.
- 0:00 Question card for worked example 1. Ace (official rig) writes "same slope" on a notepad, shrugs, and writes "no solution", nonverbal.
- 0:20 A slider bar under line 2 with the label k. The second line turns as the slider moves.
- 0:45 Window x from -4 to 6, y from -6 to 8. Slider typed to 3: the two colored lines merge into one striped line. Callout: "Same slope AND same intercept: infinitely many." Ace crosses out "no solution".
- 1:50 Three mini graphs: a line crossing a parabola twice, touching it once, missing it.
- 2:10 Window x from -5 to 5, y from -6 to 9. Parabola y = -x^2 + 6 and the line y = 2x + k as k is dragged from 0 to 10. At k = 7 a single gray dot at (-1, 5) glows.
- 3:25 Recap card: "Slider, drag, then type each choice." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `2x+y=4`. Line 2: `6x+ky=12`. Click "add slider" under line 2.
2. Click the slider's number and type each choice: 1/3, 3, 12, 6. Only 3 makes a single line on screen.
3. Clear. Line 1: `y=-x^2`, right arrow, `+6`. Line 2: `y=2x+k`, add slider.
4. Drag k from 0 to 10, then type 7: one gray dot at (-1, 5).

## Practice prompt
kx + 3y = 9
4x - y = 2
In the system of equations above, k is a constant. For which of the following values of k does the system have no solution?
A) 12
B) 4
C) -12
D) -4

Answer: C) -12. Make k a slider and type each choice: only k = -12 makes the lines parallel. By hand: the second line is y = 4x - 2, and the first is y = -(k/3)x + 3. Equal slopes need -k/3 = 4, so k = -12. The intercepts are 3 and -2, different, so the lines never meet. A) 12 gives slope -4, B) 4 gives slope -4/3, and D) -4 gives slope 4/3; each crosses the second line once.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
