---
video_id: BOTH-MATH-U00-S10-EXP-01
title: Reading points and tables
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S10]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can get exact function values in Desmos by typing f(a) or building a table, and then finish the question that was asked (a sum, difference or comparison) instead of stopping at the first value.

## Concepts
f(a) means the output of the function f when the input is a.
Define f(x) once; then typing f(a) on a new line shows the exact value.
Desmos puts a negative input in with its sign, so f(-3) is safe even when a hand computation would need parentheses.
A table with an x_1 column and a second column headed f(x_1) gives many outputs at once.
Desmos can do the arithmetic too: one line like h(3)+h(-1) gives the final number.
Clicking a curve shows special points (intercepts, turning points); for a specific input, type it instead of clicking.
After reading a value, reread the question and finish it.

## Prerequisites
BOTH-MATH-U00-S01 (typing in Desmos, video BOTH-MATH-U00-S01-EXP-01). Function notation.

## Outline
- 0:00 Hook: worked example 2 on screen; Ace finds h(3) = 5.5, sees 5.5 among the choices, and reaches for it
- 0:20 What f(a) means, and the three ways to read values: type it, table it, click it
- 0:50 Worked example 1 (easy): one value with a negative input
- 1:45 Tables: many inputs at once
- 2:05 Worked example 2 (test level): two values, then a sum
- 3:20 Recap and practice prompt

## Script notes
- A function takes an input and gives one output. In f(x) = 2x^2 - 5x + 4, the letter x is the input. f(-3) means "put -3 in for every x."
- Type it: define the function on line 1 with its name, like f(x)=2x^2-5x+4. On line 2 type f(-3). The value appears at the right of the line.
- By hand, a negative input needs parentheses: 2(-3)^2 is 2 times 9. Without them, -3^2 would be -9. Desmos handles this for you when you type f(-3).
- Table it: from the + menu choose table. Type inputs in the x_1 column. Click the second column header and type f(x_1); Desmos fills every output.
- Click it: clicking a curve shows gray dots at intercepts, turning points and intersections. These are exact for those special points, but for an input like x = 3, typing f(3) is faster and exact.
- Finish the job: a question can ask for f(a) + f(b), f(a) - f(b), or which value is greatest. Reading one value is only the first step. Desmos can do the whole thing on one line.

## Worked examples
### Worked example 1 (easy)
On screen:
Let f(x) = 2x^2 - 5x + 4. Find f(-3).
A) 7
B) 37
C) 1
D) 55

Steps:
1. Line 1: f(x)=2x^2, right arrow, -5x+4.
2. Line 2: f(-3). Desmos shows = 37.
3. By hand, with parentheses: 2(-3)^2 - 5(-3) + 4 = 18 + 15 + 4 = 37.

Answer: B) 37.

Why the wrong choices are wrong:
- A) 7: uses 3 instead of -3 in the middle term: 18 - 15 + 4.
- C) 1: squares without parentheses, so -3^2 becomes -9: 2(-9) - 5(-3) + 4 = -18 + 15 + 4.
- D) 55: squares 2x instead of x: (2(-3))^2 + 15 + 4 = 36 + 15 + 4.

### Worked example 2 (test level)
On screen:
Let h(x) = (x^2 + 2)/(x - 1). Find h(3) + h(-1).
A) 4
B) 7
C) 5.5
D) 5

Steps:
1. Line 1: h(x)=(x^2, right arrow, +2)/(x-1). Check the typeset line: all of x^2 + 2 on top, x - 1 on the bottom.
2. Line 2: h(3). Desmos shows = 5.5.
3. Line 3: h(-1). Desmos shows = -1.5.
4. Line 4: h(3)+h(-1). Desmos shows = 4.
5. By hand: h(3) = (9 + 2)/(3 - 1) = 11/2 = 5.5. h(-1) = (1 + 2)/(-1 - 1) = 3/(-2) = -1.5. 5.5 + (-1.5) = 4.

Answer: A) 4.

Why the wrong choices are wrong:
- B) 7: drops the negative sign on h(-1) and adds 5.5 + 1.5.
- C) 5.5: stops at h(3), the first value, and never finishes the sum.
- D) 5: squares -1 without parentheses, so the top becomes -1 + 2 = 1 and h(-1) = -0.5; then 5.5 - 0.5 = 5.

## Traps to call out
- `partial_step` at 0:00 and 2:05: choice C in worked example 2 stops at h(3). (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `substitution_error` at 0:50: choice C in worked example 1 substitutes -3 without parentheses, and choice D in worked example 2 does the same with -1. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `sign_error` at 2:05: choice B in worked example 2 loses the negative sign of h(-1). (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- Blueprint grid background; Desmos screens shown full frame.
- 0:00 Question card for worked example 2. Ace gets 5.5 on his notepad, spots 5.5 as choice C, and reaches toward it.
- 0:20 Three icons in a row with labels: a keyboard "type it", a grid "table it", a pointer "click it".
- 0:50 Worked example 1. The Desmos list: line 1 the function, line 2 f(-3) = 37. A side panel shows the hand version with the parentheses around -3 highlighted, next to a red "-3^2 = -9" crossed out.
- 1:45 A Desmos table: x_1 values -3, 0, 1, 2; second header f(x_1) fills in 37, 4, 1, 2. Callout: "Header f(x_1): every output at once."
- 2:05 Worked example 2. Lines 2, 3 and 4 appear one at a time with their values 5.5, -1.5 and 4. Callout pointing at line 4: "Finish the question." Ace stops his hand above C, rereads the question card, and moves to A.
- 3:20 Recap card: "Type f(a). Table many. Then finish the question." Ace gives one thumbs up (the only celebration). Then the practice prompt card.

## Desmos segment
1. Line 1: type `h(x)=(x^2` right arrow `+2)/(x-1)`. Students see the curve and the typeset fraction with all of x^2 + 2 on top.
2. Line 2: type `h(3)`. The line shows = 5.5.
3. Line 3: type `h(-1)`. The line shows = -1.5.
4. Line 4: type `h(3)+h(-1)`. The line shows = 4.
5. Optional: + menu, table; x_1 values 3 and -1; click the second header and type `h(x_1)`. The column shows 5.5 and -1.5.

## Practice prompt
Let w(x) = 2^x and v(x) = 7x - 12. For how many of the inputs x = 1, 2, 3, 4 and 5 is w(x) less than v(x)?
A) 1
B) 2
C) 4
D) 3

Answer: A) 1. Define both functions, then make a table with x_1 values 1, 2, 3, 4, 5 and two more columns headed w(x_1) and v(x_1). The w column shows 2, 4, 8, 16, 32 and the v column shows -5, 2, 9, 16, 23. w is less than v only at x = 3 (8 < 9). At x = 4 they are equal (16 and 16), and at x = 1, 2 and 5 w is larger. B) 2 also counts x = 4, where the two are equal, not less. C) 4 reverses the comparison and counts the inputs where w(x) is at least v(x). D) 3 types 2x instead of 2^x: then w gives 2, 4, 6, 8, 10, which is less than v at x = 3, 4 and 5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
