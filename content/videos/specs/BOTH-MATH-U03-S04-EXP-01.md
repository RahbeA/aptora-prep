---
video_id: BOTH-MATH-U03-S04-EXP-01
title: Systems of linear inequalities
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can decide whether a point solves a system of linear inequalities, read the overlap region on a graph, and find the greatest or least value a variable can take in that region.

## Concepts
A linear inequality in x and y, like y > x - 4, is true for a whole half of the plane, not just a line.
The boundary line is dashed for < or > (points on it are not solutions) and solid for <= or >= (points on it are solutions).
With y alone on the left, y > or y >= means shade above the line; y < or y <= means shade below.
Solving for y works like an equation, but multiplying or dividing by a negative number flips the sign.
A system of inequalities is solved by the points in the overlap of all the shaded regions: a solution must make every inequality true.
Inequalities that point the same way can be added, which can give a quick bound on x or y.
The greatest or least value of x or y in the overlap usually sits at a corner, where the boundary lines cross.

## Prerequisites
BOTH-MATH-U02-S06. BOTH-MATH-U01-S03 (video BOTH-MATH-U01-S03-EXP-01).

## Outline
- 0:00 Hook: worked example 1 on screen; Ace picks D after checking only one inequality
- 0:20 One inequality: a half-plane; dashed or solid boundary; above or below
- 1:00 Two inequalities: the overlap is the solution set
- 1:30 Worked example 1 (easy): test each point in both inequalities
- 2:30 Rewriting for y, and the flip when dividing by a negative
- 3:00 Worked example 2 (test level): greatest possible x
- 4:20 Recap and practice prompt

## Script notes
- An inequality in two variables, like y > x - 4, is true for every point above the line y = x - 4. That whole region is called a half-plane.
- The line itself is the boundary. If the sign is strict (< or >), points on the line do not count, so the line is drawn dashed. If the sign is <= or >=, points on the line count, so it is solid.
- A system of inequalities is two or more inequalities that must all be true at once. Its solutions are the points in the overlap of the shaded regions.
- To test a point, substitute its x and y into every inequality. One false inequality means it is not a solution, no matter how many others are true.
- To graph an inequality written like x - y <= -2, solve for y. Subtract x: -y <= -x - 2. Divide by -1, and because it is negative, flip the sign: y >= x + 2.
- Two inequalities with the same direction can be added: if a <= b and c <= d, then a + c <= b + d. This is a fast way to trap one variable.
- The overlap of two lines' half-planes often has a corner where the boundaries cross. The largest or smallest x or y in the region usually happens there.
- Both the SAT and the ACT test this. Desmos (built into Bluebook, and into the online ACT) can shade the regions; video BOTH-MATH-U03-S04-DESMOS-01 shows how.

## Worked examples
### Worked example 1 (easy)
On screen:
y > x - 4
y <= -2x + 5
Which point (x, y) is a solution to the system above?
A) (1, 3)
B) (0, 6)
C) (3, -1)
D) (4, -4)

Steps:
1. Test A (1, 3): 3 > 1 - 4 = -3 is true; 3 <= -2(1) + 5 = 3 is true (equal counts for <=). Both true.
2. Test B (0, 6): 6 > 0 - 4 = -4 is true; 6 <= -2(0) + 5 = 5 is false. Not a solution.
3. Test C (3, -1): -1 > 3 - 4 = -1 is false (equal does not count for >). Not a solution.
4. Test D (4, -4): -4 > 4 - 4 = 0 is false. Not a solution.

Answer: A) (1, 3)

Why the wrong choices are wrong:
- B) Above both lines: true in the first inequality, false in the second.
- C) Sits exactly on the dashed boundary y = x - 4, so it fails the strict first inequality, even though it is on the solid second boundary.
- D) This is Ace's pick: it passes the second inequality (-4 <= -3) but fails the first.

### Worked example 2 (test level)
On screen:
x - y <= -2
2x + y <= 14
If (x, y) is a solution to the system of inequalities above, what is the greatest possible value of x?
A) -2
B) 4
C) 6
D) 7

Steps:
1. Solve the first for y: -y <= -x - 2. Divide by -1 and flip: y >= x + 2.
2. Solve the second for y: y <= -2x + 14.
3. So y must be at least x + 2 and at most -2x + 14. That is only possible when x + 2 <= -2x + 14.
4. Solve: 3x <= 12, so x <= 4.
5. Shortcut check: add the original inequalities (both are <=): (x - y) + (2x + y) <= -2 + 14, so 3x <= 12 and x <= 4.
6. Confirm x = 4 works: y must satisfy y >= 6 and y <= 6, so y = 6. The point (4, 6) checks: 4 - 6 = -2 <= -2 and 8 + 6 = 14 <= 14.

Answer: B) 4

Why the wrong choices are wrong:
- A) -2: sets y = 0 in the first inequality only, giving x <= -2. That ignores that y can be positive.
- C) 6: the y-coordinate of the corner (4, 6), not the x-value the question asks for.
- D) 7: uses only the second inequality with y = 0 (2x <= 14). The point (7, 0) fails the first inequality: 7 - 0 = 7 is not <= -2.

## Traps to call out
- `partial_check` at 0:00 and 1:30: choice D in worked example 1 passes one inequality and fails the other.
- `inequality_flip` at 2:30 and 3:00: dividing -y <= -x - 2 by -1 without flipping gives y <= x + 2, which shades the wrong side.
- `partial_step` at 3:00: choice C in worked example 2 is the corner's y-value, one step short of what was asked.

## Visuals
- 0:00 Worked example 1 card. Ace tests D in the second inequality only, nods, and taps D.
- 0:20 Grid, x and y from -6 to 8. Dashed line y = x - 4 with the region above shaded light blue. Callout: "> means dashed, shade above."
- 1:00 Solid line y = -2x + 5 added with the region below shaded light green; the overlap turns darker teal. Callout: "Solutions = the overlap."
- 1:30 The four points plotted: B (0, 6) in the green-free blue region, A (1, 3) on the solid line in the teal overlap, C (3, -1) on the dashed line, D (4, -4) in green only. Each gets a two-row check table with checks and crosses. Ace looks at D outside the teal region and switches to A.
- 2:30 Algebra panel: "x - y <= -2", then "-y <= -x - 2", then a flip arrow in orange as "/ (-1)" lands, then "y >= x + 2".
- 3:00 Grid, x from -4 to 10, y from -2 to 16. Solid lines y = x + 2 (shade above) and y = -2x + 14 (shade below); the overlap is a wedge opening to the left with its corner at (4, 6), marked with a gold dot. A vertical dotted line at x = 4 with the label "farthest right".
- 4:00 Side panel: the added inequalities "3x <= 12" in one line.
- 4:20 Recap card: "Test every inequality. Dashed = not included. Flip when dividing by a negative. Extremes live at corners."

## Desmos segment
None

## Practice prompt
y < -2x + 7
y >= x - 2
Which point (x, y) is a solution to the system above?
A) (3, 1)
B) (0, -3)
C) (4, 2)
D) (1, 3)

Answer: D) (1, 3). Check: 3 < -2(1) + 7 = 5 is true and 3 >= 1 - 2 = -1 is true. A gives 1 < 1, false (on the dashed boundary). B gives -3 >= -2, false. C gives 2 < -1, false.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
