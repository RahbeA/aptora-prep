---
video_id: ACT-MATH-U02-S03-EXP-01
title: Inverse functions
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find an inverse function by swapping x and y and solving, knows that f^-1 is not 1/f, and can turn a point on f into a point on f^-1.

## Concepts
- An inverse undoes a function: if f(a) = b, then f^-1(b) = a.
- To find a formula: write y = f(x), swap x and y, then solve for y.
- The undo steps come in reverse order: undo the last thing f did first.
- The -1 in f^-1 is not an exponent and not a reciprocal: f^-1(x) is not 1/f(x).
- On a graph, f^-1 is the reflection of f across the line y = x.
- A point (a, b) on f becomes the point (b, a) on f^-1.

## Prerequisites
ACT-MATH-U02-S02 (composite functions), video ACT-MATH-U02-S02-EXP-01. BOTH-MATH-U06-S01 (function notation).

## Outline
- 0:00 Hook: worked example 1 on screen. Ace picks the reciprocal, 4/(x + 12).
- 0:20 What an inverse is: f takes a to b, f^-1 takes b back to a.
- 0:50 Undo in reverse order, then the swap-and-solve method.
- 1:30 Worked example 1 (easy): the inverse of x/4 + 3.
- 2:30 The -1 is not a reciprocal.
- 2:50 Graphs: reflection across y = x, and (a, b) becomes (b, a).
- 3:20 Worked example 2 (test level): a point on the graph of f^-1.
- 4:15 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- An inverse function, written f^-1 and read "f inverse", undoes f. If f sends 8 to 5, then f^-1 sends 5 back to 8.
- Undo in reverse order, like taking off shoes and socks: f(x) = x/4 + 3 first divides by 4, then adds 3. To undo, subtract 3 first, then multiply by 4: f^-1(x) = 4(x - 3) = 4x - 12.
- The method that always works: write y = f(x), swap the letters x and y, and solve the new equation for y. The swap is the "inputs become outputs" step.
- For x/4 + 3: y = x/4 + 3. Swap: x = y/4 + 3. Subtract 3: x - 3 = y/4. Multiply by 4: y = 4x - 12.
- Check both directions with one number: f(8) = 2 + 3 = 5, and f^-1(5) = 20 - 12 = 8.
- The -1 is notation, not a power. For numbers, 5^-1 means 1/5, but f^-1(x) does not mean 1/f(x). 1/f(x) is the reciprocal, a different function.
- Graphs: swapping x and y reflects the graph across the line y = x. Every point (a, b) on f lands at (b, a) on f^-1.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). A one-number check like f(8) = 5, f^-1(5) = 8 tests any choice quickly.

## Worked examples
### Worked example 1 (easy)
On screen: Let f(x) = x/4 + 3. Which expression gives f^-1(x)?
A. 4x - 3
B. 4x - 12
C. 4x + 12
D. 4/(x + 12)
- Write y = x/4 + 3. Swap: x = y/4 + 3.
- Subtract 3: x - 3 = y/4.
- Multiply both sides by 4: y = 4(x - 3) = 4x - 12.
- Check: f(8) = 8/4 + 3 = 5, and 4(5) - 12 = 8.
- Answer: B (4x - 12).
- A: multiplies by 4 first and then subtracts 3, undoing the steps in the wrong order. Check: 4(5) - 3 = 17, not 8. C: adds 3 instead of subtracting it before multiplying. D: is 1/f(x) = 1/(x/4 + 3) = 4/(x + 12), the reciprocal.

### Worked example 2 (test level)
On screen: Let f(x) = x^3 - 4. Which point lies on the graph of y = f^-1(x)?
A. (2, 4)
B. (2, 1/4)
C. (4, 2)
D. (4, -2)
- Find a point on f: f(2) = 2^3 - 4 = 8 - 4 = 4, so (2, 4) is on f.
- Swap the coordinates: (4, 2) is on f^-1.
- Check: f^-1(4) asks which input gives 4. f(2) = 4, so f^-1(4) = 2.
- Answer: C ((4, 2)).
- A: (2, 4) is on f itself; the coordinates were never swapped. B: flips the output into 1/4, the reciprocal idea. D: has the right x but the wrong sign; f(-2) = -8 - 4 = -12, not 4.

## Traps to call out
- `reciprocal_inverse` at 0:00 and 2:30: choice D in worked example 1 and choice B in worked example 2 treat f^-1 as 1/f.
- `wrong_order` at 1:30: choice A in worked example 1 undoes the steps in the original order.
- `sign_error` at 1:30 and 3:20: choice C in worked example 1 and choice D in worked example 2.

## Visuals
- 0:00 Blueprint grid background. Worked example 1 card. Ace writes "1/f(x)" and picks D, nonverbal.
- 0:20 Two arrows between number bubbles: "8 -> f -> 5" on top, "5 -> f^-1 -> 8" underneath in the opposite direction.
- 0:50 Step strip: "divide by 4, then add 3" above "subtract 3, then multiply by 4" with the order arrows reversed. Then the swap: "y = x/4 + 3" becomes "x = y/4 + 3" with the x and y tiles physically trading places.
- 1:30 Worked example 1 steps, choice B highlighted. Check line: "f(8) = 5, f^-1(5) = 8".
- 2:30 Text card: "5^-1 = 1/5, but f^-1(x) is NOT 1/f(x)". Ace erases his "1/f(x)".
- 2:50 Graph, x and y from -6 to 10: y = x/4 + 3 in blue, y = 4x - 12 in green, the line y = x dashed. Points (8, 5) and (5, 8) marked with a mirror arrow across y = x.
- 3:20 Worked example 2 card, then "(2, 4) on f" and "(4, 2) on f^-1" with the coordinates swapping places.
- 4:15 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online; paper testers bring a permitted calculator."
- 4:30 Recap card: "Swap x and y, solve for y. Undo in reverse. (a, b) becomes (b, a). Not 1/f." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Let f(x) = 2x + 10. What is the value of f^-1(4)?

Answer: -3. f^-1(4) is the input that gives 4: 2x + 10 = 4, so 2x = -6 and x = -3. Check: f(-3) = -6 + 10 = 4. Plugging 4 into f gives 18, which runs the function forward instead of backward.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
