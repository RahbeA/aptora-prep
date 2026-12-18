---
video_id: ACT-MATH-U03-S02-TRAP-01
title: Trap: Trig functions don't distribute
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S02, BOTH-MATH-U10-S05]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student never splits a trig function over a sum, so sin 2x is not 2 sin x and sin(A + B) is not sin A + sin B, and instead uses the real identity with the sign set by the quadrant.

## Concepts
sin is a function, not a number multiplying the angle, so sin(A + B) is not sin A + sin B.
sin 2x = sin(x + x), so it is not sin x + sin x = 2 sin x. The real identity is sin 2x = 2 sin x cos x.
Find the size of the missing ratio with sin^2 x + cos^2 x = 1.
Pick its sign from the quadrant: in quadrant II, cosine is negative.
Quick test: a sine or cosine value can never be bigger than 1 or smaller than -1.

## Prerequisites
ACT-MATH-U03-S02-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace doubles sin theta and picks B
- 0:25 Reveal: 6/5 is bigger than 1, and no sine is bigger than 1
- 0:40 Why: sin(theta + theta) does not split into sin theta + sin theta
- 0:55 The fix, worked in full: size from the identity, sign from the quadrant, then 2 sin theta cos theta
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- Ace's move looks like algebra: 2(x) means 2 times x, so sin(2 theta) "should" be 2 times sin theta. But sin is not a number. It is a rule that takes an angle and gives a ratio, and rules like that do not split over sums.
- A quick counterexample: sin(30 + 60 degrees) = sin 90 degrees = 1, but sin 30 + sin 60 = 1/2 + sqrt(3)/2, about 1.37.
- The reveal: 2 sin theta = 6/5 = 1.2. A sine value is a y-coordinate on the unit circle, so it is always between -1 and 1. 1.2 is impossible.
- The fix, step 1, size: sin^2 theta + cos^2 theta = 1 gives cos^2 theta = 1 - 9/25 = 16/25, so cos theta is 4/5 or -4/5.
- Step 2, sign: theta is in quadrant II, where x-values are negative, so cos theta = -4/5.
- Step 3, the real identity: sin 2 theta = 2 sin theta cos theta = 2(3/5)(-4/5) = -24/25.
- The same goes for cosine: cos 2x is not 2 cos x. It is cos^2 x - sin^2 x.
- The fix in one sentence: trig functions never distribute; use the identity, and let the quadrant set the sign.

## Worked examples
### Worked example 1 (test level)
On screen:
sin theta = 3/5, and theta is in quadrant II.
What is the value of sin 2 theta?
A. 24/25
B. 6/5
C. -24/25
D. 7/25

Steps:
1. Size of cos theta: cos^2 theta = 1 - (3/5)^2 = 1 - 9/25 = 16/25, so cos theta = 4/5 or -4/5.
2. Sign: quadrant II, cosine is negative. cos theta = -4/5.
3. Identity: sin 2 theta = 2 sin theta cos theta = 2(3/5)(-4/5) = -24/25.
4. Check the size: -24/25 = -0.96, which is between -1 and 1.

Answer: C (-24/25).

Why the wrong choices are wrong:
- A. 24/25: uses the identity correctly but takes cos theta = +4/5, ignoring the quadrant.
- B. 6/5: splits sin(theta + theta) into sin theta + sin theta = 2 sin theta. It is bigger than 1, so it cannot be a sine.
- D. 7/25: is cos 2 theta = cos^2 theta - sin^2 theta = 16/25 - 9/25, the wrong double-angle identity.

## Traps to call out
- `trig_identity_error` at 0:12 and 0:40: Ace splits sin(theta + theta) into 2 sin theta (choice B).
- `quadrant_sign` at 0:55: choice A takes the positive root in quadrant II.
- `identity_mixup` at 0:55: choice D uses the cos 2 theta identity.

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace at a whiteboard writes "sin(2 theta) = 2 sin theta = 2(3/5) = 6/5", underlines it twice, and taps B.
- 0:25 A unit circle with its y-values running from -1 to 1. A marker labeled 6/5 floats above the top of the circle, outside it, with a red "impossible" stamp. Ace's smile drops.
- 0:40 The expression "sin(theta + theta)" with two arrows trying to split it into "sin theta + sin theta"; the arrows snap and a red cross appears. Side card: "sin(30 + 60) = sin 90 = 1, but sin 30 + sin 60 is about 1.37".
- 0:55 Correct solve: "cos^2 theta = 16/25", then a quadrant chart with II lit and "cos < 0", then "cos theta = -4/5", then "2(3/5)(-4/5) = -24/25" boxed with a green check.
- 1:35 Fix card: "Trig functions don't distribute. Size from the identity, sign from the quadrant."

## Desmos segment
None.

## Practice prompt
For an acute angle x, sin x = 15/17 and cos x = 8/17. What is the value of cos 2x?
A. 16/17
B. 161/289
C. 240/289
D. -161/289
Answer: D (-161/289). cos 2x = cos^2 x - sin^2 x = 64/289 - 225/289 = -161/289. A splits cos(x + x) into cos x + cos x = 2 cos x, the same trap as sin 2x = 2 sin x. B subtracts in the wrong order. C is sin 2x = 2(15/17)(8/17), the other double-angle identity.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
