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
An inequality with only x, like x < 3, has a vertical boundary and shades left or right.
A solution to a system must make every inequality true, so it sits where all the shadings overlap.
A point that sits on a boundary is hard to judge by eye, so plug it in by hand.

## Prerequisites
BOTH-MATH-U00-S01 (typing in Desmos, video BOTH-MATH-U00-S01-EXP-01). Graphing lines in slope-intercept form.

## Outline
- 0:00 Hook: worked example 2 on screen; Ace checks only the first inequality for choice B and grabs it
- 0:20 One inequality is a region: boundary plus shading
- 0:45 Dashed or solid: what the sign tells you about points on the line
- 1:10 Worked example 1 (easy): one inequality, four points
- 2:00 Systems: the overlap is the answer; a vertical boundary for an x only inequality
- 2:15 Worked example 2 (test level): a slanted line and a vertical line, one point in the overlap
- 3:30 Recap and practice prompt

## Script notes
- An inequality like y < -3x + 10 is a statement that is true for some points and false for others. Graphing it shows every point that makes it true.
- The boundary line is the graph of the matching equation, here y = -3x + 10. Points on one side make the inequality true; points on the other side make it false. Desmos shades the true side for you.
- Strict means the two sides can't be equal: < or >. Then the boundary itself is not part of the answer, so Desmos draws it dashed. Non-strict means "or equal to": <= or >=. Then the boundary counts, and Desmos draws it solid. When you type <= in Desmos, it turns into the symbol for less than or equal to.
- An inequality can have just one letter. x < 3 means every point whose x-coordinate is less than 3, whatever its y. Its boundary is the vertical line x = 3, and the shading is everything to its left.
- A system of inequalities is two or more inequalities that must all be true at once. Each one shades a region; the solutions are the points in every region at the same time, the overlap.
- With answer choices, type each choice as a point, like (2,0). Points clearly inside or outside the overlap are decided by eye. A point that lands on a boundary line needs a quick check by hand: on a dashed line it fails, on a solid line it passes that inequality.
- The answer must pass every inequality. Passing one is not enough.

## Worked examples
### Worked example 1 (easy)
On screen:
Which of the following points (x, y) is a solution to the inequality y < -3x + 10?
A) (3, 1)
B) (1, 5)
C) (4, 0)
D) (0, 11)

Steps:
1. Type y<-3x+10. Desmos draws a dashed line through (0, 10) and (3, 1) and shades below it.
2. Type the four points. B sits in the shading; C and D sit above the line.
3. A lands right on the dashed line, so check it by hand: is 1 < -3(3) + 10 = 1? No, 1 is not less than 1.
4. Check B by hand: 5 < -3(1) + 10 = 7. True.

Answer: B) (1, 5).

Why the wrong choices are wrong:
- A) (3, 1): it is on the boundary, and the boundary is dashed, so 1 < 1 is false.
- C) (4, 0): 0 < -3(4) + 10 = -2 is false; the point is above the line.
- D) (0, 11): 11 < 10 is false; the point is above the line.

### Worked example 2 (test level)
On screen:
y >= 2x - 4
x < 3
Which point (x, y) makes both inequalities above true?
A) (3, 2)
B) (4, 5)
C) (0, -5)
D) (2, 0)

Steps:
1. Line 1: y>=2x-4. Solid line through (0, -4) and (2, 0), shaded above it (to its upper left).
2. Line 2: x<3. Dashed vertical line through x = 3, shaded to its left.
3. The overlap is above the solid line and left of the dashed line; the two boundaries meet at (3, 2).
4. Type the four points. B sits in the first shading only, to the right of x = 3. C sits in the second shading only, below the solid line. A sits exactly where the two boundaries meet. D sits on the solid line, inside the second shading.
5. Check the boundary points and B by hand. A: 2 >= 2(3) - 4 = 2 is true, but 3 < 3 is false. B: 5 >= 2(4) - 4 = 4 is true, but 4 < 3 is false. D: 0 >= 2(2) - 4 = 0 is true, and 2 < 3 is true.

Answer: D) (2, 0).

Why the wrong choices are wrong:
- A) (3, 2): it passes the first inequality on its solid line, but it is also on the dashed line x = 3, so x < 3 fails (3 is not less than 3).
- B) (4, 5): 5 >= 4 is true, so it passes the first inequality, but 4 < 3 is false. Checking only the first inequality picks this one.
- C) (0, -5): 0 < 3 is true, but -5 >= 2(0) - 4 = -4 is false. It passes only the second inequality.

## Traps to call out
- `partial_check` at 0:00 and 2:15: choice B in worked example 2 passes the first inequality and fails the second; choice C passes only the second. Choice A passes the first one too, on its solid line, and fails the dashed one.
- Treating a dashed boundary as part of the answer, in words (no code), at 1:10: choice A in worked example 1 is on the dashed line and is not a solution.

## Visuals
- Blueprint grid background; Desmos screens shown full frame.
- 0:00 Question card for worked example 2. Ace plugs (4, 5) into the first inequality, sees "true", and taps choice B confidently.
- 0:20 Desmos: y<-3x+10 with its dashed line and shading. Window x from -2 to 6, y from -3 to 12. Callout on the line: "boundary: equal", on the shading: "true side".
- 0:45 Two small side by side panels: "y < -3x + 10" (dashed) and the same inequality with <= (solid). Callout: "Dashed: the line doesn't count. Solid: it does."
- 1:10 Worked example 1. Points A to D appear as labeled dots. A blinks on the dashed line with the check "1 < 1? No."
- 2:00 Two shadings in different colors; the overlap glows. A small inset shows x < 3 alone: a dashed vertical line with everything to its left shaded. Callout: "Answer = overlap of all."
- 2:15 Worked example 2 in Desmos. Window x from -2 to 6, y from -6 to 7. B lights up in the first color only, to the right of the dashed line. C lights up in the second color only, below the solid line. A sits at the corner where the boundaries meet, D on the solid line inside the overlap. Ace looks at B, sees it sits right of the dashed line, and moves his hand to D.
- 3:30 Recap card: "Dashed: line doesn't count. Solid: it counts. Pass every inequality." Ace gives one small nod (the only celebration). Then the practice prompt card.

## Desmos segment
1. Line 1: type `y>=2x-4`. The >= turns into the greater than or equal to symbol. Students see a solid line and shading on its upper left side.
2. Line 2: type `x<3`. Students see a dashed vertical line at x = 3 with everything to its left shaded, in a second color.
3. Lines 3 to 6: type `(3,2)`, `(4,5)`, `(0,-5)`, `(2,0)`. Four dots appear. Only (2, 0) sits where both shadings meet, on the solid edge.
4. Click (3, 2): it is the corner where the two boundary lines meet, so check it by hand.

## Practice prompt
y > |x| - 1
y <= 2
Which point (x, y) makes both inequalities above true?
A) (0, -1)
B) (1, 3)
C) (2, 2)
D) (3, 1)

Answer: C) (2, 2). In Desmos (type abs( or the | key), the first boundary is a dashed V with its tip at (0, -1), shaded above; the second is a solid horizontal line at y = 2, shaded below. (2, 2) sits on the solid line, above the V. By hand: 2 > |2| - 1 = 1 is true, and 2 <= 2 is true. A) -1 > |0| - 1 = -1 is false: the point is the tip of the dashed V. B) 3 > 0 is true, but 3 <= 2 is false. D) 1 > |3| - 1 = 2 is false.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
