---
video_id: ACT-MATH-U03-S01-DESMOS-01
title: Graphs of sine and cosine, the Desmos way
type: DESMOS
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S01, BOTH-MATH-U00-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a sine or cosine wave in Desmos in radians, click two neighboring highest points to measure the period, and use a slider on b to see why the period is 2 pi / b.

## Concepts
Desmos measures angles in radians unless the wrench menu is switched to Degrees. Leave it on Radians when the equation has pi in it or no degree signs.
Type the equation exactly as given; typing pi gives the pi symbol.
Clicking the curve shows gray dots at its highest and lowest points; clicking a dot shows its coordinates.
The period is the distance between two neighboring highest points (or two neighboring lowest points).
Replacing the number in front of x with a slider b shows the pattern: as b grows, the cycles get shorter, matching period = 2 pi / b.

## Prerequisites
BOTH-MATH-U00-S06 (video BOTH-MATH-U00-S06-DESMOS-01). ACT-MATH-U03-S01 (video ACT-MATH-U03-S01-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace reads "pi / 5" off the equation and points at choice C
- 0:15 Check the angle mode: Radians
- 0:30 Keystrokes for y = 3 sin(pi x / 5) - 2; set the window
- 0:55 Click the curve; click two neighboring highest points: (2.5, 1) and (12.5, 1)
- 1:15 Period = 12.5 - 2.5 = 10
- 1:35 Slider: change pi / 5 to b, add a slider, drag it, and watch the cycles squeeze
- 2:00 By-hand check, 2 pi / (pi / 5) = 10, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Radians are the angle unit Desmos uses by default. A full turn is 2 pi radians. If a question uses degrees, switch the wrench menu to Degrees; this one does not, so leave it.
- Type `y=3sin(pi x/5)-2`. Typing pi turns into the pi symbol. Typing / makes a fraction: what you typed before it in the same group goes on top, so type `(pi x)/5` inside the sine, or use the right arrow to leave the fraction before typing the closing parenthesis.
- Clicking the curve shows gray dots at its highest and lowest points that are on screen. Clicking a highest dot shows (2.5, 1); the next highest dot to the right shows (12.5, 1). The gap is 10, so the period is 10.
- The heights are a check too: the highest value 1 is the midline -2 plus the amplitude 3; the lowest value is -2 - 3 = -5.
- A slider is a number you can drag. Replace pi / 5 with the letter b: `y=3sin(bx)-2`. Desmos offers an "add slider" button for b; click it. Drag b up and the waves bunch together; drag it down and they spread out. Type pi/5 into the slider's number box to get back to the original wave.
- Why 2 pi / b: one cycle ends when bx reaches 2 pi, so x = 2 pi / b. With b = pi / 5, that is 2 pi times 5 / pi = 10.
- ACT: Desmos is built in for online testers; paper testers bring a permitted calculator, so know 2 pi / |b| by hand.

## Worked examples
### Worked example 1 (test level)
On screen: How long is one full cycle of y = 3 sin(pi x / 5) - 2, measured along the x-axis?
A. 5
B. 10
C. pi / 5
D. 10 pi

Steps in Desmos:
1. Wrench menu: angle mode on Radians.
2. Line 1: y = 3 sin(pi x / 5) - 2. Window x from -2 to 22, y from -6 to 2.
3. Click the curve. Click the highest dot near x = 2.5: (2.5, 1). Click the next highest dot: (12.5, 1).
4. Period = 12.5 - 2.5 = 10.

Answer: B (10).

By-hand check: b = pi / 5, so the period is 2 pi / (pi / 5) = 2 pi times 5 / pi = 10. The first maximum is where pi x / 5 = pi / 2, at x = 2.5, and the next is 10 later, at x = 12.5.

Why the wrong choices are wrong:
- A: 5, half the period, the distance from a highest point to the next lowest point (2.5 to 7.5).
- C: pi / 5, the number b itself, not the period.
- D: 10 pi multiplies by pi instead of letting the pi cancel; that would be the period of y = 3 sin(x / 5) - 2.

## Traps to call out
- `period_as_b` at 0:00: Ace takes b = pi / 5 as the period (choice C).
- `partial_step` at 2:00: choice A measures from a peak to a valley, which is only half a cycle.

## Visuals
- 0:00 Question card. Ace points from "pi / 5" in the equation to choice C and nods.
- 0:15 The wrench menu open with "Radians" highlighted.
- 0:30 Desmos screen with the key-press ticker. Window x from -2 to 22, y from -6 to 2. A wave with a dashed guide at the midline y = -2 (added for the video).
- 0:55 Gray dots at the highest points (2.5, 1) and (12.5, 1) with their labels open, and at the lowest points (7.5, -5) and (17.5, -5).
- 1:15 A bracket from x = 2.5 to x = 12.5 labeled "period = 10". Ace looks at the bracket, looks at his choice C, and slides his finger to B.
- 1:35 The equation edited to y = 3 sin(bx) - 2 with a slider for b. Animated drag from 0.3 to 2: the cycles bunch together. Callout: "bigger b, shorter period".
- 2:00 By-hand panel: "2 pi / (pi / 5) = 10" with the two pi symbols canceling in orange.
- 2:35 Recap card: "Radians. Click two neighboring peaks. Period = the gap."

## Desmos segment
1. Open the wrench menu and check the angle mode: Radians.
2. Line 1 type: `y=3sin((pi x)/5)-2`. Typing pi shows the pi symbol, and the / puts pi x on top of 5. Students see a wave between y = -5 and y = 1.
3. Set the window to x from -2 to 22 and y from -6 to 2.
4. Click the curve. Gray dots appear at the highest and lowest points. Click the dot near x = 2.5: (2.5, 1). Click the next highest dot: (12.5, 1). The period is 12.5 - 2.5 = 10.
5. Slider: on line 2 type `y=3sin(bx)-2`, click "add slider" for b, and drag it. Then type `pi/5` into the slider's number box: line 2 lands exactly on line 1. (Script note: confirm that the slider box accepts pi/5 as an exact value while recording; if not, type 0.6283 and note it is rounded.)

## Practice prompt
The graph of y = 2 cos(3x) + 4 is drawn in the xy-plane. What is the distance along the x-axis between two neighboring highest points of the graph?
A. 3
B. pi / 3
C. 2 pi / 3
D. 6 pi
Answer: C (2 pi / 3). The distance between neighboring highest points is the period, 2 pi / 3. In Desmos (Radians), clicking the curve shows highest points at (0, 6) and (2.094, 6); 2 pi / 3 is about 2.094. A reads b as the period. B is half the period, from a peak to the next valley. D multiplies 2 pi by 3 instead of dividing.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
