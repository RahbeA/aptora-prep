---
video_id: BOTH-MATH-U06-S03-WALK-01
title: Linear vs exponential models: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can identify a linear and an exponential pattern from a table, extend both, and find when the exponential one first passes the linear one.

## Concepts
- Constant difference: linear. Constant ratio: exponential.
- Extend each pattern by its own rule: add for linear, multiply for exponential.
- "First exceeds" means the smallest input where the exponential value is strictly greater.

## Prerequisites
BOTH-MATH-U06-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Plan: name each pattern, extend both, compare row by row.
- 0:35 Step 1: f adds 4 (linear). g doubles (exponential).
- 1:00 Step 2: extend to x = 5: f(5) = 22, g(5) = 32.
- 1:25 Step 3: compare each row; first g > f at x = 5.
- 1:55 Why each wrong choice is wrong.
- 2:35 Recap and practice prompt.

## Script notes
- f: 6 - 2 = 4, 10 - 6 = 4, and so on. Constant difference 4, so f(x) = 4x + 2.
- g: 2/1 = 2, 4/2 = 2, and so on. Constant ratio 2, so g(x) = 2^x.
- Compare in the same row (same x): x = 4 gives f = 18, g = 16, so g is still behind. x = 5 gives f = 22, g = 32, so g is ahead.
- Comparing across rows (g(4) = 16 with f(3) = 14) is a common slip; always line up the same x.
- Early on the line is ahead, but doubling catches up fast. This is the shape of almost every linear vs exponential question.

## Worked examples
### The problem
On screen: The table shows some values of the functions f and g. The function f is linear and the function g is exponential.
| x | 0 | 1 | 2 | 3 | 4 |
| f(x) | 2 | 6 | 10 | 14 | 18 |
| g(x) | 1 | 2 | 4 | 8 | 16 |
What is the smallest positive integer value of x for which g(x) > f(x)?
A. 5
B. 3
C. 4
D. 6
- Step 1: f(x) = 4x + 2 (difference 4). g(x) = 2^x (ratio 2).
- Step 2: f(5) = 22, g(5) = 32.
- Step 3: rows x = 0 to 4 all have g(x) < f(x). At x = 5, 32 > 22.
- Answer: A (5).
- B: 3 compares g(4) = 16 with f(3) = 14, two different rows.
- C: at x = 4, g(4) = 16 is still less than f(4) = 18.
- D: at x = 6, g is ahead (64 > 26), but it was already ahead at x = 5.

## Traps to call out
- `wrong_table_value` at 1:55: choices B and C read values from the wrong row or stop before checking.

## Visuals
- 0:00 Blueprint grid. Problem card with the table and all four choices.
- 0:15 Three-step plan: "name", "extend", "compare".
- 0:35 Red "+4" arrows above the f row; green "x2" arrows above the g row. Labels "f(x) = 4x + 2" and "g(x) = 2^x".
- 1:00 A new column x = 5 slides in: f 22, g 32.
- 1:25 Each column gets a comparison sign: 2 > 1, 6 > 2, 10 > 4, 14 > 8, 18 > 16, 22 < 32. The x = 5 column glows. Choice A highlights.
- 1:55 Ace had circled C. He drags a ruler down the x = 4 column, sees 18 > 16, and moves to A. Red labels: B "mixed rows", C "still behind", D "not the first".
- 2:35 Recap: "Line up the same x. Extend each pattern by its own rule." Practice card.

## Desmos segment
- Type `f(x)=4x+2` and `g(x)=2^x`. Tap the intersection with x > 0: about (4.25, 19.0). The first integer after it is 5.

## Practice prompt
The functions f(x) = 50 + 10x and g(x) = 10(1.5)^x are defined for whole numbers x. What is the smallest whole number x for which g(x) > f(x)? (Student-produced response.)
Answer: 6. At x = 5: g = 10(7.59375) = 75.94 and f = 100, so g < f. At x = 6: g = 10(11.390625) = 113.91 and f = 110, so g > f.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
