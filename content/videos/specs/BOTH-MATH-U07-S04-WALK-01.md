---
video_id: BOTH-MATH-U07-S04-WALK-01
title: Percents: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U07
skill_ids: [BOTH-MATH-U07-S04]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can find an original amount from the amount after a percent increase by dividing by the multiplier, instead of working the percent forward.

## Concepts
- A 15% increase multiplies the original by 1.15.
- So original x 1.15 = new amount.
- To go backward, divide: original = new amount / 1.15.
- Taking 15% of the new amount uses the wrong base.

## Prerequisites
BOTH-MATH-U07-S04-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Ace's move: subtract 15% of 69. On-screen question: "Does that undo the increase?"
- 0:30 Step 1: write the increase as a multiplier equation.
- 1:00 Step 2: divide to go backward.
- 1:20 Step 3: check by going forward.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT, and the Desmos check.
- 2:45 Recap and practice prompt.

## Script notes
- "After a 15% increase, the club has 69 members" means the original number, call it m, was multiplied by 1.15: m x 1.15 = 69.
- Undo multiplication with division: m = 69 / 1.15 = 60.
- Check forward: 15% of 60 is 9, and 60 + 9 = 69. It works.
- Why not subtract 15% of 69: the 15% was a percent of the original (60), not of 69. Taking 15% of 69 uses the wrong base, so it does not undo the increase: 69 x 0.85 = 58.65.
- Members are whole people, so an answer like 58.65 is a red flag on its own.
- This is also a good place to plug in the answers: the choice that grows by 15% into 69 is the answer.
- On the ACT: 4 choices. On the SAT: the same question could be a student-produced response where you enter 60 yourself, and Desmos is available for the whole Math section in Bluebook.

## Worked examples
### The problem
On screen: After a 15% increase, the number of members in a chess club is 69. How many members did the club have before the increase?
A. 54
B. 58.65
C. 60
D. 79.35
- Let m be the original number of members. A 15% increase means m x 1.15 = 69.
- m = 69 / 1.15 = 60.
- Check: 60 x 1.15 = 69.
- Answer: C (60).
- A: 54 is 69 - 15, subtracting 15 members instead of 15%. B: 58.65 is 69 x 0.85, taking 15% of the new amount (the wrong base); also, members must be a whole number. D: 79.35 is 69 x 1.15, applying the increase again instead of undoing it.

## Traps to call out
- `wrong_direction` at 0:15 and again at 1:40: Ace works forward from 69 instead of backward from the original.
- `wrong_base` at 1:40: choice B takes 15% of 69, the new amount, instead of the original.

## Visuals
- 0:00 Blueprint grid background. The problem card with all four choices.
- 0:15 Ace writes "69 - 15% of 69 = 58.65" and circles B.
- 0:30 An arrow diagram: a box "m" with an arrow labeled "x 1.15" pointing to a box "69".
- 1:00 The arrow reverses: "69" with an arrow labeled "/ 1.15" pointing back to "60".
- 1:20 Forward check: "60 + 15% of 60 = 60 + 9 = 69", with a check mark. Choice C highlighted. Ace looks at his 58.65, then at the check mark, and quietly erases his circle.
- 1:40 One-line red labels on the wrong choices: A "subtracted 15 people", B "15% of the wrong number", D "increased again".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer; Desmos for all of Math". Then the Desmos screen.
- 2:45 Recap: "New = original x multiplier. Going back? Divide by the multiplier." Then the practice prompt card.

## Desmos segment
- Type `69/1.15`: Desmos shows = 60.
- Type `60*1.15`: Desmos shows = 69, the forward check.

## Practice prompt
A jacket is marked down 30%. Then the sale price is reduced by another 10%. The final price is what percent of the original price?
A. 40%
B. 60%
C. 63%
D. 70%
Answer: C (63%). Use multipliers: 0.70 x 0.90 = 0.63, so the final price is 63% of the original. With a $100 jacket: $100 to $70, then 10% of $70 is $7, so $63. A is the total of the two discounts, not the price. B subtracts both discounts from 100% as if they were taken from the same base. D ignores the second discount.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
