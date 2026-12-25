---
video_id: BOTH-MATH-U00-S02-EXP-01
title: Solving one-variable equations by graphing both sides
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S02]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can solve a one-variable equation by graphing each side as its own y = equation and reading the x-coordinate of every crossing.

## Concepts
An equation says two expressions have the same value.
Graph y = (left side) and y = (right side) as two separate graphs.
Where the graphs cross, the two sides are equal, so every crossing is a solution.
The solution is the x-coordinate of the crossing; the y-coordinate is only the value both sides share.
The number of crossings is the number of real solutions, so zoom out before you count.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-EXP-01).

## Outline
- 0:00 Hook: worked example 1 on screen; Ace clicks the crossing and circles 16
- 0:20 Concept: two sides, two graphs; a crossing is where the sides match
- 0:50 Worked example 1 (easy): a linear equation whose crossing sits above the first window; zoom out, read x = 5, not 16
- 1:45 Concept: count crossings; two crossings can sit close together
- 2:05 Worked example 2 (test level): an exponential curve against a line, two crossings close together
- 3:25 Recap and practice prompt

## Script notes
- A solution of an equation is a value of x that makes the left side and the right side equal. Graph y = left side and y = right side. At a crossing, the two graphs have the same height at the same x, which is exactly "the two sides are equal."
- Every crossing point has two numbers. The x-coordinate is the solution. The y-coordinate is the shared value of the two sides, which the question did not ask for.
- Desmos marks crossings with gray dots when you click a graph. Clicking a dot shows its coordinates.
- Zoom out before counting. A crossing can sit outside the first window, and a missed crossing means a missed solution.
- Two crossings can sit so close together that they look like one. Click the graph and count the gray dots, or zoom in, before you decide.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator and can use its graphing tools if it has them.

## Worked examples
### Worked example 1 (easy)
On screen:
What value of x satisfies the equation 5x - 9 = 2x + 6?
A) 16
B) -1
C) 5
D) 15

Steps:
1. Line 1: y = 5x - 9. Line 2: y = 2x + 6.
2. In the first window the two lines head up and off the top of the screen before they meet. Zoom out (scroll, or press the minus button) until the crossing shows.
3. Click either line; a gray dot appears at the crossing. Click it: (5, 16).
4. The solution is the x-coordinate: x = 5.
5. By hand: subtract 2x from both sides: 3x - 9 = 6. Add 9: 3x = 15. Divide by 3: x = 5. Check: 5(5) - 9 = 16 and 2(5) + 6 = 16.

Answer: C) 5.

Why the wrong choices are wrong:
- A) 16: the y-coordinate of the crossing, the value both sides share.
- B) -1: moves the constants with the wrong signs, writing 3x = 6 - 9 = -3.
- D) 15: stops at 3x = 15 and forgets to divide by 3.

### Worked example 2 (test level)
On screen:
Which of the following lists all the real solutions to the equation 3^x = 2x + 1?
A) 1 only
B) 0 and 1
C) 0 only
D) 1 and 3

Steps:
1. Line 1: y = 3^x (right arrow after the exponent). Line 2: y = 2x + 1.
2. Click a graph: two gray dots, (0, 1) and (1, 3). They are close together, so zoom in to see that the curve really dips below the line between them and comes back up.
3. Zoom out both ways: to the left the curve flattens toward 0 while the line keeps falling, and to the right the curve climbs faster than the line. No other crossings.
4. Two crossings, so two real solutions: x = 0 and x = 1.
5. Check: 3^0 = 1 and 2(0) + 1 = 1; 3^1 = 3 and 2(1) + 1 = 3.

Answer: B) 0 and 1.

Why the wrong choices are wrong:
- A) 1 only: misses the crossing on the y-axis at (0, 1).
- C) 0 only: misses the crossing at (1, 3).
- D) 1 and 3: lists the x-coordinate 1 and the y-coordinate 3 of the same crossing, and misses x = 0.

## Traps to call out
- `wrong_quantity` at 0:50: choice A in worked example 1 is the y-coordinate 16 instead of the x-coordinate 5.
- `wrong_quantity` at 2:05: choice D in worked example 2 puts the y-coordinate 3 of the crossing at (1, 3) into the solution list.
- In words (no code), at 0:50: reading nothing because the crossing is off screen; zoom out until the gray dot at (5, 16) shows.

## Visuals
- Blueprint grid background; Desmos graph panel on the right, expression list on the left.
- 0:00 Question card. Ace (official rig) zooms out, clicks the crossing, sees (5, 16) and circles the 16, nonverbal.
- 0:20 Two lines drawn in two colors; a vertical dashed guide drops from the crossing to the x-axis, labeled "x = the solution". A horizontal guide to the y-axis is labeled "y = the shared value".
- 0:50 First window x from -10 to 10, y from -7 to 7: both lines run off the top with no crossing in view. Callout: "No dot? Zoom out." Zoom out to x from -2 to 8, y from -10 to 20. Gray dot at (5, 16). Callout: "Answer with x. 16 is just the height." Ace erases his circle around 16 and circles 5.
- 1:45 Card: "Number of crossings = number of real solutions. Count every gray dot."
- 2:05 Window x from -3 to 4, y from -2 to 8. The curve y = 3^x and the line y = 2x + 1. Gray dots at (0, 1) and (1, 3). A zoomed inset shows the curve dipping just below the line between x = 0 and x = 1. Arrows down to the x-axis label "x = 0" and "x = 1".
- 3:25 Recap card: "Each side gets its own y =. Read x at every crossing." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `y=5x-9`. Line 2: `y=2x+6`. No crossing shows at first.
2. Scroll out or press the minus button until the crossing shows. Click a line, then the gray dot: (5, 16).
3. Clear both lines. Line 1: `y=3^x`. Line 2: `y=2x+1`.
4. Click a graph: gray dots at (0, 1) and (1, 3). Zoom in between them to see the curve pass under the line.

## Practice prompt
How many real solutions does the equation |x^2 - 4| = 3 have?
A) 2
B) 0
C) 3
D) 4

Answer: D) 4. Graph y = |x^2 - 4| (type abs( or the | key) and y = 3. The absolute value flips the bottom of the parabola up, making a W shape, and the flat line crosses it four times: at x = -sqrt(7), -1, 1 and sqrt(7) (about -2.65, -1, 1 and 2.65). By hand: x^2 - 4 = 3 gives x^2 = 7, and x^2 - 4 = -3 gives x^2 = 1. A) 2 solves only x^2 - 4 = 3. B) 0 would mean the W never reaches height 3, but it does, four times. C) 3 is the height of the line, not a count.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
