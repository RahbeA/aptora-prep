---
video_id: BOTH-MATH-U05-S01-DESMOS-01
title: Solving quadratics by factoring, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S01, BOTH-MATH-U00-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a quadratic equation in Desmos by graphing y = (the quadratic) and reading the x-intercepts, and can turn a decimal intercept into the matching fraction choice.

## Concepts
The solutions of ax^2 + bx + c = 0 are the zeros of y = ax^2 + bx + c: the x-values where the parabola meets the x-axis.
Clicking a parabola shows gray dots at its x-intercepts; clicking a dot shows its coordinates.
Desmos shows decimals, so match -2.5 to -5/2.
If the equation is not 0 on one side, either move everything over first or graph each side and use the crossings.
The factored form gives the same answers, so Desmos is also a check.

## Prerequisites
BOTH-MATH-U00-S04 (video BOTH-MATH-U00-S04-DESMOS-01). BOTH-MATH-U05-S01 (video BOTH-MATH-U05-S01-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace tries to factor, gets tangled in a 2x, and reaches for the calculator
- 0:15 Idea: solutions of the equation are the x-intercepts of the parabola
- 0:30 Keystrokes for y = 2x^2 - x - 15
- 0:55 Click the x-intercepts: (-2.5, 0) and (3, 0)
- 1:25 Match -2.5 to choice B, -5/2
- 1:45 By-hand check by factoring, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- A zero of a function is an input that makes the output 0. On the graph, zeros are where the curve touches or crosses the x-axis. Those x-values are exactly the solutions of 2x^2 - x - 15 = 0.
- Type the left side as y = 2x^2 - x - 15. Use the caret key (^) for the exponent, then the right arrow to come back down before typing - x.
- Click the parabola. Gray dots appear at the two x-intercepts, the y-intercept and the vertex. Click the two on the x-axis: they read (-2.5, 0) and (3, 0).
- -2.5 equals -5/2. Choices often use fractions, so convert before you choose.
- By hand: a times c is 2 times -15 = -30; the pair -6 and 5 multiplies to -30 and adds to -1. Split: 2x^2 - 6x + 5x - 15 = 2x(x - 3) + 5(x - 3) = (2x + 5)(x - 3).
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld, so know the factoring too.

## Worked examples
### Worked example 1 (test level)
On screen:
2x^2 - x - 15 = 0
Which of the following is a solution to the equation above?
A) -3
B) -5/2
C) 5/2
D) 5

Steps in Desmos:
1. Line 1: y = 2x^2 - x - 15.
2. Click the parabola; click the gray dots on the x-axis. They read (-2.5, 0) and (3, 0).
3. The solutions are x = -2.5 and x = 3. Only -2.5 is listed, as -5/2.

Answer: B) -5/2.

By-hand check: (2x + 5)(x - 3) = 0 gives 2x + 5 = 0, so x = -5/2, or x = 3. Substitute -5/2: 2(25/4) + 5/2 - 15 = 25/2 + 5/2 - 30/2 = 0.

Why the wrong choices are wrong:
- A) -3: the right root with the wrong sign, from reading (x - 3) as x = -3. Check: 18 + 3 - 15 = 6, not 0.
- C) 5/2: from 2x + 5 = 0, forgetting to change the sign. Check: 12.5 - 2.5 - 15 = -5, not 0.
- D) 5: takes the 5 from 2x + 5 without solving the factor. Check: 50 - 5 - 15 = 30, not 0.

## Traps to call out
- `sign_error` at 1:45: solving 2x + 5 = 0 as x = 5/2 (choice C) or reading (x - 3) as x = -3 (choice A).
- `missed_root` at 0:55: clicking only one intercept, then finding it is not a choice and panicking.

## Visuals
- 0:00 Question card. Ace writes (2x ...)(x ...), crosses it out, and turns to the calculator icon.
- 0:30 Desmos screen, keystrokes shown in a key-press ticker at the bottom. Parabola in blue.
- 0:55 Window x from -6 to 6, y from -20 to 10. Gray dots at (-2.5, 0) and (3, 0) with labels open; vertex dot at (0.25, -15.125) left unlabeled.
- 1:25 Callout: "-2.5 = -5/2". Ace slides a card reading -2.5 onto choice B.
- 1:45 By-hand panel: a times c box "-30", the pair -6 and 5, the grouping lines, and (2x + 5)(x - 3) = 0.
- 2:35 Recap card: "Graph it. Click where it hits the x-axis. Match decimals to fractions."

## Desmos segment
1. Line 1 type: `y=2x^2-x-15`. After typing the 2 in the exponent, press the right arrow once to leave the exponent, then type -x-15. A blue upward parabola appears.
2. Zoom out until the bottom of the parabola shows (vertex near y = -15), or set the window to x from -6 to 6 and y from -20 to 10 with the wrench icon.
3. Click the parabola. Gray dots appear. Click the dot on the left of the x-axis: it reads (-2.5, 0). Click the dot on the right: it reads (3, 0).
4. Read the answers: x = -2.5 and x = 3. Match -2.5 to choice B, -5/2.
5. Optional exact check: on line 2 type `2(-5/2)^2-(-5/2)-15`. Desmos shows = 0.

## Practice prompt
What is the negative solution to x^2 + 2x - 48 = 0?

Answer: -8. In Desmos, graph y = x^2 + 2x - 48; the x-intercepts are (-8, 0) and (6, 0). By hand: the pair 8 and -6 has product -48 and sum 2, so (x + 8)(x - 6) = 0, giving x = -8 or x = 6. Check: 64 - 16 - 48 = 0.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
