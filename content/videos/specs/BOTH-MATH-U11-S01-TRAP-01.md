---
video_id: BOTH-MATH-U11-S01-TRAP-01
title: Trap: Forgot to double
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U11
skill_ids: [BOTH-MATH-U11-S01, BOTH-MATH-U04-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student keeps the 2 in C = 2 pi r, and in the middle term of a squared binomial, instead of dropping it.

## Concepts
Circumference is 2 pi r because the distance around is pi times the diameter, and the diameter is two radii.
pi r, with no 2, is only half the circumference.
The same slip happens when squaring a binomial: (x + a)^2 has a middle term 2ax, not ax.
Fix: say the formula out loud with its 2, or write C = pi d with d = 2r.

## Prerequisites
BOTH-MATH-U11-S01-EXP-01. BOTH-MATH-U04-S02 (multiplying polynomials).

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace writes pi x 35 for one lap and picks A
- 0:25 Reveal: one lap of radius 35 is 70 pi, not 35 pi
- 0:45 Why: the 2 in 2 pi r got dropped
- 1:00 The fix, worked in full
- 1:30 Fix in one sentence, the binomial version, and practice prompt

## Script notes
- One lap around a circle is its circumference. With radius 35, the diameter is 70, and C = pi d = 70 pi. Using 2 pi r gives the same thing: 2 x 35 x pi = 70 pi.
- Ace wrote pi x 35 = 35 pi for one lap. That is only half a lap. Three of those gives 105 pi, which is a lap and a half.
- Three laps: 3 x 70 pi = 210 pi, about 659.7 meters.
- The same missing 2 shows up in algebra: (x + 4)^2 = x^2 + 8x + 16. The middle term is 2 times 4 times x. Writing x^2 + 4x + 16 forgets to double.
- The fix in one sentence: circumference is pi times the whole diameter, so double the radius first.

## Worked examples
### Worked example 1 (test level)
On screen:
A circular running track has a radius of 35 meters. A runner completes exactly 3 laps of the track. How far does the runner travel, in meters?
A) 105 pi
B) 420 pi
C) 210 pi
D) 3675 pi

Steps:
1. One lap is the circumference: C = 2 pi r = 2 pi (35) = 70 pi.
2. Three laps: 3 x 70 pi = 210 pi.
3. Check: 210 x 3.14 is about 659 meters, and one lap of about 220 meters for a track 70 meters across is reasonable.

Answer: C) 210 pi.

Why the wrong choices are wrong:
- A) 105 pi: uses pi r = 35 pi per lap, forgetting the 2.
- B) 420 pi: uses 2 pi times the diameter, 2 pi (70) = 140 pi per lap, doubling twice.
- D) 3675 pi: uses the area, pi (35)^2 = 1225 pi, times 3.

## Traps to call out
- `forgot_double` at 0:12 and 0:45: Ace uses pi r for one lap (choice A).
- `formula_error` at 1:00: choice D uses the area formula for a distance.
- `forgot_double` at 1:30: the binomial version, x^2 + 4x + 16 instead of x^2 + 8x + 16.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. A circular track from above with a radius line "35 m".
- 0:12 Ace writes "1 lap = pi x 35" on a whiteboard, multiplies by 3 to get 105 pi, and taps A confidently.
- 0:25 A runner icon goes around the track once while a counter fills to 70 pi. Ace's "35 pi" marker stops at the halfway point of the track. Ace's smile drops.
- 0:45 Formula card "C = 2 pi r" with the 2 flashing red where Ace left it out; a second line "= pi d, and d = 70".
- 1:00 Correct solve, three lines, 210 pi boxed, green check.
- 1:30 Fix card: "Around = pi x the whole diameter." Below it, an area-model square for (x + 4)^2 with two 4x boxes, labeled "8x, not 4x".

## Desmos segment
None.

## Practice prompt
A circle has a diameter of 9 centimeters. What is its circumference, in centimeters?
A) 4.5 pi
B) 9 pi
C) 18 pi
D) 20.25 pi

Answer: B) 9 pi. C = pi d = 9 pi (or 2 pi r with r = 4.5). A) 4.5 pi is pi r, forgetting to double. C) 18 pi doubles the diameter, which is already doubled. D) 20.25 pi is the area, pi (4.5)^2.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
