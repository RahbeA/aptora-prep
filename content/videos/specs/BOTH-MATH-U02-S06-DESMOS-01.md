---
video_id: BOTH-MATH-U02-S06-DESMOS-01
title: Graphing linear inequalities, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S06, BOTH-MATH-U00-S07]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can graph a system of two linear inequalities in Desmos, add a vertical line for a fixed x-value, and read which y-values (including or excluding the boundaries) are in the solution region.

## Concepts
- Desmos shades the solution region of each inequality; the overlap of the two shadings is the solution set of the system.
- Desmos draws a dashed boundary for < and >, and a solid one for <= and >=.
- Typing x=4 draws a vertical line; the part of it inside the overlap shows every allowed y-value when x = 4.
- A point on a dashed boundary is not a solution; a point on a solid boundary is.
- Confirm by hand: substitute x = 4 into each inequality.

## Prerequisites
BOTH-MATH-U00-S07-DESMOS-01 (inequalities and shading in Desmos) and BOTH-MATH-U02-S06-EXP-01.

## Outline
- 0:00 Hook: the question on screen; Ace picks C because 3 "is on the edge"
- 0:15 Keystrokes: the two inequalities
- 0:40 Read the boundaries: dashed for <, solid for >=
- 1:00 Add x=4 and the four candidate points
- 1:30 Read the answer: the segment from (4, 1) up to (4, 3); 1 is in, 3 is out
- 1:55 By-hand confirmation and why each wrong choice fails
- 2:30 On the ACT / On the SAT
- 2:40 Recap and practice prompt

## Script notes
- A system of inequalities asks for points that make both inequalities true at the same time. In Desmos that is where the two shaded regions overlap (the darker area).
- Desmos turns >= into the "greater than or equal to" symbol as you type and draws that boundary solid. For < it draws a dashed boundary. Solid means the line is included; dashed means it is not.
- The question fixes x = 4, so draw the vertical line x = 4. Every point on it inside the overlap is a solution.
- At x = 4, the solid line y = 2x - 7 is at y = 1, and the dashed line y = -x/2 + 5 is at y = 3. So the allowed y-values run from 1 (included) up to 3 (not included): 1 <= b < 3.
- Of the choices, only 1 is in that range. 3 is on the dashed edge, so it is out: this is Ace's mistake.
- By hand: y < -4/2 + 5 = 3 and y >= 2(4) - 7 = 1.
- On the SAT: Desmos is in Bluebook for the whole Math section. On the ACT: Desmos is built in for online testers; paper testers use their own permitted calculator or the by-hand check.

## Worked examples
### Worked example 1 (test level)
On screen:
y < -(1/2)x + 5
y >= 2x - 7
The point (4, b) is a solution to the system of inequalities above. Which of the following could be the value of b?
A) 0
B) 1
C) 3
D) 4

- In Desmos: line 1 y<-x/2+5, line 2 y>=2x-7, line 3 x=4, lines 4 to 7 the points (4,0), (4,1), (4,3), (4,4).
- The overlap meets x = 4 from (4, 1) (on the solid line, included) up to (4, 3) (on the dashed line, not included).
- (4, 1) is on the solid boundary of the overlap. (4, 0) is below the solid line. (4, 3) is on the dashed line. (4, 4) is above the dashed line.
- By hand for b = 1: 1 < -2 + 5 = 3 is true; 1 >= 8 - 7 = 1 is true.
- Answer: B) 1.

Why the wrong choices are wrong:
- A) 0: 0 < 3 is true, but 0 >= 1 is false. Below the solid line.
- C) 3: 3 >= 1 is true, but 3 < 3 is false. On the dashed boundary, which is not included.
- D) 4: 4 >= 1 is true, but 4 < 3 is false. Above the dashed line.

## Traps to call out
- `partial_check` at 0:00 and 1:55: choices A, C and D each pass one inequality and fail the other; Ace treats 3 as included without checking the strict sign.
- `wrong_inequality` at 0:40: reading < as "less than or equal to" would wrongly include b = 3.

## Visuals
- 0:00 Blueprint grid. Question card with choices A to D. Ace traces the top edge with his finger, stops at 3, and taps C.
- 0:15 Desmos screen, window x from -2 to 8, y from -4 to 8. Line 1 typed: a dashed line falling left to right, region below shaded. Line 2 typed: a solid line rising, region above shaded. The overlap is darker.
- 0:40 Callouts on the boundaries: "dashed: < (not included)" and "solid: >= (included)".
- 1:00 The vertical line x = 4 appears; four points stacked on it at y = 0, 1, 3 and 4, labeled A to D.
- 1:30 Zoom on x = 4: the segment from (4, 1) to (4, 3) glows inside the darker overlap. (4, 1) is a filled green dot on the solid line; (4, 3) sits on the dashed line with a red "not included" tag. Ace looks at the dashes up close and steps back from C.
- 1:55 By-hand panel: "y < 3" and "y >= 1" side by side, with check and cross marks for each choice.
- 2:30 Two-column card: "On the SAT: Desmos in Bluebook" | "On the ACT: Desmos online; paper uses a handheld".
- 2:40 Recap: "Graph both, add x = 4, read the segment. Dashed edge out, solid edge in." Then the practice prompt card.

## Desmos segment
1. Line 1 type: `y<-x/2+5`. A dashed line through (0, 5) falling to the right appears, with the region below it shaded.
2. Line 2 type: `y>=2x-7`. Desmos shows the "greater than or equal to" symbol. A solid line through (0, -7) rising to the right appears, with the region above it shaded. The overlap is darker.
3. Line 3 type: `x=4`. A vertical line appears.
4. Lines 4 to 7 type: `(4,0)`, `(4,1)`, `(4,3)`, `(4,4)`. Four points appear on the vertical line.
5. Read: (4, 1) sits on the solid line at the bottom edge of the overlap; (4, 3) sits on the dashed line at the top edge; (4, 0) and (4, 4) are outside the darker region.
6. Optional: click where the two boundary lines cross; Desmos shows (4.8, 2.6), the corner of the region.

## Practice prompt
y <= 3x - 4
x + 2y < 10
The point (a, 2) is a solution to the system of inequalities above. Which of the following could be the value of a?
A) 1
B) 2
C) 6
D) 7

Answer: B) 2. With y = 2: 2 <= 3a - 4 gives a >= 2, and a + 4 < 10 gives a < 6. So 2 <= a < 6. In Desmos, the horizontal line y=2 crosses the overlap from (2, 2) on the solid line (included) to (6, 2) on the dashed line (not included). A fails the first inequality (2 <= -1 is false). C is on the dashed boundary (6 + 4 = 10 is not less than 10). D fails the second inequality (11 < 10 is false).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
