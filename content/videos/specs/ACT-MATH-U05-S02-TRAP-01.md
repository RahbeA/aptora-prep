---
video_id: ACT-MATH-U05-S02-TRAP-01
title: Trap: Does order matter?
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student asks whether swapping two choices changes the result before counting, and divides out the order when it doesn't.

## Concepts
Multiplying down (9 x 8 x 7 x 6) counts every order of the choices as different.
When the result is a group (a bouquet, a team, a set), the same group shows up in many orders.
Each group of r things appears in r! orders, so divide the ordered count by r!.
The test: would swapping two choices make a different result? If not, divide.

## Prerequisites
ACT-MATH-U05-S02-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace multiplies 9 x 8 x 7 x 6 and picks C
- 0:25 Reveal: the same bouquet built in two different orders
- 0:45 Why: each bouquet was counted 24 times
- 1:00 The fix, worked in full: divide by 4!
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- Ace's count, 9 x 8 x 7 x 6 = 3,024, picks a first flower, then a second, then a third, then a fourth. That count treats "rose, then lily, then tulip, then daisy" and "daisy, then tulip, then lily, then rose" as different.
- But a bouquet is just the 4 flowers in it. Both of those orders make the same bouquet.
- How many times is each bouquet counted? The 4 flowers can be put in order in 4! = 4 x 3 x 2 x 1 = 24 ways, so each bouquet was counted 24 times.
- The fix: 3,024 / 24 = 126 bouquets.
- The test to run first: swap two choices. If the result changes (seats, ranks, codes, roles), keep the order. If it doesn't (groups, teams, bouquets, handshakes), divide by r!.
- The fix in one sentence: if swapping two choices gives the same result, divide the ordered count by r!.

## Worked examples
### Worked example 1 (test level)
On screen:
A florist will make a bouquet using 4 different types of flowers chosen from 9 types. How many different bouquets are possible?
A. 36
B. 126
C. 3,024
D. 6,561

Steps:
1. Swap test: rose-lily-tulip-daisy and daisy-tulip-lily-rose are the same bouquet. Order doesn't matter.
2. Ordered count: 9 x 8 x 7 x 6 = 3,024.
3. Each bouquet appears in 4! = 24 orders.
4. Divide: 3,024 / 24 = 126.
5. Check: 9 x 8 x 7 x 6 / (4 x 3 x 2 x 1) = 126.

Answer: B (126).

Why the wrong choices are wrong:
- A. 36: 9 x 4, multiplying the two numbers in the question.
- C. 3,024: counts every order of the same 4 flowers as a different bouquet.
- D. 6,561: 9 x 9 x 9 x 9, which lets the same type of flower be chosen more than once and also keeps the order.

## Traps to call out
- `order_matters` at 0:12 and 0:45: Ace's 3,024 (choice C) counts arrangements when the order of the flowers does not matter.
- `with_replacement` at 1:00: choice D lets a flower type repeat.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. A row of 9 flower icons, each a different type.
- 0:12 Ace writes "9 x 8 x 7 x 6 = 3,024" on a whiteboard and taps C confidently.
- 0:25 Two hands build bouquets side by side, adding the same 4 flowers in opposite orders. The two finished bouquets are identical, and an equals sign appears between them. Ace's smile drops.
- 0:45 One bouquet with 24 small "order" cards fanned behind it, and the label "counted 24 times".
- 1:00 Correct solve: "3,024 / 4! = 3,024 / 24 = 126", answer boxed, choice B highlighted with a green check.
- 1:30 Fix card: "Swap two choices. Same result? Divide by r!."

## Desmos segment
None.

## Practice prompt
At a meeting, each of 8 people shakes hands once with each of the other people. How many handshakes take place?
A. 56
B. 64
C. 16
D. 28

Answer: D (28). A handshake between two people is the same handshake whichever person you name first, so order doesn't matter: 8 x 7 / 2! = 56 / 2 = 28. A counts each handshake twice, once for each order. B is 8 x 8, which counts both orders and lets people shake their own hands. C is 8 x 2, multiplying the two numbers in the setup.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
