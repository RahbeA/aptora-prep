---
video_id: BOTH-MATH-U03-S03-WALK-01
title: Systems from word problems: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U03
skill_ids: [BOTH-MATH-U03-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can turn a "how many of each" word problem into a system of two equations, solve it, and answer the exact quantity the question asks for.

## Concepts
Name each unknown in words before writing any equation.
One equation counts things (how many in total); the other counts value (how much money in total).
Solve by substitution or elimination, then check both facts from the story.
Reread the question: it may ask for a difference or a total, not for one of the variables.

## Prerequisites
BOTH-MATH-U03-S01 (video BOTH-MATH-U03-S01-EXP-01). BOTH-MATH-U01-S04. Video BOTH-MATH-U03-S03-EXP-01.

## Outline
- 0:00 The question on screen; Ace solves, finds m = 16, and taps A
- 0:15 Step 1: name the variables in words
- 0:35 Step 2: the count equation and the money equation
- 1:05 Step 3: eliminate and solve for m, then c
- 1:40 Step 4: check both story facts
- 1:55 Step 5: reread the question and compute c - m
- 2:15 Why A, C and D are wrong; quick Desmos check
- 2:45 Recap and practice prompt

## Script notes
- A system of equations is two equations about the same unknowns that must both be true. Word problems with two unknowns usually give two facts, and each fact becomes one equation.
- Name the variables in words: c = number of cars, m = number of motorcycles. Writing the words stops you from mixing them up later.
- The count fact: 52 vehicles in all, so c + m = 52. The money fact: each car pays $18 and each motorcycle pays $7, so the cars bring in 18c dollars and the motorcycles 7m dollars: 18c + 7m = 760.
- Elimination means adding or subtracting equations so one variable disappears. Multiply the count equation by 18 so the c terms match: 18c + 18m = 936. Subtract the money equation: 11m = 176, so m = 16. Then c = 52 - 16 = 36.
- Check both facts: 36 + 16 = 52 and 18(36) + 7(16) = 648 + 112 = 760.
- The question asks how many more cars than motorcycles, which is a difference: 36 - 16 = 20. Solving the system is not the end; the last step is answering the question that was asked.
- Desmos is optional (built into Bluebook for the SAT and into the online ACT); paper ACT testers can check by hand.

## Worked examples
### Worked example 1 (test level)
On screen:
A ferry charges $18 for each car and $7 for each motorcycle. On one trip it carried 52 vehicles, all cars or motorcycles, and collected $760 in fares. How many more cars than motorcycles did the ferry carry on that trip?
A) 16
B) 20
C) 36
D) 52

Steps:
1. Let c = number of cars and m = number of motorcycles.
2. Count: c + m = 52. Money: 18c + 7m = 760.
3. Multiply the count equation by 18: 18c + 18m = 936.
4. Subtract the money equation from it: (18c + 18m) - (18c + 7m) = 936 - 760, so 11m = 176.
5. Divide by 11: m = 16. Then c = 52 - 16 = 36.
6. Check: 36 + 16 = 52, and 18(36) + 7(16) = 648 + 112 = 760. Both true.
7. The question asks for c - m: 36 - 16 = 20.

Answer: B) 20

Why the wrong choices are wrong:
- A) 16: the number of motorcycles. It is the first value the elimination produces, so it is tempting to stop there. This is Ace's pick.
- C) 36: the number of cars, not how many more cars than motorcycles.
- D) 52: the total number of vehicles, a number given in the problem.

## Traps to call out
- `partial_step` at 0:00 and 1:55: stopping at m = 16 (or c = 36) instead of finishing with c - m.
- `sign_error` at 1:05: subtracting the equations in a hurry and writing -11m = 176 gives a negative count, which no story allows; that is the signal to recheck.

## Visuals
- 0:00 Question card with the four choices and a small ferry icon carrying car and motorcycle icons. Ace does the elimination on a whiteboard, circles "m = 16", and taps A.
- 0:15 Two labeled boxes: "c = number of cars", "m = number of motorcycles".
- 0:35 The story sentence with "52 vehicles" highlighted in blue and "$18", "$7", "$760" in green; the two equations build underneath in matching colors.
- 1:05 Stacked algebra: 18c + 18m = 936 above 18c + 7m = 760, a minus sign, the c terms crossing out, then 11m = 176 and m = 16.
- 1:40 Check card: "36 + 16 = 52" and "648 + 112 = 760", each with a green check.
- 1:55 The question text zooms in on "how many more cars than motorcycles". Callout: "Answer the question asked: c - m = 20."
- 2:15 Choices A, C, D each get a one-line reason. Ace looks at his circled 16, shrugs, and moves his pick to B.
- 2:30 Desmos panel, window x from 0 to 60 and y from 0 to 60: line x + y = 52 and line 18x + 7y = 760 crossing at (36, 16).
- 2:45 Recap card: "Name it. Count equation. Money equation. Solve, check, then answer the actual question."

## Desmos segment
1. Type `x+y=52`. A falling line through (52, 0) and (0, 52) appears.
2. Type `18x+7y=760`. A steeper falling line appears.
3. Click the crossing point: it reads (36, 16). Here x stands for cars and y for motorcycles.
4. Compute 36 - 16 = 20 by hand. Desmos finds the solution; you still answer the question.

## Practice prompt
A bookstore sells paperbacks for $9 each and hardcovers for $16 each. One afternoon it sold 45 books, all paperbacks or hardcovers, for a total of $510. How many hardcovers did it sell?
A) 15
B) 30
C) 45
D) 105

Answer: A) 15. Let p = paperbacks and h = hardcovers. p + h = 45 and 9p + 16h = 510. Multiply the first by 9: 9p + 9h = 405. Subtract from the second: 7h = 105, so h = 15 and p = 30. Check: 9(30) + 16(15) = 270 + 240 = 510. B is the number of paperbacks. C is the total number of books. D is 7h before dividing by 7.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
