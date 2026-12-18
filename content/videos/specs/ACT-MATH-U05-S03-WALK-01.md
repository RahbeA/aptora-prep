---
video_id: ACT-MATH-U05-S03-WALK-01
title: Compound events and independence: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can break a compound event into named events, use the "or" rule inside one event and the "and" rule between events, and simplify at the end.

## Concepts
- Name each event and decide which word joins them: and, or, or not.
- Check whether the first event changes the second. Two separate rolls of a die are independent.
- Or: add the chances, then subtract the overlap.
- And (independent): multiply.
- Simplify the fraction last.

## Prerequisites
ACT-MATH-U05-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: name the events. Event 1 is about the first roll ("even or greater than 3"); event 2 is about the second roll ("a 6"). They are joined by "and".
- 0:35 Step 2: does the first roll change the second? No: independent.
- 0:50 Step 3: event 1 is an "or": 3/6 + 3/6 - 2/6 = 4/6.
- 1:15 Step 4: and, so multiply: 4/6 x 1/6 = 4/36.
- 1:30 Step 5: simplify last: 4/36 = 1/9.
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Long probability questions are two or three small ones glued together with "and" and "or". Find the glue words first.
- Event 1: the first roll is even or greater than 3. Even is 2, 4, 6. Greater than 3 is 4, 5, 6. The numbers 4 and 6 are on both lists.
- Or rule: 3/6 + 3/6 - 2/6 = 4/6. Listing it works too: 2, 4, 5, 6 are the four numbers that qualify.
- Event 2: the second roll is a 6: 1/6.
- The first roll can't change the second roll, so the events are independent and "and" means multiply: 4/6 x 1/6 = 4/36.
- Simplify last: 4/36 = 1/9. Reducing at the end keeps the arithmetic simple and avoids mistakes in the middle.
- On the ACT: 4 choices, and two of the wrong choices come from using the wrong rule for one of the glue words.

## Worked examples
### The problem
On screen: A fair 6-sided die, numbered 1 through 6, is rolled twice. What is the probability that the first roll is even or greater than 3, and the second roll is a 6?
A. 1/12
B. 1/9
C. 1/6
D. 5/6
- First roll, even or greater than 3: 3/6 + 3/6 - 2/6 = 4/6 (the numbers 2, 4, 5, 6).
- Second roll, a 6: 1/6.
- Independent rolls, "and": 4/6 x 1/6 = 4/36.
- Simplify: 4/36 = 1/9.
- Answer: B (1/9).
- A: 1/12 is 1/2 x 1/6; it uses only "even" for the first roll and drops "or greater than 3", so it misses the 5. C: 1/6 is 1 x 1/6; adding 3/6 + 3/6 without subtracting the overlap gives 1 for the first roll, as if every roll qualified. D: 5/6 is 4/6 + 1/6, adding for the "and" between the two rolls.

## Traps to call out
- `overlap_counted_twice` at 1:45: choice C counts the 4 and the 6 twice in the first roll.
- `add_vs_multiply` at 1:45: choice D adds the chances of the two rolls when "and" means multiply.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. Two dice side by side labeled "Roll 1" and "Roll 2".
- 0:15 The question text with "or" circled in orange and "and" circled in blue. Under Roll 1: "even or greater than 3". Under Roll 2: "a 6".
- 0:35 An arrow from Roll 1 to Roll 2 with a red X through it and the label "no effect: independent".
- 0:50 Two overlapping circles over the numbers 1 to 6: left circle "Even" holds 2, 4, 6; right circle "Greater than 3" holds 4, 5, 6; the overlap holds 4 and 6; the numbers 1 and 3 sit outside. "3/6 + 3/6 - 2/6 = 4/6". Ace taps the overlap, nonverbal.
- 1:15 "4/6 x 1/6 = 4/36".
- 1:30 "4/36 = 1/9", choice B highlighted.
- 1:45 Red labels: A "dropped greater than 3", C "overlap counted twice", D "added for and".
- 2:30 Card: "On the ACT: 4 choices. Circle the glue words."
- 2:45 Recap: "Name the events, find the glue words, or inside, and between, simplify last." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A fair coin is flipped, and a card is drawn at random from 10 cards numbered 1 through 10. What is the probability of tails and a card that is odd or greater than 7?
Answer: 7/20. Odd: 1, 3, 5, 7, 9 (5 cards). Greater than 7: 8, 9, 10 (3 cards). The 9 is on both lists, so the card event is 5/10 + 3/10 - 1/10 = 7/10. The coin and the card are independent: 1/2 x 7/10 = 7/20.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
