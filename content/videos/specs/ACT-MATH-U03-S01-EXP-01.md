---
video_id: ACT-MATH-U03-S01-EXP-01
title: Graphs of sine and cosine: amplitude and period
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U03
skill_ids: [ACT-MATH-U03-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read the amplitude, period and midline of y = a sin(bx) + d or y = a cos(bx) + d, and use them to find the highest and lowest values of the wave.

## Concepts
- A sine or cosine graph is a wave that repeats. One full repeat is a cycle.
- Amplitude is |a|: how far the wave reaches above and below its middle line. It is a distance, so it is never negative.
- A negative a flips the wave upside down but does not change the amplitude.
- Period is 2 pi / |b|: the length of one cycle along the x-axis. A bigger b squeezes the cycles shorter.
- Midline is y = d, the horizontal line through the middle of the wave.
- Maximum = d + |a| and minimum = d - |a|.
- A shift inside, as in sin(b(x - c)), slides the wave right by c without changing the amplitude or period.

## Prerequisites
BOTH-MATH-U10-S05 (right triangle trigonometry). Video: BOTH-MATH-U10-S05-EXP-01.

## Outline
- 0:00 Hook: a wave on screen and the equation y = -2 sin(x / 3) - 4. "How high does it go? How long is one wave?" Ace answers 2 and 3.
- 0:20 The parent waves: y = sin x and y = cos x, period 2 pi, amplitude 1.
- 0:50 What a and d do: stretch and slide up or down; the midline and the max and min.
- 1:30 What b does: the period is 2 pi / |b|.
- 2:00 Worked example 1 (easy): amplitude and period of y = 3 cos(4x).
- 2:50 Worked example 2 (test level): the hook question.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- The parent graphs y = sin x and y = cos x (x in radians) repeat every 2 pi and swing between 1 and -1. y = sin x starts at its midline going up; y = cos x starts at its maximum.
- In y = a sin(bx) + d, each number has one job. a stretches the wave up and down, b squeezes it left and right, and d slides the whole wave up or down.
- Amplitude is |a|, the distance from the midline to the top. y = -2 sin(x / 3) - 4 has amplitude 2, not -2. The negative sign only flips the wave, so it starts by going down instead of up.
- Midline: y = d. Here d = -4, so the middle of the wave sits at y = -4.
- Highest value: d + |a| = -4 + 2 = -2. Lowest value: d - |a| = -4 - 2 = -6. Both are below the x-axis, which is fine.
- Period: one cycle happens when bx runs from 0 to 2 pi, so x runs from 0 to 2 pi / b. The number b is not the period; it tells how many cycles fit in 2 pi. For b = 4, four cycles fit in 2 pi, so each one is 2 pi / 4 = pi / 2 long. For b = 1/3, the wave is stretched: 2 pi / (1/3) = 6 pi.
- Read the period from a graph as the distance from one peak to the next.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Online testers can graph the wave in the built-in Desmos (in radians) and click its highest points.

## Worked examples
### Worked example 1 (easy)
On screen: What are the amplitude and the period of the graph of y = 3 cos(4x)?
A. Amplitude 3 and period pi / 2
B. Amplitude 3 and period 4
C. Amplitude 4 and period 2 pi / 3
D. Amplitude 3 and period 8 pi
- a = 3, so the amplitude is |3| = 3.
- b = 4, so the period is 2 pi / 4 = pi / 2.
- Check: the cosine starts at its maximum at x = 0 and is back at its maximum when 4x = 2 pi, at x = pi / 2.
- Answer: A (amplitude 3 and period pi / 2).
- B: reads b as the period. C: swaps the jobs of a and b. D: multiplies 2 pi by 4 instead of dividing.

### Worked example 2 (test level)
On screen: For the graph of y = -2 sin(x / 3) - 4, what are the maximum value of y and the period?
A. Maximum 2 and period 6 pi
B. Maximum -2 and period 6 pi
C. Maximum -2 and period 2 pi / 3
D. Maximum -6 and period 6 pi
- Amplitude: |a| = |-2| = 2. Midline: y = -4.
- Maximum: -4 + 2 = -2. (Minimum: -4 - 2 = -6.)
- b = 1/3, so the period is 2 pi / (1/3) = 6 pi.
- Answer: B (maximum -2 and period 6 pi).
- A: 2 is the amplitude alone; it ignores the midline at -4. C: treats b as 3, dividing 2 pi by 3 instead of by 1/3. D: uses a = -2 as if it were the amplitude, -4 + (-2) = -6, which is the minimum.

## Traps to call out
- `period_as_b` at 0:00 and 2:00: Ace answers 3 for the period of the hook wave; choice B in worked example 1 reads b = 4 as the period.
- `amplitude_sign` at 2:50: choice A in worked example 2 ignores the midline, and choice D uses a negative amplitude.
- `wrong_operation` at 2:00: choice D in worked example 1 multiplies 2 pi by b.

## Visuals
- 0:00 Blueprint grid background. The graph of y = -2 sin(x / 3) - 4, window x from -2 to 20, y from -8 to 2, with the equation above it. Ace writes "max 2, period 3" on a sticky note.
- 0:20 y = sin x and y = cos x on one grid, x from 0 to 2 pi, with "period 2 pi" brackets and "amplitude 1" arrows.
- 0:50 Three sliders drawn as labeled dials, "a", "b" and "d". Turning a stretches the wave; turning d slides it; a dashed midline moves with d. Labels "max = d + |a|" and "min = d - |a|".
- 1:30 y = sin x and y = sin(4x) stacked: four small cycles fit under one big cycle. Callout: "period = 2 pi / |b|".
- 2:00 Worked example 1 card. Graph of y = 3 cos(4x), x from 0 to 2 pi, y from -4 to 4, with one cycle bracketed "pi / 2". A highlighted. Red labels on B, C, D.
- 2:50 Worked example 2 card. Back to the hook graph with the dashed midline y = -4, arrows up and down of length 2 to y = -2 and y = -6, and one cycle bracketed "6 pi" (from x = 0 to x = 6 pi, about 18.85). B highlighted. Ace peels off his sticky note and crumples it.
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Amplitude |a|. Period 2 pi / |b|. Midline y = d. Max d + |a|, min d - |a|." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Keep the angle mode on Radians (wrench menu). Type `y=-2sin(x/3)-4`. Zoom out until x runs from about -2 to 40 and y from -8 to 2. Click the curve: gray dots appear at the highest and lowest points. A highest point reads (14.137, -2), which is 9 pi / 2, and the next one reads (32.987, -2), which is 21 pi / 2. Their distance is 18.85, about 6 pi.

## Practice prompt
The graph of y = a cos(bx) + d, with a > 0 and b > 0, has highest value 9, lowest value 1 and period pi. Which equation could it be?
A. y = 5 cos(2x) + 4
B. y = 4 cos(pi x) + 5
C. y = 4 cos(2x) + 5
D. y = 8 cos(2x) + 5
Answer: C (y = 4 cos(2x) + 5). The midline is halfway between 9 and 1: d = 5. The amplitude is half the distance from top to bottom: (9 - 1) / 2 = 4. The period is 2 pi / b = pi, so b = 2. A swaps the amplitude and the midline. B uses b = pi, which gives period 2, not pi. D uses the whole distance 8 as the amplitude.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
