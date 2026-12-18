---
video_id: ACT-MATH-U03-S04-EXP-01
title: Solving trig equations and reciprocal trig functions
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a trig equation on 0 to 360 degrees by isolating the trig function, finding the reference angle, and placing it in every quadrant where the sign is right, flipping csc, sec and cot to sin, cos and tan first.

## Concepts
- Isolate the trig function first, the way you would isolate x.
- The reference angle is the acute angle that has the same trig value, ignoring the sign.
- Signs by quadrant: sine is positive in I and II, cosine in I and IV, tangent in I and III.
- From a reference angle r: quadrant II is 180 - r, quadrant III is 180 + r, quadrant IV is 360 - r.
- Most trig equations have two solutions per full turn, so a calculator's single answer is only a start.
- Reciprocal functions: csc x = 1 / sin x, sec x = 1 / cos x, cot x = 1 / tan x. To solve sec x = k, flip it: cos x = 1/k.
- With 2x inside, solve for 2x over twice the range (0 to 720 degrees), then halve every answer.

## Prerequisites
ACT-MATH-U03-S02 (trig identities). Video: ACT-MATH-U03-S02-EXP-01. BOTH-MATH-U10-S04 (special right triangles). Video: BOTH-MATH-U10-S04-EXP-01.

## Outline
- 0:00 Hook: "3 tan x = sqrt(3), for 0 <= x < 360 degrees." Ace types it into a calculator, gets 30, and stops.
- 0:20 Step 1: isolate. Step 2: the reference angle from the special triangles.
- 0:50 Step 3: the quadrant signs, and the 180 - r, 180 + r, 360 - r rules.
- 1:30 Worked example 1 (easy): the hook equation.
- 2:20 Reciprocal functions: flip first.
- 2:50 Worked example 2 (test level): sec x = -sqrt(2).
- 3:50 With 2x inside: double the range, then halve.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- Isolate: 3 tan x = sqrt(3) becomes tan x = sqrt(3)/3, which is 1/sqrt(3).
- Reference angle: the acute angle with that value, ignoring sign. The special triangles give the common ones: sin 30 = 1/2, sin 45 = sqrt(2)/2, sin 60 = sqrt(3)/2; tan 30 = sqrt(3)/3, tan 45 = 1, tan 60 = sqrt(3). Here r = 30 degrees.
- Quadrants: each trig value is positive in two quadrants and negative in the other two. Tangent is positive in I and III. So x = 30 and x = 180 + 30 = 210.
- Why there are usually two answers: on the unit circle, every height (sine) or width (cosine) shows up at two points, mirror images of each other. Tangent repeats every 180 degrees.
- A calculator's inverse key gives only one angle, the one it is built to return. Use it for the reference angle, then use the quadrants for the rest.
- Reciprocals: sec x = -sqrt(2) means 1 / cos x = -sqrt(2), so cos x = -1/sqrt(2) = -sqrt(2)/2. Now solve that.
- Multiple angles: sin 2x = 1 means 2x = 90 or 2x = 90 + 360 = 450 (2x runs from 0 to 720 when x runs from 0 to 360). Halving gives x = 45 and x = 225. Check: sin 90 = 1 and sin 450 = 1.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Check the calculator is in degree mode when the question uses degrees.

## Worked examples
### Worked example 1 (easy)
On screen: What are all the solutions of 3 tan x = sqrt(3) for 0 <= x < 360 degrees?
A. 30 degrees and 150 degrees
B. 60 degrees and 240 degrees
C. 30 degrees only
D. 30 degrees and 210 degrees
- Isolate: tan x = sqrt(3)/3.
- Reference angle: tan 30 = sqrt(3)/3, so r = 30 degrees.
- Tangent is positive in quadrants I and III: x = 30 and x = 180 + 30 = 210.
- Check: tan 210 = tan 30 = sqrt(3)/3, because 210 is 180 + 30.
- Answer: D (30 degrees and 210 degrees).
- A: uses the quadrants where sine is positive; tan 150 = -sqrt(3)/3. B: uses the wrong reference angle; tan 60 = sqrt(3), not sqrt(3)/3. C: stops at the calculator's one answer.

### Worked example 2 (test level)
On screen: What are all the solutions of sec x = -sqrt(2) for 0 <= x < 360 degrees?
A. 135 degrees and 225 degrees
B. 45 degrees and 315 degrees
C. 135 degrees and 315 degrees
D. 225 degrees and 315 degrees
- Flip: cos x = 1 / (-sqrt(2)) = -sqrt(2)/2.
- Reference angle: cos 45 = sqrt(2)/2, so r = 45 degrees.
- Cosine is negative in quadrants II and III: x = 180 - 45 = 135 and x = 180 + 45 = 225.
- Check: sec 135 = 1 / cos 135 = 1 / (-sqrt(2)/2) = -sqrt(2).
- Answer: A (135 degrees and 225 degrees).
- B: drops the negative sign and solves cos x = sqrt(2)/2. C: uses the quadrants where tangent is negative. D: uses the quadrants where sine is negative.

## Traps to call out
- `missed_root` at 0:00 and 1:30: Ace stops at 30 degrees (choice C in worked example 1).
- `wrong_angle` at 1:30: choice B in worked example 1 uses the 60 degree reference angle.
- `sign_error` at 2:50: choice B in worked example 2 drops the negative sign.
- `sign_error` at 2:50: choices C and D in worked example 2 use the wrong sign for the quadrants, so they land in the wrong pair.

## Visuals
- 0:00 Blueprint grid background. The hook equation. Ace taps a calculator, reads "30", and writes it down with a flourish.
- 0:20 "3 tan x = sqrt(3)" with an arrow to "tan x = sqrt(3)/3". A 30-60-90 triangle with sides 1, sqrt(3), 2 and "tan 30 = 1/sqrt(3)".
- 0:50 Quadrant chart: "I all, II sin, III tan, IV cos". Reference angle r drawn in each quadrant, labeled "r", "180 - r", "180 + r", "360 - r".
- 1:30 Worked example 1 card. Unit circle with rays at 30 and 210 degrees, both in the tan-positive quadrants. D highlighted. Ace looks at the second ray, sighs, and adds 210 to his note.
- 2:20 Card: "csc = 1/sin, sec = 1/cos, cot = 1/tan. Flip first."
- 2:50 Worked example 2 card. "sec x = -sqrt(2)" flips to "cos x = -sqrt(2)/2". Unit circle with rays at 135 and 225 degrees, the left half shaded "cos < 0". A highlighted. Red labels on B, C, D.
- 3:50 Card: "sin 2x = 1: 2x = 90, 450, so x = 45, 225".
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Isolate. Reference angle. Every quadrant with the right sign. Flip reciprocals first." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Switch the wrench menu to Degrees. Type `y=tan(x)` and `y=sqrt(3)/3`, with the window x from 0 to 360. Clicking the line shows gray intersection dots at (30, 0.577) and (210, 0.577).

## Practice prompt
What are all the solutions of csc x = sqrt(2) for 0 <= x < 360 degrees?
A. 45 degrees and 315 degrees
B. 45 degrees and 135 degrees
C. 135 degrees and 225 degrees
D. 45 degrees only
Answer: B (45 degrees and 135 degrees). Flip: sin x = 1 / sqrt(2) = sqrt(2)/2. The reference angle is 45 degrees, and sine is positive in quadrants I and II: 45 and 180 - 45 = 135. A uses the cosine-positive quadrants. C uses the cosine-negative quadrants. D stops at one solution.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
