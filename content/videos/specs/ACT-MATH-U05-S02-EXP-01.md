---
video_id: ACT-MATH-U05-S02-EXP-01
title: Permutations and combinations
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can decide whether order matters, count arrangements with a falling product, count groups by dividing out the order, and count arrangements of letters that repeat.

## Concepts
- First question every time: does order matter? Would swapping two choices make a different result?
- Permutation (order matters: ranks, positions, codes): choosing r of n in order is a falling product of r factors, n x (n - 1) x ...
- n! (n factorial) means n x (n - 1) x ... x 1, the number of ways to line up n different things.
- Combination (order doesn't matter: groups, teams, selections): take the permutation count and divide by r!, because each group shows up in r! orders.
- Identical items: to arrange letters where some repeat, divide n! by the factorial of each repeat count.

## Prerequisites
ACT-MATH-U05-S01 (counting principle). Video: ACT-MATH-U05-S01-EXP-01.

## Outline
- 0:00 Hook: two cards side by side, "a 4-letter password" and "a 4-book reading list". "Same math?"
- 0:20 The order question: would swapping two choices change the result?
- 0:45 Permutations: the falling product.
- 1:15 Worked example 1 (easy): the password.
- 2:05 Combinations: divide out the order with r!.
- 2:40 Worked example 2 (test level): the reading list.
- 3:40 Identical items: arranging the letters of BOOK.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- Ask the swap question. In a password, swapping two letters makes a different password, so order matters. In a reading list, swapping two books gives the same list, so order doesn't matter.
- Permutation: fill the positions one at a time. With 6 letters and 4 positions, no repeats: 6 x 5 x 4 x 3. That is a falling product with r = 4 factors.
- Factorial: n! means multiply n by every whole number below it down to 1. 4! = 4 x 3 x 2 x 1 = 24. It counts the ways to line up 4 different things.
- Combination: count as if order mattered, then divide by r!, the number of orders each group can appear in. For 4 books, every set of 4 shows up in 4! = 24 orders, so divide by 24.
- Identical items: BOOK has 4 letters, but the two Os look the same. 4! = 24 counts each word twice (swap the Os and nothing changes), so divide by 2!: 24 / 2 = 12.
- Don't count on a formula sheet (check act.org for your test). The falling product and "divide by r!" are easy to rebuild from the swap question.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). The wrong choices are usually the other count: the permutation when you needed the combination, or the reverse.

## Worked examples
### Worked example 1 (easy)
On screen: A password is made of 4 different letters chosen from the letters A, B, C, D, E and F. How many different passwords are possible?
A. 15
B. 24
C. 30
D. 360
- Does order matter? Yes: ABCD and DCBA are different passwords.
- Falling product, 4 factors: 6 x 5 x 4 x 3 = 360.
- Answer: D (360).
- A: 15 is the number of groups of 4 letters (360 / 24), which ignores that the order of the letters matters. B: 24 is 4!, the ways to arrange 4 letters once they are chosen, without counting which letters were chosen. C: 30 is 6 x 5, stopping after 2 of the 4 positions.

### Worked example 2 (test level)
On screen: A reading club will choose 4 of 10 novels for its summer list. The order of the novels on the list does not matter. How many different summer lists are possible?
A. 40
B. 210
C. 5,040
D. 10,000
- Does order matter? No: the same 4 novels in a different order are the same list.
- Count in order first: 10 x 9 x 8 x 7 = 5,040.
- Each list of 4 appears in 4! = 24 orders, so divide: 5,040 / 24 = 210.
- Check: 10 x 9 x 8 x 7 / (4 x 3 x 2 x 1) = 210.
- Answer: B (210).
- A: 40 is 10 x 4, multiplying the two numbers in the question. C: 5,040 counts every order of the same 4 novels as a different list. D: 10,000 is 10 x 10 x 10 x 10, which lets the same novel be picked more than once.

## Traps to call out
- `order_ignored` at 1:15: choice A in worked example 1 counts groups when the order of the letters matters.
- `partial_step` at 1:15: choice C stops the falling product after two factors.
- `order_matters` at 2:40: choice C in worked example 2 counts orders when the list has none.
- `with_replacement` at 2:40: choice D lets a novel repeat.
- `identical_items` at 3:40: 4! = 24 for BOOK counts the two Os as different.

## Visuals
- 0:00 Blueprint grid background. Two cards: a padlock with 4 blank letter slots, and a clipboard labeled "Summer list" with 4 blank lines. Text: "Same math?"
- 0:20 On the padlock, two letters swap places and a red "different!" stamp appears. On the clipboard, two titles swap places and a green "same list" stamp appears. Ace looks from one card to the other and shrugs, nonverbal.
- 0:45 Four slots labeled 1st to 4th fill with "6", "5", "4", "3" one at a time.
- 1:15 Worked example 1 card with choices A to D, then "6 x 5 x 4 x 3 = 360". D highlighted.
- 2:05 One set of 4 book spines shown in 24 small rows, each a different order, bracketed as "1 list". Rule card: "groups = (falling product) / r!".
- 2:40 Worked example 2 card, then "10 x 9 x 8 x 7 = 5,040" and "5,040 / 24 = 210". B highlighted.
- 3:40 The letters B, O, O, K. The two Os swap and the word does not change. "4! / 2! = 24 / 2 = 12".
- 4:10 Card: "On the ACT: 4 choices. Ask the swap question first."
- 4:30 Recap card: "Order matters: falling product. Order doesn't: divide by r!. Repeats: divide by each repeat's factorial." Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
How many different arrangements of the letters in the word LLAMA are possible?
A. 20
B. 30
C. 60
D. 120
Answer: B (30). LLAMA has 5 letters with L twice and A twice: 5! / (2! x 2!) = 120 / 4 = 30. A divides by 3! as if one letter appeared three times. C divides by only one 2!, so it still counts the two As (or the two Ls) as different. D is 5!, which treats every letter as different.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
