---
video_id: ACT-MATH-U03-S02-WALK-01
title: Trig identities: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can simplify a trig expression with a reciprocal function and a fraction by rewriting it in sine and cosine, combining over a common denominator, using the Pythagorean identity and canceling.

## Concepts
- Rewrite every function in sin and cos: sec x = 1 / cos x and tan x = sin x / cos x.
- Combine a difference over a common denominator before simplifying.
- Use sin^2 x + cos^2 x = 1 in the form 1 - cos^2 x = sin^2 x.
- Dividing by a fraction means multiplying by its flip; then cancel and compare with the choices.

## Prerequisites
ACT-MATH-U03-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: rewrite sec x and tan x in sin and cos.
- 0:40 Step 2: combine the top over the common denominator cos x.
- 1:00 Step 3: 1 - cos^2 x = sin^2 x.
- 1:20 Step 4: divide by tan x (multiply by its flip) and cancel.
- 1:45 Check with x = 30 degrees, and why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Step 1: sec x - cos x becomes 1 / cos x - cos x. tan x becomes sin x / cos x.
- Step 2: to subtract, write cos x as cos^2 x / cos x. Then the top is (1 - cos^2 x) / cos x.
- Step 3: by the Pythagorean identity, 1 - cos^2 x = sin^2 x. The top is sin^2 x / cos x.
- Step 4: dividing by sin x / cos x is the same as multiplying by cos x / sin x. So (sin^2 x / cos x) times (cos x / sin x). The cos x cancels, one sin x cancels, and sin x is left.
- Check with x = 30 degrees: sec 30 = 2/sqrt(3), cos 30 = sqrt(3)/2, so the top is 2/sqrt(3) - sqrt(3)/2 = 4/(2 sqrt(3)) - 3/(2 sqrt(3)) = 1/(2 sqrt(3)). tan 30 = 1/sqrt(3). Dividing: (1/(2 sqrt(3))) times sqrt(3) = 1/2. And sin 30 = 1/2. It matches.
- Plugging in an angle like 30 degrees is a good backup on any "simplify" question: work out the expression and each choice, and keep the one that matches. Avoid angles like 45 degrees, where sin and cos are equal and two choices can tie.
- On the ACT: 4 choices, and a calculator is allowed on Math. A calculator can check the 30 degree values in degree mode.

## Worked examples
### The problem
On screen: For all values of x where the expression is defined, (sec x - cos x) / tan x is equal to which of the following?
A. sin x
B. cos x cot x
C. sin x tan^2 x
D. 1
- Rewrite: (1 / cos x - cos x) / (sin x / cos x).
- Common denominator on top: ((1 - cos^2 x) / cos x) / (sin x / cos x).
- Pythagorean identity: (sin^2 x / cos x) / (sin x / cos x).
- Multiply by the flip: (sin^2 x / cos x)(cos x / sin x) = sin x.
- Answer: A (sin x).
- B: replaces 1 - cos^2 x with cos^2 x instead of sin^2 x, which leads to cos^2 x / sin x = cos x cot x. C: multiplies by tan x instead of dividing, giving sin^3 x / cos^2 x = sin x tan^2 x. D: treats sec x - cos x as 0 or assumes everything cancels; sec x and cos x are reciprocals, not equal.

## Traps to call out
- `identity_mixup` at 1:00 and 1:45: choice B swaps sin^2 x and cos^2 x in the Pythagorean identity.
- `wrong_operation` at 1:20 and 1:45: choice C multiplies by tan x instead of dividing. Ace picks C.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Each function swaps out for its sin and cos version in a different color: sec x to "1 / cos x", tan x to "sin x / cos x".
- 0:40 The top gets a common denominator: "1 / cos x - cos^2 x / cos x = (1 - cos^2 x) / cos x".
- 1:00 "1 - cos^2 x" flips over like a tile to reveal "sin^2 x", with a small "sin^2 + cos^2 = 1" badge.
- 1:20 Ace multiplies by "sin x / cos x" and writes sin^3 x / cos^2 x, then circles C. A callout "divide = multiply by the flip" appears, the fraction turns upside down to "cos x / sin x", and the cancels happen in orange. Ace erases his line. A highlighted.
- 1:45 Check panel for x = 30 degrees: expression 1/2, choice A 1/2 (green), B 3/2, C 1/6, D 1 (red).
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "Sin and cos. Common denominator. sin^2 + cos^2 = 1. Flip to divide." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
For all values of x where the expression is defined, (1 + cot^2 x) sin^2 x is equal to which of the following?
A. sin^2 x
B. 1
C. cos^2 x
D. csc^2 x
Answer: B (1). Rewrite cot^2 x as cos^2 x / sin^2 x and distribute the sin^2 x: sin^2 x + cos^2 x, which is 1. A forgets the cot^2 x term. C keeps only the cot^2 x part, cos^2 x, and drops the sin^2 x from the 1. D stops at 1 + cot^2 x = csc^2 x and never multiplies by sin^2 x.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
