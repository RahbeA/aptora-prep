---
video_id: BOTH-MATH-U09-S02-EXP-01
title: Conditional probability
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find a conditional probability from a two-way table or from given probabilities by dividing by the "given" group only.

## Concepts
- A conditional probability, P(A given B), is the chance of A when you already know B happened.
- The condition shrinks the group: the denominator is only the B group.
- From a table: P(A given B) = (count in both A and B) / (count in B).
- From probabilities: P(A given B) = P(A and B) / P(B).
- P(A given B) and P(B given A) share a numerator but usually have different denominators.
- Words that signal a condition: "given that", "of those who", "if one of the ... is chosen".

## Prerequisites
BOTH-MATH-U09-S01-EXP-01.

## Outline
- 0:00 Hook: a shelter table on screen. "Pick a cat. Was it adopted?" The full table glows, then shrinks to the cat row.
- 0:20 What "given" does: it picks the denominator.
- 1:00 Worked example 1 (easy): the shelter table.
- 2:00 The formula P(A and B) / P(B), and why order matters.
- 2:50 Worked example 2 (test level): percents of households.
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- The table in words: dogs, 48 adopted and 32 not adopted, 80 dogs. Cats, 27 adopted and 33 not adopted, 60 cats. In all, 75 adopted and 65 not adopted, 140 animals.
- "One of the cats is chosen" means we only look at the 60 cats. The other 80 animals are out of the picture.
- Of those 60 cats, 27 were adopted: 27/60 = 9/20.
- Flip the condition and the answer changes: "one of the adopted animals is chosen, what is the chance it is a dog?" uses the 75 adopted animals: 48/75 = 16/25.
- With probabilities instead of counts, divide the "and" probability by the probability of the condition: P(A given B) = P(A and B) / P(B).
- A conditional probability is still between 0 and 1. If you get more than 1, the division is upside down.
- On the ACT: 4 choices; may also use drawing items one after another. On the SAT: two-way tables with "selected at random from those who" are common; Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: An animal shelter recorded 140 animals. Dogs: 48 were adopted and 32 were not adopted (80 dogs). Cats: 27 were adopted and 33 were not adopted (60 cats). In all, 75 animals were adopted and 65 were not. One of the cats is picked at random. Find the probability that the cat picked was adopted.
A. 27/140
B. 9/25
C. 9/20
D. 11/20
- The condition is "one of the cats": the denominator is 60.
- Cats that were adopted: 27.
- P = 27/60 = 9/20.
- Answer: C (9/20).
- A: 27/140 divides by every animal, ignoring the condition. B: 9/25 is 27/75, dividing by the adopted animals; that answers "given adopted, what is the chance it is a cat?". D: 11/20 is 33/60, the cats that were not adopted.

### Worked example 2 (test level)
On screen: In a town, 60% of households own a car, and 21% of households own both a car and a bike. A household that owns a car is picked at random. Find the probability that the household picked also owns a bike.
A. 0.35
B. 0.126
C. 0.39
D. about 2.86
- The condition is "owns a car": P(car) = 0.60.
- P(bike and car) = 0.21.
- P(bike given car) = 0.21 / 0.60 = 0.35.
- Check with 100 households: 60 have a car, 21 of those have a bike, 21/60 = 0.35.
- Answer: A (0.35).
- B: 0.126 is 0.21 x 0.60, multiplying instead of dividing. C: 0.39 is 0.60 - 0.21, the car owners without a bike. D: about 2.86 is 0.60 / 0.21, upside down, and a probability can't be more than 1.

## Traps to call out
- `wrong_condition` at 1:00: choice A divides by all 140 animals and choice B divides by the adopted animals.
- `wrong_table_value` at 1:00: choice D uses the not adopted cell.
- `wrong_operation` at 2:50: choice B multiplies the probabilities instead of dividing.
- `reversed_ratio` at 2:50: choice D divides P(car) by P(car and bike).

## Visuals
- 0:00 Blueprint grid background. The shelter table: rows Dogs, Cats, Total; columns Adopted, Not adopted, Total; cells 48, 32, 80 / 27, 33, 60 / 75, 65, 140. Ace holds a cat sign, nonverbal.
- 0:20 The table dims except the Cats row; label "given cat: only these 60".
- 1:00 Worked example 1 card with choices; "27/60 = 9/20"; C highlighted.
- 2:00 Formula card: "P(A given B) = P(A and B) / P(B)". Then two arrows from the 27: one to the 60 ("given cat"), one to the 75 ("given adopted").
- 2:50 Worked example 2 card. A 10 by 10 grid of houses: 60 shaded for car, 21 of those with a bike icon. "21 out of 60 = 0.35"; A highlighted.
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: tables, enter-your-answer possible; Desmos for all of Math".
- 4:30 Recap card: "Given = the denominator. Divide, don't multiply." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Using the shelter table, one of the adopted animals is picked at random. Find the probability that the animal picked is a dog.
Answer: 16/25. The condition is "adopted", so the denominator is 75. Adopted dogs: 48. 48/75 = 16/25. Dividing by the 80 dogs gives 3/5, which answers a different question.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
