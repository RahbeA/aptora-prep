---
video_id: BOTH-MATH-U05-S02-DESMOS-01
title: The quadratic formula and the discriminant, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S02, BOTH-MATH-U00-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can use a Desmos slider to see how many real solutions a quadratic has as a constant changes, and confirm the count with the discriminant.

## Concepts
The number of real solutions of ax^2 + bx + c = 0 equals the number of times y = ax^2 + bx + c meets the x-axis.
A slider lets a letter like c change while the graph updates.
The discriminant b^2 - 4ac gives the count exactly: positive means two, zero means one, negative means none.
The graph shows the pattern; the discriminant gives the exact cutoff.

## Prerequisites
BOTH-MATH-U00-S04 (video BOTH-MATH-U00-S04-DESMOS-01). BOTH-MATH-U05-S02 (video BOTH-MATH-U05-S02-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace stares at four values of c and taps the calculator icon
- 0:15 Idea: real solutions are x-axis hits
- 0:30 Keystrokes: y = x^2 + 6x + c and the slider for c
- 0:55 Drag c through each choice: -9, 0, 9, 10
- 1:35 At c = 10 the parabola floats above the axis: no real solutions
- 1:55 Discriminant check, typed in Desmos
- 2:35 Recap and practice prompt

## Script notes
- A real solution is a real number x that makes the equation true. On the graph of y = x^2 + 6x + c, it is a point where the parabola meets the x-axis.
- When you type a letter Desmos does not know, like c, it offers to add a slider. Click "c" on the slider prompt. Then type each choice into the slider's value box, or drag it.
- c = -9: two crossings. c = 0: two crossings, at x = -6 and x = 0. c = 9: the vertex sits exactly on the axis at (-3, 0), one solution. c = 10: the vertex is at (-3, 1), above the axis, so no crossings.
- Discriminant: b^2 - 4ac with a = 1 and b = 6 is 36 - 4c. It is negative when c > 9, so c = 10 is the only choice with no real solutions.
- The question asks about no real solutions, not exactly one; c = 9 is the boundary, not the answer.

## Worked examples
### Worked example 1 (test level)
On screen:
In the equation x^2 + 6x + c = 0, c is a constant. For which of the following values of c does the equation have no real solutions?
A) -9
B) 0
C) 9
D) 10

Steps in Desmos:
1. Line 1: y = x^2 + 6x + c, and add the slider for c.
2. Set c to -9, then 0, then 9, then 10, watching the x-axis.
3. Only at c = 10 does the parabola stay entirely above the x-axis; its lowest point is (-3, 1).

Answer: D) 10.

Discriminant check: 36 - 4c. For c = 10: 36 - 40 = -4, negative, so no real solutions.

Why the wrong choices are wrong:
- A) -9: 36 + 36 = 72, positive, two real solutions.
- B) 0: 36 - 0 = 36, positive, two real solutions (x = 0 and x = -6).
- C) 9: 36 - 36 = 0, exactly one real solution, x = -3. Tempting because it is the cutoff value.

## Traps to call out
- `wrong_quantity` at 1:35: choosing c = 9, the value for exactly one solution, when the question asks for none (choice C).
- `formula_error` at 1:55: computing the discriminant as b - 4ac or forgetting to square b.

## Visuals
- 0:00 Question card. Ace looks at the four values, then taps the calculator icon.
- 0:30 Desmos screen with the key-press ticker. Parabola in blue, slider for c from -10 to 10 below line 1.
- 0:55 Window x from -10 to 4, y from -12 to 12. Four quick snapshots as c changes, each labeled with its count of x-axis hits: 2, 2, 1, 0.
- 1:35 c = 10 frame: vertex dot at (-3, 1) with its label open and a callout "Never touches the x-axis". Ace pumps a fist once.
- 1:55 Line 2 shows 36 - 4c with the slider value, reading -4 at c = 10.
- 2:35 Recap card: "Slider for the constant. Count x-axis hits. Confirm with b^2 - 4ac."

## Desmos segment
1. Line 1 type: `y=x^2+6x+c`. Press the right arrow after the 2 in the exponent before typing +6x+c. A prompt appears: "add slider: c". Click "c". A slider appears under line 1.
2. Set the window to x from -10 to 4 and y from -12 to 12 with the wrench icon.
3. Click the slider value and type -9: the parabola crosses the x-axis twice (near x = -7.24 and x = 1.24).
4. Type 0: it crosses at (-6, 0) and (0, 0).
5. Type 9: it touches the x-axis once at (-3, 0).
6. Type 10: the lowest point is (-3, 1); the parabola does not reach the x-axis. This is the answer.
7. Line 2 type: `36-4c`. Desmos shows the discriminant for the current slider value: -4 when c = 10.

## Practice prompt
What is the larger solution to x^2 - 3x - 5 = 0, rounded to the nearest tenth?

Answer: 4.2. In Desmos, graph y = x^2 - 3x - 5 and click the right x-intercept: about (4.193, 0). By the formula: a = 1, b = -3, c = -5, discriminant 9 + 20 = 29, so x = (3 plus or minus the square root of 29)/2. The square root of 29 is about 5.385, so the larger solution is about 8.385/2 = 4.193, which rounds to 4.2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
