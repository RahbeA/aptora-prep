---
video_id: ACT-MATH-U06-S03-WALK-01
title: Interpreting, evaluating and improving a model: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U06
skill_ids: [ACT-MATH-U06-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can compute a residual from a linear model and one measurement, explain what its sign means, and check that the input is in a sensible domain.

## Concepts
- Predicted value: substitute the input into the model.
- Residual = actual - predicted.
- A positive residual means the model predicted too low; a negative residual means it predicted too high.
- Check the domain before trusting any prediction.

## Prerequisites
ACT-MATH-U06-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: the model's prediction at y = 5: 3 + 1.2(5) = 9 feet.
- 0:35 Step 2: the tree is 10 feet. Residual = 10 - 9 = 1.
- 0:55 Step 3: positive, so the model predicted 1 foot too low.
- 1:15 Step 4: check the domain before trusting any prediction.
- 1:40 Why each wrong choice is wrong.
- 2:25 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- The model h = 3 + 1.2y says the tree started at 3 feet (y = 0) and grows 1.2 feet each year.
- At y = 5 the model predicts h = 3 + 1.2(5) = 3 + 6 = 9 feet.
- The tree is actually 10 feet tall. Residual = actual - predicted = 10 - 9 = 1 foot.
- Read the sign: positive means the real tree is taller than the model said, so the model predicted too low, by 1 foot.
- Memory hook: actual first, like reality checking the model.
- Domain: the model fits the years it was built from. Far outside them it can break: at y = 60 it predicts 3 + 72 = 75 feet, but nothing in the data says the tree keeps growing at the same rate for 60 years, so that prediction is not trustworthy. Negative years make no sense at all.
- On the ACT: 4 choices. Residual questions often pair a number with a meaning, so check both the size and the direction.

## Worked examples
### The problem
On screen: A model predicts that a tree's height h, in feet, will be h = 3 + 1.2y, where y is the number of years after it was planted. Five years after planting, the tree is 10 feet tall. What is the residual for that year, and what does it mean?
A. -1; the model predicted 1 foot too high.
B. 1; the model predicted 1 foot too high.
C. 1; the model predicted 1 foot too low.
D. 4; the model predicted 4 feet too low.
- Predicted: h = 3 + 1.2(5) = 9 feet.
- Residual: actual - predicted = 10 - 9 = 1.
- Positive, so the model predicted 1 foot too low.
- Answer: C (1; the model predicted 1 foot too low).
- A: -1 is predicted - actual, the subtraction done backward, and the meaning follows the wrong sign. B: the size is right, but a positive residual means the actual value is above the prediction, so the model was too low, not too high. D: 4 is 10 - 1.2(5), which leaves out the starting 3 feet when finding the prediction.

## Traps to call out
- `residual_error` at 1:40: choices A and B get the residual's sign or its meaning backward. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `dropped_term` at 1:40: choice D leaves out the constant 3 of the model. (Mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A small tree with a measuring pole beside it.
- 0:15 A graph, y (years) from 0 to 8 and h (feet) from 0 to 14: the line h = 3 + 1.2y in orange, a dot on the line at (5, 9) labeled "predicted 9".
- 0:35 A green dot at (5, 10) labeled "actual 10", one unit above the line, with a vertical segment between them labeled "residual = 10 - 9 = 1".
- 0:55 The segment points up with the label "actual above the line: model too low". Choice C highlighted. Ace stretches up on tiptoe next to the tree to show it is taller than the line says, nonverbal.
- 1:15 The graph zooms out to y = 60 with the line reaching 75 feet, dashed and marked "?" beyond the years in the data.
- 1:40 Red labels: A "backward subtraction", B "right size, wrong meaning", D "dropped the 3".
- 2:25 Card: "On the ACT: 4 choices | Check the size and the direction".
- 2:45 Recap: "Predict, then actual minus predicted. Positive: model too low." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A model predicts that a reader will have read p = 40 + 6w pages of a book after w weeks. After 3 weeks, she has read 55 pages. What is the residual, and what does it mean?
Answer: -3; the model predicted 3 pages too many. Predicted: 40 + 6(3) = 58 pages. Residual: 55 - 58 = -3. Negative means the model predicted too high.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
