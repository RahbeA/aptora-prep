---
video_id: ACT-MATH-U06-S02-EXP-01
title: Building a model from a situation
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U06
skill_ids: [ACT-MATH-U06-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can turn a described situation into an equation or inequality by naming the variable and output, finding the start value and the kind of change, and testing the model with numbers from the story.

## Concepts
- Name the variable (what it counts) and the output (what it measures), each with units.
- The start value is the output when the variable is 0.
- A fixed amount per step gives a linear model: output = start + (amount per step) x variable.
- A fixed percent per step gives an exponential model: output = start x (1 + rate)^variable, or start x (1 - rate)^variable for a decrease.
- Test the model with a number from the story before trusting it.
- "At most" becomes less than or equal to; "at least" becomes greater than or equal to.

## Prerequisites
None. Helpful: BOTH-MATH-U06-S01 (function notation).

## Outline
- 0:00 Hook: two jars, one gaining $15 a week, one gaining 15% a week. "Same number, different model."
- 0:20 Step 1: name the variable and the output, with units.
- 0:45 Step 2: the start value, the output at 0.
- 1:05 Worked example 1 (easy): a savings account, linear.
- 1:55 Step 3: fixed amount or fixed percent.
- 2:25 Worked example 2 (test level): a shrinking fish population, exponential.
- 3:30 Step 4: test with a story number; "at most" and "at least".
- 4:05 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A model is an equation (or inequality) that describes a situation with numbers.
- Name things first. "w = number of weeks, S = dollars saved." Units keep you honest.
- Start value: the output when the variable is 0, before anything has happened. In a story it is often the word "starts", "already" or "initially".
- Linear: the same amount is added or subtracted each step. Write output = start + (change) x variable, with a negative change for a decrease.
- Exponential: the same percent is applied each step, so the amount changes by a multiplier. A 6% decrease leaves 100% - 6% = 94% each year, a multiplier of 0.94. A 6% increase is a multiplier of 1.06.
- Test the model: plug in a value the story tells you about. If after 1 week there should be $75, the model must give 75 at w = 1. Test at 0 as well, to check the start.
- Inequalities: "at most 1,000" means 1,000 or less, so use less than or equal to. "At least 450" means 450 or more, so use greater than or equal to.
- On the ACT: 4 choices per Math question. Testing each choice with one or two story numbers is a fast way to rule choices out.

## Worked examples
### Worked example 1 (easy)
On screen: A savings account starts with $60, and $15 is added to it at the end of each week. No money is taken out. Which equation gives the amount S, in dollars, in the account after w weeks?
A. S = 15 + 60w
B. S = 60(1.15)^w
C. S = 75w
D. S = 60 + 15w
- Variable: w, weeks. Output: S, dollars.
- Start: $60 at w = 0.
- Change: a fixed $15 each week, so the model is linear: S = 60 + 15w.
- Test: w = 0 gives 60, and w = 1 gives 75, which is $60 plus one $15 deposit. Both match.
- Answer: D (S = 60 + 15w).
- A: swaps the start value and the weekly amount; at w = 0 it gives 15, not 60. B: treats the $15 as 15% growth; at w = 1 it gives 69, not 75. C: works at w = 1 (75) but gives 0 at w = 0, so it loses the starting $60.

### Worked example 2 (test level)
On screen: A lake has 2,400 fish. The number of fish decreases by 6% each year. Which model gives the number of fish P after t years?
A. P = 2,400(0.06)^t
B. P = 2,400 - 6t
C. P = 2,400(0.94)^t
D. P = 2,400(1.06)^t
- Variable: t, years. Output: P, fish.
- Start: 2,400 at t = 0.
- Change: a fixed percent each year, so the model is exponential. Losing 6% leaves 94%, a multiplier of 0.94.
- Test: t = 1 gives 2,400 x 0.94 = 2,256, and 2,400 - (6% of 2,400) = 2,400 - 144 = 2,256. They match.
- Answer: C (P = 2,400(0.94)^t).
- A: multiplies by 0.06, which keeps only 6% each year; at t = 1 it gives 144 fish. B: subtracts 6 fish a year, a fixed amount instead of a percent. D: multiplies by 1.06, which is a 6% increase.

## Traps to call out
- `linear_vs_exponential` at 2:25: choice B in worked example 2 treats a percent change as a fixed amount.
- `factor_vs_rate` at 2:25: choice A in worked example 2 uses the rate 0.06 as the multiplier.
- None from traps.csv at 1:05: choice A in worked example 1 swaps the start value and the rate; the test at w = 0 catches it.
- (`linear_vs_exponential` and `factor_vs_rate` are mapped to other skills in traps.csv; their meanings fit exactly.)

## Visuals
- 0:00 Blueprint grid background. Two jars of coins, each starting with $60: "+$15 each week" and "+15% each week". Their bar heights over 10 weeks rise side by side; the percent jar starts slower and then pulls ahead. Ace looks from one to the other, nonverbal.
- 0:20 Labels card: "w = weeks", "S = dollars saved".
- 0:45 A table with the row "w = 0" highlighted: "start".
- 1:05 Worked example 1 card with choices. A table: w = 0, 1, 2, 3 gives S = 60, 75, 90, 105, with "+15" arrows between rows. Choice D highlighted; red labels on A "15 at the start?", B "that's a percent", C "lost the $60".
- 1:55 Two-row card: "same amount each step: linear, start + change x variable" and "same percent each step: exponential, start x multiplier^variable".
- 2:25 Worked example 2 card. "100% - 6% = 94%, multiplier 0.94". A table t = 0, 1, 2 gives 2,400, 2,256, 2,120.64 (about 2,121) with "x 0.94" arrows. Choice C highlighted. Ace crosses out the "- 6t" choice, nonverbal.
- 3:30 Card: "Test: t = 0 and one story value." Then "at most: less than or equal to" and "at least: greater than or equal to", with the symbols drawn large.
- 4:05 Card: "On the ACT: 4 choices | Test the choices with story numbers".
- 4:30 Recap card: "Name it. Start at 0. Amount: linear. Percent: exponential. Test it." Practice prompt card.

## Desmos segment
- Type `y=2400(0.94)^x` and `y=2400-6x`: the curve and the nearly flat line start together at (0, 2400) and then split apart, showing why the fixed amount model is wrong.

## Practice prompt
A student has 180 points and earns 30 points for each quiz she passes. She needs at least 450 points to earn a prize. Write an inequality for q, the number of quizzes she must pass, and find the least number that works.
Answer: 180 + 30q is greater than or equal to 450, so q is at least 9. Subtract 180: 30q is at least 270, so q is at least 9. Check: 180 + 30(9) = 450, which meets "at least 450"; 8 quizzes give only 420.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
