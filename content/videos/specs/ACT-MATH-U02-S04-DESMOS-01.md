---
video_id: ACT-MATH-U02-S04-DESMOS-01
title: Logarithms and solving exponential equations, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S04, BOTH-MATH-U00-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve an exponential or log equation in Desmos by graphing each side as its own y = line and reading the x-coordinate of the crossing, including equations whose bases don't match.

## Concepts
Each side of the equation becomes its own graph: y = (left side) and y = (right side).
The solution is the x-coordinate of the crossing point, not the y-coordinate.
Put exponents in parentheses (or press the right arrow) so the whole exponent stays raised.
Type log_b for a base other than 10.
Where a log's inside is 0 or negative, the log graph doesn't exist, so extraneous roots never show up as crossings.

## Prerequisites
BOTH-MATH-U00-S02 (video BOTH-MATH-U00-S02-DESMOS-01). ACT-MATH-U02-S04 (video ACT-MATH-U02-S04-EXP-01).

## Outline
- 0:00 Hook: the question on screen. 2 and 5 have no common base, so matching bases fails. Ace tries to rewrite 5 as a power of 2 and gives up.
- 0:15 Idea: left side is one graph, right side is another, the crossing is the solution.
- 0:30 Keystrokes for both sides, with the exponents in parentheses.
- 0:55 Click the crossing: (2.513, 11.416). The answer is the x-value, about 2.51.
- 1:20 Log equations: type log_2, and see that no crossing appears where a log's inside is negative.
- 1:50 By-hand fallback with logs, and the wrong choices.
- 2:35 Recap and practice prompt.

## Script notes
- A solution is an x that makes both sides equal. Graph y = 2^(x + 1) and y = 5^(x - 1). Where the graphs meet, the two sides have the same height, so that x solves the equation.
- Read the x-coordinate. The y-coordinate, about 11.42, is the value both sides share there. The question asks for x.
- In Desmos, typing ^ starts an exponent, and everything typed next stays in the exponent until you press the right arrow. Typing the exponent in parentheses, like 2^(x+1), is the safe habit. Always look at the typeset expression before trusting it.
- These two curves cross only once. Both grow, but the 5^(x - 1) curve grows faster, so it starts below and ends above.
- For a log with base b, type log, then an underscore and the base, then the inside in parentheses: log_2(x). Desmos draws a log only where its inside is positive. So when algebra produces an extraneous root, there is simply no crossing there.
- By hand: take log of both sides. (x + 1) log 2 = (x - 1) log 5. Collect x: x(log 5 - log 2) = log 5 + log 2. The right side is log 10 = 1 and the left bracket is log 2.5, so x = 1/log(2.5), about 2.513.
- On the ACT: Desmos is built in for online testers. Paper testers bring a permitted calculator, so know the by-hand route too.

## Worked examples
### Worked example 1 (test level)
On screen:
2^(x + 1) = 5^(x - 1)
What is the solution to the equation above, to the nearest hundredth?
A. 2.51
B. 2.33
C. -1
D. 11.42

Steps in Desmos:
1. Line 1: y = 2^(x + 1).
2. Line 2: y = 5^(x - 1).
3. Click either curve; a gray dot appears where they cross. Click it: the label reads (2.513, 11.416).
4. The solution is the x-coordinate: about 2.51.

Answer: A (2.51).

By-hand check: take log of both sides: (x + 1) log 2 = (x - 1) log 5. Distribute: x log 2 + log 2 = x log 5 - log 5. Collect: log 2 + log 5 = x(log 5 - log 2), so log 10 = x log(5/2), and x = 1/log(2.5) = 1/0.398 = 2.513. Check: 2^3.513 and 5^1.513 are both about 11.42.

Why the wrong choices are wrong:
- B (2.33): treats the exponents like a proportion, (x + 1)/(x - 1) = 5/2, giving 7/3, about 2.33.
- C (-1): moves -log 5 across without changing its sign: log 2 - log 5 = x(log 5 - log 2), so x = -1.
- D (11.42): the y-coordinate of the crossing, the shared value of both sides, not x.

## Traps to call out
- `wrong_quantity` at 0:55: answering 11.42, the y-coordinate, instead of x (choice D).
- `sign_error` at 1:50: the by-hand slip that gives -1 (choice C).
- `wrong_operation` at 1:50: setting up a proportion from the bases and exponents (choice B).
- `extraneous_root` at 1:20: a log equation's algebra can produce a root that the graph shows is not a solution.

## Visuals
- 0:00 Question card. Ace writes "5 = 2^?" and shrugs, then looks at the calculator icon.
- 0:30 Desmos screen with a key-press ticker at the bottom. Curve 1 in blue, curve 2 in green. Window x from -2 to 5, y from -5 to 30.
- 0:55 Gray dot at (2.513, 11.416) with its label open. Callout: "x, about 2.51, is the answer. 11.42 is just the height." Ace points at 11.42, then follows the callout arrow down to the x-axis.
- 1:20 New graph: y = log_2(x + 1) + log_2(x - 1) in blue and y = 3 in green, window x from -6 to 10, y from -4 to 8. The curve starts just right of x = 1. One crossing at (3, 3). A ghost marker at x = -3 labeled "algebra says -3; no graph here".
- 1:50 By-hand panel: the log lines, ending in "x = 1/log(2.5), about 2.513". Red labels on B, C and D.
- 2:35 Recap card: "Left side = graph 1. Right side = graph 2. Read x at the crossing."

## Desmos segment
1. Line 1 type: `y=2^(x+1)`. The parentheses keep the whole x+1 in the exponent. Press the right arrow to leave the exponent. Students see an increasing curve through (0, 2).
2. Line 2 type: `y=5^(x-1)`, then the right arrow. Students see a steeper curve through (0, 0.2) and (1, 1).
3. Zoom so both curves fit: x from -2 to 5, y from -5 to 30.
4. Click either curve. A gray dot appears at the crossing; click it. Its label reads (2.513, 11.416).
5. Read the answer: x is about 2.51.
6. Log demo, new graph. Line 1 type: `y=log_2(x+1)+log_2(x-1)`: type log, then _2, press the right arrow to leave the subscript, then (x+1); then +, log, _2, right arrow, (x-1). Line 2 type: `y=3`. One crossing appears, at (3, 3). The curve does not exist for x <= 1, so the algebra's other root, -3, never appears. (By hand: (x + 1)(x - 1) = 2^3 = 8 gives x^2 = 9, so x = 3 or x = -3, and -3 makes log_2(-2).)
7. Script notes: confirm while recording that typing log then _2 gives a base-2 log in the current Desmos version, and that the crossing label shows 3 decimal places as written.

## Practice prompt
Solve log_2(x) + log_2(x - 6) = 4.

Answer: 8. In Desmos, graph y = log_2(x) + log_2(x - 6) and y = 4; they cross once, at (8, 4), so x = 8. By hand: combine to log_2(x(x - 6)) = 4, so x^2 - 6x = 16, x^2 - 6x - 16 = 0, (x - 8)(x + 2) = 0. x = -2 makes log_2(-2) undefined, so only 8 works. Check: log_2(8) + log_2(2) = 3 + 1 = 4.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
