---
video_id: BOTH-MATH-U09-UNIT-01
title: Unit review: Probability
type: UNIT
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S01, BOTH-MATH-U09-S02]
target_minutes: 10
priority: 2
visual_style: blueprint-lab
---

## Goal
The student reviews both skills of the unit (probability of a single event and conditional probability) and solves mixed test-level problems, choosing the right denominator and operation from the wording.

## Concepts
- Single event: P = favorable / all outcomes, always between 0 and 1. P(not A) = 1 - P(A).
- A sample proportion estimates a probability; expected count = probability x total.
- Conditional: P(A given B) = (count in A and B) / (count in B), or P(A and B) / P(B). The condition is the denominator.
- "And" with a condition: P(A and B) = P(B) x P(A given B).

## Prerequisites
BOTH-MATH-U09-S01-EXP-01, BOTH-MATH-U09-S02-EXP-01.

## Outline
- 0:00 Hook: a factory bin, a phone test table and a class schedule on screen. "Three problems, one unit. Ready?"
- 0:20 Skill 1, probability of a single event (see BOTH-MATH-U09-S01-EXP-01).
- 1:30 Skill 2, conditional probability (see BOTH-MATH-U09-S02-EXP-01).
- 2:40 Problem 1 (single event: a sample and an expected count).
- 4:30 Problem 2 (conditional, from a table).
- 6:20 Problem 3 (and, built from a conditional).
- 8:10 Mixed tips: which word picks the denominator.
- 9:20 Recap and practice prompt.

## Script notes
- Single event: count the total first, including the outcomes you want. Favorable over unfavorable is odds, not probability.
- A random sample stands in for the whole group: if 9 of 150 sampled parts are defective, the estimated probability is 9/150 = 0.06. Multiply by the whole count to estimate how many.
- Conditional: read the words after "given", "of those who" or "if one of the ... is chosen". That group is the denominator.
- Building an "and": if 35% of students take Spanish and 60% of those also take art, then 0.35 x 0.60 = 0.21 of all students take both. Multiply, don't add.
- Every answer is a probability between 0 and 1, or a count no bigger than the group.
- On the ACT: 4 choices per question. On the SAT: some questions are student-produced responses, and Desmos is available for the whole Math section.

## Worked examples
### Problem 1
On screen: A factory makes 2,400 parts in a day. In a random sample of 150 of those parts, 9 are defective. Based on the sample, about how many of the day's 2,400 parts are defective?
A. 16
B. 216
C. 2,256
D. 144
- Estimated probability of a defect: 9/150 = 0.06.
- Expected count: 0.06 x 2,400 = 144.
- Check with a proportion: 9/150 = d/2,400, so d = 9 x 16 = 144.
- Answer: D (144).
- A: 16 is 2,400 / 150, the scale factor, not the count. B: 216 treats 9 out of 150 as 9%, which would be 9 out of 100. C: 2,256 is the parts that are not defective.

### Problem 2
On screen: A lab tested 120 phones of two models. Model X: 45 passed and 5 failed (50 phones). Model Y: 58 passed and 12 failed (70 phones). In all, 103 phones passed and 17 failed. A phone that failed is picked at random. Find the probability that the phone picked is a Model Y phone.
A. 6/35
B. 12/17
C. 1/10
D. 5/17
- The condition: the phone failed. Denominator: 17.
- Failed and Model Y: 12.
- P = 12/17.
- Answer: B (12/17).
- A: 6/35 is 12/70, dividing by the Model Y phones; that is P(fails given Model Y). C: 1/10 is 12/120, dividing by every phone. D: 5/17 is the failed phones that are Model X.

### Problem 3
On screen: At a school, 35% of the students take Spanish. Of the students who take Spanish, 60% also take art. A student is picked at random from the whole school. Find the probability that the student picked takes both Spanish and art.
A. 0.25
B. 0.95
C. 0.21
D. 0.60
- P(Spanish) = 0.35. P(art given Spanish) = 0.60.
- P(Spanish and art) = 0.35 x 0.60 = 0.21.
- Check with 100 students: 35 take Spanish, and 60% of 35 is 21. 21/100 = 0.21.
- Answer: C (0.21).
- A: 0.25 is 0.60 - 0.35, a subtraction with no meaning here. B: 0.95 adds the two percents. D: 0.60 is the conditional probability, the share of Spanish students, not of the whole school.

## Traps to call out
- `wrong_quantity` at 2:40: choice C in Problem 1 counts the parts that are not defective.
- `wrong_condition` at 4:30: choices A and C in Problem 2 divide by the Model Y phones or by every phone.
- `add_vs_multiply` at 6:20: choice B in Problem 3 adds the probabilities for an "and" event.
- `wrong_quantity` at 6:20: choice D gives the conditional probability instead of the "and" probability.

## Visuals
- 0:00 Blueprint grid background. Three small icons: a bin of parts, a phone with a check and a cross, a class schedule.
- 0:20 Skill 1 card: "P = favorable / all. Not = 1 minus." with its EXP video ID tag.
- 1:30 Skill 2 card: "Given = the denominator." with its EXP video ID tag.
- 2:40 Problem 1 card; a strip of 150 small squares with 9 red, then "x 16" arrow to a strip labeled 2,400 with "144" red; D highlighted.
- 4:30 Problem 2 card and table: rows Model X, Model Y, Total; columns Passed, Failed, Total; cells 45, 5, 50 / 58, 12, 70 / 103, 17, 120. The Failed column lights up; B highlighted. Ace points at the 70, then follows an arrow to the 17 and nods, nonverbal.
- 6:20 Problem 3 card; a 10 by 10 grid, 35 squares shaded for Spanish, 21 of those with an art palette icon; C highlighted.
- 8:10 Word card: "given / of those who / if one of the ... is chosen" all pointing to "denominator".
- 9:20 Recap card listing the two skills' rules. Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
- Type `9/150*2400`: Desmos shows = 144, the check for Problem 1.
- Type `0.35*0.6`: Desmos shows = 0.21, the check for Problem 3.

## Practice prompt
A fair six-sided die is rolled once. Given that the number rolled is even, find the probability that the number rolled is greater than 3. (Enter your answer.)
Answer: 2/3. The condition "even" leaves 2, 4 and 6. Of those, 4 and 6 are greater than 3. 2/3. Using all six faces gives 2/6 = 1/3, which ignores the condition.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
