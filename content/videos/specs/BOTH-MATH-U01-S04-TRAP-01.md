---
video_id: BOTH-MATH-U01-S04-TRAP-01
title: Trap: Round the way the situation needs
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S04, BOTH-MATH-U07-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can decide whether a non-whole answer to a counting problem must be rounded up or down by asking what the situation needs, instead of rounding to the nearest whole number.

## Concepts
When the answer counts whole things (vans, tickets, people), a decimal answer has to become a whole number.
"Enough to cover everyone" (a minimum) means round up, even if the decimal is small.
"As many as you can afford" (a maximum) means round down, even if the decimal is large.
Check the whole number you chose, and the one next to it, in the original situation.

## Prerequisites
BOTH-MATH-U01-S04 (video BOTH-MATH-U01-S04-EXP-01). Helpful: BOTH-MATH-U07-S02.

## Outline
- 0:00 The question on screen; pause to pick
- 0:12 Ace computes 100 / 14 = 7.14, rounds to 7, picks A
- 0:25 Reveal: 7 vans carry only 98 students; 2 students are left on the curb
- 0:45 The model: 14v >= 100, so v >= 7.14, and the smallest whole number that works is 8
- 1:05 Why C and D are wrong
- 1:20 The fix in one sentence, plus the budget flip side (round down)
- 1:45 Recap and practice prompt

## Script notes
- 100 divided by 14 is about 7.14. Rounding to the nearest whole number gives 7, and 7 is the first choice, so it feels done.
- But check it: 7 vans times 14 seats is 98 seats, and there are 100 students. Two students have no seat. 8 vans give 112 seats, enough for everyone.
- Write the situation as an inequality: seats must be at least the number of students, 14v >= 100. Dividing gives v >= 7.14..., and the least whole number that is at least 7.14 is 8.
- The fix: decide from the situation, not the decimal: if you need enough to cover everything, round up; if you cannot go over a limit, round down.
- The flip side: with $250 and $18 tickets, 250 / 18 is about 13.89. Rounding to the nearest gives 14, but 14 tickets cost $252, which is over budget, so the answer is 13. (This is the practice prompt, so show only the rule, not the numbers.)

## Worked examples
### Worked example 1 (test level)
On screen:
A school is taking 100 students on a field trip. Each van can carry at most 14 students. What is the least number of vans the school needs so that every student has a seat?
A) 7
B) 8
C) 14
D) 86

Steps:
1. Let v = number of vans. Seats: 14v. Seats must cover all 100 students: 14v >= 100.
2. Divide by 14: v >= 100/14, which is about 7.14.
3. v must be a whole number, and it must be at least 7.14, so v = 8.
4. Check: 7 vans seat 98 (not enough); 8 vans seat 112 (enough).

Answer: B) 8

Why the wrong choices are wrong:
- A) Rounds 7.14 to the nearest whole number. Seven vans leave 2 students without seats.
- C) This is the number of seats in one van, not the number of vans.
- D) Subtracts 14 from 100 instead of dividing, which does not answer anything the question asks.

## Traps to call out
- `rounded_wrong_way` at 0:12 and 0:25: rounding 7.14 down to 7 when the situation needs enough vans for everyone.
- `wrong_operation` at 1:05: choice D subtracts where the situation calls for division.

## Visuals
- 0:00 Question card with choices; a 5-second "pick one" timer ring.
- 0:12 Ace taps a calculator showing 7.142857..., crosses out the decimals with a flourish, and slams A.
- 0:25 Animation: 7 vans fill up with dots (14 each); 2 dots remain on the curb, blinking. Ace looks at the 2 stranded dots and covers his face.
- 0:45 Inequality "14v >= 100" with "v >= 7.14" below. Number line from 6 to 9 with a closed dot at 7.14 and shading right; the first whole number in the shading, 8, glows.
- 1:20 Two-panel rule card: left "Need enough? Round UP" (van icon); right "Can't go over? Round DOWN" (wallet icon).
- 1:45 Recap card: "Ask what the situation needs, then round."

## Desmos segment
None

## Practice prompt
Jamal has $250 to spend on concert tickets that cost $18 each, with no other fees. What is the greatest number of tickets he can buy?
A) 12
B) 14
C) 13
D) 15

Answer: C) 13. The cost must be at most the budget: 18t <= 250, so t <= 250/18, about 13.89. The greatest whole number that works is 13 (cost $234). B rounds to the nearest whole number, but 14 tickets cost $252, over budget. D overshoots further. A rounds down one step too far; 13 tickets still fit.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
