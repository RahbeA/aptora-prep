---
video_id: ACT-MATH-U05-S03-TRAP-01
title: Trap: Without replacement changes the odds
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S03, ACT-MATH-U05-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student updates both the top and the bottom of each fraction after every draw when items are not put back.

## Concepts
Without replacement, each draw removes an item, so the next draw has one fewer item in all.
If the item drawn was the kind you want, the next draw also has one fewer of that kind.
Using the same fraction for every draw treats the draws as if items could repeat.
The same answer comes from counting groups: favorable groups over all groups.

## Prerequisites
ACT-MATH-U05-S03-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace uses 5/8 three times and picks B
- 0:25 Reveal: after a blue pen comes out, there aren't 5 blue pens and 8 pens anymore
- 0:45 Why: each draw changes what's left
- 1:00 The fix, worked in full: 5/8 x 4/7 x 3/6
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- Ace's answer, 5/8 x 5/8 x 5/8 = 125/512, would be right only if each pen went back in the drawer before the next pick.
- Here the pens stay out. After one blue pen is taken, the drawer has 7 pens and 4 of them are blue. After a second blue pen, it has 6 pens and 3 are blue.
- So the chances are 5/8, then 4/7, then 3/6. Multiply: 5/8 x 4/7 x 3/6 = 60/336 = 5/28.
- Check by counting groups (from ACT-MATH-U05-S02): there are 10 groups of 3 blue pens out of 56 groups of 3 pens, and 10/56 = 5/28.
- The fix in one sentence: when items aren't put back, take one off the bottom every draw, and one off the top every time you drew the kind you want.

## Worked examples
### Worked example 1 (test level)
On screen:
A drawer holds 3 red pens and 5 blue pens. Three pens are taken out at random, one at a time, and no pen is put back. What is the probability that all three pens are blue?
A. 5/28
B. 125/512
C. 5/14
D. 5/8

Steps:
1. First pen blue: 5/8.
2. Second pen blue, with 4 blue of 7 left: 4/7.
3. Third pen blue, with 3 blue of 6 left: 3/6.
4. Multiply: 5/8 x 4/7 x 3/6 = 60/336 = 5/28.
5. Check by groups: 5C3 / 8C3 = 10/56 = 5/28.

Answer: A (5/28).

Why the wrong choices are wrong:
- B. 125/512: 5/8 x 5/8 x 5/8, as if each pen were put back before the next draw.
- C. 5/14: 5/8 x 4/7, which stops after two pens.
- D. 5/8: the chance for the first pen only.

## Traps to call out
- `with_replacement` at 0:12 and 0:45: Ace's 125/512 (choice B) uses 5/8 for every draw as if the pens went back.
- `partial_step` at 1:00: choices C and D stop before all three draws are multiplied.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. A drawer with 3 red pens and 5 blue pens.
- 0:12 Ace writes "5/8 x 5/8 x 5/8 = 125/512" and taps B confidently.
- 0:25 A blue pen lifts out of the drawer and stays on the desk. The drawer's label changes from "5 blue of 8" to "4 blue of 7". Ace's smile drops.
- 0:45 A second blue pen comes out: the label changes to "3 blue of 6". The three fractions 5/8, 4/7, 3/6 line up next to Ace's 5/8, 5/8, 5/8 with the last two of his crossed out in red.
- 1:00 Correct solve: "5/8 x 4/7 x 3/6 = 60/336 = 5/28", answer boxed, choice A highlighted with a green check. Small side note: "10/56 = 5/28".
- 1:30 Fix card: "Not put back? One less on the bottom every draw."

## Desmos segment
None.

## Practice prompt
A playlist has 12 different songs, and 3 of them are by the same band. The shuffle plays 2 different songs at random, one after the other, and never repeats a song. What is the probability that both songs are by that band?
A. 1/16
B. 1/4
C. 1/2
D. 1/22

Answer: D (1/22). First song: 3/12. Second song, with 2 of that band's songs among the 11 left: 2/11. Multiply: 3/12 x 2/11 = 6/132 = 1/22. A is 3/12 x 3/12, as if the first song could play again. B is the chance for the first song only. C is 3/12 + 3/12, adding instead of multiplying.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
