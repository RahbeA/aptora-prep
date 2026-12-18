---
video_id: ACT-MATH-U02-S08-DESMOS-01
title: Rational functions and asymptotes, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S08, BOTH-MATH-U00-S10]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a rational function in Desmos, see the vertical asymptote where the graph splits, confirm the horizontal asymptote with a table of far-out values, and use typed values near a suspicious x to tell a hole from an asymptote.

## Concepts
Type the function with a fraction bar: / starts a fraction, and the whole top and the whole bottom each go in their own part.
A vertical asymptote shows where the graph splits, shooting up on one side and down on the other.
The horizontal asymptote is the height the graph levels off toward far to the left and right; a table with very large and very negative x-values shows it as numbers.
A hole is a single missing point, so the graph does not show it clearly. Values just left and right of the x stay close together at a hole and blow up at an asymptote.
Factor by hand to confirm what the graph suggests.

## Prerequisites
BOTH-MATH-U00-S10 (video BOTH-MATH-U00-S10-DESMOS-01). ACT-MATH-U02-S08 (video ACT-MATH-U02-S08-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace sets the bottom equal to 0, gets x = 1 and x = -1, and frowns at "exactly one"
- 0:15 Keystrokes: define f(x) with a fraction bar
- 0:40 The graph splits at x = -1; at x = 1 it looks unbroken
- 1:00 Table: far-out x-values level off near 2
- 1:25 Table: values just beside x = -1 blow up; values beside x = 1 stay near 2.5; f(1) is undefined
- 1:50 By-hand check by factoring, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Type the function as f(x)= so you can ask Desmos for values later. When you type / after the closing parenthesis of the top, Desmos moves the whole top into the numerator. Then type the bottom inside parentheses.
- A vertical asymptote is a vertical line the graph runs alongside, heading up or down without end. In Desmos it shows as a split: one branch dives down on one side and the other shoots up on the other side.
- A horizontal asymptote is a horizontal line y = b that the graph levels off toward far out. A table makes this exact: with x_1 values like 1000 and -1000, the f(x_1) column fills with numbers very close to 2.
- A hole is a point the function skips because a factor canceled. Desmos draws the curve right through it, so it is easy to miss. The table test: at a hole, values just left and right (0.999 and 1.001) are close to each other; at an asymptote (-1.001 and -0.999) they are huge with opposite signs.
- Typing f(1) on its own line shows that f is undefined there, because the original bottom is 0. (Script note: confirm the exact word Desmos shows for an undefined value while recording.)
- ACT: Desmos is built in for online testers; paper testers bring a permitted calculator, so know the factoring method too.

## Worked examples
### Worked example 1 (test level)
On screen:
f(x) = (2x^2 + x - 3) / (x^2 - 1)
The graph of the function f above has exactly one vertical asymptote. Which of the following gives the vertical asymptote and the horizontal asymptote of the graph of f?
A. x = -1 and y = 2
B. x = 1 and y = 2
C. x = -1 and y = 0
D. x = -1 and y = 3

Steps in Desmos:
1. Line 1: f(x) = (2x^2 + x - 3) / (x^2 - 1). The graph splits at x = -1 and looks unbroken at x = 1.
2. Table with x_1 values 1000 and -1000 and header f(x_1): about 2.001 and 1.999. The graph levels off at y = 2.
3. Table rows -1.001 and -0.999: about -998 and 1002, opposite signs and huge, so x = -1 is an asymptote.
4. Table rows 0.999 and 1.001: about 2.50025 and 2.49975, both near 2.5, so x = 1 is a hole, not an asymptote. Typing f(1) shows it is undefined.

Answer: A (x = -1 and y = 2).

By-hand check: 2x^2 + x - 3 = (2x + 3)(x - 1) and x^2 - 1 = (x - 1)(x + 1). The x - 1 cancels: f(x) = (2x + 3) / (x + 1) for x not equal to 1. Hole at (1, 5/2); vertical asymptote x = -1. Degrees 2 and 2, so the horizontal asymptote is y = 2 / 1 = 2.

Why the wrong choices are wrong:
- B: x = 1 is the hole. x - 1 cancels, so the graph does not blow up there.
- C: y = 0 is the rule for a top degree smaller than the bottom's; here the degrees are equal.
- D: y = 3 is the y-intercept, f(0) = -3 / -1 = 3, not the horizontal asymptote.

## Traps to call out
- `hole_vs_asymptote` at 0:00 and 1:25: setting the bottom to 0 and stopping gives x = 1 as an asymptote (choice B).
- `horizontal_asymptote_rule` at 1:50: choice C uses y = 0 with equal degrees.
- `wrong_feature` at 1:50: choice D gives the y-intercept instead of the asymptote.

## Visuals
- 0:00 Question card. Ace writes "x^2 - 1 = 0, x = 1 or -1", reads "exactly one", and scratches his head.
- 0:15 Desmos expression list with the key-press ticker at the bottom. Window x from -6 to 6, y from -10 to 10.
- 0:40 The curve with a dashed guide line drawn at x = -1 (added for the video, labeled "split") and an arrow at x = 1 labeled "looks fine here".
- 1:00 Table panel: x_1 column 1000, -1000; f(x_1) column about 2.001 and 1.999. A dashed guide at y = 2 appears on the graph.
- 1:25 Table rows added: -1.001, -0.999, 0.999, 1.001 with their values. The -998 and 1002 cells glow red ("blows up"); the 2.50025 and 2.49975 cells glow green ("stays close"). Line f(1) with its undefined readout. An open circle is drawn at (1, 2.5) for the video. Ace circles A.
- 1:50 By-hand panel: the factored fraction with x - 1 crossed out in orange, then "hole (1, 5/2)", "VA x = -1", "HA y = 2".
- 2:35 Recap card: "Split = vertical asymptote. Far-out table = horizontal asymptote. Values beside x: close means hole, huge means asymptote."

## Desmos segment
1. Line 1 type: `f(x)=(2x^2+x-3)/(x^2-1)`. After typing the 3 and the closing parenthesis, typing / moves the top into the numerator; then type `(x^2-1)` in the bottom. Press the right arrow to leave the exponent after each ^2. Students see two pieces: a branch on the left of x = -1 and a branch on the right that passes smoothly through x = 1.
2. Add a table from the + menu. In the x_1 column type 1000 and -1000. Click the second column header and type `f(x_1)`. The column fills with about 2.000999 and 1.998999.
3. Add rows to the same table: -1.001, -0.999, 0.999, 1.001. The f(x_1) column shows about -998, 1002, 2.50025 and 2.49975.
4. On a new line type `f(1)`: Desmos shows that it is undefined.
5. Optional: type `y=2` to draw the horizontal asymptote as a line and watch both ends of the graph hug it.

## Practice prompt
What is the horizontal asymptote of the graph of g(x) = (6 - 4x) / (2x + 5)?
A. y = 2
B. y = -2
C. y = 6/5
D. y = 3
Answer: B (y = -2). In Desmos, define g and make a table with x_1 values 1000 and -1000; the g(x_1) column shows about -1.992 and -2.008, both near -2. By hand: the degrees are equal, and the leading coefficients are -4 on top and 2 on the bottom, so y = -4 / 2 = -2. A drops the negative sign of -4x. C divides the constants 6 and 5. D divides 6 by 2, using the constant instead of the leading coefficient.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
