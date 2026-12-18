---
video_id: BOTH-MATH-U07-S03-WALK-01
title: Unit conversion: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U07
skill_ids: [BOTH-MATH-U07-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can convert a rate with two units (liters per minute) into a different pair of units (milliliters per second) by multiplying by conversion factors written as fractions equal to 1, so the unwanted units cancel.

## Concepts
- A conversion factor is a fraction whose top and bottom are equal amounts in different units, such as 1000 milliliters over 1 liter. Its value is 1, so multiplying by it changes the units but not the amount.
- Write each factor so the unit you want to remove appears once on top and once on the bottom, then cancel it.
- A rate has two units, so a rate conversion may need two factors: one for the top unit and one for the bottom unit.

## Prerequisites
BOTH-MATH-U07-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Ace's move: multiply 15 by 60. On-screen question: "Are the units right?"
- 0:30 Step 1: write 15 liters per minute as a fraction with units.
- 0:55 Step 2: convert liters to milliliters.
- 1:20 Step 3: convert minutes to seconds (60 seconds in 1 minute).
- 1:45 Step 4: cancel units and compute.
- 2:05 Why each wrong choice is wrong.
- 2:35 On the ACT / On the SAT, and the Desmos check.
- 2:45 Recap and practice prompt.

## Script notes
- "Per" means "divided by," so 15 liters per minute is the fraction 15 L over 1 min.
- To get rid of liters on top, multiply by 1000 mL over 1 L. Now L is on top once and bottom once, so it cancels, leaving milliliters on top.
- To get rid of minutes on the bottom, multiply by 1 min over 60 s. Minutes cancel, leaving seconds on the bottom.
- 15 x 1000 / 60 = 15000 / 60 = 250 milliliters per second.
- Sense check: a milliliter is much smaller than a liter (bigger number), and a second is shorter than a minute (smaller number). The milliliter change is bigger, so the answer should be larger than 15, and 250 is.
- Ace multiplied by 60, but minutes are on the bottom of the rate. Less water flows in one second than in one minute, so the time change must make the number smaller.
- On the ACT: 4 choices. On the SAT: this could be a student-produced response where you enter 250, and Desmos is available for the whole Math section in Bluebook.

## Worked examples
### The problem
On screen: A pump moves water at a steady 15 liters per minute. How many milliliters of water does the pump move each second? (1 liter = 1000 milliliters)
A. 0.25
B. 250
C. 900
D. 900,000
- Write the rate: 15 L / 1 min.
- Multiply by 1000 mL / 1 L: L cancels, giving 15000 mL / 1 min.
- Multiply by 1 min / 60 s: min cancels, giving 15000 mL / 60 s.
- 15000 / 60 = 250.
- Answer: B (250 milliliters per second).
- A: 0.25 is 15 / 60, liters per second, without converting liters to milliliters. C: 900 is 15 x 60, multiplying by 60 and skipping liters to milliliters. D: 900,000 is 15 x 1000 x 60, multiplying by 60 where it should divide.

## Traps to call out
- `wrong_operation` at 0:15 and again at 2:05: Ace multiplies by 60 where he should divide, because he grabs the numbers without checking that the units cancel.

## Visuals
- 0:00 Blueprint grid background. The problem card with all four choices.
- 0:15 Ace scribbles "15 x 60 = 900" and points at C, then tilts his head at the units.
- 0:30 The fraction "15 L / 1 min" in large type.
- 0:55 The chain "15 L / 1 min x 1000 mL / 1 L" with both "L" crossed out in orange.
- 1:20 The chain extends: "x 1 min / 60 s", both "min" crossed out.
- 1:45 Result line: "15000 mL / 60 s = 250 mL/s". Choice B highlighted.
- 2:05 One-line red labels: A "still in liters", C "multiplied by 60, no mL", D "multiplied by 60 instead of dividing".
- 2:35 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer; Desmos for all of Math". Then the Desmos screen.
- 2:45 Recap card: "Write units. Cancel top with bottom." Ace gives a small nod. Then the practice prompt card.

## Desmos segment
- Type `15*1000/60`: Desmos shows = 250.
- Type `250*60/1000`: Desmos shows = 15, the reverse check back to liters per minute.

## Practice prompt
How many square inches are in 3 square feet? (1 foot = 12 inches)
A. 36
B. 108
C. 432
D. 1296
Answer: C (432). One square foot is 12 inches by 12 inches, which is 144 square inches, so 3 square feet = 3 x 144 = 432 square inches. A multiplies by 12 only once (that converts length, not area). B is 3 x 36, using 36 (inches in a yard) in place of 144. D is 3 x 432, multiplying by 3 one extra time.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
