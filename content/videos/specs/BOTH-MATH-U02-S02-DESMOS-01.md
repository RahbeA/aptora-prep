---
video_id: BOTH-MATH-U02-S02-DESMOS-01
title: Graphing lines, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S02, BOTH-MATH-U00-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can type a line in standard form straight into Desmos, read its exact intercepts from the gray points, and use them to answer intercept and slope questions.

## Concepts
- Desmos graphs Ax + By = C as typed; there is no need to solve for y first.
- Clicking a line shows gray points at its intercepts; clicking a gray point shows its exact coordinates.
- The x-intercept has y = 0; the y-intercept has x = 0.
- Rise over run between the two intercepts gives the slope.
- Read what the question asks for (here a sum), not just the first number on screen.

## Prerequisites
BOTH-MATH-U00-S01-DESMOS-01 (typing equations correctly) and BOTH-MATH-U02-S02-EXP-01.

## Outline
- 0:00 Hook: the question on screen; Ace starts solving for y on paper and gets tangled in fractions.
- 0:15 Type the equation as given, in standard form.
- 0:35 Click the line: the gray intercept points and their coordinates.
- 1:05 Read a = 6 and b = -4.5, then add: 1.5.
- 1:35 Bonus: slope from the two intercepts, 4.5 / 6 = 0.75.
- 1:55 By-hand check, and the usual wrong answers.
- 2:30 On the ACT / On the SAT.
- 2:40 Recap and practice prompt.

## Script notes
- Desmos understands an equation in x and y in any arrangement. Typing 3x - 4y = 18 draws the line immediately.
- When you click (or tap) a graphed line, Desmos marks its points of interest with gray dots. For a line, those are the intercepts. Clicking a gray dot shows its coordinates, and they are exact for a line like this.
- The x-intercept here is (6, 0), so a = 6. The y-intercept is (0, -4.5), so b = -4.5. The question wants a + b = 6 + (-4.5) = 1.5.
- Slope bonus: from (0, -4.5) up to (6, 0) is a rise of 4.5 over a run of 6, which is 0.75, or 3/4. By hand, -4y = -3x + 18 gives y = (3/4)x - 4.5.
- By hand: set y = 0: 3x = 18, x = 6. Set x = 0: -4y = 18, y = -4.5. Sum 1.5.
- Common wrong answers: 10.5 (a minus b instead of a plus b) and -1.5 (sign slips on both). The intercept 6 alone answers only part of the question.
- On the SAT: Desmos is in Bluebook for the whole Math section, and this question could be a student-produced response, where you enter 3/2 yourself. On the ACT: Desmos is built in for online testers; paper testers use their own permitted calculator or the by-hand method.

## Worked examples
### Worked example 1 (test level)
On screen: The graph of 3x - 4y = 18 in the xy-plane has an x-intercept at (a, 0) and a y-intercept at (0, b). What is the value of a + b?
- In Desmos, type 3x-4y=18 and click the line.
- Gray points: (6, 0) and (0, -4.5). So a = 6 and b = -4.5.
- a + b = 6 + (-4.5) = 1.5.
- Answer: 1.5 (also accepted as 3/2).
- By hand: y = 0 gives 3x = 18, x = 6. x = 0 gives -4y = 18, y = -4.5.
- Wrong answers to warn about: 10.5 subtracts instead of adds; 6 stops at the first intercept; -1.5 flips both signs.

## Traps to call out
- `partial_step` at 1:05: stopping at a = 6 instead of finishing the sum.
- `sign_error` at 1:55: the y-intercept is negative because -4y = 18 divides by a negative.
- `wrong_quantity` at 1:55: answering with one intercept, or with a - b, when the question asks for a + b.

## Visuals
- 0:00 Blueprint grid. Question card. Ace writes "-4y = -3x + 18" on a notepad, then a mess of fractions, and pulls at his collar.
- 0:15 Desmos screen, window x from -4 to 10, y from -8 to 4. The expression appears as typed.
- 0:35 The line appears. A click on it reveals two gray dots; labels "(6, 0)" and "(0, -4.5)" pop up.
- 1:05 Callout: "a = 6, b = -4.5, a + b = 1.5". Ace drops his notepad and points at the screen.
- 1:35 A right triangle between the intercepts: "rise 4.5", "run 6", "slope 0.75 = 3/4".
- 1:55 By-hand steps on the side; a small card listing the wrong answers 10.5, 6 and -1.5 with one-line reasons.
- 2:30 Two-column card: "On the SAT: Desmos in Bluebook; you may enter the answer yourself" | "On the ACT: Desmos online; paper uses a handheld".
- 2:40 Recap: "Type it as given. Click the line. Read exact points. Answer what is asked." Then the practice prompt card.

## Desmos segment
1. Line 1 type: `3x-4y=18`. Desmos draws a line rising left to right.
2. Click the line. Two gray points appear where it meets the axes.
3. Click the gray point on the x-axis: Desmos shows (6, 0). Click the gray point on the y-axis: Desmos shows (0, -4.5).
4. Optional check on line 2: type `6+(-4.5)`. Desmos shows = 1.5.
5. Optional slope check on line 3: type `y=0.75x-4.5`. It lies exactly on line 1.

## Practice prompt
The graph of 5x + 2y = 15 in the xy-plane has an x-intercept at (p, 0) and a y-intercept at (0, q). What is the value of q - p?

Answer: 4.5 (or 9/2). Type 5x+2y=15 and click the line: gray points at (3, 0) and (0, 7.5). So p = 3 and q = 7.5, and q - p = 4.5. By hand: y = 0 gives 5x = 15, x = 3; x = 0 gives 2y = 15, y = 7.5. Answering -4.5 computes p - q instead.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
