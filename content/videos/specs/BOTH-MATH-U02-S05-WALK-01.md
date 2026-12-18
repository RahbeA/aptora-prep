---
video_id: BOTH-MATH-U02-S05-WALK-01
title: Interpreting slope and intercepts in context: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can use the slope of a budget equation in standard form to say how one quantity changes when the other changes, with units.

## Concepts
- A budget equation ax + by = total says the two spending amounts always add to the same total.
- Solving for one variable gives a slope: how many of one item you give up for each extra item of the other.
- The slope's units come from the variables: tulips per rose.
- For a change of several units, multiply the slope by the change.
- Money check: extra money spent on one item must be taken from the other.

## Prerequisites
BOTH-MATH-U02-S05-EXP-01. Helpful: BOTH-MATH-U02-S02-EXP-01 (slope from standard form).

## Outline
- 0:00 The problem on screen (no title card); Ace divides 2.5 by 4
- 0:15 What the equation says in words
- 0:35 Method 1: follow the money
- 1:05 Method 2: solve for t and read the slope
- 1:40 Scale the slope to 10 roses
- 2:00 Why each wrong choice is tempting
- 2:35 Recap and practice prompt

## Script notes
- The equation 4r + 2.5t = 360 says: money on roses (4 dollars each) plus money on tulips (2.50 dollars each) is always 360 dollars.
- Follow the money: 10 more roses cost 10 times 4 = 40 more dollars. The total cannot change, so tulip spending drops by 40 dollars. At 2.50 dollars each, that is 40 / 2.5 = 16 tulips.
- The slope way: solve for t. 2.5t = 360 - 4r, so t = 144 - 1.6r. The slope is -1.6 tulips per rose: each extra rose means 1.6 fewer tulips.
- For 10 more roses: 10 times -1.6 = -16. Sixteen fewer tulips.
- The sign matters: the slope is negative, so more roses means fewer tulips. "16 more" has the right size and the wrong direction.
- Ace computed 2.5 / 4 = 0.625 tulips per rose, the ratio upside down. A unit check catches it: the dollars on top and bottom must cancel to leave tulips per rose, which happens with 4 / 2.5.
- On the ACT and the SAT, questions like this ask for an increase or decrease; read whether the choice says "more" or "fewer".

## Worked examples
### The problem
On screen: A florist spends exactly $360 on roses and tulips. Each rose costs $4 and each tulip costs $2.50. The equation 4r + 2.5t = 360 represents this situation, where r is the number of roses and t is the number of tulips. If the florist buys 10 more roses and still spends exactly $360, how does the number of tulips change?
A) 6.25 fewer tulips
B) 16 fewer tulips
C) 16 more tulips
D) 40 fewer tulips

- Step 1: solve for t: 2.5t = 360 - 4r, so t = 144 - 1.6r.
- Step 2: the slope is -1.6 tulips per rose.
- Step 3: 10 more roses: change in t = 10(-1.6) = -16.
- Check with numbers: r = 40 gives t = 144 - 64 = 80. r = 50 gives t = 144 - 80 = 64. 80 - 64 = 16 fewer. And 4(50) + 2.5(64) = 200 + 160 = 360.
- Answer: B) 16 fewer tulips.

Why the wrong choices are wrong:
- A) 6.25 fewer: uses 2.5/4 tulips per rose (the ratio upside down): 10 times 0.625 = 6.25.
- C) 16 more: the right size with the wrong direction; the slope is negative.
- D) 40 fewer: 40 is the extra dollars spent on roses, not a number of tulips.

## Traps to call out
- `reversed_ratio` at 0:00 and 2:00: Ace divides 2.5 by 4 and gets choice A.
- `partial_step` at 0:35 and 2:00: stopping at the 40 extra dollars gives choice D.
- `sign_error` at 1:40: dropping the negative slope gives choice C.

## Visuals
- 0:00 Blueprint card with the problem and choices; small rose and tulip icons with price tags "$4" and "$2.50". Ace writes "2.5 / 4 = 0.625" and taps A.
- 0:15 The equation with labels under each term: "rose money", "tulip money", "always 360".
- 0:35 Two bars that always add to 360: the rose bar grows by 40 and the tulip bar shrinks by 40; the shrink is split into 16 tulip icons.
- 1:05 Algebra lines appear one at a time; "slope = -1.6 tulips per rose" boxed.
- 1:40 Graph, r from 0 to 90, t from 0 to 150: line t = 144 - 1.6r from (0, 144) to (90, 0). Points (40, 80) and (50, 64) marked with a step triangle "+10 roses, -16 tulips".
- 2:00 Wrong-choice panel: A "ratio upside down", C "wrong direction", D "dollars, not tulips". Unit check card: "(dollars per rose) / (dollars per tulip) = tulips per rose: 4 / 2.5". Ace turns his fraction upside down and lands on 1.6.
- 2:35 Recap card: "Follow the money, or solve for one variable and read the slope with units." Practice prompt card.

## Desmos segment
Optional check at 1:40:
1. Line 1 type: `4x+2.5y=360`. A falling line appears from (0, 144) to (90, 0) (zoom out to see it).
2. Line 2 type: `(40,80)`. Line 3 type: `(50,64)`. Both points sit on the line, 10 apart across and 16 apart down.

## Practice prompt
A hiker's elevation E, in feet, t hours after starting down a trail is modeled by E = 6200 - 850t. According to the model, by how many feet does the hiker's elevation decrease in 90 minutes?

Answer: 1275. The slope -850 means the elevation drops 850 feet each hour. 90 minutes is 1.5 hours, so the drop is 850(1.5) = 1275 feet. Check: E(0) = 6200 and E(1.5) = 6200 - 1275 = 4925; 6200 - 4925 = 1275. Using t = 90 gives 76,500, which treats minutes as hours. Giving 4925 answers the elevation, not the decrease.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
