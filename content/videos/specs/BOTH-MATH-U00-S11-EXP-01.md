---
video_id: BOTH-MATH-U00-S11-EXP-01
title: When doing it by hand is faster
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S11]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can spot the questions where a line or two of algebra beats Desmos (an expression to find, letters in the answer choices, short linear equations) and solve them by hand without falling for the value of the letter.

## Concepts
Desmos is a tool, not a rule: use it when typing beats thinking.
The two-line test: if the problem finishes in about two lines of algebra, write it by hand.
When the question asks for an expression like 3x + 2, look for a way to get the expression directly instead of solving for x.
When the answer choices contain letters, solve for one letter in terms of the others by hand; Desmos can't give a number.
Use Desmos for curves, systems, counting solutions and checking answer choices.

## Prerequisites
BOTH-MATH-U00-S02 (video BOTH-MATH-U00-S02-EXP-01). Solving linear equations (BOTH-MATH-U01-S01).

## Outline
- 0:00 Hook: worked example 1 on screen; Ace opens Desmos and starts zooming while two lines of algebra finish the problem beside him
- 0:20 The two-line test and the by-hand signals
- 0:45 Worked example 1 (easy): find an expression, not x
- 1:40 Letters in the choices: Desmos has nothing to show
- 2:00 Worked example 2 (test level): solve for one letter in terms of another
- 3:15 Recap: when to graph, when to write; practice prompt

## Script notes
- Desmos is built into Bluebook for the whole SAT Math section, and the ACT has it built in for online testers; paper ACT testers bring a permitted calculator. Either way, it is a choice, not a requirement.
- The two-line test: before opening Desmos, glance at the problem. If one or two lines of algebra finish it, writing is faster than typing, zooming and clicking.
- Expression questions: "what is the value of 3x + 2?" asks for the expression, not x. Here 3x = 18 appears after one step, and 3x + 2 is one more step. Solving all the way to x = 6 is a detour, and 6 sits in the choices.
- Letters in the choices: when every choice is an expression like m = (7n + 4)/2, the answer is a rearrangement, not a number. Desmos graphs it but can't hand you the formula. Treat the other letter as a number and use the usual equation steps.
- Use Desmos when the problem has curves, systems, counting solutions or choices you can graph against the original. That is where typing beats thinking.

## Worked examples
### Worked example 1 (easy)
On screen:
If 3x - 7 = 11, what is the value of 3x + 2?
A) 6
B) 18
C) 20
D) 13

Steps:
1. Add 7 to both sides: 3x = 18.
2. Add 2: 3x + 2 = 20.
3. Check with x = 6: 3(6) - 7 = 11, and 3(6) + 2 = 20.

Answer: C) 20.

Why the wrong choices are wrong:
- A) 6: this is x, not 3x + 2.
- B) 18: this is 3x; it stops one step early.
- D) 13: adds 2 to the 11 on the right side of the given equation, skipping the +7.

### Worked example 2 (test level)
On screen:
2(m - n) = 5n + 4
The equation above relates the numbers m and n. Which of the following expresses m in terms of n?
A) m = (7n + 4)/2
B) m = (3n + 4)/2
C) m = 7n + 4
D) m = 7n + 2

Steps:
1. Distribute: 2m - 2n = 5n + 4.
2. Add 2n to both sides: 2m = 7n + 4.
3. Divide both whole sides by 2: m = (7n + 4)/2.
4. Check with n = 2: the original gives 2(m - 2) = 14, so m = 9; choice A gives (14 + 4)/2 = 9.

Answer: A) m = (7n + 4)/2.

Why the wrong choices are wrong:
- B) subtracts 2n instead of adding it: 5n - 2n = 3n.
- C) stops at 2m = 7n + 4 and never divides by 2.
- D) divides only the 4 by 2, not the 7n.

## Traps to call out
- `wrong_quantity` at 0:45: choice A in worked example 1 is the value of x, not 3x + 2.
- `partial_step` at 0:45 and 2:00: choice B in worked example 1 stops at 3x, and choice C in worked example 2 stops at 2m. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `partial_division` at 2:00: choice D in worked example 2 divides only part of the right side by 2. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- Blueprint grid background; a split screen for the hook.
- 0:00 Left half: Ace at a Desmos screen typing y=3x-7 and y=11, zooming out to find the crossing. Right half: a pencil writes "3x = 18" and "3x + 2 = 20" and is already done. Ace notices, looks at his zoomed screen, and closes the calculator.
- 0:20 Card: "Two-line test" with three by-hand signals: "Expression asked for", "Letters in the choices", "Short linear equation". Below it, "Desmos: curves, systems, counting solutions, checking choices."
- 0:45 Worked example 1. Two lines of algebra appear; the moment "3x = 18" shows, an arrow jumps straight to "+ 2 = 20". Choice A gets a tag "that's x".
- 1:40 Desmos graphing 2(m - n) = 5n + 4 typed with x and y: a single slanted line with no point to click. Callout: "No number to read. Rearrange by hand."
- 2:00 Worked example 2. The three steps appear with the move written in the margin ("distribute", "add 2n", "divide both whole sides by 2"). A divide-by-2 bar stretches under the whole of 7n + 4.
- 3:15 Recap card: "Two lines? Write it. Expression? Go straight to it. Letters? Rearrange." Ace gives one small nod (the only celebration). Then the practice prompt card.

## Desmos segment
- For contrast only, at 1:40: type `2(y-x)=5x+4` (y standing for m, x for n). Students see a straight line, every point of which fits the equation; Desmos has no single answer to show, which is why the choices with letters are faster by hand.

## Practice prompt
If 4x + 12 = 28, what is the value of x + 3?
A) 4
B) 16
C) 10
D) 7

Answer: D) 7. 4x + 12 = 4(x + 3), so 4(x + 3) = 28 and x + 3 = 7, in one step. Check: x = 4, and 4 + 3 = 7. A) 4 is x. B) 16 is 4x. C) 10 forgets to subtract the 12: 4x = 28 gives x = 7, and 7 + 3 = 10.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
