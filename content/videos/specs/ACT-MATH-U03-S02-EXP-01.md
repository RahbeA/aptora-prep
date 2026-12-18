---
video_id: ACT-MATH-U03-S02-EXP-01
title: Trig identities
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can simplify trig expressions by rewriting them in sine and cosine, use sin^2 x + cos^2 x = 1 to find one ratio from another, and choose the sign from the quadrant.

## Concepts
- An identity is an equation that is true for every x where both sides are defined.
- Pythagorean identity: sin^2 x + cos^2 x = 1. It comes from the right triangle (or the unit circle) with hypotenuse 1.
- Ratio identity: tan x = sin x / cos x.
- Reciprocals: csc x = 1 / sin x, sec x = 1 / cos x, cot x = 1 / tan x = cos x / sin x.
- To simplify, rewrite everything in sin and cos, then cancel.
- The identity gives the size of a ratio; the quadrant decides its sign. Positive ratios: quadrant I all; II sine (and csc); III tangent (and cot); IV cosine (and sec).

## Prerequisites
BOTH-MATH-U10-S05 (right triangle trigonometry). Video: BOTH-MATH-U10-S05-EXP-01.

## Outline
- 0:00 Hook: "cos x tan x csc x = ?" written on a long, scary line. Ace backs away.
- 0:20 The three building blocks: sin^2 x + cos^2 x = 1, tan = sin / cos, and the reciprocals.
- 1:00 The method: rewrite in sin and cos, then cancel.
- 1:30 Worked example 1 (easy): the hook expression.
- 2:10 Finding one ratio from another, and the quadrant signs.
- 2:50 Worked example 2 (test level): sec theta from sin theta in quadrant III.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- sin^2 x means (sin x)^2. The Pythagorean identity says (sin x)^2 + (cos x)^2 = 1 for every angle. On the unit circle, cos x and sin x are the legs of a right triangle with hypotenuse 1, so this is the Pythagorean theorem.
- Rearranged versions: 1 - sin^2 x = cos^2 x and 1 - cos^2 x = sin^2 x.
- tan x = sin x / cos x. The reciprocal functions are just flips: csc x = 1 / sin x, sec x = 1 / cos x, cot x = cos x / sin x. A useful memory hook: each "co" goes with a non-"co": csc with sin, sec with cos.
- The simplify method: replace every tan, csc, sec and cot with its sin and cos version, multiply out, and cancel factors that appear on the top and the bottom.
- Finding a ratio: if you know sin theta, the identity gives cos^2 theta = 1 - sin^2 theta. Taking the square root gives two possible values, a positive one and a negative one. The quadrant tells you which.
- Quadrant signs: in quadrant I everything is positive. In II only sine (and its reciprocal csc) is positive. In III only tangent (and cot). In IV only cosine (and sec).
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Don't count on a formula sheet (check act.org for your test), so know these identities.

## Worked examples
### Worked example 1 (easy)
On screen: For all values of x where the expression is defined, cos x tan x csc x is equal to which of the following?
A. sin x
B. sec x
C. sin^2 x
D. 1
- Rewrite in sin and cos: cos x times (sin x / cos x) times (1 / sin x).
- Cancel cos x with cos x, and sin x with sin x.
- What is left: 1.
- Check with x = 30 degrees: cos 30 = sqrt(3)/2, tan 30 = 1/sqrt(3), csc 30 = 2. The product is (sqrt(3)/2)(1/sqrt(3))(2) = 1.
- Answer: D (1).
- A: leaves out the csc x factor: cos x times tan x alone is sin x. B: leaves out the cos x in front: tan x times csc x alone is 1 / cos x = sec x. C: treats csc x as sin x instead of 1 / sin x, giving sin x times sin x.

### Worked example 2 (test level)
On screen: sin theta = -8/17, and theta is in quadrant III. What is the value of sec theta?
A. -17/15
B. 17/15
C. -15/17
D. -17/8
- Pythagorean identity: cos^2 theta = 1 - (64/289) = 225/289.
- Size: cos theta = 15/17 or -15/17.
- Quadrant III: cosine is negative, so cos theta = -15/17.
- Reciprocal: sec theta = 1 / cos theta = -17/15.
- Answer: A (-17/15).
- B: takes the positive root without checking the quadrant. C: stops at cos theta and never flips to sec theta. D: flips sin theta instead, which is csc theta.

## Traps to call out
- `quadrant_sign` at 2:10 and 2:50: choice B in worked example 2 takes the positive root in quadrant III.
- `identity_mixup` at 1:30 and 2:50: choice C in worked example 1 treats csc x as sin x; choice D in worked example 2 uses csc for sec.
- `dropped_term` at 1:30: choices A and B in worked example 1 each leave out one of the three factors.
- `partial_step` at 2:50: choice C in worked example 2 stops at cos theta.

## Visuals
- 0:00 Blueprint grid background. The hook expression stretched across the screen in big letters. Ace takes a step back.
- 0:20 Unit circle with a point (cos x, sin x), a right triangle under it with legs labeled cos x and sin x and hypotenuse 1. Then three cards: "sin^2 x + cos^2 x = 1", "tan x = sin x / cos x", "csc = 1/sin, sec = 1/cos, cot = cos/sin".
- 1:00 Method card: "Rewrite in sin and cos. Cancel."
- 1:30 Worked example 1 card. The product written as three fractions, with cos x and sin x crossed out in orange in pairs. "= 1" boxed. D highlighted. Red labels on A, B, C. Ace steps back in and gives the shrunken expression a poke.
- 2:10 Quadrant chart: I "All", II "sin", III "tan", IV "cos", each in its quadrant.
- 2:50 Worked example 2 card. "cos^2 theta = 225/289", then "+15/17 or -15/17" with the quadrant chart's III lit up and the + crossed out. "sec theta = -17/15" boxed. A highlighted.
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Rewrite in sin and cos. sin^2 + cos^2 = 1 gives the size. The quadrant gives the sign. Flip for csc, sec, cot." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
cos theta = 5/13, and theta is in quadrant IV. What is the value of csc theta?
A. 13/12
B. -13/12
C. -12/13
D. 13/5
Answer: B (-13/12). sin^2 theta = 1 - 25/169 = 144/169, so sin theta is 12/13 or -12/13. In quadrant IV sine is negative: sin theta = -12/13. Then csc theta = 1 / sin theta = -13/12. A ignores the quadrant. C stops at sin theta. D flips cos theta, which gives sec theta.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
