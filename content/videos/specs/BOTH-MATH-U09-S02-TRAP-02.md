---
video_id: BOTH-MATH-U09-S02-TRAP-02
title: Trap: The wrong number from the table
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S02, BOTH-MATH-U08-S05, BOTH-READ-U03-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student pulls the inside cell that matches both labels, not the row or column total that sits next to it.

## Concepts
Inside cells of a two-way table fit two labels at once; totals fit only one.
A conditional probability needs one cell on top and one total on the bottom.
Point at the cell with two fingers: one on its row label, one on its column label.

## Prerequisites
BOTH-MATH-U09-S02-EXP-01. BOTH-MATH-U08-S05 (two-way tables).

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace grabs the iced total, 90, and picks A
- 0:25 Reveal: 90 includes small iced drinks, so it can't be part of 120 large drinks
- 0:45 Why: the total sits right next to the cell
- 1:00 The fix, worked in full
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The table in words: hot drinks, 34 small and 56 large, 90 in all. Iced drinks, 26 small and 64 large, 90 in all. Small drinks total 60, large drinks total 120, and all orders total 180.
- The condition is "from the large drinks", so the denominator is 120.
- The numerator must be iced AND large: one cell, 64.
- Ace used 90, the iced total. That number counts the 26 small iced drinks too, which aren't large at all.
- Quick sense check: the numerator must be a part of the denominator's group. 90 iced drinks can't all be among the large ones once you see 26 of them are small.
- The same habit matters when reading tables in a Reading passage: the cell and the total answer different questions.
- The fix in one sentence: the top of the fraction is the cell where both labels meet, never a total.

## Worked examples
### Worked example 1 (test level)
On screen:
A cafe recorded 180 drink orders. Hot drinks: 34 small and 56 large (90 hot). Iced drinks: 26 small and 64 large (90 iced). In all, 60 orders were small and 120 were large. One of the large drinks is picked at random. Find the probability that the drink picked is iced.
A) 3/4
B) 8/15
C) 32/45
D) 16/45

Steps:
1. The condition: large. Denominator: 120.
2. The cell that is both iced and large: 64.
3. P = 64/120 = 8/15.
4. Check: hot and large is 56/120 = 7/15, and 8/15 + 7/15 = 1.

Answer: B) 8/15.

Why the wrong choices are wrong:
- A) 3/4: 90/120, using the iced total instead of the iced and large cell.
- C) 32/45: 64/90, dividing by the iced drinks instead of the large drinks.
- D) 16/45: 64/180, dividing by every order.

## Traps to call out
- `wrong_table_value` at 0:12 and 0:45: Ace takes the iced total, 90, instead of the cell, 64 (choice A).
- `wrong_condition` at 1:00: choices C and D divide by the wrong group.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. The table beside it: rows Hot, Iced, Total; columns Small, Large, Total; cells 34, 56, 90 / 26, 64, 90 / 60, 120, 180.
- 0:12 Ace slides a finger along the Iced row to the end, circles 90, writes "90/120", and taps A.
- 0:25 The 90 splits into two blocks, 26 small and 64 large; the 26 block flashes red. Ace's smile drops.
- 0:45 Two hands point: one at the Iced row label, one at the Large column label. They meet at 64, which glows green.
- 1:00 Correct solve: "64/120 = 8/15", B boxed with a green check, and the check line "7/15 + 8/15 = 1".
- 1:30 Fix card: "Top = the cell where both labels meet. Bottom = the condition's total."

## Desmos segment
None.

## Practice prompt
Using the same cafe table, one of the hot drinks is picked at random. Find the probability that the drink picked is small.

Answer: 17/45. The condition is hot: 90 drinks. The cell that is hot and small is 34. 34/90 = 17/45. Using the small total, 60, gives 60/90 = 2/3, the trap.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
