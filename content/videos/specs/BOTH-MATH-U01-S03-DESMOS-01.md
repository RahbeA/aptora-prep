---
video_id: BOTH-MATH-U01-S03-DESMOS-01
title: Solving linear and compound inequalities, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S03, BOTH-MATH-U00-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can type a one-variable inequality straight into Desmos, read the shaded region and its dashed or solid boundary, and use it to answer questions such as "greatest integer solution."

## Concepts
Typed with only x, an inequality shades a vertical strip of the plane: every x in the shaded part is a solution.
The boundary is a vertical line at the endpoint: dashed for < or > (endpoint not included), solid for <= or >= (endpoint included).
Graphing each side as y = (side) shows the same answer: the solution is where one line is above the other.
Desmos does the sign flip for you, so it is a strong check on a hand solve.

## Prerequisites
BOTH-MATH-U00-S07 (video BOTH-MATH-U00-S07-DESMOS-01). BOTH-MATH-U01-S03 (video BOTH-MATH-U01-S03-EXP-01).

## Outline
- 0:00 Hook: the question on screen; Ace solves by hand, forgets to flip, and reaches for -4
- 0:15 Idea: Desmos shades every x that makes the inequality true
- 0:30 Keystrokes: type the whole inequality on line 1
- 0:55 Read it: shading to the left of a dashed vertical line at x = -5
- 1:15 Second view: graph each side as a line; the left side is above the right side when x < -5
- 1:45 Greatest integer: -5 is excluded (dashed), so the answer is -6
- 2:05 By-hand check, with the flip, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- When an inequality has only x in it, Desmos shades all the points whose x-value makes it true. That is a vertical band: the solution set drawn across the whole screen.
- The edge of the band is the boundary value. A dashed edge means the inequality is strict (< or >), so the boundary itself is not a solution. A solid edge means <= or >=, so it is.
- Here the band is to the left of a dashed line at x = -5: the solution is x < -5.
- "Greatest integer" means the largest whole number in the solution set. -5 is not included because the boundary is dashed, so the largest integer is -6.
- Second view, for questions that mix ideas: graph y = 4(x - 1) - 9 and y = 7x + 2. They cross at (-5, -33). To the left of x = -5, the first line is above the second, which is exactly where the left side is greater.
- By hand you must flip the sign when dividing by -3. Desmos never forgets, so use it to check.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld or solve by hand.

## Worked examples
### Worked example 1 (test level)
On screen:
4(x - 1) - 9 > 7x + 2
What is the greatest integer value of x that satisfies the inequality above?
A) -6
B) -5
C) -4
D) 5

Steps in Desmos:
1. Line 1: type the inequality exactly as written. Desmos shades the region to the left of a dashed vertical line at x = -5.
2. The solution set is x < -5. The dashed boundary means -5 is not included.
3. The greatest integer to the left of -5 is -6.
4. Optional second view: line 2 y = 4(x - 1) - 9 and line 3 y = 7x + 2 cross at (-5, -33); line 2 is above line 3 for x < -5.

Answer: A) -6.

By-hand check: distribute: 4x - 4 - 9 > 7x + 2, so 4x - 13 > 7x + 2. Subtract 7x: -3x - 13 > 2. Add 13: -3x > 15. Divide by -3 and flip: x < -5. Check x = -6: 4(-7) - 9 = -37 and 7(-6) + 2 = -40; -37 > -40 is true. Check x = -5: both sides are -33, and -33 > -33 is false.

Why the wrong choices are wrong:
- B) -5: the boundary value. It makes both sides equal, and the inequality is strict, so it is not a solution.
- C) -4: comes from forgetting the flip (x > -5) and taking the integer just past -5. Check: 4(-5) - 9 = -29 and 7(-4) + 2 = -26; -29 > -26 is false.
- D) 5: loses the negative and the flip together. Check: 4(4) - 9 = 7 and 7(5) + 2 = 37; 7 > 37 is false.

## Traps to call out
- `inequality_flip` at 0:00 and 2:05: Ace divides by -3 without flipping, gets x > -5, and picks -4 (choice C).
- `partial_check` at 1:45: picking the boundary -5 without checking that the strict sign leaves it out (choice B).
- `sign_error` at 2:05: losing the negative on the 5 (choice D).

## Visuals
- 0:00 Question card. Ace solves on a whiteboard, writes x > -5 without flipping, and reaches for C.
- 0:30 Desmos screen, window x from -10 to 5, y from -50 to 20. Line 1 typed; a shaded band fills everything left of a dashed vertical line at x = -5.
- 0:55 Zoom bubble on the boundary: "dashed = -5 not included". Integer ticks at -8, -7, -6 lit inside the band; -6 labeled "greatest".
- 1:15 Lines 2 and 3 added: y = 4(x - 1) - 9 in blue (slope 4), y = 7x + 2 in green (slope 7). Gray dot at (-5, -33). The blue line is above the green one on the left side of the dot; that stretch is highlighted. Ace looks from the shaded band to his whiteboard and adds the missing flip.
- 2:05 By-hand panel: four lines of algebra, the divide-by-negative step in orange with a flip arrow. Check table for x = -6 and x = -5.
- 2:35 Recap card: "Type the inequality. Shaded = solutions. Dashed edge = not included."

## Desmos segment
1. Line 1 type: `4(x-1)-9>7x+2`. Students see the plane shaded to the left of a dashed vertical line at x = -5.
2. Read the boundary: click the dashed line or look at the x-axis tick; it sits at x = -5. The shading is on the left, so x < -5.
3. Line 2 type: `y=4(x-1)-9`. Line 3 type: `y=7x+2`. Students see two lines crossing.
4. Click either line, then the gray dot at the crossing: it reads (-5, -33).
5. Left of x = -5 the blue line (line 2) is higher than the green line (line 3), which matches the shaded band.
6. Answer: the greatest integer less than -5 is -6.

## Practice prompt
How many integer values of x satisfy 3 <= (x + 7)/2 < 6?
A) 3
B) 5
C) 6
D) 7

Answer: C) 6. Multiply all three parts by 2: 6 <= x + 7 < 12. Subtract 7 from all three parts: -1 <= x < 5. The integers are -1, 0, 1, 2, 3, 4, so there are 6. In Desmos, graph y = (x + 7)/2 with y = 3 and y = 6: the slanted line is between the two horizontal lines for x from -1 (where it touches y = 3, included because of <=) up to 5 (where it reaches y = 6, not included because of <). A forgets to multiply by 2 (3 <= x + 7 < 6 gives -4, -3, -2). B leaves out -1. D includes 5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
