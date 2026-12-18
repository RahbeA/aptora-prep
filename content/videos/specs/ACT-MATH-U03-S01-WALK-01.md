---
video_id: ACT-MATH-U03-S01-WALK-01
title: Graphs of sine and cosine: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can pick the equation of a sine or cosine wave from a description by reading a, b, c and d off each choice, turning them into amplitude, period, shift and midline, and checking one point.

## Concepts
- Match each choice to y = a sin(b(x - c)) + d or y = a cos(b(x - c)) + d.
- Read the numbers: amplitude |a|, period 2 pi / |b|, shift c, midline y = d.
- Knock out choices that miss any one feature.
- Check one known point, such as f(0), against what is left. Cosine starts at its maximum; sine starts at its midline.

## Prerequisites
ACT-MATH-U03-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: write the general form and what each letter controls.
- 0:30 Step 2: read a, b, c and d from each choice.
- 1:00 Step 3: turn them into amplitude, period and midline; two choices fall out.
- 1:30 Step 4: check f(0) = 5 against the last two.
- 1:55 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Every choice is in the form y = a sin(b(x - c)) + d or y = a cos(b(x - c)) + d. None of them has a shift, so c = 0 in all four.
- Step 2 and 3, choice by choice:
  - A: y = 3 sin(x / 2) + 2. a = 3, b = 1/2, d = 2. Amplitude 3, period 2 pi / (1/2) = 4 pi, midline 2. All three features match.
  - B: y = 3 cos(2x) + 2. Period 2 pi / 2 = pi. Wrong period. Out.
  - C: y = 2 cos(x / 2) + 3. Amplitude 2 and midline 3. Wrong amplitude and midline. Out.
  - D: y = 3 cos(x / 2) + 2. Amplitude 3, period 4 pi, midline 2. All three match.
- Step 4: two choices are left, A and D. They differ only in sin versus cos, and the point decides it. f(0) for A: 3 sin(0) + 2 = 0 + 2 = 2. f(0) for D: 3 cos(0) + 2 = 3 + 2 = 5. Only D gives 5.
- The point check alone is not enough either: C also gives f(0) = 2 cos(0) + 3 = 5, but its amplitude is wrong. Check the features and the point.
- Why the point picks cosine: f(0) = 5 is the midline 2 plus the amplitude 3, so the wave is at its maximum when x = 0. Cosine waves start at their maximum.
- On the ACT: 4 choices, and a calculator is allowed on Math. Online testers can graph the two finalists in the built-in Desmos and see which one passes through (0, 5).

## Worked examples
### The problem
On screen: A function f has amplitude 3, period 4 pi and midline y = 2, and f(0) = 5. Which of the following equations could define f?
A. f(x) = 3 sin(x / 2) + 2
B. f(x) = 3 cos(2x) + 2
C. f(x) = 2 cos(x / 2) + 3
D. f(x) = 3 cos(x / 2) + 2
- Features of D: amplitude |3| = 3, period 2 pi / (1/2) = 4 pi, midline y = 2.
- Point: f(0) = 3 cos(0) + 2 = 3(1) + 2 = 5.
- Answer: D (f(x) = 3 cos(x / 2) + 2).
- A: has the right amplitude, period and midline, but f(0) = 3 sin(0) + 2 = 2, not 5. B: period 2 pi / 2 = pi, because it uses b = 2 where 1/2 is needed. C: passes the point test, 2(1) + 3 = 5, but swaps the amplitude and the midline.

## Traps to call out
- `period_as_b` at 1:00 and 1:55: choice B puts the 2 from "period 4 pi" in the wrong place, giving period pi.
- `partial_check` at 1:30 and 1:55: choice A matches all three features but fails the point; choice C passes the point but fails the features. Ace picks C after checking only f(0).

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 General form card: "y = a sin(b(x - c)) + d" with "a: amplitude", "b: period 2 pi / |b|", "c: shift", "d: midline" under each letter.
- 0:30 A four-row table, one row per choice, with columns a, b, c, d filled in.
- 1:00 Two more columns, "amplitude" and "period", with "midline" beside them, filled in. Rows B and C get red crosses in the cells that miss (B: period pi; C: amplitude 2, midline 3).
- 1:30 Graph, x from -2 to 14, y from -2 to 6: the curves of A and D drawn together, dashed midline y = 2, and the point (0, 5) marked. D passes through it; A starts at (0, 2). D highlighted. Earlier, Ace had plugged 0 into C, got 5, and circled it; now he sees C's red crosses, frowns, and moves his circle to D.
- 1:55 Red one-line labels: A "right shape, wrong start", B "period pi", C "amplitude and midline swapped".
- 2:30 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 2:45 Recap: "Read a, b, c, d. Check every feature. Then check a point." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. In Radians mode, type `y=3sin(x/2)+2` and `y=3cos(x/2)+2`, then type the point `(0,5)`. Only the cosine curve passes through the point. Clicking the cosine curve shows a highest point at (0, 5) and the next one at (12.566, 5), which is 4 pi.

## Practice prompt
For y = 2 cos(pi x) - 3, what are the lowest value of y and the length of one cycle?
A. Minimum -5 and period 2
B. Minimum -1 and period 2
C. Minimum -5 and period pi
D. Minimum -3 and period 2
Answer: A (minimum -5 and period 2). Amplitude 2 and midline -3, so the minimum is -3 - 2 = -5. The period is 2 pi / pi = 2. B gives the maximum, -3 + 2. C reads b = pi as the period. D gives the midline, not the minimum.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
