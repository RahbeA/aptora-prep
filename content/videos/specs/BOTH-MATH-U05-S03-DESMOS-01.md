---
video_id: BOTH-MATH-U05-S03-DESMOS-01
title: Completing the square, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S03, BOTH-MATH-U00-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can use Desmos to find which completed-square (vertex) form matches a quadratic, by graphing the original and each choice and seeing which graph lands exactly on top, and by reading the vertex.

## Concepts
Completing the square rewrites a quadratic with leading coefficient 1 as (x + h)^2 + k.
Two expressions are equivalent when they give the same output for every x, so their graphs are the same curve.
The vertex of y = (x - h)^2 + k is (h, k), so the vertex Desmos shows tells you the numbers in the completed form.
Desmos checks the answer; the by-hand method is still needed for paper testers.

## Prerequisites
BOTH-MATH-U00-S04 (video BOTH-MATH-U00-S04-DESMOS-01). BOTH-MATH-U05-S03 (video BOTH-MATH-U05-S03-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace starts halving 6 on a notepad, then grabs the calculator
- 0:15 Idea: equivalent expressions draw the same graph
- 0:30 Type the original, y = x^2 - 6x + 2, and click the vertex: (3, -7)
- 1:00 Type each choice on its own line; only D sits exactly on the original
- 1:40 By-hand check by completing the square, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Equivalent means equal for every value of x. If two expressions are equivalent, their graphs are the same curve, so one hides the other.
- The vertex is the turning point of a parabola: its lowest point when it opens up. Clicking the parabola in Desmos shows a gray dot at the vertex; clicking it shows coordinates.
- y = (x - 3)^2 - 7 has vertex (3, -7). The vertex Desmos shows for the original, (3, -7), already points to choice D.
- Watch the sign: (x - 3)^2 has vertex x = 3, while (x + 3)^2 has vertex x = -3.
- By hand: take half of the x-coefficient, -6, to get -3. Square it: 9. Add and subtract 9: x^2 - 6x + 9 - 9 + 2 = (x - 3)^2 - 7.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld, so know the method too.

## Worked examples
### Worked example 1 (test level)
On screen:
Which expression is equivalent to x^2 - 6x + 2?
A) (x + 3)^2 - 7
B) (x - 3)^2 + 11
C) (x - 6)^2 - 34
D) (x - 3)^2 - 7

Steps in Desmos:
1. Line 1: y = x^2 - 6x + 2. Click the parabola; the vertex dot reads (3, -7).
2. Lines 2 to 5: type each choice as y = (choice).
3. Only line 5, y = (x - 3)^2 - 7, lies exactly on line 1. The others are separate parabolas.

Answer: D) (x - 3)^2 - 7.

By-hand check: half of -6 is -3, and (-3)^2 = 9. x^2 - 6x + 2 = (x^2 - 6x + 9) - 9 + 2 = (x - 3)^2 - 7. Expand to confirm: x^2 - 6x + 9 - 7 = x^2 - 6x + 2.

Why the wrong choices are wrong:
- A) (x + 3)^2 - 7: wrong sign inside. It expands to x^2 + 6x + 2; its vertex is (-3, -7).
- B) (x - 3)^2 + 11: adds the 9 instead of subtracting it, so 9 + 2 = 11. It expands to x^2 - 6x + 20.
- C) (x - 6)^2 - 34: uses the whole coefficient 6 instead of half. It expands to x^2 - 12x + 2.

## Traps to call out
- `sign_error` at 1:40: writing (x + 3)^2 when the middle term is -6x (choice A).
- `dropped_term` at 1:40: adding the 9 to the constant instead of taking it away (choice B).

## Visuals
- 0:00 Question card with choices A to D. Ace writes "-6 / 2 = ..." on a notepad, pauses, and turns to the calculator icon.
- 0:30 Desmos screen with a key-press ticker at the bottom. Window x from -6 to 10, y from -10 to 15. Line 1 in blue; vertex dot labeled (3, -7).
- 1:00 Choices in four colors: A red, B green, C purple, D orange. The orange curve covers the blue one exactly; a callout reads "Same curve = equivalent". Ace taps choice D.
- 1:40 By-hand panel: "half of -6 is -3", "(-3)^2 = 9", then x^2 - 6x + 9 - 9 + 2 = (x - 3)^2 - 7.
- 2:35 Recap card: "Graph both. Same curve means equivalent. Vertex (h, k) means (x - h)^2 + k."

## Desmos segment
1. Line 1 type: `y=x^2-6x+2`. Press the right arrow after the exponent 2 before typing -6x. A blue upward parabola appears.
2. Click the parabola. Gray dots appear; the vertex dot reads (3, -7).
3. Line 2: `y=(x+3)^2-7`. A parabola with vertex (-3, -7) appears, shifted left.
4. Line 3: `y=(x-3)^2+11`. A parabola with vertex (3, 11) appears, above the original.
5. Line 4: `y=(x-6)^2-34`. A parabola with vertex (6, -34) appears, far below.
6. Line 5: `y=(x-3)^2-7`. No new curve appears to be drawn: it lies exactly on line 1. Toggle line 1 off and on (click its colored circle) to show the curves are the same.
7. Read the answer: the line that matches the original is choice D.

## Practice prompt
The expression x^2 + 10x + 18 can be written as (x + h)^2 + k, where h and k are constants. What is the value of k?

Answer: -7. Half of 10 is 5, and 5^2 = 25. x^2 + 10x + 18 = (x^2 + 10x + 25) - 25 + 18 = (x + 5)^2 - 7. In Desmos, y = x^2 + 10x + 18 has vertex (-5, -7), which matches.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
