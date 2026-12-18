---
video_id: ACT-MATH-U05-S03-WALK-02
title: Compound events and independence: worked problem 2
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
The student can spot an "at least one" question, find the chance that none happen, subtract it from 1, and check that the answer is a sensible probability.

## Concepts
- The words "at least one" are the signal.
- The opposite of "at least one" is "none".
- Find P(none) by multiplying the chances of each "not" event.
- P(at least one) = 1 - P(none).
- Check: every probability is between 0 and 1.

## Prerequisites
ACT-MATH-U05-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: spot "at least one". Counting every case (one red, two red, three red) is slow.
- 0:35 Step 2: the opposite is "no red lights". Each light is not red with chance 1 - 0.4 = 0.6.
- 0:55 Step 3: none red: 0.6 x 0.6 x 0.6 = 0.216.
- 1:15 Step 4: subtract from 1: 1 - 0.216 = 0.784.
- 1:30 Step 5: check: 0.784 is between 0 and 1, and it is larger than the 0.4 chance for one light, which makes sense with three lights.
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- "At least one red light" covers exactly one, exactly two, or all three. Adding those cases takes three calculations.
- The only other possibility is that no light is red. "At least one" and "none" together cover everything, so their chances add to 1.
- Each light is not red with probability 1 - 0.4 = 0.6. The lights are independent, so all three not red: 0.6 x 0.6 x 0.6 = 0.216.
- At least one red: 1 - 0.216 = 0.784.
- Sense check: a probability can never be more than 1. With three chances to hit red, the answer should be bigger than 0.4 but less than 1. 0.784 fits.
- On the ACT: 4 choices, and the chance of "none" is almost always one of the wrong choices, because it is the last number you write before subtracting.

## Worked examples
### The problem
On screen: A driver passes through 3 traffic lights on the way to school. At each light, the probability that it is red when the driver arrives is 0.4, and the lights are independent of each other. What is the probability that the driver gets at least one red light?
A. 0.064
B. 0.216
C. 0.784
D. 1.2
- At least one red is the opposite of no red lights.
- Not red at one light: 1 - 0.4 = 0.6.
- No red at all three: 0.6 x 0.6 x 0.6 = 0.216.
- At least one red: 1 - 0.216 = 0.784.
- Check: 0.784 is between 0 and 1 and greater than 0.4.
- Answer: C (0.784).
- A: 0.064 is 0.4 x 0.4 x 0.4, the chance that all three lights are red, not at least one. B: 0.216 is the chance of no red lights; it stops before the subtraction. D: 1.2 is 0.4 + 0.4 + 0.4; adding counts the cases with two or three red lights more than once, and it fails the check because a probability can't be more than 1.

## Traps to call out
- `complement_error` at 1:45: choice B gives the chance of none, the complement of what was asked.
- `wrong_quantity` at 1:45: choice A is the chance of all three red.
- `overlap_counted_twice` at 1:45: choice D adds the three chances without taking out the outcomes where more than one light is red.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A road with three traffic lights in a row.
- 0:15 "at least one" highlighted in the question. Three small panels appear: "1 red", "2 red", "3 red", then a fourth panel "0 red" set apart from the others.
- 0:35 Each light shows "not red: 0.6".
- 0:55 "0.6 x 0.6 x 0.6 = 0.216" under the "0 red" panel. Ace drives a toy car past three green lights, nonverbal.
- 1:15 A full bar labeled "1" split into a short piece "none: 0.216" and a long piece "at least one: 0.784". Choice C highlighted.
- 1:30 A number line from 0 to 1 with 0.4 and 0.784 marked; 1.2 sits off the end in red.
- 1:45 Red labels: A "all three red", B "none: stopped early", D "more than 1".
- 2:30 Card: "On the ACT: 4 choices. At least one = 1 - none."
- 2:45 Recap: "Spot at least one, find none, subtract from 1, check 0 to 1." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A spinner has 5 equal sections, and exactly one of them is gold. The spinner is spun 2 times. What is the probability that it lands on gold at least once?
Answer: 9/25. Not gold on one spin: 4/5. Not gold on both spins: 4/5 x 4/5 = 16/25. At least once: 1 - 16/25 = 9/25. Check: 9/25 = 0.36 is between 0 and 1 and greater than the 1/5 chance for one spin.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
