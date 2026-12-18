---
video_id: BOTH-MATH-U00-S10-DESMOS-01
title: Desmos keystrokes: Reading points and tables
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S10]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can get exact function values from Desmos three ways (typing f(a), building a table with a column like f(x_1), and clicking points on a graph) and use those values to answer the question.

## Concepts
Once f(x) is defined, typing f(5) on its own line shows the exact value.
A table with an x_1 column and a column headed f(x_1) fills in outputs for every input you list.
Clicking a graph shows gray dots at special points; clicking any other spot on the curve shows that point's coordinates, which may be rounded.
For values, prefer typed or table values; use clicked points for intercepts, intersections and turning points.
After reading values, finish the computation the question asks for.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01).

## Outline
- 0:00 Hook: the question on screen; Ace reads f(5) = 17 and stops there
- 0:15 Three ways to read values: type f(a), table, click the graph
- 0:35 Keystrokes: define f(x) = 2^x - 3x, then type f(5) and f(2)
- 1:00 Table: x_1 column 2 and 5, header f(x_1): 17 and -2
- 1:25 One line does it all: f(5)-f(2) shows 19
- 1:45 Clicking the graph: gray dots and a point you drag along the curve; why typed values are safer
- 2:05 By-hand check, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- f(5) means "the output when the input is 5." With f defined on line 1, typing f(5) on a new line shows = 17 at the right edge of that line.
- A table is the fastest way to get many outputs. Make a table from the + menu. The first column header is x_1. Click the second column header and type f(x_1): Desmos fills each row with f of that row's x_1.
- Clicking a curve shows gray dots at intercepts, turning points and intersections, and clicking those shows their coordinates. You can also click and hold elsewhere on the curve to trace along it, but those readouts depend on where you click and may be rounded, so for a specific input, type it.
- Desmos does arithmetic with function values: f(5)-f(2) on one line gives 19.
- Type exponents carefully: 2^x needs the caret. Typing 2x means 2 times x and gives a different function.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld, many of which also have a table feature.

## Worked examples
### Worked example 1 (test level)
On screen:
The function f is defined by f(x) = 2^x - 3x. What is the value of f(5) - f(2)?
A) -3
B) 15
C) 17
D) 19

Steps:
1. Line 1: f(x)=2^x, right arrow, -3x.
2. Line 2: f(5). Shows = 17. Line 3: f(2). Shows = -2.
3. Line 4: f(5)-f(2). Shows = 19.

Answer: D) 19.

By-hand check: f(5) = 32 - 15 = 17. f(2) = 4 - 6 = -2. 17 - (-2) = 19.

Why the wrong choices are wrong:
- A) -3: uses 2x instead of 2^x: f(5) = 10 - 15 = -5 and f(2) = 4 - 6 = -2, so -5 - (-2) = -3.
- B) 15: subtracts 2 instead of -2: 17 - 2 = 15.
- C) 17: stops at f(5) and never subtracts f(2).

## Traps to call out
- `partial_step` at 0:00: choice C stops at f(5).
- `sign_error` at 2:05: choice B, 17 - 2 instead of 17 - (-2).
- `substitution_error` at 2:05: choice A evaluates 2x instead of 2^x.

## Visuals
- 0:00 Question card. Ace finds f(5) = 17 on a notepad, circles C, and leans back.
- 0:35 Desmos expression list: f(x) = 2^x - 3x, f(5) = 17, f(2) = -2. Graph window x from -2 to 6, y from -6 to 20.
- 1:00 Table with headers x_1 and f(x_1); rows (2, -2) and (5, 17). The two rows appear as points on the curve.
- 1:25 One line f(5) - f(2) = 19 in a highlight box. Ace looks at "- f(2)", shrugs, and moves from C to D.
- 1:45 Click on the curve: gray dots at the minimum and at the x-intercepts; a hand-drawn arrow to a traced point with a rounded label, captioned "fine for a look, type it for a number".
- 2:05 By-hand arithmetic in two lines, with the parentheses around -2 highlighted.
- Recap card: "Type f(a). Table for many. Click for special points."

## Desmos segment
1. Line 1 type: `f(x)=2^x` then the right arrow, then `-3x`. Students see the curve, which dips below the x-axis and then rises steeply.
2. Line 2 type: `f(5)`. Shows = 17. Line 3 type: `f(2)`. Shows = -2.
3. Table: + menu, table. In the x_1 column enter 2 and 5. Click the second header and type `f(x_1)`. The column fills with -2 and 17, and the two points appear on the curve.
4. Line: `f(5)-f(2)`. Shows = 19.
5. Click the curve: gray dots appear at its special points (its x-intercepts and its lowest point). Click one to see coordinates (decimals).

## Practice prompt
The function g is defined by g(x) = x^2 - 5x + 2. Which of the following has the greatest value?
A) g(-1)
B) g(3)
C) g(5)
D) g(7)

Answer: D) g(7). In Desmos, a table with x_1 values -1, 3, 5, 7 and header g(x_1) shows 8, -4, 2 and 16. By hand: g(-1) = 1 + 5 + 2 = 8; g(3) = 9 - 15 + 2 = -4; g(5) = 25 - 25 + 2 = 2; g(7) = 49 - 35 + 2 = 16. A) 8 comes from a negative input that looks small but gives a large output; B) and C) are near the vertex at x = 2.5, where g is smallest.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
