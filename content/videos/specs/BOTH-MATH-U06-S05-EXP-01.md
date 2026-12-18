---
video_id: BOTH-MATH-U06-S05-EXP-01
title: Rational and radical equations
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve equations with a square root or a variable in a denominator, and checks every answer in the original equation to throw out extraneous solutions.

## Concepts
- A radical equation has the variable under a square root. Isolate the root, then square both sides.
- A rational equation has the variable in a denominator. Multiply both sides by the denominator to clear it.
- Squaring both sides or multiplying by an expression with x can create answers that do not work in the original equation. These are called extraneous solutions.
- A square root (the principal root) is never negative, and a denominator can never be 0.
- Every candidate answer must be checked in the original equation.

## Prerequisites
BOTH-MATH-U04-S05 (radicals), BOTH-MATH-U04-S06 (rational expressions), BOTH-MATH-U05-S01 (solving quadratics by factoring), all soft prerequisites.

## Outline
- 0:00 Hook: "sqrt(x + 5) = 4. Ace says x = 3." On screen, his work: 4 times 2 is 8, minus 5 is 3. Is he right?
- 0:25 What makes an equation radical or rational. The two moves: square to undo a root; multiply to clear a denominator.
- 1:00 Worked example 1: sqrt(x + 5) = 4.
- 1:50 Why checking matters: extraneous solutions, defined.
- 2:20 Worked example 2: 8/(x + 2) = x, a rational equation that becomes a quadratic.
- 3:40 The check rule card: square root results are never negative; denominators are never 0.
- 4:10 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A radical equation has a variable inside a square root, like sqrt(x + 5) = 4. To undo a square root, first get it alone on one side, then square both sides.
- Squaring means multiplying a quantity by itself. It is not the same as doubling. Ace doubled 4 to get 8; the square of 4 is 16.
- A rational equation has a variable in a denominator, like 8/(x + 2) = x. Multiply both sides by the denominator so it cancels.
- An extraneous solution is a number your algebra produces that does not make the original equation true. Squaring can turn a false statement like -3 = 3 into a true one, 9 = 9, and multiplying by an expression that equals 0 can hide a forbidden value.
- So the last step is always: plug each candidate into the original equation. Keep the ones that work.
- In 8/(x + 2) = x, x cannot be -2, because then the denominator is 0. Both answers we get, 2 and -4, pass the check, so both stay. Checking does not always remove something; it confirms.
- On the ACT: 4 choices (A to D). Online testers have Desmos built in; paper testers bring their own permitted calculator.
- On the SAT: multiple choice or a student-produced response. Desmos is in Bluebook for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: What value of x satisfies the equation sqrt(x + 5) = 4?
A. 3
B. 11
C. 16
D. 21
- The root is already alone. Square both sides: x + 5 = 16.
- Subtract 5: x = 11.
- Check: sqrt(11 + 5) = sqrt(16) = 4. True.
- Answer: B (11).
- A: 3 comes from doubling 4 instead of squaring it: 8 - 5. C: 16 is x + 5, one step short. D: 21 adds 5 instead of subtracting.

### Worked example 2 (test level)
On screen: Which choice lists every value of x that satisfies 8/(x + 2) = x?
A. {2}
B. {-4}
C. {-4, 2}
D. {-2, 4}
- Note x cannot be -2.
- Multiply both sides by (x + 2): 8 = x(x + 2) = x^2 + 2x.
- Set to 0: x^2 + 2x - 8 = 0.
- Factor: (x + 4)(x - 2) = 0, so x = -4 or x = 2.
- Check x = 2: 8/4 = 2. True. Check x = -4: 8/(-2) = -4. True.
- Answer: C ({-4, 2}).
- A and B each keep only one of two valid solutions. D factors with the two signs swapped, giving 4 and -2; and -2 is the forbidden value that makes the denominator 0.

## Traps to call out
- `extraneous_root` at 1:50 and 3:40: keeping an answer without checking it in the original equation.
- `missed_root` at 2:20: choices A and B stop after finding one solution.
- `sign_error` at 2:20: choice D factors x^2 + 2x - 8 with flipped signs.

## Visuals
- 0:00 Blueprint grid. "sqrt(x + 5) = 4" with Ace's scratch work "4 x 2 = 8, 8 - 5 = 3" beside it. Ace taps his pencil, pleased.
- 0:25 Two-panel card: "Radical: square both sides" with a root symbol; "Rational: multiply by the denominator" with a fraction bar.
- 1:00 Worked example 1 card, each step appearing beneath it. A callout: "Square, not double: 4^2 = 16".
- 1:50 Callout: "Extraneous solution: the algebra found it, the original equation rejects it." Small example: "-3 = 3 is false, but (-3)^2 = 3^2 is true."
- 2:20 Worked example 2 card. A red "x cannot be -2" tag sits under the denominator. Two green check marks appear next to 2 and -4.
- 3:40 Rule card: "sqrt(...) is never negative. A denominator is never 0. Check every answer." Ace looks back at his 3, tries it (sqrt(8) is not 4), and erases it.
- 4:10 Two-column card: "On the ACT: 4 choices; Desmos online or your own calculator on paper" | "On the SAT: multiple choice or enter your own answer; Desmos in Bluebook for all of Math".
- 4:30 Recap card: "Isolate. Square or clear. Solve. Check every answer." Then the practice prompt card.

## Desmos segment
- Type `y=8/(x+2)` and on a new line `y=x`. Desmos draws a two-branch curve and a line.
- Click the curve: gray intersection points appear at (-4, -4) and (2, 2). The x-coordinates, -4 and 2, are the solutions, matching worked example 2.

## Practice prompt
What value of x satisfies sqrt(3x - 2) + 4 = 9? (Enter your answer.)
Answer: 9. Subtract 4: sqrt(3x - 2) = 5. Square: 3x - 2 = 25. Add 2: 3x = 27, so x = 9. Check: sqrt(27 - 2) + 4 = 5 + 4 = 9. True.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
