---
video_id: ACT-MATH-U02-S01-DESMOS-01
title: Domain and range, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S01, BOTH-MATH-U00-S10]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a function in Desmos, spot domain limits from gaps or starting points in the graph, and read a range limit by clicking the highest or lowest point and checking it with a table.

## Concepts
Graph the function exactly as given, with y = in front.
A gap, a break or a place where the graph starts or stops marks a domain limit.
The highest or lowest point of the graph marks a range limit; clicking it shows its exact coordinates.
A table with x_1 and f(x_1) columns confirms values near that point.
Range uses the y-coordinate of the point, not the x-coordinate.

## Prerequisites
BOTH-MATH-U00-S10 (video BOTH-MATH-U00-S10-DESMOS-01). ACT-MATH-U02-S01 (video ACT-MATH-U02-S01-EXP-01).

## Outline
- 0:00 Hook: the question on screen. The function is in standard form, not vertex form, so the range is hidden. Ace squints at it.
- 0:15 Idea: the graph shows every output. The lowest point is where the range starts.
- 0:30 Keystrokes: define f(x) and see the parabola.
- 0:50 Click the curve, then the gray dot at the bottom: (-3, -7). The range limit is the y-value, -7.
- 1:15 Table check: f(-4), f(-3) and f(-2) give -5, -7, -5, so -7 really is the lowest.
- 1:35 Domain limits on the graph: a quick look at y = sqrt(x + 3), which starts at x = -3, and y = 1/(x - 4), which breaks apart at x = 4.
- 2:05 By-hand fallback: the vertex formula for x, then plug in. Why each wrong choice is wrong.
- 2:40 Recap and practice prompt.

## Script notes
- Desmos draws every output of the function. Reading the range means asking: what is the lowest height the graph reaches, and the highest?
- This parabola opens up because the x^2 coefficient, 2, is positive, so it has a lowest point and no highest point.
- When you click a curve, Desmos shows gray dots at special points such as intercepts and the turning point. Clicking the turning point's dot opens its label: (-3, -7). The range uses the second number, -7.
- To be sure the label isn't rounded, check with a table: make a table, put -4, -3 and -2 in the x_1 column, and type f(x_1) as the second column's header. The outputs -5, -7, -5 show -7 is the bottom, and both sides rise.
- Domain shows up as where the graph exists. A square root graph starts at a point and runs one way; the domain begins there. A fraction's graph splits apart at the x-value that makes the bottom 0. If the graph runs forever left and right with no gaps, the domain is all real numbers.
- By hand: for a parabola ax^2 + bx + c, the vertex x-value is the opposite of b divided by twice a. Here that is -12 divided by 4, which is -3, and f(-3) = 2(9) - 36 + 11 = -7.
- On the ACT: Desmos is built in for online testers. Paper testers bring a permitted calculator, so know the by-hand route too.

## Worked examples
### Worked example 1 (test level)
On screen: What is the range of f(x) = 2x^2 + 12x + 11?
A. y >= -3
B. y >= 11
C. y >= -7
D. y <= -7

Steps in Desmos:
1. Line 1: f(x) = 2x^2 + 12x + 11. A parabola opening up appears.
2. Click the curve, then click the gray dot at its lowest point. The label reads (-3, -7).
3. The graph's lowest height is -7 and it rises forever on both sides, so the range is y >= -7.
4. Table check: x_1 = -4, -3, -2 gives f(x_1) = -5, -7, -5.

Answer: C (y >= -7).

By-hand check: the vertex x-value is -12 divided by (2 x 2), which is -3. f(-3) = 2(9) + 12(-3) + 11 = 18 - 36 + 11 = -7. a = 2 > 0, so it opens up and y >= -7.

Why the wrong choices are wrong:
- A: -3 is the x-coordinate of the lowest point. Range is about y.
- B: 11 is the y-intercept, f(0). The graph dips well below it.
- D: points the inequality the wrong way. The parabola opens up, so outputs are at or above -7.

## Traps to call out
- `domain_range_swap` at 0:50: choice A reads the x-coordinate of the vertex as the range.
- `wrong_feature` at 2:05: choice B uses the y-intercept instead of the vertex.
- `wrong_inequality` at 2:05: choice D has the parabola opening down.

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D. Ace squints at "2x^2 + 12x + 11", nonverbal.
- 0:30 Desmos screen with a key-press ticker at the bottom. The parabola in blue. Window x from -8 to 3, y from -10 to 15.
- 0:50 Gray dot at (-3, -7) with its label open. A dashed horizontal line at y = -7 and the area above it tinted. Callout: "range starts at the y-value: -7". The x-value -3 gets a small "x, not range" tag.
- 1:15 Table panel: x_1 column -4, -3, -2 and f(x_1) column -5, -7, -5. The three points appear on the curve.
- 1:35 Two small graphs side by side: y = sqrt(x + 3), x from -5 to 6, y from -1 to 4, starting at (-3, 0), labeled "domain starts here: x >= -3"; and y = 1/(x - 4), x from -2 to 10, y from -6 to 6, splitting at x = 4, labeled "break: x != 4".
- 2:05 By-hand panel: "x = -12/(2 x 2) = -3", "f(-3) = 18 - 36 + 11 = -7". Red labels on A ("x-value"), B ("y-intercept") and D ("wrong way").
- 2:40 Recap card: "Graph it. Gaps and start points: domain. Highest and lowest y: range." Practice prompt card.

## Desmos segment
1. Line 1 type: `f(x)=2x^2` then press the right arrow to leave the exponent, then type `+12x+11`. Students see f(x) = 2x^2 + 12x + 11 typeset and a parabola opening up.
2. Click the parabola. Gray dots appear at its special points. Click the one at the bottom: the label reads (-3, -7).
3. Table: from the + menu, choose table. In the x_1 column type -4, -3 and -2. Click the second column's header and type `f(x_1)`. The column fills with -5, -7 and -5.
4. Domain demo, line 2 type: `y=sqrt(x+3)`. Typing sqrt makes a root symbol; x+3 goes under it. Press the right arrow to leave the root. The curve starts at (-3, 0) and runs right only.
5. Domain demo, line 3 type: `y=1/(x-4)`. The graph splits into two pieces on either side of x = 4.
6. Script notes: confirm while recording that the gray dot at the vertex appears on the first click of the parabola in the current Desmos version.

## Practice prompt
Use the graph or the vertex: what is the greatest value in the range of f(x) = -x^2 + 4x + 1?

Answer: 5. In Desmos, graph y = -x^2 + 4x + 1 and click its highest point: (2, 5), so the range is y <= 5 and the greatest value is 5. By hand: x = -4/(2(-1)) = 2, and f(2) = -4 + 8 + 1 = 5. The x-coordinate 2 is not the answer.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
