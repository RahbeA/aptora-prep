---
video_id: BOTH-MATH-U00-S09-DESMOS-01
title: Desmos keystrokes: Checking answer choices by graphing
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S09]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can check "which expression is equivalent" questions by graphing the original expression and each choice, keeping only the choice whose graph lies exactly on top of the original, and can confirm with a table of values.

## Concepts
Two expressions are equivalent when they give the same output for every input, so their graphs are identical.
Graph the original as y = (original); graph each choice as its own y = (choice).
The equivalent choice disappears into the original's graph; the others separate somewhere.
Turning a line's graph on and off (clicking its colored circle) shows which choice matches.
One matching x-value proves nothing; equivalent means every x-value matches, which a table of several x-values shows quickly.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Course prerequisite: BOTH-MATH-U00-S02.

## Outline
- 0:00 Hook: the question on screen; Ace plugs in x = 1, sees two choices match, and freezes
- 0:15 Equivalent means same graph, everywhere
- 0:35 Keystrokes: original on line 1, choices A to D on lines 2 to 5
- 1:10 Toggle each choice: only B sits exactly on the original
- 1:35 Table check: x = 0, 1, 2 for the original, B and D
- 2:00 By-hand expansion, and why each wrong choice happens
- 2:35 Recap and practice prompt

## Script notes
- Equivalent expressions are equal for every value of x. If two expressions are equivalent, their graphs are the same curve, so one hides the other exactly.
- Each line in Desmos has a colored circle on its left. Clicking it hides or shows that graph, which makes it easy to see which choice matches.
- Plugging in one number can fool you: at x = 1, the original and choice D both give 8. A second number, x = 0, separates them (-3 vs 5). A graph checks every x at once.
- Make a table in Desmos (+ menu, table) with x_1 values and, as a column header, the original written in x_1; Desmos fills in the outputs. Do the same for a choice and compare.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld or plug in two or three numbers by hand.

## Worked examples
### Worked example 1 (test level)
On screen:
Which of the following is equivalent to (2x + 1)^2 - (x - 2)^2?
A) 3x^2 - 3
B) 3x^2 + 8x - 3
C) 3x^2 + 8x + 5
D) 3x^2 + 5

Steps:
1. Line 1: y=(2x+1)^2-(x-2)^2.
2. Lines 2 to 5: y=3x^2-3, y=3x^2+8x-3, y=3x^2+8x+5, y=3x^2+5.
3. Hide all choices, then show one at a time. A, C and D separate from line 1. B lies exactly on it.

Answer: B) 3x^2 + 8x - 3.

By-hand check: (2x + 1)^2 = 4x^2 + 4x + 1 and (x - 2)^2 = x^2 - 4x + 4. Subtract every term: 4x^2 + 4x + 1 - x^2 + 4x - 4 = 3x^2 + 8x - 3.

Why the wrong choices are wrong:
- A) 3x^2 - 3: squares each part separately, (2x)^2 + 1 - (x^2 + 4), dropping both middle terms.
- C) 3x^2 + 8x + 5: subtracts the x^2 and -4x but adds the +4 instead of subtracting it.
- D) 3x^2 + 5: subtracts only the x^2 term: 4x^2 + 4x + 1 - x^2 - 4x + 4. It still matches the original at x = 1 (both give 8), which is why one plug-in is not enough.

## Traps to call out
- `distribution_error` at 2:00: choices C and D apply the minus sign to only part of (x - 2)^2.
- `dropped_term` at 2:00: choice A loses the middle terms when squaring.
- `partial_check` at 0:00 and 1:35: checking only x = 1, where D also gives 8.

## Visuals
- 0:00 Question card. Ace plugs in x = 1 on a notepad: original 8, B 8, D 8. He looks back and forth between B and D, stuck.
- 0:35 Desmos, window x from -5 to 3, y from -12 to 20. Original in a thick dark line; choices A to D in four thin colors, each labeled.
- 1:10 Toggle sequence: A shown (separates), hidden; B shown (vanishes under the original), C shown (shifted up by 8), D shown (crosses the original only at x = 1). Ace points at B.
- 1:35 Table: x_1 = 0, 1, 2. Original: -3, 8, 25. B: -3, 8, 25. D: 5, 8, 17.
- 2:00 Expansion in three lines with the subtracted bracket highlighted.
- Recap card: "Equivalent = same graph everywhere. One matching point is not proof."

## Desmos segment
1. Line 1 type: `y=(2x+1)^2` right arrow `-(x-2)^2`. Students see an upward parabola.
2. Lines 2 to 5 type: `y=3x^2` right arrow `-3`; `y=3x^2` right arrow `+8x-3`; `y=3x^2` right arrow `+8x+5`; `y=3x^2` right arrow `+5`.
3. Click the colored circles to hide lines 2 to 5, then show one at a time. Only line 3 (choice B) disappears exactly into line 1.
4. Table check: + menu, table. Enter x_1 values 0, 1, 2. Type the column header `(2x_1+1)^2-(x_1-2)^2` and a second column header `3x_1^2+5`. Students see -3, 8, 25 and 5, 8, 17.

## Practice prompt
Which of the following is equivalent to (x^3 - 8)/(x - 2), for x not equal to 2?
A) x^2 + 4
B) x^2 - 2x + 4
C) x^2 + 2x + 4
D) x^2 + 4x + 4

Answer: C) x^2 + 2x + 4. Graph y = (x^3 - 8)/(x - 2) and each choice; only C lies on it. By hand: x^3 - 8 = (x - 2)(x^2 + 2x + 4), a difference of cubes. A) drops the middle term. B) has the wrong sign on the middle term (that pattern goes with x^3 + 8). D) is (x + 2)^2, not the cube factor; at x = 1 the original gives 7 and D gives 9.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
