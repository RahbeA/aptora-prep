---
video_id: ACT-MATH-U02-S05-DESMOS-01
title: Piecewise functions, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S05, BOTH-MATH-U00-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can type a piecewise function into Desmos with braces, define it with a name like h(x) so Desmos evaluates it at any input, and spot jumps at the boundaries.

## Concepts
Braces make a piecewise rule: {condition: rule, condition: rule, other rule}. A rule after the last comma with no condition is used everywhere else.
Each piece draws only on its own interval.
Define it with a name, such as h(x)= ..., once, then type h(2) on a new line to get the exact value.
Type the boundary symbols exactly: < versus <= decides which piece owns a boundary input.
A jump in the graph at a boundary is a warning that the two pieces give different values there, so the symbol matters.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). ACT-MATH-U02-S05 (video ACT-MATH-U02-S05-EXP-01).

## Outline
- 0:00 Hook: the question on screen. Two inputs, both on boundaries. Ace's pencil hovers between pieces.
- 0:15 Idea: let Desmos pick the piece. Type the conditions exactly and it applies the right rule.
- 0:30 Keystrokes for the brace, the conditions and the rules, with the right arrow after the exponent.
- 1:00 The graph: three pieces, with jumps at x = 2 and x = 5.
- 1:20 Evaluate: h(2) = 3, h(5) = 25, h(2)+h(5) = 28.
- 1:50 By-hand check, and the wrong choices.
- 2:35 Recap and practice prompt.

## Script notes
- In Desmos, a piecewise function goes inside curly braces. Each piece is a condition, a colon, then the rule, and pieces are separated by commas. The last rule can have no condition: it covers every input the earlier conditions don't.
- Desmos turns <= into the "less than or equal to" symbol as you type. Look at the typeset line and make sure each symbol matches the question.
- For a compound condition like 2 <= x < 5, type it as one chain: 2<=x<5.
- Remember the exponent habit from the typing lesson: after x^2, press the right arrow before typing -1, or the -1 lands in the exponent.
- Defining the function with a name, h(x)=, lets you type h(2) on a new line. Desmos shows the value at the right of that line. It uses the condition that 2 meets, so it never mixes up the pieces.
- At x = 2, the first piece is heading toward 11 but the second piece starts at 3. At x = 5, the second piece is heading toward 24 but the third starts at 25. Those jumps are exactly where picking the wrong piece changes the answer.
- On the ACT: Desmos is built in for online testers. Paper testers bring a permitted calculator, so know how to read the conditions by hand too.

## Worked examples
### Worked example 1 (test level)
On screen:
A function h has three pieces.
h(x) = 2x + 7 if x < 2
h(x) = x^2 - 1 if 2 <= x < 5
h(x) = 30 - x if x >= 5
Find h(2) + h(5).
A. 27
B. 35
C. 28
D. 36

Steps in Desmos:
1. Line 1: h(x) = {x < 2: 2x + 7, 2 <= x < 5: x^2 - 1, 30 - x}.
2. Line 2: h(2). Desmos shows = 3.
3. Line 3: h(5). Desmos shows = 25.
4. Line 4: h(2)+h(5). Desmos shows = 28.

Answer: C (28).

By-hand check: 2 is not less than 2, but 2 <= 2 < 5 is true, so h(2) = 2^2 - 1 = 3. 5 is not less than 5, but 5 >= 5, so h(5) = 30 - 5 = 25. Sum 3 + 25 = 28.

Why the wrong choices are wrong:
- A (27): uses the middle rule at 5: 5^2 - 1 = 24, so 3 + 24. But 5 < 5 is false.
- B (35): uses the first rule at 2 (11) and the middle rule at 5 (24): both boundaries wrong.
- D (36): uses the first rule at 2: 2(2) + 7 = 11, so 11 + 25. But 2 < 2 is false.

## Traps to call out
- `wrong_piece` at 1:00 and 1:50: choices A, B and D each use a piece whose condition excludes the boundary input.

## Visuals
- 0:00 Question card with the three-line brace and choices A to D. Ace's pencil hovers between the first two lines, nonverbal.
- 0:30 Desmos screen with a key-press ticker at the bottom. The typeset line shows the brace with three pieces and the symbols <, <= and the chain 2 <= x < 5.
- 1:00 The graph in one color, window x from -2 to 10, y from -2 to 30: a line rising to just below (2, 11), a parabola piece from (2, 3) rising to just below (5, 24), and a line from (5, 25) falling. Callouts on the two jumps: "jump at x = 2" and "jump at x = 5".
- 1:20 Lines 2 to 4 with "= 3", "= 25" and "= 28" at the right edge. Choice C highlighted. Ace taps the 28, nonverbal.
- 1:50 By-hand panel with the two boundary checks: "2 < 2? no. 2 <= 2 < 5? yes" and "5 < 5? no. 5 >= 5? yes". Red labels on A, B and D.
- 2:35 Recap card: "Braces: {condition: rule, ...}. Name it h(x). Type h(a). Watch the jumps." Practice prompt card.

## Desmos segment
1. Line 1 type: `h(x)={x<2:2x+7,2<=x<5:x^2` then press the right arrow to leave the exponent, then type `-1,30-x}`. Typing { opens a matching pair of braces. Students see the typeset piecewise function and a three-part graph.
2. Check the typeset symbols: the first condition shows x < 2, the second shows 2 <= x < 5 with the "or equal" symbol, and the last piece has no condition.
3. Line 2 type: `h(2)`. Shows = 3.
4. Line 3 type: `h(5)`. Shows = 25.
5. Line 4 type: `h(2)+h(5)`. Shows = 28.
6. Zoom to x from -2 to 10, y from -2 to 30 to see the jumps at x = 2 and x = 5.
7. Script notes: confirm while recording that Desmos converts <= to the "or equal" symbol as typed, that the chain 2<=x<5 is accepted as one condition, that typing { gives a matching pair of braces, and whether the current version draws open and closed dots at piece endpoints (if it does not, don't mention dots on screen).

## Practice prompt
Let g(x) = x^2 when x <= -1, and g(x) = 4 - x when x > -1. How many values of x satisfy g(x) = 3?

Answer: 2. In Desmos, type g(x)={x<=-1:x^2, press the right arrow to leave the exponent, then type ,4-x} on line 1 and y=3 on line 2, then click the crossings: about (-1.732, 3) and (1, 3). By hand: x^2 = 3 gives x = sqrt(3) or -sqrt(3); only -sqrt(3), about -1.73, meets x <= -1. 4 - x = 3 gives x = 1, which meets x > -1. So there are 2 solutions; counting sqrt(3) as well would give 3.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
