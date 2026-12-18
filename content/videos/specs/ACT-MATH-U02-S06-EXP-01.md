---
video_id: ACT-MATH-U02-S06-EXP-01
title: Arithmetic and geometric sequences and series
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S06]
target_minutes: 5
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can tell arithmetic from geometric sequences, find any term with the nth-term formulas, and add the first n terms with the sum formulas.

## Concepts
- A sequence is an ordered list of numbers; each number is a term.
- Arithmetic sequence: add the same number each time; that number is the common difference, d.
- nth term of an arithmetic sequence: a_n = a_1 + (n - 1)d.
- Geometric sequence: multiply by the same number each time; that number is the common ratio, r.
- nth term of a geometric sequence: a_n = a_1 x r^(n - 1).
- A series is the sum of the terms of a sequence.
- Arithmetic sum of the first n terms: S_n = n(a_1 + a_n) / 2.
- Geometric sum of the first n terms (r not equal to 1): S_n = a_1(1 - r^n) / (1 - r).
- The "n - 1": to reach term n from term 1 you take n - 1 steps, not n.

## Prerequisites
BOTH-MATH-U06-S01 (function notation), soft prerequisite. Video: BOTH-MATH-U06-S01-EXP-01.

## Outline
- 0:00 Hook: on screen "7, 11, 15, 19, ... What is the 20th term?" Ace answers 87.
- 0:20 Terms, arithmetic vs geometric: add the same number or multiply by the same number.
- 0:50 The nth-term formulas and why it is n - 1 steps (fence-post picture).
- 1:40 Worked example 1: the 20th term of 7, 11, 15, 19, ...
- 2:30 Series: the arithmetic sum and the geometric sum formulas.
- 3:00 Worked example 2: geometric sequence from two terms, then the sum of 5 terms.
- 4:20 Ace's two traps: off by one and stopping early.
- 4:40 Recap and practice prompt.

## Script notes
- A sequence is a list of numbers in a set order. a_1 is the first term, a_2 the second, a_n the nth term.
- Arithmetic: each term is the one before plus d, the common difference. 7, 11, 15, 19 has d = 4. Find d by subtracting any term from the next one.
- Geometric: each term is the one before times r, the common ratio. 3, 9, 27 has r = 3. Find r by dividing any term by the one before it.
- Quick test: check the differences; if they are all the same, it is arithmetic. Check the ratios; if they are all the same, it is geometric.
- Why n - 1: picture fence posts. From post 1 to post 20 there are 19 gaps. Term 1 is already there, so term 20 needs 19 more steps of d.
- a_n = a_1 + (n - 1)d for arithmetic. a_n = a_1 x r^(n - 1) for geometric.
- A series is what you get when you add the terms. Arithmetic: S_n = n(a_1 + a_n) / 2, the number of terms times the average of the first and last. Geometric: S_n = a_1(1 - r^n) / (1 - r), for r not equal to 1. For short sums, listing the terms and adding works too.
- Don't count on a formula sheet (check act.org for your test). The arithmetic formulas come from the step picture; the geometric sum is worth memorizing, but listing 5 or 6 terms is often just as fast.
- Read what is asked: a term, or a sum. They are different numbers.

## Worked examples
### Worked example 1 (easy)
On screen: What is the 20th term of the arithmetic sequence 7, 11, 15, 19, ...?
A. 80
B. 83
C. 87
D. 140
- First term a_1 = 7. Common difference d = 11 - 7 = 4.
- a_20 = 7 + (20 - 1)(4) = 7 + 76 = 83.
- Answer: B (83).
- A: 80 is 20 x 4, which forgets the starting 7 and takes 20 steps. C: 87 is 7 + 20 x 4, one step too many. D: 140 is 7 x 20, treating the 7 as if it were added 20 times.

### Worked example 2 (test level)
On screen: In a geometric sequence, the second term is 6 and the fifth term is 162. What is the sum of the first 5 terms of the sequence?
A. 242
B. 162
C. 290
D. 80
- From term 2 to term 5 is 3 steps: a_5 = a_2 x r^3, so 162 = 6r^3, r^3 = 27, r = 3.
- Step back once for the first term: a_1 = 6 / 3 = 2.
- Terms: 2, 6, 18, 54, 162.
- Sum: 2 + 6 + 18 + 54 + 162 = 242.
- Formula check: S_5 = 2(1 - 3^5) / (1 - 3) = 2(1 - 243) / (-2) = 2(-242) / (-2) = 242.
- Answer: A (242).
- D: 80 is the sum of the first 4 terms, one term short. B: 162 is the 5th term, not the sum. C: 290 treats the sequence as arithmetic (d = (162 - 6) / 3 = 52, terms -46, 6, 58, 110, 162).

## Traps to call out
- `off_by_one` at 0:00 and again at 4:20: Ace answers 87 for the 20th term by using 20 steps instead of 19.
- `partial_step` at 4:20: choice B in worked example 2 is the 5th term, a step on the way to the sum.

## Visuals
- 0:00 Blueprint grid background. "7, 11, 15, 19, ... a_20 = ?" Ace writes 87 and taps it.
- 0:20 Two rows of number tiles: "7, 11, 15, 19" with "+4" arrows between them, and "3, 9, 27, 81" with "x3" arrows. Labels: "arithmetic: d = 4" and "geometric: r = 3".
- 0:50 Fence-post diagram: 20 posts numbered 1 to 20, the 19 gaps highlighted and labeled "19 steps". Formula cards: "a_n = a_1 + (n - 1)d" and "a_n = a_1 x r^(n - 1)".
- 1:40 Worked example 1 card. "a_20 = 7 + 19(4) = 83".
- 2:30 Formula cards: "S_n = n(a_1 + a_n) / 2" and "S_n = a_1(1 - r^n) / (1 - r)". A bar picture pairing the first and last terms of 1 to 10 to show the average idea.
- 3:00 Worked example 2 card. "162 = 6r^3, r = 3", then "a_1 = 6 / 3 = 2". Five tiles 2, 6, 18, 54, 162 slide together into a sum box reading 242.
- 4:20 Ace looks at the fence posts, counts the gaps on his fingers, and erases 87.
- 4:40 Recap card: "Add d: arithmetic. Multiply by r: geometric. n - 1 steps. Term or sum? Read the question." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers (Desmos is built into the online test).
- Type `a(n)=2*3^(n-1)`. Then type `a(5)`: Desmos shows = 162.
- Type `total(a([1...5]))`: Desmos shows = 242 (the list [1...5] is 1, 2, 3, 4, 5, and total adds the outputs).

## Practice prompt
In an arithmetic sequence, the 3rd term is 14 and the 7th term is 30. What is the 1st term?
A. 2
B. 6
C. 10
D. 16
Answer: B (6). From term 3 to term 7 is 4 steps, so 4d = 30 - 14 = 16 and d = 4. From term 3 back to term 1 is 2 steps: a_1 = 14 - 2(4) = 6. A goes back 3 steps (14 - 12). C goes back only 1 step (14 - 4). D is 30 - 14, the total change, not a term.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
