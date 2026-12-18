---
video_id: BOTH-MATH-U00-S11-DESMOS-01
title: Desmos keystrokes: When doing it by hand is faster
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S11]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can spot questions where algebra is faster or more reliable than graphing (short linear equations, "what is the value of 6x + 9y" structure questions, and solving for one letter in terms of others) and solve them by hand in a few lines.

## Concepts
Desmos is a tool, not a rule: use it when typing is faster than thinking, skip it when one or two algebra steps finish the job.
A short linear equation takes two steps by hand; graphing it means typing, then often zooming out to find the crossing.
A question that asks for the value of an expression like 6x + 9y, when x and y are not fixed, has no single crossing to click; spot the multiple instead.
"Solve for b in terms of a and c" has letters for answers, not a number Desmos can show.
Desmos shows decimals; when choices are fractions or radicals you must still match them, which can cost time.

## Prerequisites
BOTH-MATH-U00-S01 (video BOTH-MATH-U00-S01-DESMOS-01). Helpful: BOTH-MATH-U00-S09 (video BOTH-MATH-U00-S09-DESMOS-01).

## Outline
- 0:00 Hook: race on a split screen; Ace types into Desmos while a pencil solves (x + 6)/2 = x - 9
- 0:20 Worked example 1: pencil finishes in two lines, x = 24; Desmos needs a zoom out to find the crossing at x = 24
- 1:00 The quick test: "Can I finish this in two lines?" If yes, write it
- 1:15 Worked example 2: 2x + 3y = 7, find 6x + 9y; Desmos draws a line with endless points and no single answer; multiply by 3: 21
- 2:00 Other by-hand signals: letters in the answer choices, and exact fractions or radicals in the choices
- 2:35 Recap and practice prompt

## Script notes
- Desmos is great for curves, systems, counting solutions and checking choices. For a one-variable linear equation, two algebra steps are usually faster than typing two lines and hunting for a crossing that may be off screen.
- The two-line test: before opening Desmos, ask whether the problem finishes in about two lines of algebra. If yes, write it. If no, or if the problem has curves, graph it.
- Structure questions: "If 2x + 3y = 7, what is 6x + 9y?" The equation has infinitely many solutions (x, y), all on one line, so Desmos has no single point to give. But 6x + 9y is exactly 3 times 2x + 3y, so the answer is 3 times 7 = 21.
- Literal equations ask for one letter in terms of other letters. The answer choices contain letters, so there is no number for Desmos to compute. Undo the operations by hand.
- Desmos shows coordinates in decimals. If the choices are like 5/3 or 1 + sqrt(2), you would still have to convert or type each choice, so algebra can be faster.
- SAT: Desmos is in Bluebook for the whole Math section. ACT: built in for online testers; paper testers use an approved handheld. On both tests, a question solved by hand in 20 seconds saves time for questions where graphing really helps.

## Worked examples
### Worked example 1 (easy)
On screen:
What value of x satisfies the equation (x + 6)/2 = x - 9?
A) 12
B) 15
C) 24
D) 30

By hand:
1. Multiply both sides by 2: x + 6 = 2x - 18.
2. Subtract x and add 18: x = 24.

Desmos route (shown for comparison): y = (x + 6)/2 and y = x - 9 cross at (24, 15), which is off the default screen, so you have to zoom out before you can click it.

Answer: C) 24. Check: (24 + 6)/2 = 15 and 24 - 9 = 15.

Why the wrong choices are wrong:
- A) 12: moves the 6 across without changing its sign: -x = -18 + 6 gives x = 12.
- B) 15: multiplies only the x on the right by 2: x + 6 = 2x - 9 gives x = 15.
- D) 30: divides only the x by 2 on the left: x/2 + 6 = x - 9 gives x = 30.

### Worked example 2 (test level)
On screen:
If 2x + 3y = 7, what is the value of 6x + 9y?
A) 14
B) 21
C) 28
D) 63

By hand: 6x + 9y = 3(2x + 3y) = 3(7) = 21.

Desmos route (shown for comparison): typing 2x+3y=7 draws a whole line. Every point on it is a solution, so there is no single (x, y) to click. You could click one point, say (2, 1), and compute 6(2) + 9(1) = 21, but noticing the factor of 3 is faster.

Answer: B) 21.

Why the wrong choices are wrong:
- A) 14: multiplies 7 by 2, the coefficient of x, instead of by the common factor 3.
- C) 28: multiplies by 4.
- D) 63: multiplies 7 by 9, the coefficient of y, instead of by the common factor 3.

## Traps to call out
- `partial_division` at 0:20: choice D divides only the x by 2.
- `distribution_error` at 0:20: choice B multiplies only the x on the right by 2.
- `sign_error` at 0:20: choice A, the 6 moved across without changing its sign.
- `wrong_quantity` at 1:15: solving for x or y alone (the question asks for 6x + 9y).

## Visuals
- 0:00 Split screen race. Left: a pencil hand writes x + 6 = 2x - 18, then x = 24, with a small timer. Right: Ace types both sides into Desmos, sees two lines that do not meet on screen, and starts scrolling.
- 0:20 Desmos panel, default view, then zoomed out to x from -5 to 30, y from -10 to 25; gray dot at (24, 15). Pencil side already shows a check mark.
- 1:00 Card: "Two lines of algebra? Write it."
- 1:15 Desmos panel: 2x + 3y = 7 as one line, window x from -4 to 8, y from -4 to 6, with several points on it labeled (2, 1), (5, -1), (-1, 3). Each shows 6x + 9y = 21 in a small tag. Ace clicks one point after another, then stops and shrugs.
- 1:40 Algebra: 6x + 9y = 3(2x + 3y) with the 3 pulled out in a highlight, = 21.
- 2:00 Signal list card: "Two-line linear equation. 'What is the value of [expression]?' Letters in the choices. Exact fractions or radicals."
- Recap card: "Graph curves and systems. Write the short stuff."

## Desmos segment
Comparison only; the lesson's point is when not to graph.
1. Type `y=(x+6)/2` and `y=x-9`. In the default view the two lines do not meet on screen, because the crossing is far up and to the right. Zoom out until it appears; click it: (24, 15). The answer is the x-coordinate, 24.
2. Type `2x+3y=7`. One line appears. Type `(2,1)`, `(5,-1)` and `(-1,3)`: all three lie on the line, showing there is no single solution point. On a new line type `6(2)+9(1)`: shows 21.

## Practice prompt
If a = (3b - c)/2, which of the following expresses b in terms of a and c?
A) b = (2a - c)/3
B) b = (2a + c)/3
C) b = 2a/3 + c
D) b = (a + c)/6

Answer: B) b = (2a + c)/3. Multiply both sides by 2: 2a = 3b - c. Add c: 2a + c = 3b. Divide by 3: b = (2a + c)/3. Desmos cannot give a number here because the answer contains letters. A) subtracts c instead of adding it. C) divides only 2a by 3, not c. D) divides 2 and 3 into the wrong places (it treats the steps as dividing by 6).

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
