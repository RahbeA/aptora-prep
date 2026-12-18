---
video_id: BOTH-MATH-U09-S02-WALK-01
title: Conditional probability: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the probability that two picks made without replacement both succeed, using the conditional probability of the second pick.

## Concepts
- Without replacement means the first item is not put back before the second pick.
- After one success is removed, the second pick has one fewer success and one fewer item in all.
- P(both) = P(first) x P(second given first).
- With replacement would use the same fraction twice; that only fits if the item goes back.

## Prerequisites
BOTH-MATH-U09-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: first pick, 5 working of 8: 5/8.
- 0:40 Step 2: second pick given the first worked: 4 working of 7: 4/7.
- 1:05 Step 3: multiply, 5/8 x 4/7 = 20/56 = 5/14.
- 1:25 Check by counting pairs: 10 good pairs out of 28.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT / On the SAT.
- 2:45 Recap and practice prompt.

## Script notes
- 8 batteries: 5 work and 3 are dead. Two are taken out one after the other and not put back.
- First pick: 5 of the 8 work, so 5/8.
- Now one working battery is gone. The box has 7 batteries, and 4 of them work. That is P(second works given the first worked) = 4/7, a conditional probability.
- Both: 5/8 x 4/7 = 20/56. Divide top and bottom by 4: 5/14.
- Counting check: the number of ways to choose 2 of 8 is 8 x 7 / 2 = 28. The ways to choose 2 of the 5 working ones: 5 x 4 / 2 = 10. 10/28 = 5/14.
- On the ACT: 4 choices, and picks without replacement show up often. On the SAT: you might enter 5/14 or a decimal such as .3571.

## Worked examples
### The problem
On screen: A box holds 8 batteries: 5 work and 3 are dead. Two batteries are taken from the box at random, one after the other, without being put back. Find the probability that the two batteries taken both work.
A. 5/14
B. 25/64
C. 4/7
D. 5/8
- First pick: P(works) = 5/8.
- Second pick, given the first worked: 4 working out of 7 left, so 4/7.
- Both: (5/8)(4/7) = 20/56 = 5/14.
- Check: 10 working pairs out of 28 possible pairs, 10/28 = 5/14.
- Answer: A (5/14).
- B: 25/64 is (5/8)(5/8), as if the first battery were put back. C: 4/7 is only the second pick. D: 5/8 is only the first pick.

## Traps to call out
- `with_replacement` at 0:40 and 1:50: choice B uses 5/8 twice.
- `partial_step` at 1:50: choices C and D stop after one of the two picks.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. Eight battery icons, 5 green (work) and 3 gray (dead).
- 0:15 One green battery lifts out: "5/8".
- 0:40 Seven batteries remain, 4 green: "4/7, given the first worked". Ace sets the first battery aside on the table, not back in the box, nonverbal.
- 1:05 "5/8 x 4/7 = 20/56 = 5/14"; choice A highlighted.
- 1:25 Counting card: "pairs from 8: 28", "pairs from the 5 green: 10", "10/28 = 5/14".
- 1:50 Red labels: B "put it back?", C "second pick only", D "first pick only".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer".
- 2:45 Recap: "Without replacement: take one away from the top and the bottom." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A basket holds 4 plain bagels and 6 sesame bagels. Two bagels are taken at random, one after the other, and not put back. Find the probability that the two bagels taken are both sesame.
Answer: 1/3. First pick: 6/10. Second pick given the first was sesame: 5/9. (6/10)(5/9) = 30/90 = 1/3. Using 6/10 twice gives 9/25, which treats the first bagel as if it went back.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
