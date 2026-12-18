---
video_id: BOTH-MATH-U09-S02-TRAP-01
title: Trap: Dividing by the wrong group
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U09
skill_ids: [BOTH-MATH-U09-S02, BOTH-MATH-U08-S05]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student divides by the group named in the condition, not by the group mentioned first in the question.

## Concepts
In a conditional probability, the condition ("if a person who ... is chosen") names the group you divide by.
The group mentioned first in the story is often not the condition.
Find the condition group, total it, and only then pick the numerator.

## Prerequisites
BOTH-MATH-U09-S02-EXP-01. BOTH-MATH-U08-S05 (two-way tables).

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace divides 52 by 80 and picks B
- 0:25 Reveal: the chosen person streams daily, so the group is the 100 daily streamers
- 0:45 Why: "under 30" came first in the story, but it is not the condition
- 1:00 The fix, worked in full
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The story lists people by age first: 80 under 30 and 120 aged 30 or older. That is why the 80 feels like the total.
- The question picks "a person who streams music daily". That is the condition. Everyone else is out.
- Daily streamers: 52 under 30 plus 48 aged 30 or older, 100 people.
- Of those 100, 52 are under 30: 52/100 = 13/25.
- Ace's 52/80 answers a different question: "if a person under 30 is chosen, what is the chance they stream daily?"
- The fix in one sentence: find the words after "if a person who" or "given that", total that group, and divide by it.

## Worked examples
### Worked example 1 (test level)
On screen:
A survey asked 200 people whether they stream music daily. Of the 80 people under 30, 52 stream music daily. Of the 120 people aged 30 or older, 48 stream music daily. A person who streams music daily is picked at random. Find the probability that the person picked is under 30.
A) 13/50
B) 13/20
C) 12/25
D) 13/25

Steps:
1. The condition: the person streams music daily.
2. Total of that group: 52 + 48 = 100.
3. Under 30 within that group: 52.
4. P = 52/100 = 13/25.

Answer: D) 13/25.

Why the wrong choices are wrong:
- A) 13/50: 52/200, dividing by everyone surveyed.
- B) 13/20: 52/80, dividing by the people under 30, the group named first. This is P(streams daily given under 30).
- C) 12/25: 48/100, the daily streamers who are 30 or older.

## Traps to call out
- `wrong_condition` at 0:12 and 0:45: Ace divides by the 80 people under 30 (choice B); choice A divides by all 200.
- `wrong_table_value` at 1:00: choice C takes the 48 from the other age group.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace writes "52/80" on a whiteboard, simplifies to 13/20, and taps B confidently.
- 0:25 A two-way table builds from the text: rows Under 30 and 30 or older; columns Streams daily, Does not, Total. Cells 52, 28, 80 / 48, 72, 120 / 100, 100, 200. The Streams daily column lights up. Ace's smile drops.
- 0:45 The 80 flashes red with the label "named first, not the condition". The words "a person who streams music daily" are underlined in the question.
- 1:00 Correct solve: "52 + 48 = 100", "52/100 = 13/25", D boxed with a green check.
- 1:30 Fix card: "The condition picks the denominator. Total that group first."

## Desmos segment
None.

## Practice prompt
A library surveyed its card holders: 90 are under 40 and 60 are 40 or older. Last month, 27 of the card holders under 40 and 39 of those 40 or older borrowed an audiobook. A card holder who borrowed an audiobook is picked at random. Find the probability that the card holder picked is 40 or older.

Answer: 13/22. The condition is "borrowed an audiobook": 27 + 39 = 66 people. Of those, 39 are 40 or older. 39/66 = 13/22. Dividing by the 60 people aged 40 or older gives 13/20, the trap.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
