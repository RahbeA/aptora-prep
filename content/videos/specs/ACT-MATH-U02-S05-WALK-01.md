---
video_id: ACT-MATH-U02-S05-WALK-01
title: Piecewise functions: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can evaluate a three-piece function g at several inputs, two of them on boundaries, by matching each input to exactly one condition before computing.

## Concepts
- Read every condition before computing anything.
- Match each input to the one condition it meets.
- Evaluate with that rule only.
- Check the boundary symbol: <= and >= include the endpoint, < and > do not.

## Prerequisites
ACT-MATH-U02-S05-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:10 Step 1: read every condition and sketch them on a number line.
- 0:30 Step 2: match each input. -2 and 1 are boundaries; both sit in the middle piece. 3 is in the last piece.
- 0:55 Step 3: evaluate each with its rule: 4, 4 and 2.
- 1:15 Step 4: check the boundary symbols once more, then add: 10.
- 1:30 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- This function has three rules. Before plugging in, read all three conditions: x < -2, then -2 <= x <= 1, then x > 1.
- Put them on a number line. The middle piece includes both of its ends, -2 and 1, because both signs are "or equal to". The outer pieces use strict signs, so they don't include -2 or 1.
- Match the inputs. -2: not less than -2, but it is in -2 <= x <= 1. Middle piece. 1: in -2 <= x <= 1, and not greater than 1. Middle piece. 3: greater than 1. Last piece.
- The middle rule is the constant 4: every input in that interval gives 4. So g(-2) = 4 and g(1) = 4. Then g(3) = 8 - 2(3) = 2.
- Add: 4 + 4 + 2 = 10.
- Each wrong choice comes from putting one or both boundary inputs into a neighboring piece.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator).

## Worked examples
### The problem
On screen: A function g has three pieces.
g(x) = x^2 - 1 if x < -2
g(x) = 4 if -2 <= x <= 1
g(x) = 8 - 2x if x > 1
Find g(-2) + g(1) + g(3).
A. 10
B. 9
C. 12
D. 11
- Conditions: x < -2; -2 <= x <= 1; x > 1.
- g(-2): -2 fits -2 <= x <= 1, so g(-2) = 4.
- g(1): 1 fits -2 <= x <= 1, so g(1) = 4.
- g(3): 3 > 1, so g(3) = 8 - 6 = 2.
- Sum: 4 + 4 + 2 = 10.
- Answer: A (10).
- B: puts -2 into the first rule, (-2)^2 - 1 = 3, giving 3 + 4 + 2 = 9. But -2 is not less than -2. C: puts 1 into the last rule, 8 - 2 = 6, giving 4 + 6 + 2 = 12. But 1 is not greater than 1. D: makes both boundary mistakes, 3 + 6 + 2 = 11.

## Traps to call out
- `wrong_piece` at 0:30 and 1:30: choices B, C and D each send a boundary input to a piece whose condition excludes it.

## Visuals
- 0:00 Blueprint grid background. Problem card with the three-line brace and all four choices.
- 0:10 Number line from -5 to 5 split into three colored zones: blue for x < -2 with an open dot at -2, yellow for -2 <= x <= 1 with filled dots at both ends, green for x > 1 with an open dot at 1.
- 0:30 Three input chips, -2, 1 and 3, drop onto the line. The -2 and 1 chips land on the filled yellow dots; the 3 chip lands in green.
- 0:55 Three evaluation lines in matching colors: "g(-2) = 4", "g(1) = 4", "g(3) = 8 - 6 = 2".
- 1:15 Sum line "4 + 4 + 2 = 10". Choice A highlighted. Ace slides the three chips into a box labeled 10, nonverbal.
- 1:30 Red labels: B "-2 is not < -2", C "1 is not > 1", D "both boundaries missed".
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:45 Recap: "Read every condition. Match the input. One rule only. Check the symbol." Practice prompt card.

## Desmos segment
None.

## Practice prompt
An electric company charges $0.12 per kilowatt-hour (kWh) for the first 500 kWh used in a month and $0.18 per kWh for each kWh above 500. What is the bill, in dollars, for a month in which 650 kWh are used?

Answer: 87. The first 500 kWh cost 500 x 0.12 = 60. The other 650 - 500 = 150 kWh cost 150 x 0.18 = 27. Total 60 + 27 = 87. Charging all 650 kWh at the higher rate gives 117, and charging all of it at the lower rate gives 78.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
