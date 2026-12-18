---
video_id: ACT-MATH-U06-UNIT-01
title: Unit review: Modeling and Multi-Step Problems
type: UNIT
test: ACT
section: MATH
unit_id: ACT-MATH-U06
skill_ids: [ACT-MATH-U06-S01, ACT-MATH-U06-S02, ACT-MATH-U06-S03]
target_minutes: 10
priority: 2
visual_style: blueprint-lab
---

## Goal
The student reviews the three skills of the unit (multi-step word problems, building a model, interpreting and improving a model) and solves one test-level problem for each.

## Concepts
- Multi-step problems: find the target and its units first, chain the steps with units on every number, and round only at the end in the direction the situation allows.
- Building a model: name the variable and output, find the start value at 0, decide between a fixed amount (linear) and a fixed percent (exponential), and test with story numbers. "At most" is less than or equal to; "at least" is greater than or equal to.
- Interpreting a model: the rate goes with the variable, the starting value is the output at 0, a multiplier r means a percent change of r - 1, and residual = actual - predicted.

## Prerequisites
ACT-MATH-U06-S01-EXP-01, ACT-MATH-U06-S02-EXP-01, ACT-MATH-U06-S03-EXP-01.

## Outline
- 0:00 Hook: a paint roller, a delivery van and a website counter on screen. "Three skills, three problems."
- 0:20 Skill 1, multi-step word problems (see ACT-MATH-U06-S01-EXP-01).
- 1:30 Skill 2, building a model from a situation (see ACT-MATH-U06-S02-EXP-01).
- 2:40 Skill 3, interpreting, evaluating and improving a model (see ACT-MATH-U06-S03-EXP-01).
- 3:50 Problem 1 (a painting job).
- 5:30 Problem 2 (an earnings inequality).
- 7:10 Problem 3 (reading an exponential model).
- 8:50 On the ACT.
- 9:15 Recap and practice prompt.

## Script notes
- Multi-step: a fee that applies to each room repeats for every room; a fee that applies once does not. Read which one the story says.
- Building: hourly pay for a set number of hours is a fixed part of the total; the variable part is what changes with the unknown. "At least $200" means the total must be 200 or more.
- Interpreting: in y = a(r)^t, the multiplier r = 1.05 means each week's value is 105% of the week before, which is 5% growth. Growth by a percent is not the same as adding a fixed number each week.
- Test any model or answer with a number from the story.
- On the ACT: 4 choices per Math question. A calculator is allowed on Math: Desmos is built in for online testers, and paper testers bring a permitted calculator.

## Worked examples
### Problem 1
On screen: A painter charges $35 per hour of work plus $60 for supplies for each room. She paints 3 rooms, and each room takes 4.5 hours. What is the total charge?
A. $217.50
B. $652.50
C. $532.50
D. $472.50
- Target: total dollars.
- Hours: 3 rooms x 4.5 hours per room = 13.5 hours.
- Labor: 13.5 hours x $35 per hour = $472.50.
- Supplies: 3 rooms x $60 per room = $180.
- Total: $472.50 + $180 = $652.50.
- Check per room: 4.5 x 35 + 60 = $217.50 per room, and 3 x $217.50 = $652.50.
- Answer: B ($652.50).
- A: $217.50 is the charge for one room only. C: $532.50 counts the $60 supplies charge once instead of once per room. D: $472.50 is the labor alone, without supplies.

### Problem 2
On screen: A delivery driver is paid $18 per hour plus $2 for each delivery. In an 8-hour shift, the driver wants to earn at least $200. Which inequality can be solved for d, the number of deliveries needed?
A. 144 + 2d >= 200
B. 144 + 2d <= 200
C. 18 + 2d >= 200
D. 2d >= 200
- Fixed part: 8 hours x $18 per hour = $144.
- Variable part: $2 per delivery, 2d.
- "At least $200": total >= 200 (greater than or equal to). So 144 + 2d >= 200.
- Solve to check: 2d is at least 56, so d is at least 28. Test d = 28: 144 + 56 = 200.
- Answer: A (144 + 2d >= 200).
- B: uses <= (less than or equal to), which means "at most $200". C: counts only one hour of pay instead of 8. D: leaves out the hourly pay entirely.

### Problem 3
On screen: The number of visitors to a new website t weeks after launch is modeled by V = 900(1.05)^t. According to the model, by what percent does the number of visitors grow each week?
A. 1.05%
B. 105%
C. 45 visitors each week
D. 5%
- The multiplier is 1.05: each week's visitors are 1.05 times, or 105% of, the week before.
- Growth: 105% - 100% = 5% per week.
- Check: t = 0 gives 900, and t = 1 gives 945, which is 900 plus 5% of 900 (45).
- Answer: D (5%).
- A: 1.05% reads the multiplier as the percent. B: 105% is the new amount as a percent of the old one, not the growth. C: 45 visitors is the growth only in the first week; after that the weekly gain grows (945 x 0.05 = 47.25), so it is not a fixed amount.

## Traps to call out
- `dropped_term` at 3:50: choices C and D in Problem 1 leave out part of the supplies or all of it.
- `wrong_inequality` at 5:30: choice B in Problem 2 uses the wrong direction for "at least".
- `factor_vs_rate` at 7:10: choices A and B in Problem 3 confuse the multiplier 1.05 with the growth rate.
- `linear_vs_exponential` at 7:10: choice C in Problem 3 treats percent growth as a fixed amount.
- (All four codes are mapped to other skills in traps.csv; their meanings fit exactly.)

## Visuals
- 0:00 Blueprint grid background. Three icons: a paint roller, a delivery van, a website visitor counter.
- 0:20 to 2:40 One summary card per skill, each with its one-line rule from Concepts and an "EXP" tag with its video ID.
- 3:50 Problem 1 card. A chain diagram: "3 rooms x 4.5 h = 13.5 h", "13.5 h x $35 = $472.50", "3 x $60 = $180", "total $652.50". Choice B highlighted; red labels on A "one room", C "supplies once", D "no supplies".
- 5:30 Problem 2 card with all four choices. A bar split into "$144 fixed" and "2d" reaching up to a line marked "$200 or more". Choice A highlighted. Ace points at the word "least", then at the >= sign, nonverbal.
- 7:10 Problem 3 card. A table t = 0, 1, 2 gives V = 900, 945, 992.25 with "x 1.05" arrows, and "+45" then "+47.25" under them. Choice D highlighted.
- 8:50 Card: "On the ACT: 4 choices | Calculator allowed on Math | Desmos built in online".
- 9:15 Recap card listing the three skills' rules. Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
- Type `900*1.05^2`: Desmos shows = 992.25, the week 2 value for Problem 3.

## Practice prompt
A theater uses a model that predicted 64 tickets would be sold for a Friday show. The theater actually sold 71 tickets. What is the residual, and what does it mean?
Answer: 7; the model predicted 7 tickets too few. Residual = actual - predicted = 71 - 64 = 7. It is positive, so the model predicted too low.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
