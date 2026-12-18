---
video_id: BOTH-MATH-U06-S07-DESMOS-01
title: Key features of graphs, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S07, BOTH-MATH-U00-S10]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student uses Desmos to find the maximum of a function on a restricted interval by clicking the curve's labeled points and comparing them with the endpoints.

## Concepts
- Clicking a curve in Desmos shows its key points in gray: intercepts, relative maximums and relative minimums.
- A relative maximum is a point higher than everything near it. On a restricted interval, the overall maximum is the largest of the relative maximums and the endpoint values.
- Curly braces after an expression restrict the domain, for example {-3 <= x <= 2}.
- The maximum value of a function is a y-value (an output), not the x where it happens.

## Prerequisites
BOTH-MATH-U00-S10-DESMOS-01 (reading key points in Desmos), BOTH-MATH-U06-S07-EXP-01 (Interpreting graphs and key features).

## Outline
- 0:00 The question on screen. A cubic with no easy way to find its peak by hand.
- 0:20 Type f(x) and restrict it to the interval.
- 0:45 Click the curve: a relative maximum at (-1, 7).
- 1:15 Check the endpoints: f(-3) = -25 and f(2) = -20.
- 1:45 The largest output is 7. The answer is the y-value.
- 2:10 Why each wrong choice is tempting.
- 2:35 Recap and practice prompt.

## Script notes
- A cubic like this does not have a vertex formula you would use on these tests. Desmos finds the turning point for you.
- A restricted interval means only part of the graph counts. Typing {-3 <= x <= 2} after the function draws just that piece.
- The highest point of that piece is either a peak inside the interval or one of its ends. Here the peak (-1, 7) is higher than both ends, (-3, -25) and (2, -20).
- The question asks for the maximum value of f, which is an output: 7. The -1 is where it happens.
- On the SAT, Desmos is in Bluebook for the whole Math section. On the ACT, online testers have it built in; paper testers use a permitted handheld calculator's table or graph.

## Worked examples
### Worked example 1 (test level)
On screen: Let f(x) = x^3 - 3x^2 - 9x + 2. What is the maximum value of f(x) for -3 <= x <= 2?
A. -1
B. 2
C. 7
D. -20
- Type `f(x)=x^3-3x^2-9x+2{-3<=x<=2}`.
- Click the curve: a relative maximum appears at (-1, 7).
- Check the endpoints with `f(-3)` and `f(2)`: Desmos shows -25 and -20.
- By hand, f(-1) = -1 - 3 + 9 + 2 = 7.
- Largest output on the interval: 7.
- Answer: C (7).
- A: -1 is the x-value where the maximum happens. B: 2 is f(0), the y-intercept. D: -20 is f(2), the value at the right endpoint, not the highest point.

## Traps to call out
- `wrong_quantity` at 1:45: choice A gives the x-coordinate of the maximum.
- `wrong_feature` at 2:10: choice B gives the y-intercept instead of the maximum.

## Visuals
- 0:00 Blueprint grid. Question card with all four choices. Ace stares at the cubic, then shrugs.
- 0:20 Desmos panel, window x from -4 to 3, y from -30 to 12. Only the piece of the cubic from x = -3 to x = 2 is drawn.
- 0:45 Gray point labeled (-1, 7) with the word "relative max".
- 1:15 Endpoint dots at (-3, -25) and (2, -20). Lines `f(-3)` = -25 and `f(2)` = -20 in the expression list.
- 1:45 Callout on the 7 in (-1, 7): "maximum value = y". Ace gives one small fist pump and taps C.
- 2:10 Choice strip with one-line reasons under A, B and D.
- 2:35 Recap card: "Restrict. Click. Compare with the ends. Report the y-value." Then the practice prompt card.

## Desmos segment
1. Line 1 type: `f(x)=x^3-3x^2-9x+2{-3<=x<=2}` (type <= and Desmos turns it into the symbol; the braces restrict the graph). Only the piece from x = -3 to x = 2 appears.
2. Click the curve. Gray points appear, including the relative maximum (-1, 7) and the y-intercept (0, 2).
3. Line 2 type: `f(-3)`. Desmos shows = -25.
4. Line 3 type: `f(2)`. Desmos shows = -20.
5. Compare the outputs 7, -25 and -20. The maximum value is 7.

## Practice prompt
Let f(x) = x^3 - 12x. The graph of y = f(x) has a relative minimum at a point with a positive x-coordinate. What is the y-coordinate of that relative minimum? (Enter your answer.)
Answer: -16. Graph `f(x)=x^3-12x` and click the low turning point to the right of the y-axis: (2, -16). Check: f(2) = 8 - 24 = -16.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
