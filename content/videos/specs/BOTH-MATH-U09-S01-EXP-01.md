---
video_id: BOTH-MATH-U09-S01-EXP-01
title: Probability of a single event
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the probability of a single event as favorable outcomes over all outcomes, use the complement, and work backward from a probability to a count.

## Concepts
- An outcome is one possible result. When every outcome is equally likely, P(event) = (favorable outcomes) / (all possible outcomes).
- Every probability is between 0 and 1. A fraction bigger than 1 is never a probability.
- The denominator counts everything that could happen, including the outcomes you want.
- Complement: the event happens or it doesn't, so P(not A) = 1 - P(A).
- The probabilities of all the separate outcomes in a situation add up to 1.
- Working backward: if a known count makes up a known fraction of the total, total = count / fraction.
- Expected count: probability x number of trials.

## Prerequisites
None.

## Outline
- 0:00 Hook: a 12-sided die spins on screen. "What are the chances it lands above 8?"
- 0:20 Favorable over total, and why probabilities live between 0 and 1.
- 1:00 Worked example 1 (easy): the 12-sided die.
- 2:00 The complement and "all the parts add to 1", plus working backward to a total.
- 2:50 Worked example 2 (test level): the bead jar.
- 4:00 Expected count in one line, then On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- An outcome is one result that can happen. A fair 12-sided die has 12 outcomes, the numbers 1 to 12, each equally likely.
- An event is the set of outcomes you care about. "Greater than 8" is the event {9, 10, 11, 12}: 4 outcomes. 8 itself is not greater than 8.
- Probability = favorable / total = 4/12 = 1/3. The total is all 12 faces, not the 8 faces that miss.
- Favorable over unfavorable (4/8 here) is called odds, not probability. Tests put it in the choices.
- The complement of an event is everything else. P(not A) = 1 - P(A). Use it when "not" or "neither" is easier to count the other way.
- If a jar has only red, blue and green, then P(red) + P(blue) + P(green) = 1. That lets you find the missing probability.
- Working backward: 21 beads make up 7/20 of the jar, so the jar holds 21 / (7/20) = 21 x 20/7 = 60 beads.
- Expected count: if P = 0.12 and you spin 350 times, expect about 0.12 x 350 = 42.
- On the ACT: 4 choices per Math question, often dice, spinners and bags. On the SAT: often a table or a word problem, multiple choice or enter your answer, with Desmos available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A fair 12-sided die has faces numbered 1 through 12. The die is rolled once. Find the probability of rolling a number greater than 8.
A. 1/3
B. 5/12
C. 1/2
D. 2/3
- Total outcomes: 12.
- Favorable outcomes: 9, 10, 11 and 12. That is 4.
- P = 4/12 = 1/3.
- Check: the complement, 8 or less, has 8 outcomes, and 8/12 + 4/12 = 1.
- Answer: A (1/3).
- B: 5/12 counts 8 as well, but 8 is not greater than 8. C: 1/2 is 4/8, favorable over unfavorable, which is odds. D: 2/3 is the probability of 8 or less, the complement.

### Worked example 2 (test level)
On screen: A jar contains only red, blue and green beads. A bead is chosen at random. The probability that it is red is 1/4, and the probability that it is blue is 2/5. There are 21 green beads in the jar. How many beads are in the jar?
A. 35
B. 39
C. 60
D. 84
- The three probabilities add to 1: P(green) = 1 - 1/4 - 2/5.
- Common denominator 20: 1 - 5/20 - 8/20 = 7/20.
- 21 green beads are 7/20 of the jar: total = 21 / (7/20) = 21 x 20 / 7 = 60.
- Check: red = 60/4 = 15, blue = 2/5 x 60 = 24, green = 21, and 15 + 24 + 21 = 60.
- Answer: C (60).
- A: 35 is 21 / (3/5), using 1 - 2/5 and forgetting to take away the red. B: 39 is the number of beads that are not green, 60 - 21. D: 84 is 21 x 4, treating green as the 1/4.

## Traps to call out
- `wrong_total` at 1:00: choice C in worked example 1 divides by the unfavorable outcomes instead of all 12.
- `off_by_one` at 1:00: choice B counts 8 as greater than 8.
- `complement_error` at 1:00: choice D gives the probability of the other outcomes.
- `partial_step` at 2:50: choice A in worked example 2 subtracts only one of the two known probabilities.
- `wrong_quantity` at 2:50: choice B gives the beads that are not green instead of all the beads.

## Visuals
- 0:00 Blueprint grid background. A 12-sided die tumbles and stops; the faces 9, 10, 11, 12 glow. Ace peeks over the edge of the table, nonverbal.
- 0:20 Text card: "P(event) = favorable / all outcomes" and a number line from 0 to 1 labeled "impossible" and "certain".
- 1:00 Worked example 1 card with choices A to D. A strip of 12 boxes numbered 1 to 12, boxes 9 to 12 shaded. "4/12 = 1/3".
- 2:00 Card: "P(not A) = 1 - P(A)". A pie split into three slices labeled red 1/4, blue 2/5, green ?.
- 2:50 Worked example 2 card. The pie fills in: green = 7/20. A bar of 20 equal boxes, 7 shaded green, with "7 boxes = 21 beads, so 1 box = 3 beads, 20 boxes = 60".
- 4:00 Line: "expected count = P x trials: 0.12 x 350 = 42". Two-column card: "On the ACT: 4 choices" | "On the SAT: tables and word problems; Desmos for all of Math".
- 4:30 Recap card: "Count the total first. Not = 1 minus. Backward: count / fraction." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A spinner lands on red with probability 0.12. If the spinner is spun 350 times, about how many times would you expect it to land on red?
Answer: 42. Expected count = probability x trials = 0.12 x 350 = 42. Dividing 350 by 12 or using 12% of 100 are the slips to avoid.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
