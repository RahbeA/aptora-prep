---
video_id: ACT-MATH-U05-S03-EXP-01
title: Compound events: and, or, complements and independence
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the probability of "and", "or", "not" and "at least one" events, and can tell whether two events are independent.

## Concepts
- Probability of an event = favorable outcomes / total outcomes, a number from 0 to 1.
- And, independent events: P(A and B) = P(A) x P(B), using the plain chances, when one event doesn't change the other's chances.
- And, without replacement: the second chance uses what's left after the first.
- Or: add P(A) and P(B), then subtract P(A and B), the overlap, so it isn't counted twice.
- Not: P(not A) = 1 - P(A).
- At least one: 1 - P(none).
- Independence test: A and B are independent exactly when P(A and B) = P(A) x P(B).

## Prerequisites
ACT-MATH-U05-S01 (Venn diagrams). Video: ACT-MATH-U05-S01-EXP-01.

## Outline
- 0:00 Hook: a die and a four-color spinner. "Even and red: add or multiply?"
- 0:20 And for independent events: multiply.
- 0:45 Worked example 1 (easy): the die and the spinner.
- 1:35 Without replacement: the second chance uses what's left (quick demo).
- 2:05 Or: add, then subtract the overlap.
- 2:30 Worked example 2 (test level): instrument or sport, plus the independence test.
- 3:40 Not and at least one: subtract from 1 (quick demo).
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- Probability is favorable outcomes over total outcomes when every outcome is equally likely. It is always between 0 and 1.
- Two events are independent when one happening doesn't change the chances of the other. A die roll and a spin are independent: the die can't affect the spinner.
- And: for independent events, multiply the plain chances. "And" makes the event harder to get, so the answer should be smaller than each chance on its own. Adding makes it bigger, which is a warning sign.
- Without replacement: a bag has 3 red and 2 blue marbles. Draw two without putting the first back. P(both red) = 3/5 x 2/4 = 6/20 = 3/10. After a red is drawn, only 2 reds and 4 marbles are left.
- Or: add the two chances, then subtract the chance of both, because the outcomes in both were counted in each chance. This is the Venn diagram rule from ACT-MATH-U05-S01, written with probabilities.
- Independence test: compare P(A and B) with P(A) x P(B). Equal means independent. Not equal means one event changes the other's chances.
- Not: P(not A) = 1 - P(A). At least one: the opposite of "at least one" is "none", so P(at least one) = 1 - P(none). Three fair coin flips: P(no heads) = 1/2 x 1/2 x 1/2 = 1/8, so P(at least one head) = 1 - 1/8 = 7/8.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Fractions here are quicker by hand.

## Worked examples
### Worked example 1 (easy)
On screen: A fair 6-sided die, numbered 1 through 6, is rolled, and a spinner with 4 equal sections colored red, blue, green and yellow is spun. What is the probability that the die shows an even number and the spinner lands on red?
A. 1/24
B. 1/8
C. 1/2
D. 3/4
- Even numbers: 2, 4 and 6, so P(even) = 3/6 = 1/2.
- P(red) = 1/4.
- The die doesn't affect the spinner, so multiply: 1/2 x 1/4 = 1/8.
- Answer: B (1/8).
- A: 1/24 is 1/6 x 1/4, which uses only one even number instead of all three. C: 1/2 is the chance of an even number alone; it stops before the spinner. D: 3/4 is 1/2 + 1/4, adding the chances for an "and" event.

### Worked example 2 (test level)
On screen: In a class of 40 students, 18 play an instrument, 15 play a sport, and 6 do both. If one student from the class is picked at random, what is the chance that the student plays an instrument or a sport?
A. 3/20
B. 27/160
C. 27/40
D. 33/40
- P(instrument) = 18/40, P(sport) = 15/40, P(both) = 6/40.
- Or: 18/40 + 15/40 - 6/40 = 27/40.
- Check with a Venn diagram: instrument only 12, both 6, sport only 9, so 27 students play at least one, and 27/40.
- Independence test: P(instrument) x P(sport) = 18/40 x 15/40 = 27/160, about 0.169, but P(both) = 6/40 = 0.15. They are not equal, so these two events are not independent.
- Answer: C (27/40).
- A: 3/20 is 6/40, the chance of both, not either one. B: 27/160 multiplies the two chances, which is an "and" rule for independent events, used for an "or" question. D: 33/40 is 18/40 + 15/40, which counts the 6 students who do both twice.

## Traps to call out
- `add_vs_multiply` at 0:45 and 2:30: choice D in worked example 1 adds for an "and" event; choice B in worked example 2 multiplies for an "or" event.
- `partial_step` at 0:45: choice C in worked example 1 stops after the die.
- `overlap_counted_twice` at 2:30: choice D in worked example 2 adds 18 and 15 without subtracting the 6.
- `wrong_quantity` at 2:30: choice A gives the chance of both instead of either.

## Visuals
- 0:00 Blueprint grid background. A die and a spinner with four equal quarter sections: red, blue, green, yellow. Text: "Even and red: add or multiply?"
- 0:20 A 6 by 4 grid of outcomes, die faces 1 to 6 down the side and the four colors across the top. The cells for even and red (three cells) light up: "3 out of 24".
- 0:45 Worked example 1 card with choices A to D, then "1/2 x 1/4 = 1/8". B highlighted. Ace spins the spinner and rolls the die, nonverbal.
- 1:35 A bag with 3 red and 2 blue marbles. One red comes out and stays out; the bag now shows 2 red and 2 blue. "3/5 x 2/4 = 3/10".
- 2:05 Two overlapping circles labeled A and B inside a rectangle. Rule card: "Or: add the two chances, then subtract the chance of both."
- 2:30 Worked example 2 card. A rectangle labeled "40 students" with two overlapping circles, left "Instrument 18", right "Sport 15"; overlap 6, instrument only 12, sport only 9, outside 13. Then "27/40", C highlighted. Then a side panel: "18/40 x 15/40 = 27/160, about 0.169" next to "6/40 = 0.15" with a "not equal" sign and the label "not independent".
- 3:40 Three coins with a branch for "no heads" highlighted: "1/8". Then "1 - 1/8 = 7/8" under the label "at least one head".
- 4:10 Card: "On the ACT: 4 choices. And: multiply. Or: add, subtract the overlap. At least one: 1 - none."
- 4:30 Recap card with the four rules. Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
Events A and B are independent, with P(A) = 0.5 and P(B) = 0.4. What is the probability that neither A nor B happens?
Answer: 0.3. P(not A) = 1 - 0.5 = 0.5 and P(not B) = 1 - 0.4 = 0.6. Independent, so multiply: 0.5 x 0.6 = 0.3. Check: P(A or B) = 0.5 + 0.4 - 0.5 x 0.4 = 0.7, and 1 - 0.7 = 0.3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
