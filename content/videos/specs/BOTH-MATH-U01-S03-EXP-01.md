---
video_id: BOTH-MATH-U01-S03-EXP-01
title: Solving linear and compound inequalities
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a linear inequality, flip the sign when multiplying or dividing by a negative, and solve and count the solutions of an "and" or "or" compound inequality.

## Concepts
An inequality compares two sides with <, >, <= (at most) or >= (at least); its solution is a whole range of numbers.
Solve it like an equation: add, subtract, multiply or divide both sides.
Multiplying or dividing both sides by a negative number reverses the direction of the sign.
A compound "and" inequality such as -5 < 2x + 3 <= 11 means both parts are true at once; do every step to all three parts.
A compound "or" inequality is true when either part is true; solve each part separately.
Strict signs (< and >) leave the endpoint out (open circle); <= and >= include it (closed circle).

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01).

## Outline
- 0:00 Hook: the test-level counting question on screen; Ace counts integers on a number line and lands on 9
- 0:20 What an inequality and its solution set are; open and closed circles
- 0:50 Same moves as equations, plus one new rule: a negative flips the sign
- 1:20 Why it flips: -2 < 3, but multiply both by -1 and 2 > -3
- 1:45 Worked example 1 (easy): 7 - 3x <= 19
- 2:40 Compound inequalities: "and" (between) and "or" (outside pieces)
- 3:10 Worked example 2 (test level): count the integers
- 4:20 Recap and practice prompt

## Script notes
- An inequality says one side is less than or greater than the other. Its solution set is every number that makes it true, usually a ray on the number line.
- The symbol <= reads "less than or equal to" (at most). The symbol >= reads "greater than or equal to" (at least). Strict signs < and > do not allow equality.
- On a number line, an open circle means the endpoint is not included; a closed (filled) circle means it is.
- Adding or subtracting any number, or multiplying or dividing by a positive number, keeps the sign the same.
- Multiplying or dividing by a negative number reverses the sign. Reason: multiplying by -1 mirrors every number across 0, so the order flips. -2 is less than 3, but 2 is greater than -3.
- A compound inequality joins two inequalities. "And" means both must be true, so the solution is the overlap: one stretch between two numbers. The three-part form a < (expression) <= b is an "and." Do each step to all three parts.
- "Or" means at least one must be true, so the solution is usually two pieces pointing away from each other, like x < -4 or x > 3.
- To count integers in a range, list them or use (last - first + 1), and watch whether each endpoint is included.

## Worked examples
### Worked example 1 (easy)
On screen:
Which of the following is the solution to the inequality 7 - 3x <= 19?
A) x <= -4
B) x <= 4
C) x >= 4
D) x >= -4

Steps:
1. Subtract 7 from both sides: -3x <= 12.
2. Divide both sides by -3 and reverse the sign: x >= -4.
3. Check a value in the solution, x = 0: 7 - 0 = 7, and 7 <= 19 is true. Check a value outside it, x = -5: 7 + 15 = 22, and 22 <= 19 is false.

Answer: D) x >= -4.

Why the wrong choices are wrong:
- A) x <= -4: right number, but the sign was not reversed after dividing by -3.
- B) x <= 4: divides by 3 instead of -3, losing both the negative and the flip.
- C) x >= 4: flips the sign but loses the negative on the 4.

### Worked example 2 (test level)
On screen:
How many integers x satisfy -5 < 2x + 3 <= 11?
A) 7
B) 8
C) 9
D) 16

Steps:
1. Subtract 3 from all three parts: -8 < 2x <= 8.
2. Divide all three parts by 2 (positive, so no flip): -4 < x <= 4.
3. -4 is not included (strict <); 4 is included (<=).
4. The integers are -3, -2, -1, 0, 1, 2, 3, 4. That is 8 integers. (Formula: 4 - (-3) + 1 = 8.)
5. Check the ends: x = 4 gives 2(4) + 3 = 11, and 11 <= 11 is true. x = -4 gives -5, and -5 < -5 is false.

Answer: B) 8.

Why the wrong choices are wrong:
- A) 7: treats both ends as strict and leaves out 4.
- C) 9: includes both ends, counting -4 too.
- D) 16: stops at -8 < 2x <= 8 and counts the integer values of 2x (-7 through 8) instead of x.

## Traps to call out
- `inequality_flip` at 1:45: dividing by -3 without reversing the sign (choice A in worked example 1).
- `partial_step` at 3:10: counting the values of 2x instead of x (choice D in worked example 2).
- `off_by_one` at 3:10: including or excluding an endpoint the wrong way (choices A and C in worked example 2).

## Visuals
- 0:00 Question card for worked example 2. Ace hops along a number line from -4 to 4, counting on his fingers, and holds up 9.
- 0:20 Symbol card: <, >, <= "at most", >= "at least". Number line examples: x > 2 with an open circle at 2 and arrow right; x <= -1 with a closed circle at -1 and arrow left.
- 1:20 Number line from -4 to 4 with dots at -2 and 3. Multiply by -1 animation: the dots mirror across 0 to 2 and -3, and the < between them turns into >.
- 1:45 Worked example 1, with the divide-by-negative step in orange and a curved "flip" arrow over the sign. Final number line: closed circle at -4, arrow right.
- 2:40 Two number lines: "and" with a shaded segment between two circles; "or" with two rays pointing outward.
- 3:10 Worked example 2. Three-part inequality with each step applied to all three parts (three arrows per step). Number line from -6 to 6: open circle at -4, closed circle at 4, shaded between, integer tick marks -3 to 4 lit and numbered 1 to 8. Ace's "9" sign gets a red slash; he checks the open circle at -4 and nods.
- 4:20 Recap card: "Negative multiply or divide: flip. And: between. Or: outside. Open circle out, closed circle in."

## Desmos segment
None.

## Practice prompt
Which of the following is the solution to the compound inequality 3x - 4 > 5 or 2x + 1 < -7?
A) x > 3
B) -4 < x < 3
C) x < -3 or x > 4
D) x < -4 or x > 3

Answer: D) x < -4 or x > 3. First part: 3x > 9, so x > 3. Second part: 2x < -8, so x < -4. "Or" keeps both pieces. A keeps only the first piece. B treats "or" as a between statement and reverses the pieces. C swaps the two boundary numbers.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
