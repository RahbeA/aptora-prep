---
video_id: ACT-MATH-U05-UNIT-01
title: Unit review: Counting and Probability
type: UNIT
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S01, ACT-MATH-U05-S02, ACT-MATH-U05-S03, ACT-MATH-U05-S04, ACT-MATH-U05-S05]
target_minutes: 14
priority: 2
visual_style: blueprint-lab
---

## Goal
The student reviews all five skills of the unit (the counting principle and Venn diagrams, permutations and combinations, compound events, expected value, normal distributions) and solves one test-level problem for each, choosing the right tool from the wording.

## Concepts
- Counting principle: choices made in steps multiply. No repeats: one fewer option each step. Fill restricted steps first. Venn diagrams: overlap first.
- Permutations and combinations: ask whether swapping two choices changes the result. If it does, use the falling product. If not, divide by r!.
- Compound events: "and" multiplies (with updated chances when items aren't put back), "or" adds and subtracts the overlap, "at least one" is 1 - P(none).
- Expected value: multiply each value by its probability and add. Costs and losses are negative. Fair means an expected net value of 0.
- Normal distributions: 68-95-99.7 within 1, 2 and 3 SDs on both sides together; one side gets half. z = (x - mean) / SD.

## Prerequisites
ACT-MATH-U05-S01-EXP-01, ACT-MATH-U05-S02-EXP-01, ACT-MATH-U05-S03-EXP-01, ACT-MATH-U05-S04-EXP-01, ACT-MATH-U05-S05-EXP-01.

## Outline
- 0:00 Hook: five icons on screen: number tiles, a club roster, a quiz sheet, a 4-sided die, a bell curve. "Five problems, one unit. Ready?"
- 0:20 Skill 1, counting principle and Venn diagrams (see ACT-MATH-U05-S01-EXP-01).
- 1:20 Skill 2, permutations and combinations (see ACT-MATH-U05-S02-EXP-01).
- 2:20 Skill 3, compound events (see ACT-MATH-U05-S03-EXP-01).
- 3:20 Skill 4, expected value (see ACT-MATH-U05-S04-EXP-01).
- 4:20 Skill 5, normal distributions (see ACT-MATH-U05-S05-EXP-01).
- 5:20 Problem 1 (counting with a restriction).
- 6:50 Problem 2 (a role plus a group).
- 8:20 Problem 3 (at least one).
- 9:50 Problem 4 (expected net value).
- 11:20 Problem 5 (normal distribution, one side).
- 12:50 On the ACT.
- 13:20 Recap and practice prompt.

## Script notes
- Counting: write one slot per step and fill the slot with a rule first. Multiply the slots. "No digit repeated" means each later slot loses one option.
- Order: a role (president, lead, first place) makes order count. A group (committee, team, set) doesn't. A problem can have both: count each part, then multiply.
- Probability: find the glue words. "And" multiplies, "or" adds and subtracts the overlap, "at least one" goes through "none". Every answer must be between 0 and 1.
- Expected value: build a small table of value and probability. A cost comes out of every outcome, or subtract it once at the end.
- Normal: count SDs from the mean first. The 68-95-99.7 numbers cover both sides; one side gets half. Everything below the mean is 50%.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Don't count on a formula sheet (check act.org for your test); every rule in this unit can be rebuilt from its idea.

## Worked examples
### Problem 1
On screen: A 3-digit number is made from the digits 1 through 9, with no digit used more than once. The number must be greater than 700. How many such numbers are possible?
A. 168
B. 192
C. 243
D. 504
- Restricted step first: the hundreds digit must be 7, 8 or 9 (3 choices). Any such number is greater than 700, since 700 itself can't be made without a 0.
- Tens digit: 8 digits left. Ones digit: 7 digits left.
- 3 x 8 x 7 = 168.
- Answer: A (168).
- B: 192 is 3 x 8 x 8; it forgets that the ones digit has one fewer option than the tens digit. C: 243 is 3 x 9 x 9, which lets every digit repeat. D: 504 is 9 x 8 x 7, every 3-digit number with different digits, ignoring "greater than 700".

### Problem 2
On screen: A club has 7 members. One member will be chosen as president, and then a committee of 3 will be chosen from the other 6 members. The order of the committee members does not matter. How many different ways can the president and the committee be chosen?
A. 27
B. 35
C. 140
D. 840
- President (a role): 7 choices.
- Committee (a group of 3 from the other 6): 6 x 5 x 4 / 3! = 120 / 6 = 20.
- Both happen: 7 x 20 = 140.
- Answer: C (140).
- A: 27 is 7 + 20, adding two choices that both happen. B: 35 is the number of groups of 4 from 7; it picks the 4 people but not which one is president. D: 840 is 7 x 6 x 5 x 4, which also counts the order of the committee members.

### Problem 3
On screen: A student guesses at random on 2 multiple-choice questions. Each question has 4 answer choices, and exactly one choice is correct. What is the probability that the student gets at least one of the 2 questions right?
A. 1/16
B. 1/4
C. 3/8
D. 7/16
- At least one right is the opposite of none right.
- Wrong on one question: 3/4. Wrong on both: 3/4 x 3/4 = 9/16.
- At least one right: 1 - 9/16 = 7/16.
- Answer: D (7/16).
- A: 1/16 is 1/4 x 1/4, both right. B: 1/4 is the chance for one question only. C: 3/8 is 2 x 1/4 x 3/4, exactly one right; it leaves out the case where both are right.

### Problem 4
On screen: A player pays $6 to roll a fair 4-sided die numbered 1 through 4. The player wins a number of dollars equal to twice the number rolled. What is the player's expected net gain per game?
A. -$1.00
B. $1.00
C. $2.50
D. $5.00
- Prizes: $2, $4, $6, $8, each with probability 1/4.
- Expected prize: (2 + 4 + 6 + 8) / 4 = 20 / 4 = 5. Equal chances, so this simple average is the weighted one.
- Net: 5 - 6 = -1.
- Answer: A (-$1.00).
- B: $1.00 is 6 - 5, subtracting in the wrong order, which flips the sign. C: $2.50 is the expected number rolled, before doubling and before the cost. D: $5.00 is the expected prize; it forgets the $6 cost.

### Problem 5
On screen: Scores on a test are normally distributed with a mean of 75 and a standard deviation of 5. About 84% of the scores are below which of the following values?
A. 70
B. 75
C. 80
D. 85
- Below the mean: 50%.
- From the mean to 1 SD above: half of 68% = 34%.
- 50% + 34% = 84%, so the value is 1 SD above the mean: 75 + 5 = 80.
- Answer: C (80).
- A: about 16% of scores are below 70, 1 SD below the mean. B: 50% of scores are below 75, the mean. D: about 97.5% of scores are below 85, 2 SDs above the mean.

## Traps to call out
- `with_replacement` at 5:20: choices B and C in Problem 1 let digits repeat.
- `wrong_operation` at 6:50: choice A in Problem 2 adds instead of multiplying.
- `order_ignored` at 6:50: choice B in Problem 2 ignores that the president's role makes order count.
- `order_matters` at 6:50: choice D in Problem 2 counts orders inside the committee.
- `complement_error` at 8:20: in Problem 3, stopping at 9/16 (none right) instead of subtracting it from 1.
- `sign_error` at 9:50: choice B in Problem 4 flips the sign of the net gain.
- `partial_step` at 9:50: choice D in Problem 4 stops before subtracting the cost.
- `one_sided_band` at 11:20: in Problem 5, adding the whole 68% to the 50% below the mean gives 118%, more than all the scores.

## Visuals
- 0:00 Blueprint grid background. Five small icons in a row: number tiles 1 to 9, a club roster, a quiz sheet, a 4-sided die, a bell curve.
- 0:20 to 4:20 One summary card per skill, each with a one-line rule and an "EXP" tag with its video ID.
- 5:20 Problem 1 card. Three slots labeled hundreds, tens, ones; the hundreds slot shows "7, 8, 9" and a lock icon, then "3 x 8 x 7 = 168". A highlighted; red labels on B, C, D.
- 6:50 Problem 2 card. A crown over one of 7 member silhouettes, then a bracket around 3 of the remaining 6. "7 x 20 = 140". C highlighted.
- 8:20 Problem 3 card. A bar labeled "1" split into "none right: 9/16" and "at least one: 7/16". D highlighted. Ace crosses his fingers over a quiz sheet, nonverbal.
- 9:50 Problem 4 card. A table: roll 1, 2, 3, 4; prize $2, $4, $6, $8; probability 1/4 each. "Expected prize $5, minus $6 = -$1". A highlighted.
- 11:20 Problem 5 card. A bell curve over an axis with ticks 60, 65, 70, 75, 80, 85, 90 (mean 75, SD 5). Everything left of 80 is shaded, labeled "50% + 34% = 84%". C highlighted.
- 12:50 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online, your own permitted calculator on paper."
- 13:20 Recap card listing the five rules. Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
- Type `3*8*7`: Desmos shows = 168, the check for Problem 1.
- Type `1-(3/4)^2`: Desmos shows = 0.4375, which is 7/16, the check for Problem 3.
- Script notes: confirm while recording that Desmos shows the decimal 0.4375 for the second expression.

## Practice prompt
Five different books are placed in a row on a shelf. One particular book must be at the left end. How many different orders are possible? (Enter your answer.)
Answer: 24. The left end has 1 choice (the required book). The other 4 books fill the remaining 4 spots in 4 x 3 x 2 x 1 = 24 orders, so 1 x 24 = 24.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
