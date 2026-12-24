---
video_id: BOTH-MATH-U00-S07-EXP-01
title: Inequalities and shading
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S07]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can read a graphed inequality (boundary line and shading) and pick the point that solves a system of inequalities by finding where every shading overlaps.

## Concepts
An inequality in x and y is true for a whole region of points, not just one line.
The boundary line is where the two sides are equal; the shading is the side where the inequality is true.
Strict signs (< and >) give a dashed boundary: points on the line are not solutions.
Non-strict signs (<= and >=) give a solid boundary: points on the line are solutions.
A solution to a system must make every inequality true, so it sits where all the shadings overlap.
A point that sits on a boundary is hard to judge by eye, so plug it in by hand.

## Prerequisites
BOTH-MATH-U00-S01 (typing in Desmos, video BOTH-MATH-U00-S01-EXP-01). Graphing lines in slope-intercept form.

## Outline
- 0:00 Hook: worked example 2 on screen; Ace checks only the first inequality for choice C and grabs it
- 0:20 One inequality is a region: boundary plus shading
- 0:45 Dashed or solid: what the sign tells you about points on the line
- 1:10 Worked example 1 (easy): one inequality, four points
- 2:00 Systems: the overlap is the answer
- 2:15 Worked example 2 (test level): two inequalities, one point in the overlap, one sitting on a solid line
- 3:30 Recap and practice prompt

## Script notes
- An inequality like y < -x + 5 is a statement that is true for some points and false for others. Graphing it shows every point that makes it true.
- The boundary line is the graph of the matching equation, here y = -x + 5. Points above or below it make the inequality true or false. Desmos shades the true side for you.
- Strict means the two sides can't be equal: < or >. Then the boundary itself is not part of the answer, so Desmos draws it dashed. Non-strict means "or equal to": <= or >=. Then the boundary counts, and Desmos draws it solid. When you type <= in Desmos, it turns into the symbol for less than or equal to.
- A system of inequalities is two or more inequalities that must all be true at once. Each one shades a region; the solutions are the points in every region at the same time, the overlap.
- With answer choices, type each choice as a point, like (2,0). Points clearly inside or outside the overlap are decided by eye. A point that lands on a boundary line needs a quick check by hand: on a dashed line it fails, on a solid line it passes that inequality.
- The answer must pass every inequality. Passing one is not enough.

## Worked examples
### Worked example 1 (easy)
On screen:
Which of the following points (x, y) is a solution to the inequality y < -x + 5?
A) (2, 3)
B) (1, 2)
C) (4, 3)
D) (0, 6)

Steps:
1. Type y<-x+5. Desmos draws a dashed line through (0, 5) and (5, 0) and shades below it.
2. Type the four points. B sits in the shading; C and D sit above the line.
3. A lands right on the dashed line, so check it by hand: is 3 < -2 + 5 = 3? No, 3 is not less than 3.
4. Check B by hand: 2 < -1 + 5 = 4. True.

Answer: B) (1, 2).

Why the wrong choices are wrong:
- A) (2, 3): it is on the boundary, and the boundary is dashed, so 3 < 3 is false.
- C) (4, 3): 3 < -4 + 5 = 1 is false; the point is above the line.
- D) (0, 6): 6 < 5 is false; the point is above the line.

### Worked example 2 (test level)
On screen:
y >= 2x - 4
x + y < 5
Which of the following points (x, y) is a solution to the system of inequalities above?
A) (3, 2)
B) (4, 1)
C) (0, 6)
D) (2, 0)

Steps:
1. Line 1: y>=2x-4. Solid line through (0, -4) and (2, 0), shaded above (to the left).
2. Line 2: x+y<5. Dashed line through (0, 5) and (5, 0), shaded below.
3. The overlap is the wedge to the left of the solid line and below the dashed line; the two boundaries meet at (3, 2).
4. Type the four points. C is in the first shading only. B is in the second shading only. A sits exactly where the two boundaries meet. D sits on the solid line.
5. Check the boundary points by hand. A: 2 >= 2(3) - 4 = 2 is true, but 3 + 2 = 5 < 5 is false. D: 0 >= 2(2) - 4 = 0 is true, and 2 + 0 = 2 < 5 is true.

Answer: D) (2, 0).

Why the wrong choices are wrong:
- A) (3, 2): it passes the first inequality on its solid line, but it is also on the dashed line, so x + y < 5 fails (5 is not less than 5).
- B) (4, 1): 1 >= 2(4) - 4 = 4 is false, and 4 + 1 = 5 < 5 is false too. It fails both.
- C) (0, 6): 6 >= -4 is true, so it passes the first inequality, but 0 + 6 = 6 < 5 is false. Checking only the first inequality picks this one.

## Traps to call out
- `partial_check` at 0:00 and 2:15: choice C in worked example 2 passes the first inequality and fails the second. Choice A passes the first one too, on its solid line, and fails the dashed one.
- Treating a dashed boundary as part of the answer, in words (no code), at 1:10: choice A in worked example 1 is on the dashed line and is not a solution.

## Visuals
- Blueprint grid background; Desmos screens shown full frame.
- 0:00 Question card for worked example 2. Ace plugs (0, 6) into the first inequality, sees "true", and taps choice C confidently.
- 0:20 Desmos: y<-x+5 with its dashed line and shading. Window x from -2 to 7, y from -2 to 7. Callout on the line: "boundary: equal", on the shading: "true side".
- 0:45 Two small side by side panels: "y < -x + 5" (dashed) and "y <= -x + 5" (solid). Callout: "Dashed: the line doesn't count. Solid: it does."
- 1:10 Worked example 1. Points A to D appear as labeled dots. A blinks on the dashed line with the check "3 < 3? No."
- 2:00 Two shadings in different colors; the overlap glows. Callout: "Answer = overlap of all."
- 2:15 Worked example 2 in Desmos. Window x from -3 to 6, y from -5 to 7. C lights up in the first color only, B in the second color only, A at the corner where the lines meet, D on the solid line. Ace looks at C, sees it sits outside the second shading, and moves his hand to D.
- 3:30 Recap card: "Dashed: line doesn't count. Solid: it counts. Pass every inequality." Ace gives one small nod (the only celebration). Then the practice prompt card.

## Desmos segment
1. Line 1: type `y>=2x-4`. The >= turns into the greater than or equal to symbol. Students see a solid line and shading on its upper left side.
2. Line 2: type `x+y<5`. Students see a dashed line and shading below it, in a second color.
3. Lines 3 to 6: type `(3,2)`, `(4,1)`, `(0,6)`, `(2,0)`. Four dots appear. Only (2, 0) sits where both shadings meet, on the solid edge.
4. Click (3, 2): it is the corner where the two boundary lines cross, so check it by hand.

## Practice prompt
y <= x + 1
y > -x + 3
Which of the following points (x, y) is a solution to the system of inequalities above?
A) (2, 3)
B) (1, 2)
C) (0, 4)
D) (3, 0)

Answer: A) (2, 3). In Desmos, the first boundary is solid and the second is dashed; (2, 3) is on the solid line and above the dashed one. By hand: 3 <= 2 + 1 = 3 is true, and 3 > -2 + 3 = 1 is true. B) 2 <= 2 is true, but 2 > -1 + 3 = 2 is false (on the dashed line). C) 4 <= 0 + 1 = 1 is false, even though 4 > 3 is true. D) 0 <= 4 is true, but 0 > -3 + 3 = 0 is false (on the dashed line).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
