---
video_id: BOTH-MATH-U03-S01-DESMOS-01
title: Solving a system of two linear equations, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S01, BOTH-MATH-U00-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a decimal-heavy system of two linear equations in Desmos by typing both equations as printed, reading the intersection, and then computing the quantity the question asks for.

## Concepts
The solution of a system of two linear equations is the point where their lines cross.
Desmos graphs equations in standard form, such as 1.2x + 0.5y = 7.9, exactly as printed.
Click a line to show gray dots; the dot where the lines meet is the intersection, and clicking it shows its coordinates.
A sign typed wrong moves a whole line, so compare each typed line with the printed one before reading the answer.
The last step is arithmetic on the coordinates: the question may ask for a combination such as 2x + y.

## Prerequisites
BOTH-MATH-U00-S03 (video BOTH-MATH-U00-S03-DESMOS-01). BOTH-MATH-U03-S01 (video BOTH-MATH-U03-S01-EXP-01).

## Outline
- 0:00 Hook: the question on screen, decimals everywhere; Ace looks at the decimals and slowly pushes his pencil away
- 0:15 Why Desmos fits: decimals make elimination slow
- 0:30 Keystrokes for both equations, typed as printed, including the negative 3.9
- 1:00 Set the window and click the crossing: (4.5, 5)
- 1:25 Answer the question asked: 2x + y = 14
- 1:45 By-hand check: multiply by 10, then eliminate; the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- Elimination works here, but every coefficient is a decimal, so each step is a chance for an arithmetic slip. Desmos does the solving; you do the reading.
- Type each equation the way it is printed. Desmos does not need y on its own side.
- The minus signs matter. The second equation has -1.5y on the left and -3.9 on the right. If you drop either negative, Desmos draws a different line and the crossing moves.
- Clicking either line shows gray dots at intercepts and at the intersection. The intersection is the dot that sits on both lines. Its label is (4.5, 5): x = 4.5 and y = 5.
- Then reread the stem. It asks for 2x + y, so compute 2(4.5) + 5 = 14.
- By hand, multiplying each equation by 10 turns the decimals into whole numbers, which is the fastest paper route.
- SAT: Desmos is built into Bluebook for the whole Math section. ACT: Desmos is built in for online testers; paper testers use an approved handheld, so keep the by-hand route.

## Worked examples
### Worked example 1 (test level)
On screen:
1.2x + 0.5y = 7.9
0.8x - 1.5y = -3.9
If (x, y) is the solution to the system of equations above, what is the value of 2x + y?
A) 4.5
B) 5
C) 9.5
D) 14

Steps in Desmos:
1. Line 1: 1.2x+0.5y=7.9.
2. Line 2: 0.8x-1.5y=-3.9.
3. Click either line, then click the gray dot where the lines cross. Label: (4.5, 5).
4. Compute what was asked: 2x + y = 2(4.5) + 5 = 9 + 5 = 14.

Answer: D) 14.

By-hand check: multiply each equation by 10: 12x + 5y = 79 and 8x - 15y = -39. Multiply the first by 3: 36x + 15y = 237. Add to the second: 44x = 198, so x = 4.5. Then 12(4.5) + 5y = 79 gives 54 + 5y = 79, so 5y = 25 and y = 5. Check the original second equation: 0.8(4.5) - 1.5(5) = 3.6 - 7.5 = -3.9. True.

Why the wrong choices are wrong:
- A) 4.5: the x-coordinate alone.
- B) 5: the y-coordinate alone.
- C) 9.5: x + y, not 2x + y.

## Traps to call out
- `wrong_quantity` at 1:25: stopping at a coordinate or at x + y (choices A, B and C) when the question asks for 2x + y.
- `sign_error` at 0:30: typing 3.9 instead of -3.9 moves line 2, so the crossing is no longer (4.5, 5).

## Visuals
- 0:00 Question card with "2x + y" highlighted. Ace stares at the decimals and nudges his pencil off the desk.
- 0:30 Desmos screen with a key-press ticker at the bottom. Line 1 in blue, line 2 in green. The two minus signs in line 2 flash as they are typed.
- 0:45 Side panel, three seconds: line 2 typed with +3.9 by mistake shown in red and dashed (a broken-line style), crossing somewhere else; a red cross stamps it, and it is deleted.
- 1:00 Window x from -2 to 10, y from -2 to 18. Line 1 falls steeply through (0, 15.8); line 2 rises gently through (0, 2.6). Gray dot at (4.5, 5) with its label open.
- 1:25 Callout under the label: "2(4.5) + 5 = 14". Ace points at the 5 in the label, then at the choice 14, and gives one thumbs up.
- 1:45 By-hand panel: the times-10 versions, the times-3 step, 44x = 198, x = 4.5, y = 5.
- 2:35 Recap card: "Type it as printed. Watch the negatives. Finish the arithmetic."

## Desmos segment
1. Line 1 type: `1.2x+0.5y=7.9`. A falling line appears through (0, 15.8).
2. Line 2 type: `0.8x-1.5y=-3.9`. A rising line appears through (0, 2.6).
3. Set the window to x from -2 to 10 and y from -2 to 18 (wrench icon, or zoom with the mouse).
4. Click either line. Gray dots appear; click the one where the lines cross. Its label reads (4.5, 5).
5. Optional: on line 3 type `2(4.5)+5`. Desmos shows = 14.
6. Read the answer from the stem: 2x + y = 14.

## Practice prompt
y = 0.5x + 3
4x - 3y = 1
If (x, y) is the solution to the system above, what is the value of xy?

Answer: 20. In Desmos, graph both equations; they cross at (4, 5), so xy = 4 times 5 = 20. By hand: substitute y = 0.5x + 3 into 4x - 3y = 1: 4x - 1.5x - 9 = 1, so 2.5x = 10 and x = 4. Then y = 0.5(4) + 3 = 5. Check: 4(4) - 3(5) = 16 - 15 = 1.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
