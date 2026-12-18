---
video_id: BOTH-MATH-U01-S04-WALK-01
title: Writing equations from words: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write a two-variable revenue equation from a word problem, substitute the given value, and solve for the quantity the question asks for.

## Concepts
Each item type contributes price times quantity to the total.
Total = (price 1)(quantity 1) + (price 2)(quantity 2).
Substitute the given quantity before solving, and multiply before you subtract.
Answer the quantity the question names, with a quick check.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01). Video BOTH-MATH-U01-S04-EXP-01.

## Outline
- 0:00 The question on screen; Ace subtracts 22 from 262 and picks D
- 0:15 Step 1: name both variables in words
- 0:35 Step 2: build the equation, price times quantity for each item
- 1:00 Step 3: substitute b = 22 and multiply first: 7(22) = 154
- 1:25 Step 4: solve 3m = 108, so m = 36
- 1:45 Check: 3(36) + 7(22) = 108 + 154 = 262
- 2:05 Why A, B and D are wrong
- 2:30 Quick Desmos check
- 2:45 Recap and practice prompt

## Script notes
- Two kinds of things are sold, so there are two variables: m = number of muffins, b = number of loaves.
- Money from muffins is $3 each times m: 3m dollars. Money from bread is $7 each times b: 7b dollars. Add them for the total: 3m + 7b = 262.
- The problem tells us b = 22. Put it in: 3m + 7(22) = 262. Multiply first: 7 times 22 is 154 dollars of bread.
- Subtract dollars from dollars: 262 - 154 = 108 dollars of muffins. Divide by $3 each: 36 muffins.
- Units keep you honest: 262 is dollars and 22 is loaves, so 262 - 22 mixes dollars with loaves and cannot mean anything.

## Worked examples
### Worked example 1 (test level)
On screen:
A bakery sells muffins for $3 each and loaves of bread for $7 each. On Monday, the bakery sold m muffins and b loaves of bread for a total of $262. If the bakery sold 22 loaves of bread on Monday, how many muffins did it sell?
A) 22
B) 28
C) 36
D) 80

Steps:
1. Equation: 3m + 7b = 262.
2. Substitute b = 22: 3m + 7(22) = 262.
3. Multiply: 3m + 154 = 262.
4. Subtract 154: 3m = 108.
5. Divide by 3: m = 36.
6. Check: 3(36) + 7(22) = 108 + 154 = 262.

Answer: C) 36

Why the wrong choices are wrong:
- A) 22 is the number of loaves, which was given. The question asks for muffins.
- B) Swaps the prices: 7m + 3(22) = 262 gives 7m = 196, so m = 28. Check: muffins cost $3, not $7.
- D) Ace's choice: subtracts 22 loaves from 262 dollars, then divides 240 by 3. Loaves must be turned into dollars first.

## Traps to call out
- `wrong_operation` at 0:00 and 2:05: subtracting the number of loaves from the dollar total instead of multiplying by the price first.
- `wrong_quantity` at 2:05: choice A gives the given quantity (loaves) instead of the one asked for (muffins).

## Visuals
- 0:00 Question card with choices. Ace writes "262 - 22 = 240", "240 / 3 = 80", and taps D with a grin.
- 0:15 Two labeled jars: "m = muffins ($3 each)" and "b = loaves ($7 each)".
- 0:35 Equation builds term by term: "3m" under the muffin jar, "7b" under the bread jar, "= 262" on the right.
- 1:00 "b = 22" drops into the bread jar; "7(22)" morphs into "154" with a "$" tag.
- 1:25 Solve stack, one line per step, with "dollars" written in small gray text next to 262, 154 and 108.
- 1:45 Check line with a green check mark.
- 2:05 Unit callout over Ace's work: "dollars minus loaves = ?" with a red question mark. Ace looks at the callout, shrugs, and moves his pick to C.
- 2:45 Recap card: "Price times quantity, for each item. Multiply first. Answer what was asked."

## Desmos segment
1. Line 1 type: `y=3x+7(22)`. Use x for the number of muffins, since Desmos graphs in x and y. A rising line appears.
2. Line 2 type: `y=262`. A horizontal line appears. Zoom out until both lines and their crossing are visible (x from 0 to 50, y from 0 to 300 works).
3. Click the crossing; the gray dot shows (36, 262).
4. Read the x-coordinate: 36 muffins, matching choice C. The 262 is just the total in dollars.

## Practice prompt
A phone plan charges $18 per month plus $0.05 for each text message sent. Last month, the total bill was $26.40. How many text messages were sent last month?
A) 168
B) 360
C) 528
D) 1,680

Answer: A) 168. Equation: 18 + 0.05t = 26.40. Subtract 18: 0.05t = 8.40. Divide by 0.05: t = 168. Check: 18 + 0.05(168) = 18 + 8.40 = 26.40. B divides the monthly charge by 0.05. C divides the whole bill by 0.05 without removing the $18. D is a decimal slip, dividing 8.40 by 0.005.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
