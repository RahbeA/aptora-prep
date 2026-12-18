---
video_id: BOTH-MATH-U02-S04-DESMOS-01
title: Parallel and perpendicular lines, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S04, BOTH-MATH-U00-S09]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can check "which line is perpendicular (or parallel) and passes through this point" questions in Desmos by graphing the given line, the point and each choice, and keeping the one choice that meets both conditions.

## Concepts
- A choice must pass two tests: the right slope relationship and the given point.
- Graph the given line and plot the point; then show the choices one at a time.
- Parallel choices never cross the given line; perpendicular choices cross it at a square corner.
- Keep the default view so one unit on the x-axis matches one unit on the y-axis; a stretched view distorts angles.
- The point test is exact: the right line goes straight through the plotted point.
- Confirm the slope by hand: perpendicular slopes multiply to -1.

## Prerequisites
BOTH-MATH-U00-S09-DESMOS-01 (checking answer choices by graphing) and BOTH-MATH-U02-S04-EXP-01.

## Outline
- 0:00 Hook: the question on screen; Ace picks D because it "looks perpendicular".
- 0:15 Two tests every choice must pass.
- 0:30 Keystrokes: the given line, the point, then choices A to D on lines 3 to 6.
- 1:05 Toggle the choices: B is parallel, A is not at a right angle, C and D both are.
- 1:30 The point test: only C goes through (6, -2).
- 1:50 By-hand confirmation, and why each wrong choice happens.
- 2:30 On the ACT / On the SAT.
- 2:40 Recap and practice prompt.

## Script notes
- The question has two conditions: perpendicular to the given line, and through the given point. Checking only one of them is how most students miss it.
- Desmos graphs standard form as typed. Typing (6,-2) on its own line plots the point.
- Show one choice at a time by clicking the colored circle beside each line (the same toggle move from BOTH-MATH-U00-S09-DESMOS-01).
- Parallel lines never meet: choice B runs alongside the given line. Choice A crosses it at a narrow angle, not a square corner. Choices C and D both cross at a right angle, so both are perpendicular.
- Angles only look right when the axes use the same scale. Desmos does this by default; zooming with the plus and minus buttons keeps it. Stretching one axis in graph settings does not.
- The point test settles it: C passes exactly through (6, -2); D passes below it. Click C's line near the point and Desmos shows the point is on it.
- By hand: 3x - 4y = 12 gives y = (3/4)x - 3, slope 3/4. Perpendicular slope: -4/3. Through (6, -2): y + 2 = (-4/3)(x - 6) = (-4/3)x + 8, so y = (-4/3)x + 6. Multiply by 3: 3y = -4x + 18, so 4x + 3y = 18.
- On the SAT: Desmos is in Bluebook for the whole Math section. On the ACT: Desmos is built in for online testers; paper testers use their own permitted calculator or the by-hand method.

## Worked examples
### Worked example 1 (test level)
On screen: In the xy-plane, line m has the equation 3x - 4y = 12. A second line is perpendicular to line m and contains the point (6, -2). Which equation represents the second line?
A. 4x - 3y = 30
B. 3x - 4y = 26
C. 4x + 3y = 18
D. 4x + 3y = 6
- In Desmos: line 1 is 3x-4y=12, line 2 is (6,-2), lines 3 to 6 are the choices.
- Toggle: B is parallel to line m (never crosses). A crosses at a narrow angle. C and D cross at right angles.
- Point test: C goes through (6, -2). D does not.
- By hand: slope of m is 3/4, so the perpendicular slope is -4/3. C has slope -4/3, and 4(6) + 3(-2) = 24 - 6 = 18. It passes both tests.
- Answer: C.
- A: slope 4/3 (flipped but not negated) through the point: 4(6) - 3(-2) = 30. B: the parallel line through the point (3(6) - 4(-2) = 26), the wrong slope relationship. D: perpendicular slope but misses the point: 4(6) + 3(-2) = 18, not 6.

## Traps to call out
- `partial_check` at 0:00 and 1:30: Ace picks D because it is perpendicular, without checking the point.
- `slope_rule` at 1:50: choice A flips the slope without negating it, and choice B keeps the same slope.

## Visuals
- 0:00 Blueprint grid. Question card. Ace sketches D beside line m, sees the square corner, and stamps D with a big check mark.
- 0:15 Two checkboxes: "perpendicular" and "through (6, -2)".
- 0:30 Desmos screen, window x from -4 to 12, y from -8 to 8 (equal scale on both axes). Line m thick and dark, the point (6, -2) labeled, choices in four colors, each labeled A to D.
- 1:05 Toggle sequence: B shown (parallel, never meets m); A shown (crosses m at a narrow angle); C and D shown (both cross m with a right-angle marker drawn over the screen). Both "perpendicular" checkboxes tick for C and D.
- 1:30 Zoom on (6, -2): C passes through the dot; D passes below it. The "through (6, -2)" box ticks for C only. Ace looks at D's line sliding under the point and drops his stamp.
- 1:50 By-hand steps beside the graph; "(3/4)(-4/3) = -1" in green. One-line labels: A "flip only", B "parallel", D "misses the point".
- 2:30 Two-column card: "On the SAT: Desmos in Bluebook" | "On the ACT: Desmos online; paper uses a handheld".
- 2:40 Recap: "Two tests: slope and point. Graph, toggle, check the point. Confirm with product -1." Then the practice prompt card.

## Desmos segment
1. Line 1 type: `3x-4y=12`. A line rising left to right appears.
2. Line 2 type: `(6,-2)`. A dot appears at (6, -2).
3. Lines 3 to 6 type: `4x-3y=30`, `3x-4y=26`, `4x+3y=18`, `4x+3y=6`.
4. Click the colored circles to hide lines 3 to 6, then show one at a time. Line 4 (B) never meets line 1. Line 3 (A) meets it at a narrow angle. Lines 5 (C) and 6 (D) meet it at right angles.
5. With line 5 (C) shown, the dot at (6, -2) sits exactly on it. Line 6 (D) passes below the dot (at x = 6, D has y = -6).
6. Optional: click where line 5 crosses line 1; Desmos shows the intersection (4.32, 0.24).

## Practice prompt
In the xy-plane, line n has the equation 5x + 2y = 4. A second line is parallel to line n and contains the point (2, 3). Which equation represents the second line?
A. 5x + 2y = 16
B. 2x - 5y = -11
C. 5x + 2y = 4
D. 5x - 2y = 4

Answer: A. Line n has slope -5/2. A parallel line has the same slope, so it has the form 5x + 2y = C; through (2, 3), C = 10 + 6 = 16. In Desmos, A runs alongside line n and passes through the plotted point. B is perpendicular (slope 2/5) through the point. C is line n itself and misses the point (10 + 6 = 16, not 4). D has slope 5/2 (sign changed) through the point.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
