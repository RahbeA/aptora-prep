---
video_id: ACT-MATH-U02-S06-WALK-02
title: Arithmetic and geometric sequences and series: worked problem 2
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a geometric sequence's ratio from two terms that are not next to each other, step back to the first term, and add exactly the number of terms the question asks for.

## Concepts
- The number of steps between term m and term n is n - m, so a_n = a_m x r^(n - m).
- Undo steps to reach the first term: divide by r once for each step back.
- Geometric sum of the first n terms: S_n = a_1(1 - r^n) / (1 - r), for r not equal to 1.
- The count of terms in the sum must match the question, not the highest term you were given.

## Prerequisites
ACT-MATH-U02-S06-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: the two given terms are 3 steps apart, so r^3 = 320 / 40.
- 0:45 Step 2: step back from term 4 to term 1.
- 1:05 Step 3: sum of the first 6 terms, by formula and by listing.
- 1:35 Step 4: check the count of terms against the choices.
- 1:55 Why each wrong choice is wrong, with Ace's trap.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Read the question for three things: what kind of sequence (geometric), what is given (term 4 and term 7), and what is asked (the sum of the first 6 terms).
- Term 4 to term 7 is 7 - 4 = 3 steps. Each step multiplies by r, so 40 x r^3 = 320. Then r^3 = 8 and r = 2. Every term is positive, so there is no sign question here.
- Step back: term 4 is 3 steps after term 1, so a_1 = 40 / 2^3 = 40 / 8 = 5.
- The sequence is 5, 10, 20, 40, 80, 160, ... The sum of the first 6 terms is 5 + 10 + 20 + 40 + 80 + 160 = 315.
- Formula: S_6 = 5(1 - 2^6) / (1 - 2) = 5(1 - 64) / (-1) = 5(63) = 315. Listing is just as fast for 6 terms and doubles as a check.
- Count check: the 7th term, 320, was given, but the question stops at 6 terms. Adding 7 terms gives 635, which is a choice.
- On the ACT this is multiple choice with 4 choices. A calculator is allowed on Math; online testers have Desmos built in, and paper testers bring a permitted calculator.

## Worked examples
### The problem
On screen: In a geometric sequence, every term is positive. The 4th term is 40 and the 7th term is 320. What is the sum of the first 6 terms of the sequence?
A. 315
B. 635
C. 160
D. 155
- Steps between the given terms: 7 - 4 = 3, so r^3 = 320 / 40 = 8 and r = 2.
- First term: a_1 = 40 / 2^3 = 5.
- Terms: 5, 10, 20, 40, 80, 160.
- Sum: S_6 = 5(1 - 2^6) / (1 - 2) = 5(-63) / (-1) = 315.
- Check by adding: 5 + 10 + 20 + 40 + 80 + 160 = 315.
- Answer: A (315).
- B: 635 adds 7 terms, through the given 320: 315 + 320 = 635. C: 160 is the 6th term itself, not the sum. D: 155 adds only 5 terms: 5 + 10 + 20 + 40 + 80 = 155.

## Traps to call out
- `off_by_one` at 1:55: choices B and D add one term too many or one too few.
- `partial_step` at 1:55: Ace picks C (160), stopping at the 6th term instead of adding the terms.

## Visuals
- 0:00 Blueprint grid background. The problem card with all four choices. A row of 7 empty tiles labeled term 1 to term 7, with 40 in tile 4 and 320 in tile 7.
- 0:15 Three "x r" arrows from tile 4 to tile 7. "40 x r^3 = 320", then "r^3 = 8", then "r = 2".
- 0:45 Three "/ 2" arrows pointing back from tile 4 to tile 1: 40, 20, 10, 5. All tiles fill in: 5, 10, 20, 40, 80, 160, 320.
- 1:05 A bracket over tiles 1 to 6 only, labeled "first 6 terms". "S_6 = 5(1 - 2^6) / (1 - 2) = 315". Tile 7 is grayed out.
- 1:35 Ace had circled C (160) and is pointing at tile 6. The bracket slides over tiles 1 to 6 and the sum box reads 315. Ace looks at his circle and moves it to A.
- 1:55 Red one-line labels on the wrong choices: B "7 terms", C "6th term, not a sum", D "5 terms".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed".
- 2:45 Recap: "Steps between terms = gap in the term numbers. Step back to a_1. Sum exactly the terms asked." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers.
- Type `a(n)=5*2^(n-1)`. Then type `a(4)`: Desmos shows = 40. Type `a(7)`: Desmos shows = 320.
- Type `total(a([1...6]))`: Desmos shows = 315.

## Practice prompt
In an arithmetic sequence, the 5th term is 23 and the 12th term is 58. What is the sum of the first 20 terms of the sequence?
A. 98
B. 912
C. 2,020
D. 1,010
Answer: D (1,010). Term 5 to term 12 is 7 steps, so 7d = 58 - 23 = 35 and d = 5. Step back 4 steps: a_1 = 23 - 4(5) = 3. Then a_20 = 3 + 19(5) = 98, and S_20 = 20(3 + 98) / 2 = 10(101) = 1,010. A (98) is the 20th term, not the sum. B (912) adds only 19 terms: 19(3 + 93) / 2 = 912. C (2,020) forgets to divide by 2.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
