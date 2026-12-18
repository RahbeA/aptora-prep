---
video_id: ACT-MATH-U05-S02-WALK-01
title: Permutations and combinations: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can split a counting problem into separate choices, decide for each one whether order matters, and multiply the counts.

## Concepts
- Decide for each choice: permutation (order matters) or combination (order doesn't).
- Write the falling product for each choice.
- Divide by r! only for the choice where order doesn't matter.
- Separate choices that both happen get multiplied.

## Prerequisites
ACT-MATH-U05-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: two separate choices. Chorus: order doesn't matter. Lead and understudy: order matters.
- 0:40 Step 2: falling products, 8 x 7 x 6 = 336 and 5 x 4 = 20.
- 1:00 Step 3: divide the chorus count by 3! = 6: 336 / 6 = 56.
- 1:20 Step 4: both choices happen, so multiply: 56 x 20 = 1,120.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- This problem has two separate choices. Treat each one on its own before combining.
- The chorus: 3 dancers stand together with no special spots, so swapping two of them gives the same chorus. Order doesn't matter: combination.
- The singers: lead and understudy are different jobs. Swapping the two people gives a different result. Order matters: permutation.
- Chorus: 8 x 7 x 6 = 336 ordered picks, and each chorus appears in 3! = 6 orders, so 336 / 6 = 56 choruses.
- Singers: 5 choices for the lead, then 4 for the understudy: 5 x 4 = 20.
- Every chorus can go with every lead and understudy pair, so multiply: 56 x 20 = 1,120. Add only when you choose one option or the other, never when both choices happen.
- On the ACT: 4 choices, and the wrong ones here are exactly what you get by treating both choices the same way.

## Worked examples
### The problem
On screen: A director will choose 3 of 8 dancers to form a chorus, where the order of the 3 dancers does not matter. The director will also choose a lead singer and an understudy, two different people, from 5 singers. How many different ways can the director make both choices?
A. 76
B. 560
C. 1,120
D. 6,720
- Chorus (order doesn't matter): 8 x 7 x 6 / (3 x 2 x 1) = 336 / 6 = 56.
- Lead and understudy (order matters): 5 x 4 = 20.
- Both happen: 56 x 20 = 1,120.
- Answer: C (1,120).
- A: 76 is 56 + 20, adding counts for two choices that both happen. B: 560 is 56 x 10; it treats the lead and understudy as a pair with no roles (5 x 4 / 2 = 10), but swapping them gives a different result. D: 6,720 is 336 x 20; it never divides the chorus count by 3!, so it counts every order of the same 3 dancers.

## Traps to call out
- `wrong_operation` at 1:40: choice A adds the two counts instead of multiplying.
- `order_ignored` at 1:40: choice B divides out the order of the lead and the understudy, whose roles make order count.
- `order_matters` at 1:40: choice D keeps the order of the chorus, which has none.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. Two zones: a stage with 3 empty spots in a row labeled "Chorus", and two chairs labeled "Lead" and "Understudy".
- 0:15 On the stage, two dancer silhouettes swap and a green "same chorus" stamp appears. On the chairs, the two singers swap and a red "different!" stamp appears. Ace sorts a "combination" tag onto the stage and a "permutation" tag onto the chairs, nonverbal.
- 0:40 Under the stage: "8 x 7 x 6 = 336". Under the chairs: "5 x 4 = 20".
- 1:00 "336 / 3! = 336 / 6 = 56" under the stage.
- 1:20 A big multiplication sign joins the two zones: "56 x 20 = 1,120". Choice C highlighted.
- 1:40 Red labels: A "added", B "lost the roles", D "kept the chorus order".
- 2:30 Card: "On the ACT: 4 choices. Decide order for each choice separately."
- 2:45 Recap: "One choice at a time: order or not? Then multiply." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A lunch combo comes with 2 different side dishes chosen from 6, where the order of the sides doesn't matter, and 1 drink chosen from 5. How many different combos are possible?
Answer: 75. Sides: 6 x 5 / 2 = 15. Drinks: 5. Both choices happen, so multiply: 15 x 5 = 75.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
