---
video_id: ACT-MATH-U05-S04-EXP-01
title: Expected value
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find an expected value by weighting each outcome by its probability, handle costs and losses as negative values, and tell whether a game is fair.

## Concepts
- Expected value (E) is the long-run average result of a random process.
- Multiply each value by its probability.
- Add the products: E = x_1 p_1 + x_2 p_2 + ...
- E doesn't have to be a value that can actually happen.
- Losses are negative. The cost to play comes out of every outcome, or gets subtracted once at the end.
- A game is fair when the expected net value is 0.

## Prerequisites
ACT-MATH-U05-S03 (probability of events). Video: ACT-MATH-U05-S03-EXP-01.

## Outline
- 0:00 Hook: a cereal box prize card worth 1, 2 or 5 points. "Average prize: 8/3?"
- 0:20 Expected value: weight each value by its chance.
- 0:50 Worked example 1 (easy): the prize card.
- 1:50 Money games: losses are negative, take out the cost.
- 2:30 Worked example 2 (test level): the card game.
- 3:40 Fair games: expected net value 0.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- Expected value is what the results average out to over many, many tries. It is a weighted average: values that happen more often count more.
- To find it, multiply each value by its probability, then add the products. Before you start, check that the probabilities add to 1.
- Averaging the values without the probabilities (adding them and dividing by how many there are) treats every value as equally likely. That is only right when they really are.
- E can be a value that never happens on one try, such as 2.1 points. It is an average, not a prediction for one box.
- Money games: the net result is prize minus cost. A player who wins nothing still paid, so that outcome is a loss, written as a negative number. Either subtract the cost from every outcome, or find the expected prize and subtract the cost once at the end. Both give the same answer.
- A game is fair when the expected net value is 0: over time, a player neither gains nor loses. The fair price equals the expected prize.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). A small table keeps the work organized.

## Worked examples
### Worked example 1 (easy)
On screen: Each box of a cereal holds one prize card. A card is worth 1 point with probability 0.5, 2 points with probability 0.3, and 5 points with probability 0.2. What is the expected number of points on one card?
A. 1
B. 2.1
C. 2.67
D. 8
- Check: 0.5 + 0.3 + 0.2 = 1.
- Multiply each value by its probability: 1(0.5) = 0.5, 2(0.3) = 0.6, 5(0.2) = 1.0.
- Add: 0.5 + 0.6 + 1.0 = 2.1.
- Answer: B (2.1).
- A: 1 is 0.5 + 0.3 + 0.2, the sum of the probabilities, not the expected value. C: 2.67 is (1 + 2 + 5) / 3, rounded, which treats the three values as equally likely. D: 8 is 1 + 2 + 5, the sum of the values with no probabilities.

### Worked example 2 (test level)
On screen: A game costs $3 to play. The player draws one card at random from 10 cards. One card wins $15, two cards win $5 each, and the other seven cards win nothing. What is the player's expected net gain for one game?
A. -$0.50
B. $1.60
C. $2.50
D. $3.67
- Table of net values (prize minus the $3 cost): $12 with probability 1/10, $2 with probability 2/10, -$3 with probability 7/10.
- Check: 1/10 + 2/10 + 7/10 = 1.
- Multiply and add: 12(0.1) + 2(0.2) + (-3)(0.7) = 1.2 + 0.4 - 2.1 = -0.5.
- Other way: expected prize 15(0.1) + 5(0.2) = 2.5, then 2.5 - 3 = -0.5.
- Answer: A (-$0.50).
- B: $1.60 is 12(0.1) + 2(0.2); it takes the $3 out of the winning cards but forgets that the seven losing cards cost the player $3 too. C: $2.50 is the expected prize; it never subtracts the cost. D: $3.67 is (15 + 5 + 0) / 3 - 3, rounded; it averages the three prize amounts as if they were equally likely.

## Traps to call out
- `unweighted_mean` at 0:50 and 2:30: choice C in worked example 1 and choice D in worked example 2 average the values without weighting them.
- `sign_error` at 2:30: choice B in worked example 2 drops the -$3 loss on the losing cards.
- `partial_step` at 2:30: choice C in worked example 2 stops before subtracting the cost.

## Visuals
- 0:00 Blueprint grid background. A cereal box with three prize cards fanned out: "1 point", "2 points", "5 points". Text: "(1 + 2 + 5) / 3?" with a question mark.
- 0:20 A bar of 10 equal cells: 5 cells labeled "1", 3 cells labeled "2", 2 cells labeled "5". Caption: "Values that happen more often count more."
- 0:50 Worked example 1 card with choices A to D, then a table with columns "value", "probability", "value x probability": rows 1 | 0.5 | 0.5, 2 | 0.3 | 0.6, 5 | 0.2 | 1.0, total 2.1. B highlighted. Ace opens a cereal box and peeks at a card, nonverbal.
- 1:50 A ticket labeled "Cost $3" with an arrow to "every outcome: prize - 3".
- 2:30 Worked example 2 card. Ten face-down cards, then flipped: one "$15", two "$5", seven blank. Table: "net value", "probability", "product": 12 | 0.1 | 1.2, 2 | 0.2 | 0.4, -3 | 0.7 | -2.1, total -0.5 (the -3 and -2.1 in red). A highlighted.
- 3:40 A balance scale with "expected prize $2.50" on one side and "price" on the other. It levels when the price reads "$2.50". Caption: "Fair: expected net = 0".
- 4:10 Card: "On the ACT: 4 choices. Value x probability, then add."
- 4:30 Recap card: "Weight by probability. Losses negative. Fair means 0." Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
A game pays a prize of $20 with probability 0.15 and pays nothing otherwise. What price to play would make the game fair?
Answer: $3. Expected prize: 20(0.15) + 0(0.85) = 3. The game is fair when the expected net value is 0, so the price must equal the expected prize, $3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
