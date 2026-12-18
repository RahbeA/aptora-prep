---
video_id: BOTH-MATH-U06-S03-DESMOS-01
title: Linear vs exponential models, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S03, BOTH-MATH-U00-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a linear model and an exponential model in Desmos, find where they cross, and turn the crossing into a whole-number answer.

## Concepts
- Write each model from words first: "$150 each year" gives a line; "8% each year" gives a factor of 1.08.
- Desmos marks intersections as gray points; tap one to see its coordinates.
- Two curves like these can cross twice. Use the crossing that fits the situation (time t >= 0).
- "First year it is greater" means round the crossing up to the next whole number, then check.

## Prerequisites
BOTH-MATH-U00-S05-DESMOS-01 and BOTH-MATH-U06-S03-EXP-01.

## Outline
- 0:00 The question on screen.
- 0:15 Write the two models from the words.
- 0:40 Type both in Desmos; set the window.
- 1:05 Tap the right-hand intersection: about (17.36, 3804).
- 1:35 Round up to 18; check years 17 and 18.
- 2:10 Why each wrong choice is wrong.
- 2:35 Recap and practice prompt.

## Script notes
- Account A: 1,200 + 150t (adds $150 a year, linear). Account B: 1,000(1.08)^t (grows 8% a year, exponential).
- At t = 0, B is behind (1,000 vs 1,200), so the question is when B catches up.
- Desmos shows a second crossing at a negative t; negative years are outside the situation, so ignore it.
- Check at whole years: t = 17: A = 3,750, B = 1,000(1.08)^17 = 3,700.02, so B is still behind. t = 18: A = 3,900, B = 3,996.02, so B is ahead.
- On the SAT, Desmos is available for the whole Math section; on the ACT it is built in for online testers.

## Worked examples
### The problem
On screen: Account A starts with $1,200, and $150 is added at the end of each year. Account B starts with $1,000 and grows by 8% each year. After how many whole years will the value of account B first be greater than the value of account A?
A. 12
B. 15
C. 17
D. 18
- Models: A(t) = 1,200 + 150t. B(t) = 1,000(1.08)^t.
- Desmos intersection for t > 0: about t = 17.36.
- Check: t = 17: B = 3,700.02 < A = 3,750. t = 18: B = 3,996.02 > A = 3,900.
- Answer: D (18).
- A: at t = 12, B = 2,518.17 and A = 3,000; B is far behind.
- B: at t = 15, B = 3,172.17 and A = 3,450; still behind.
- C: 17 rounds the crossing 17.36 down; at t = 17 B is still $49.98 behind.

## Traps to call out
- `rounded_wrong_way` at 2:10: choice C rounds 17.36 down.
- `linear_vs_exponential` at 0:15: writing B as 1,000 + 80t would say B never catches up, since it adds less each year than A.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices.
- 0:15 Two model cards: "A(t) = 1200 + 150t" (blue) and "B(t) = 1000(1.08)^t" (orange).
- 0:40 Desmos screen; window x from -5 to 25, y from 0 to 6,000. The blue line and orange curve.
- 1:05 Gray intersection points appear; the right-hand one is tapped and shows (17.36, 3804.04). The left-hand one near x = -2.5 is crossed out with "t < 0".
- 1:35 Two callouts: "t = 17: 3,700.02 < 3,750" (red) and "t = 18: 3,996.02 > 3,900" (green). Choice D highlights.
- 2:10 Ace had circled C. He zooms into the crossing, sees the orange curve still under the line at 17, and moves to D.
- 2:35 Recap: "Two models, one crossing, round up, check." Practice card.

## Desmos segment
- Type `y=1200+150x` (x stands for t). A line appears.
- Type `y=1000(1.08)^x`. A rising curve appears.
- Set the window: x from -5 to 25, y from 0 to 6000.
- Tap the right-hand gray intersection: (17.36, 3804.04).
- Type `1000(1.08)^17` (shows 3700.018...) and `1000(1.08)^18` (shows 3996.019...). Compare with 1200 + 150(17) = 3750 and 1200 + 150(18) = 3900.

## Practice prompt
In Desmos, graph f(x) = 200 + 40x and g(x) = 100(1.25)^x. What is the smallest whole number x for which g(x) > f(x)? (Student-produced response.)
Answer: 8. The curves cross at about x = 7.05 (for x > 0). Check: x = 7: g = 476.84 < f = 480. x = 8: g = 596.05 > f = 520.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
