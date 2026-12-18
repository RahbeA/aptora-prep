---
video_id: BOTH-MATH-U03-S04-DESMOS-01
title: Systems of linear inequalities, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S04, BOTH-MATH-U00-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can type a system of linear inequalities into Desmos as written, find the overlap region, and read its corner to answer a "least possible value" question.

## Concepts
Desmos accepts inequalities in any form, like 2x - y <= 4; it shades the solutions and draws the boundary dashed or solid.
Where two shaded regions overlap, the color is darker: that overlap is the solution set of the system.
The least or greatest value of y in the overlap sits at a corner, where the boundary lines cross.
Typing the boundary lines as equations gives a clickable intersection point with exact coordinates.

## Prerequisites
BOTH-MATH-U00-S07 (video BOTH-MATH-U00-S07-DESMOS-01). Video BOTH-MATH-U03-S04-EXP-01.

## Outline
- 0:00 Hook: the question on screen; Ace eyeballs the 5 in x + y >= 5 and picks B
- 0:15 Line 1: type the first inequality as written
- 0:35 Line 2: type the second; spot the darker overlap
- 0:55 Where is y smallest? The bottom corner of the overlap
- 1:20 Lines 3 and 4: the boundary equations; click the crossing (3, 2)
- 1:45 Read the answer: least y is 2
- 2:05 By-hand check and the wrong choices
- 2:40 Recap and practice prompt

## Script notes
- Desmos shades every point that makes an inequality true. You do not have to solve for y first: type it exactly as printed.
- Two inequalities shade two regions. Where they overlap the color is darker. Every point in the darker region satisfies both, so the darker region is the solution set of the system.
- Here both regions are above their lines, so the overlap is a V-shaped region opening upward. The lowest point of it is the corner where the two boundary lines meet.
- Desmos does not always label corners of shaded regions, so type the boundary lines as equations (same expressions with = instead of the inequality sign) and click where they cross: (3, 2).
- The corner is on both solid boundaries, so it is included, and its y-value 2 is the least possible y.
- Read carefully: the question asks for y, not x. The corner's x-value 3 is a choice too.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers solve by hand as in the check below.

## Worked examples
### Worked example 1 (test level)
On screen:
2x - y <= 4
x + y >= 5
If (x, y) is a solution to the system of inequalities above, what is the least possible value of y?
A) -4
B) 5
C) 3
D) 2

Steps in Desmos:
1. Line 1: 2x-y<=4. Solid line through (2, 0) and (0, -4), shading above it.
2. Line 2: x+y>=5. Solid line through (5, 0) and (0, 5), shading above it. The overlap is the darker V-shaped region above both lines.
3. Lines 3 and 4: 2x-y=4 and x+y=5. Click the crossing: (3, 2).
4. The overlap's lowest point is (3, 2), and it is included (both boundaries are solid). The least possible y is 2.

Answer: D) 2

By-hand check: 2x - y <= 4 means y >= 2x - 4. x + y >= 5 means y >= -x + 5. Adding the two boundary equations 2x - y = 4 and x + y = 5 gives 3x = 9, so x = 3 and y = 2. At any x, y must be at least the larger of 2x - 4 and -x + 5; that larger value is smallest where they are equal, at x = 3, giving 2. Check (3, 2): 6 - 2 = 4 <= 4 and 3 + 2 = 5 >= 5.

Why the wrong choices are wrong:
- A) -4: the y-intercept of the first boundary. The point (0, -4) fails x + y >= 5.
- B) 5: Ace's pick, the number in the second inequality. The point (3, 2) is a solution with a smaller y.
- C) 3: the x-coordinate of the corner, not the y-value asked for.

## Traps to call out
- `partial_check` at 2:05: choice A comes from one inequality alone; (0, -4) fails the other.
- `partial_step` at 1:45: choice C reads the corner's x-value instead of finishing with its y-value.

## Visuals
- 0:00 Question card with choices. Ace points at the 5 in "x + y >= 5" and confidently taps B.
- 0:15 Desmos screen, window x from -4 to 10, y from -6 to 12. Line 1 typed; a solid line rises through (2, 0), region above it shaded red.
- 0:35 Line 2 typed; a solid falling line through (5, 0), region above it shaded blue. The overlap is a darker V-shape opening upward. Callout: "Darker = both true."
- 0:55 A gold arrow slides down inside the overlap and stops at the bottom corner. Callout: "Lowest y lives at the corner."
- 1:20 Lines 3 and 4 typed; clicking the crossing shows the gray label (3, 2).
- 1:45 Callout: "Least y = 2". Ace watches the arrow stop at (3, 2), below his 5, and moves his pick from B to D.
- 2:05 By-hand panel: "y >= 2x - 4", "y >= -x + 5", then "3x = 9, x = 3, y = 2". Check card for (3, 2) with two green checks; card for (0, -4) with a red cross on the second inequality.
- 2:40 Recap card: "Type as written. Darker = solutions. Click the corner. Read the coordinate they asked for."

## Desmos segment
1. Line 1 type: `2x-y<=4`. Typing <= becomes the at-most symbol. Students see a solid line through (2, 0) and (0, -4), with the region above it shaded.
2. Line 2 type: `x+y>=5`. Students see a solid line through (5, 0) and (0, 5), with the region above it shaded. The overlap of the two shadings is darker.
3. Line 3 type: `2x-y=4`. Line 4 type: `x+y=5`. These lie exactly on the two boundaries.
4. Click line 3 or 4, then the gray dot where they cross: it reads (3, 2).
5. The darker region's lowest point is that corner, and solid boundaries mean it counts. Least y = 2.

## Practice prompt
x + y <= 13
3x - y >= 3
If (x, y) is a solution to the system of inequalities above, what is the greatest possible value of y?

Answer: 9. Rewrite: y <= -x + 13 and y <= 3x - 3 (from 3x - y >= 3, subtract 3x to get -y >= -3x + 3, then divide by -1 and flip). The overlap is below both lines, so the highest point is where they cross: -x + 13 = 3x - 3 gives 4x = 16, x = 4, y = 9. In Desmos, type both inequalities, then x+y=13 and 3x-y=3, and click the crossing: (4, 9). Check: 4 + 9 = 13 <= 13 and 12 - 9 = 3 >= 3.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
