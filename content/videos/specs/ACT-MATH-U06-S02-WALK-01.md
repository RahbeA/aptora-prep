---
video_id: ACT-MATH-U06-S02-WALK-01
title: Building a model from a situation: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U06
skill_ids: [ACT-MATH-U06-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can build a linear model for a quantity that decreases by a fixed amount each minute and test it at two values from the story.

## Concepts
- Name the variable and the output with units: m minutes, G gallons left.
- Start value: the gallons at m = 0.
- A fixed amount removed each minute is a linear decrease: subtract (amount per minute) x m.
- Test the model at m = 0 and at a second value to make sure it matches the story.

## Prerequisites
ACT-MATH-U06-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: variable m minutes, output G gallons left.
- 0:35 Step 2: start 9,000; change -150 per minute: G = 9,000 - 150m.
- 1:00 Step 3: test m = 0 and m = 60: 9,000 and 0. The pool is empty after an hour.
- 1:25 Why each wrong choice is wrong.
- 2:25 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Name things: m is the number of minutes the pump has run, and G is the number of gallons still in the pool.
- Start: before the pump runs, at m = 0, the pool holds 9,000 gallons.
- Change: the pump removes the same 150 gallons every minute, a fixed amount, so the model is linear and the change is negative: -150 gallons per minute.
- Model: G = 9,000 - 150m.
- Test 1: m = 0 gives 9,000. Matches the start.
- Test 2: m = 60 gives 9,000 - 150(60) = 9,000 - 9,000 = 0. The pool is empty after 60 minutes, one hour. That makes sense: 9,000 / 150 = 60.
- Units check: 150 gallons per minute times m minutes is gallons, so every term in the model is in gallons.
- On the ACT: 4 choices. Testing each choice at m = 0 and m = 1 rules out wrong models in seconds.

## Worked examples
### The problem
On screen: A pool holds 9,000 gallons of water. A pump removes 150 gallons of water from the pool each minute. Which equation gives the number of gallons G left in the pool m minutes after the pump starts?
A. G = 9,000m - 150
B. G = 9,000 - 150m
C. G = 9,000 + 150m
D. G = 9,000 - 2.5m
- Variable: m, minutes. Output: G, gallons left.
- Start 9,000; change -150 per minute: G = 9,000 - 150m.
- Test: m = 0 gives 9,000, and m = 1 gives 8,850, which is 150 fewer. m = 60 gives 0.
- Answer: B (G = 9,000 - 150m).
- A: puts m on the 9,000 instead of the 150; at m = 0 it gives -150 gallons. C: adds 150 each minute, so the pool fills instead of drains. D: 2.5 is 150 / 60, the gallons removed per second, but m counts minutes; at m = 1 it gives 8,997.5 instead of 8,850.

## Traps to call out
- `sign_error` at 1:25: choice C uses +150 where the pump takes water away. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- None from traps.csv at 1:25: choice A attaches the variable to the start value, and choice D uses a per-second rate with a variable in minutes.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. A pool with a pump and a hose, a gauge reading "9,000 gal".
- 0:15 Labels: "m = minutes" and "G = gallons left".
- 0:35 The gauge drops by "150" with each tick of a minute counter. The model "G = 9,000 - 150m" builds piece by piece: "9,000" (start) then "- 150m" (change).
- 1:00 A table: m = 0, 1, 60 gives G = 9,000, 8,850, 0. A graph, m from 0 to 70 and G from 0 to 10,000, shows a straight line from (0, 9000) down to (60, 0). Choice B highlighted. Ace watches the gauge hit 0 and gives the empty pool a look, nonverbal.
- 1:25 Red labels: A "-150 at the start?", C "the pool fills up", D "per second, not per minute".
- 2:25 Card: "On the ACT: 4 choices | Test at 0 and at 1".
- 2:45 Recap: "Name it, start at 0, fixed amount means linear, test it." Practice prompt card.

## Desmos segment
- Type `y=9000-150x`. Zoom out until both axes crossings show (about x from -10 to 80 and y from -1,000 to 10,000), then click the line: gray dots mark the intercepts (0, 9000) and (60, 0), so the pool is empty after 60 minutes.
- Script notes: confirm while recording that clicking the line shows both intercept dots in this window.

## Practice prompt
A hiker starts at an elevation of 1,800 meters and walks downhill, losing 12 meters of elevation each minute. Write a model for her elevation E, in meters, after t minutes, and find when she reaches 1,200 meters.
Answer: E = 1,800 - 12t, and she reaches 1,200 meters after 50 minutes. Set 1,800 - 12t = 1,200: 12t = 600, so t = 50. Check: 1,800 - 12(50) = 1,800 - 600 = 1,200.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
