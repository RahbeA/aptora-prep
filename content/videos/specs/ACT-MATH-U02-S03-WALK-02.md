---
video_id: ACT-MATH-U02-S03-WALK-02
title: Inverse functions: worked problem 2
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find one value of an inverse, f^-1(b), by solving f(x) = b without finding the inverse formula, and can read the same value from a table or graph.

## Concepts
- Read f^-1(b) as a question: which input gives the output b?
- Set f(x) = b and solve for x. No inverse formula is needed.
- In a table, find b in the output column and read its input. On a graph, the point (a, b) on f means (b, a) is on f^-1.
- Check by putting the answer into f: it must give b.

## Prerequisites
ACT-MATH-U02-S03-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:10 Step 1: translate f^-1(8) into "which input makes f(x) = 8?"
- 0:25 Step 2: set 3 + sqrt(4x + 1) = 8 and solve: subtract 3, square, solve.
- 1:00 Step 3: the same answer from a table of f, and from the swapped point on the graph.
- 1:25 Step 4: check f(6) = 8.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- f^-1(8) means "the input that f turns into 8." So instead of finding a whole inverse formula, solve the equation f(x) = 8.
- 3 + sqrt(4x + 1) = 8. Take 3 away from both sides: sqrt(4x + 1) = 5.
- Square both sides: 4x + 1 = 25. Subtract 1: 4x = 24. Divide by 4: x = 6.
- The domain of f is x >= -1/4 (the inside of the root must be at least 0), and 6 is in it.
- Table view: list a few inputs, 0, 2 and 6. Their outputs are f(0) = 3 + 1 = 4, f(2) = 3 + 3 = 6 and f(6) = 3 + 5 = 8. Find 8 among the outputs: it sits next to the input 6.
- Graph view: (6, 8) is on the graph of f, so (8, 6) is on the graph of f^-1. The second coordinate, 6, is f^-1(8).
- Check: f(6) = 3 + sqrt(25) = 3 + 5 = 8.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Plugging each choice into f and looking for 8 also works.

## Worked examples
### The problem
On screen: Let f(x) = 3 + sqrt(4x + 1). Find f^-1(8).
A. 25
B. 6
C. 30
D. 1
- f^-1(8) is the input that gives 8. Set f(x) = 8: 3 + sqrt(4x + 1) = 8.
- Take away 3: sqrt(4x + 1) = 5.
- Square both sides: 4x + 1 = 25.
- Solve: 4x = 24, so x = 6.
- Check: f(6) = 3 + sqrt(24 + 1) = 3 + 5 = 8.
- Answer: B (6).
- A: 25 is the value of 4x + 1, a step before x. It stops early. C: adds 3 to the 8 instead of subtracting, so sqrt(4x + 1) = 11, 4x + 1 = 121, x = 30. Check: f(30) = 3 + 11 = 14. D: skips squaring and solves 4x + 1 = 5. Check: f(1) = 3 + sqrt(5), about 5.24.

## Traps to call out
- `partial_step` at 1:40: choice A stops at 4x + 1 = 25.
- `sign_error` at 1:40: choice C moves the 3 with the wrong sign.
- `forgot_square` at 1:40: choice D uses 5 where its square, 25, was needed.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:10 Translation card: "f^-1(8) = ?" becomes "f( ? ) = 8".
- 0:25 Solve lines with side tags: "take away 3", "square both sides", "subtract 1", "/ 4". Final "x = 6" boxed.
- 1:00 Table panel: x column 0, 2, 6 and f(x) column 4, 6, 8. The 8 glows and an arrow points left to the 6. Next to it, a graph of y = 3 + sqrt(4x + 1), x from 0 to 15, y from 0 to 12, with (6, 8) marked, and a small swapped point "(8, 6) on f^-1".
- 1:25 Check line: "f(6) = 3 + 5 = 8" with a green check. Choice B highlighted. Ace drops the number 6 into a slot labeled "input", nonverbal.
- 1:40 Red labels: A "that's 4x + 1", C "+ 3 instead of taking 3 away", D "didn't square". Their failed checks shown: f(30) = 14 and f(1) about 5.24.
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:45 Recap: "f^-1(b): which input gives b? Solve f(x) = b, then check." Practice prompt card.

## Desmos segment
None.

## Practice prompt
The table shows some values of a one-to-one function g.

x: -1, 0, 2, 3, 6
g(x): 4, 6, -1, 0, 2

What is the value of g^-1(2) + g^-1(0)?

Answer: 9. g^-1(2) is the input whose output is 2: g(6) = 2, so g^-1(2) = 6. g^-1(0): g(3) = 0, so g^-1(0) = 3. Total 6 + 3 = 9. Reading the table forward, g(2) + g(0) = -1 + 6 = 5, answers a different question.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
