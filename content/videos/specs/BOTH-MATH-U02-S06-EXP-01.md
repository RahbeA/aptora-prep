---
video_id: BOTH-MATH-U02-S06-EXP-01
title: Linear inequalities in two variables and their graphs
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S06]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can match a linear inequality in two variables to its graph (solid or dashed boundary, which side shaded) and test whether a point is a solution.

## Concepts
- A linear inequality in two variables, such as y > 2x + 1, has infinitely many solutions: all the points on one side of a line.
- The boundary line is the graph of the matching equation.
- Strict signs (< or >) give a dashed boundary: points on the line are not solutions. Signs with "or equal to" (<= or >=) give a solid boundary.
- In y > mx + b form, shade above the line; in y < mx + b form, shade below.
- Solving for y: dividing or multiplying by a negative number flips the sign.
- Test point: substitute a point (often (0, 0)) into the original inequality; if true, shade its side.

## Prerequisites
BOTH-MATH-U01-S03 (one-variable inequalities, the sign flip) and BOTH-MATH-U02-S02 (graphing lines). Videos BOTH-MATH-U01-S03-EXP-01 and BOTH-MATH-U02-S02-EXP-01.

## Outline
- 0:00 Hook: 3x - 2y < 6. Ace shades below the line. Right side?
- 0:20 What a solution is: a point that makes the inequality true
- 0:45 Boundary line: dashed for < and >, solid for <= and >=
- 1:15 Which side: above for y >, below for y <
- 1:40 The flip when dividing by a negative; the test point as a safety check
- 2:10 Worked example 1: name the inequality from its graph
- 2:55 Worked example 2: describe the graph of 3x - 2y < 6
- 4:05 On the ACT / On the SAT
- 4:25 Recap and practice prompt

## Script notes
- A solution of an inequality in x and y is an ordered pair (x, y) that makes it true. There are infinitely many, so the graph shades a whole region (a half-plane, everything on one side of a line).
- The boundary is the line you get by changing the inequality sign to an equals sign.
- Dashed or solid: if the sign is < or >, points on the line do not count, so draw it dashed. If the sign is <= or >=, they count, so draw it solid.
- Once the inequality is solved for y, "y >" means the y-values above the line, so shade above. "y <" means below.
- Solving 3x - 2y < 6 for y: subtract 3x to get -2y < -3x + 6. Divide every term by -2, and flip the sign because -2 is negative: y > (3/2)x - 3. So shade above, not below.
- Test point check: (0, 0) gives 3(0) - 2(0) = 0, and 0 < 6 is true. The origin is above the line y = (3/2)x - 3 (the line is at -3 when x = 0), so the shaded side is above. Both methods agree.
- Never use a test point that sits on the boundary line; pick another.
- On the ACT: 4 choices, often matching an inequality to a graph or a point. On the SAT: the same idea, and also student-produced answers about points in the region.

## Worked examples
### Worked example 1 (easy)
On screen: A graph in the xy-plane (x from -4 to 6, y from -5 to 5) shows a dashed line through (0, -2) and (3, 0), with the region above the line shaded. Which inequality is graphed?
A) y > (2/3)x - 2
B) y >= (2/3)x - 2
C) y < (2/3)x - 2
D) y > (3/2)x - 2
- Boundary: slope = (0 - (-2)) / (3 - 0) = 2/3; y-intercept -2. Line: y = (2/3)x - 2.
- Dashed line: strict sign, > or <.
- Shaded above: y >.
- Answer: A.
- B: >= would draw a solid line. C: < would shade below. D: slope 3/2 is the run over the rise; that line meets the x-axis at (4/3, 0), not (3, 0).

### Worked example 2 (test level)
On screen: Which choice describes the graph of 3x - 2y < 6 in the xy-plane?
A) A dashed line with the region above it shaded
B) A dashed line with the region below it shaded
C) A solid line with the region above it shaded
D) A solid line with the region below it shaded
- The sign is <, strict, so the boundary is dashed.
- Solve for y: -2y < -3x + 6. Divide by -2 and flip: y > (3/2)x - 3.
- y > means shade above the line.
- Test point (0, 0): 0 < 6 is true, and (0, 0) is above the line (the line passes through (0, -3)). Shade above.
- Answer: A.
- B: forgets to flip when dividing by -2, so it shades below. C and D: a solid line would include the boundary, but < does not.

## Traps to call out
- `inequality_flip` at 0:00 and 2:55: Ace divides by -2 without flipping and shades the wrong side (choice B in worked example 2).
- `wrong_inequality` at 0:45 and 2:10: mixing up the strict and "or equal to" signs gives the wrong boundary (choice B in worked example 1).

## Visuals
- 0:00 Blueprint grid, x from -4 to 6, y from -6 to 6. Card "3x - 2y < 6". Ace draws the dashed line and rolls a paint roller below it. A question mark hangs over the shading.
- 0:20 A few points light up green (solutions) and red (not solutions) to show a region forming.
- 0:45 Two side-by-side lines: dashed labeled "< or >: line not included", solid labeled "<= or >=: line included".
- 1:15 Arrows from "y >" pointing up and "y <" pointing down from a line.
- 1:40 Card: "divide by -2: flip the sign", with the < turning into >. Then a test-point dot at (0, 0) with "0 < 6: true".
- 2:10 Worked example 1 card with its graph: dashed line through (0, -2) and (3, 0), shaded above.
- 2:55 Worked example 2 card. Graph of y = (3/2)x - 3, dashed, through (0, -3) and (2, 0), shaded above. Ace's paint below fades away and the correct region fills in. Ace looks at the roller and turns it around. Small reaction only.
- 4:05 Two-column card: "On the ACT: 4 choices" | "On the SAT: choices or enter a value".
- 4:25 Recap card: "Dashed for < >, solid for <= >=. Solve for y, flip for negatives. Above for y >, below for y <. Test a point." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Which point (x, y) is a solution to the inequality 2x + 5y > 10?
A) (5, 0)
B) (0, 2)
C) (1, 1)
D) (3, 1)

Answer: D. Substitute each point: A gives 10, B gives 10, C gives 7, D gives 6 + 5 = 11. Only 11 is greater than 10. A and B lie on the dashed boundary, which is not included; C is on the other side.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
