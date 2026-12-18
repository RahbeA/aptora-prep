---
video_id: BOTH-MATH-U03-S03-DESMOS-01
title: Systems from word problems, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S03, BOTH-MATH-U00-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write a word problem as two equations in x and y, graph them in Desmos, read the intersection, and match the coordinate to the quantity the question asks for.

## Concepts
Desmos graphs only in x and y, so decide in words what x counts and what y counts before typing.
One equation per fact: a count fact and a value fact.
The intersection is the one pair of amounts that satisfies both facts.
Each coordinate has a meaning; the answer is the coordinate (or combination) the question names.
Only the intersection answers the question; an intercept dot is a different feature of the graph.

## Prerequisites
BOTH-MATH-U00-S03 (video BOTH-MATH-U00-S03-DESMOS-01). BOTH-MATH-U03-S03 (video BOTH-MATH-U03-S03-EXP-01).

## Outline
- 0:00 Hook: the coffee blend question on screen; Ace clicks the first gray dot he sees and points at 30
- 0:15 Name the unknowns: x = pounds of $8.50 beans, y = pounds of $13 beans
- 0:35 Write the two equations: weight fact and cost fact
- 0:55 Type both into Desmos and set the window
- 1:20 Click the crossing: (18, 12); y is the answer
- 1:45 By-hand check and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Write the letter meanings on screen first: x = pounds of the $8.50 beans, y = pounds of the $13.00 beans. When you read the intersection later, this note tells you which coordinate answers the question.
- Weight fact: the two kinds of beans add up to 30 pounds, so x + y = 30.
- Cost fact: x pounds at $8.50 cost 8.5x dollars, and y pounds at $13 cost 13y dollars. Together they cost $309, so 8.5x + 13y = 309.
- In Desmos, the first gray dot you click might be an intercept, where a line meets an axis. The line x + y = 30 has intercept dots at (30, 0) and (0, 30). The answer is the dot where the two lines meet.
- The intersection is (18, 12): 18 pounds of $8.50 beans and 12 pounds of $13 beans. The question asks about the $13 beans, which is y, so the answer is 12.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld, so keep the substitution route ready.

## Worked examples
### Worked example 1 (test level)
On screen:
A coffee shop mixes beans that cost $8.50 per pound with beans that cost $13.00 per pound to make 30 pounds of a blend. The beans in the blend cost $309 in all. How many pounds of the $13.00 beans are in the blend?
A) 12
B) 15
C) 18
D) 30

Steps in Desmos:
1. Let x = pounds of $8.50 beans and y = pounds of $13.00 beans.
2. Line 1: x+y=30. Line 2: 8.5x+13y=309.
3. Set the window to x from -5 to 40 and y from -5 to 40.
4. Click either line, then click the gray dot where the lines cross. Label: (18, 12).
5. y counts the $13.00 beans, so the answer is 12 pounds.

Answer: A) 12.

By-hand check: from x + y = 30, x = 30 - y. Substitute: 8.5(30 - y) + 13y = 309, so 255 - 8.5y + 13y = 309, which gives 255 + 4.5y = 309, so 4.5y = 54 and y = 12. Then x = 18. Check: 8.5(18) + 13(12) = 153 + 156 = 309.

Why the wrong choices are wrong:
- B) 15: assumes half of each kind and ignores the cost fact. With 15 pounds of each, the cost is 8.5(15) + 13(15) = 127.5 + 195 = 322.5 dollars, not 309.
- C) 18: the x-coordinate, which is the pounds of $8.50 beans. It is also what you get if the prices are attached to the wrong letters.
- D) 30: the y-intercept of line 1, (0, 30), which is the first gray dot that shows when line 1 is clicked. It is not where the lines meet.

## Traps to call out
- `wrong_quantity` at 1:20: answering 18, the pounds of the cheaper beans, when the question asks about the $13.00 beans (choice C).
- `wrong_feature` at 0:00 and 1:45: reading the intercept dot (0, 30) instead of the intersection (choice D).

## Visuals
- 0:00 Question card with "$13.00 beans" highlighted. Ace clicks line 1 in Desmos, taps the dot at (0, 30), and points at choice D.
- 0:15 Labels card: "x = pounds of $8.50 beans" in blue, "y = pounds of $13.00 beans" in green. It stays pinned in the top corner for the rest of the video.
- 0:35 Two equation boxes: "weight: x + y = 30" and "cost: 8.5x + 13y = 309", with the matching words in the story underlined in the same colors.
- 0:55 Desmos with a key-press ticker. Window x from -5 to 40, y from -5 to 40. Line 1 blue through (30, 0) and (0, 30); line 2 green through about (36.4, 0) and (0, 23.8).
- 1:20 Gray dot at (18, 12) with its label open. Arrow from the 12 to the pinned "y = pounds of $13.00 beans" label. Ace looks from his dot at (0, 30) to the crossing, shrugs, and moves to choice A.
- 1:45 By-hand panel: substitution in four lines, then the check 153 + 156 = 309.
- 2:35 Recap card: "Name x and y. One equation per fact. Read the crossing, not an intercept."

## Desmos segment
1. Line 1 type: `x+y=30`. A falling line appears through (30, 0) and (0, 30).
2. Line 2 type: `8.5x+13y=309`. A less steep falling line appears through about (36.35, 0) and (0, 23.77).
3. Set the window to x from -5 to 40 and y from -5 to 40 (wrench icon).
4. Click either line. Gray dots appear at the intercepts and at the crossing. Click the crossing; its label reads (18, 12).
5. Read the answer from the labels card: y is pounds of $13.00 beans, so the answer is 12.

## Practice prompt
A theater sold 250 tickets for one show. Balcony tickets cost $18 and floor tickets cost $26. Ticket sales totaled $5,620. How many floor tickets were sold?

Answer: 140. Let x = balcony tickets and y = floor tickets. Type x+y=250 and 18x+26y=5620 into Desmos; the lines cross at (110, 140). y counts floor tickets, so the answer is 140. By hand: 18(250 - y) + 26y = 5620, so 4500 + 8y = 5620, 8y = 1120 and y = 140. Check: 18(110) + 26(140) = 1980 + 3640 = 5620.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
